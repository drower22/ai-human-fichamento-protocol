#!/usr/bin/env python3
"""Autorreparo dos fichamentos da série ai-api/ (Claude corrige o próprio
trabalho): coleta os erros do verificador mecânico e devolve ao modelo o
artigo completo + fichamento atual + lista de erros, exigindo quotes
literais. A série permanece produzida pelo Claude — registramos o reparo
em `api_repair` dentro do JSON.

Uso: scripts/repair_r2_api.py [A18 A28 ...]   (default: todos com erro)
"""
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fichamento import paths  # noqa: E402
from fichamento.generate import _normalize, _fix_null_strings  # noqa: E402
from fichamento.llm import call_model  # noqa: E402
from fichamento.models import FichamentoContent  # noqa: E402

MODEL = "anthropic/claude-sonnet-5-5"
TEMPERATURE = 1.0
MAX_ROUNDS = 3

REF = re.compile(r"p\.(\d+)(?:/L(\d+)(?:-(\d+))?)?")


def load_md(article_id):
    page_lines, cur, text = {}, None, {}
    for ln in paths.md_path(article_id).read_text().splitlines():
        m = re.match(r"<<p\.(\d+)", ln)
        if m:
            cur = int(m.group(1))
            page_lines[cur] = []
            continue
        m = re.match(r"L(\d+)\| ?(.*)", ln)
        if m and cur:
            page_lines[cur].append(int(m.group(1)))
            text[int(m.group(1))] = m.group(2)
    return page_lines, text


def collect_errors(art, c):
    """Mesma lógica de verify_fichamento.py, mas estruturada."""
    page_lines, text = load_md(art)
    errors = []

    def span(ref):
        m = REF.fullmatch(ref)
        p = int(m.group(1))
        if not m.group(2):
            return p, page_lines[p]
        a, b = int(m.group(2)), int(m.group(3) or m.group(2))
        return p, list(range(a, b + 1))

    def check_ref(ref, where):
        if not REF.fullmatch(ref):
            errors.append({"where": where, "kind": "formato_invalido", "ref": ref})
            return None
        p, ls = span(ref)
        bad = [n for n in ls if n not in page_lines.get(p, [])]
        if bad:
            errors.append({"where": where, "kind": "linha_fora_da_pagina",
                           "ref": ref, "bad_lines": bad[:4]})
            return None
        return ls

    def joined(lines):
        out = ""
        for n in lines:
            t = text[n].strip()
            out = (out[:-1] + t) if out.endswith("-") else ((out + " " + t) if out else t)
        return re.sub(r"\s+", " ", out)

    def check_quote(q, refs, where):
        lines = []
        for r in refs:
            ls = check_ref(r, where)
            if ls:
                lines += ls
        if not q or not lines:
            return
        pool = joined(sorted(set(lines)))
        raw = "".join(text[n].strip() for n in sorted(set(lines))).replace("-", "")
        ok = (re.sub(r"\s+", " ", q) in pool
              or re.sub(r"[\s-]", "", q) in raw.replace(" ", ""))
        if not ok:
            errors.append({"where": where, "kind": "quote_nao_encontrada",
                           "quote": q, "source_refs": refs})

    for blob in (c.get("executive_summary", ""), c.get("research_question", ""),
                 (c.get("contribution") or {}).get("theoretical", ""),
                 (c.get("contribution") or {}).get("practical", ""),
                 (c.get("methodology") or {}).get("analysis_note", "")):
        for r in re.findall(r"p\.\d+/L\d+(?:-\d+)?", blob):
            check_ref(r, "inline")

    for i, v in enumerate(c.get("theory_verdicts", [])):
        if v["verdict"] != "does_not_use" and not v["source_refs"]:
            errors.append({"where": f"theory_verdicts[{i}] ({v['item_id']})",
                           "kind": "veredito_sem_ref"})
        check_quote(v.get("quote", ""), v["source_refs"],
                    f"theory_verdicts[{i}] {v.get('name', '')[:30]}")
    for i, k in enumerate(c.get("key_concepts", [])):
        check_quote(k.get("quote", ""), k["source_refs"],
                    f"key_concepts[{i}] {k['concept'][:30]}")
    for i, f in enumerate(c.get("main_findings", [])):
        check_quote(f.get("quote", ""), f["source_refs"],
                    f"main_findings[{i}] {f['finding'][:35]}")
    for r in (c.get("methodology") or {}).get("source_refs", []):
        check_ref(r, "methodology.source_refs")
    return errors


PROMPT = """Você produziu o fichamento JSON abaixo, mas a auditoria mecânica encontrou
erros de citação. O artigo fonte segue no final, com linhas Lnnn e páginas
<<p.N>>.

ERROS ENCONTRADOS:
{errors}

FICHAMENTO ATUAL (JSON):
{content}

TAREFA: devolva o MESMO fichamento JSON completo e válido, corrigindo APENAS
os itens com erro:
- "quote" deve ser substring LITERAL do artigo, copiada caractere a caractere
  das linhas referenciadas (permitido unir linhas vizinhas com espaço e
  desfazer hifenização de quebra de linha). Se a evidência está em outra
  linha, corrija "source_refs" para a linha/página correta. Se não existe
  trecho que comprove, use "".
- ref "fora da página": corrija página/linha para onde o trecho realmente
  está no artigo.
- Formato de ref: "p.N/Lnnn" ou "p.N/Lnnn-mmm" (o segundo número NÃO leva L).
- Não altere nenhum outro campo, texto ou conteúdo.

Responda APENAS com o JSON corrigido, sem comentários.

ARTIGO:
{document}
"""


def repair(art):
    path = paths.fichamento_path(2, art, "ai-api")
    doc = json.loads(path.read_text())
    md = paths.md_path(art).read_text()
    for rnd in range(1, MAX_ROUNDS + 1):
        errors = collect_errors(art, doc["content"])
        if not errors:
            print(f"{art}: limpo (rodada {rnd - 1} de reparo)")
            return True
        print(f"{art}: {len(errors)} erros -> reparo {rnd}")
        prompt = PROMPT.format(
            errors=json.dumps(errors, ensure_ascii=False, indent=1),
            content=json.dumps(doc["content"], ensure_ascii=False),
            document=md,
        )
        data, meta = call_model(MODEL, prompt, TEMPERATURE)
        data = _normalize(data)
        _fix_null_strings(data)
        try:
            content = FichamentoContent.model_validate(data)
        except Exception as e:
            print(f"{art}: reparo inválido ({type(e).__name__}), tentando de novo")
            continue
        doc["content"] = content.model_dump()
        doc.setdefault("api_repair", []).append({
            "round": rnd, "model": MODEL, "errors_before": len(errors),
            "at": datetime.now(timezone.utc).isoformat(),
            "output_tokens": meta.get("output_tokens"),
        })
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False))
    errors = collect_errors(art, doc["content"])
    print(f"{art}: {'limpo' if not errors else str(len(errors)) + ' erros restantes'}")
    return not errors


arts = [a for a in sys.argv[1:] if a.startswith("A")] or \
    [f"A{n:02d}" for n in range(17, 33)]
fails = []
t0 = time.time()
for art in arts:
    path = paths.fichamento_path(2, art, "ai-api")
    if not path.exists():
        print(f"{art}: sem fichamento ai-api, pulando")
        continue
    if not repair(art):
        fails.append(art)
print(f"\n{time.time() - t0:.0f}s | limpos: {len(arts) - len(fails)}/{len(arts)}"
      + (f" | restam: {fails}" if fails else ""))
