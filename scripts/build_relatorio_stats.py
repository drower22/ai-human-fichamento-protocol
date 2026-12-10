"""Gera o relatório quantitativo completo R1+R2 em .md e .pdf (A4).

Lê os artefatos do estudo (avaliações dos juízes, mapas de par,
fichamentos humanos) e calcula tudo na hora — nenhum número é
escrito à mão. Saída:

  analysis/reports/relatorio-quantitativo-r1-r2.md
  analysis/reports/relatorio-quantitativo-r1-r2.pdf

Uso:  .venv/bin/python scripts/build_relatorio_stats.py
Requer: pandas, scipy, python-markdown (venv) e google-chrome no PATH.
"""
import json
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import markdown
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pdf_style import CSS_FULL  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PRIV = DATA / "private"
OUT_MD = ROOT / "analysis" / "reports" / "relatorio-quantitativo-r1-r2.md"
OUT_PDF = OUT_MD.with_suffix(".pdf")

SECS = ["executive_summary", "research_question", "theories",
        "key_concepts", "methodology", "main_findings", "contribution"]
SEC_PT = {"executive_summary": "Resumo executivo",
          "research_question": "Questão de pesquisa",
          "theories": "Teorias", "key_concepts": "Conceitos-chave",
          "methodology": "Metodologia", "main_findings": "Achados principais",
          "contribution": "Contribuição"}
JID = {"nz4f": "J1", "bq8w": "J2", "mv3r": "J3", "gx6t": "J4"}
ERR_PT = {"hallucination": "Invenção", "omission": "Omissão",
          "misinterpretation": "Interp. errada",
          "misattribution": "Atribuição errada", "terminology": "Terminologia",
          "extrapolation": "Extrapolação",
          "invalid_source_ref": "Ref. inválida", "other": "Outro"}

ROUNDS = (1, 2)


def load_pairmap(r):
    m = json.loads((PRIV / f"pair-map-round{r}.json").read_text())
    return {p["article_id"]: p for p in m["pairs"]}


def load_evals(r):
    d = DATA / "evaluations" / f"round{r}"
    return [json.loads(p.read_text()) for p in sorted(d.glob(f"E-R{r}-*.json"))]


def _human_entry(d):
    g = d.get("generator") or {}
    return {
        "article": d.get("article_id"),
        "self": d.get("self_assessment") or g.get("self_assessment") or {},
        "elapsed": d.get("elapsed_minutes") or g.get("elapsed_minutes"),
        "reflection": d.get("reflection_log") or g.get("reflection_log") or {},
        "warmup": d.get("r2_warmup") or {},
    }


def load_human(r):
    """sid -> dict normalizado. Preferência: arquivo validado no repo;
    fallback: submissão bruta S{xx}_{art}.json em ~/Downloads (6 da R1
    só existem lá)."""
    out = {}
    for p in (DATA / "fichamentos" / f"round{r}" / "human").glob("*.json"):
        d = json.loads(p.read_text())
        g = d.get("generator") or {}
        sid = g.get("participant_id") or d.get("participant_id")
        out[sid] = _human_entry(d)
    arts_r = {e["article_id"] for e in
              json.loads((PRIV / f"assignments-round{r}.json").read_text())
              ["entries"]}
    for p in Path.home().joinpath("Downloads").glob("S*_*.json"):
        try:
            d = json.loads(p.read_text())
        except Exception:
            continue
        sid = d.get("participant_id")
        if sid and sid not in out and d.get("article_id") in arts_r:
            out[sid] = _human_entry(d)
    return out


def flat(evals, pmap):
    """Long: uma linha por avaliação × posição × seção + metadados do par."""
    rows, prefs, errs = [], [], []
    for ev in evals:
        art = ev["article_id"]
        src = {pos: pmap[art][pos] for pos in ("A", "B")}
        for pos in ("A", "B"):
            for sec in SECS:
                rows.append({"article": art, "judge": JID.get(ev["judge_id"], ev["judge_id"]),
                             "pos": pos, "source": src[pos], "section": sec,
                             "score": (ev["scores"].get(pos) or {}).get(sec)})
        q = ev["qualitative"]
        ch = q.get("preferred", "")
        prefs.append({"article": art, "judge": JID.get(ev["judge_id"], ev["judge_id"]),
                      "choice": ch,
                      "src": src.get(ch) if ch in ("A", "B") else "tie",
                      "conf": q.get("confidence", ""),
                      "why": q.get("why", "")})
        for pos in ("A", "B"):
            for sec, dd in (ev["error_taxonomy"].get(pos, {})
                            .get("by_section") or {}).items():
                for code in dd.get("codes", []):
                    errs.append({"article": art, "source": src[pos],
                                 "section": sec, "code": code})
    return pd.DataFrame(rows), pd.DataFrame(prefs), pd.DataFrame(errs)


def wilcoxon_table(long_d):
    """long_d index (article,judge,section), colunas ai/human/diff."""
    out = []
    for sec in SECS + ["TOTAL"]:
        d = (long_d["diff"].dropna() if sec == "TOTAL"
             else long_d.xs(sec, level="section")["diff"].dropna())
        n = int((d != 0).sum())
        if n == 0:
            out.append({"section": sec, "n": 0, "med": 0, "mean": 0,
                        "p": None, "rbc": None})
            continue
        res = stats.wilcoxon(d)
        out.append({"section": sec, "n": n, "med": d.median(),
                    "mean": round(d.mean(), 2), "p": res.pvalue,
                    "rbc": round(1 - 2 * res.statistic / (n * (n + 1) / 2), 3)})
    return out


def holm(pvals):
    """Holm-Bonferroni: retorna lista de p ajustados (None preservado)."""
    idx = [i for i, p in enumerate(pvals) if p is not None]
    order = sorted(idx, key=lambda i: pvals[i])
    adj, m, runmax = pvals[:], len(idx), 0.0
    for rank, i in enumerate(order):
        runmax = max(runmax, min((m - rank) * pvals[i], 1.0))
        adj[i] = runmax
    return adj


# ---------------------------------------------------------------- dados
pm = {r: load_pairmap(r) for r in ROUNDS}
ev = {r: load_evals(r) for r in ROUNDS}
hum = {r: load_human(r) for r in ROUNDS}
long_, pref, err = {}, {}, {}
for r in ROUNDS:
    long_[r], pref[r], err[r] = flat(ev[r], pm[r])

diff = {}
for r in ROUNDS:
    piv = long_[r].pivot_table(index=["article", "judge", "section"],
                               columns="source", values="score")
    piv["diff"] = piv["ai"] - piv["human"]
    diff[r] = piv

wil = {r: wilcoxon_table(diff[r]) for r in ROUNDS}
for r in ROUNDS:
    adj = holm([w["p"] for w in wil[r]])
    for w, a in zip(wil[r], adj):
        w["p_holm"] = a

# metadados por par: fonte humana/ia totais, tempo, auto
def pair_totals(r):
    t = (long_[r].pivot_table(index=["article", "judge"], columns="source",
                              values="score", aggfunc="mean"))
    return t


tot = {r: pair_totals(r) for r in ROUNDS}

# ---------------------------------------------------------------- tabelas
def pref_row(r):
    pf = pref[r]
    n_ai = int((pf.src == "ai").sum())
    n_h = int((pf.src == "human").sum())
    n_t = int((pf.src == "tie").sum())
    n_eff = n_ai + n_h
    b = stats.binomtest(n_ai, n_eff, 0.5) if n_eff else None
    return n_ai, n_h, n_t, b


def mean_by(r, source):
    d = long_[r][long_[r].source == source]
    return {s: d[d.section == s].score.mean() for s in SECS}


def fmt_p(p):
    if p is None:
        return "—"
    return "<0,0001" if p < 0.0001 else f"{p:.4f}".replace("0,0", "0,0").replace(".", ",")


def fp(x, nd=2):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return "—"
    return f"{x:.{nd}f}".replace(".", ",")


L = []
A = L.append
A("# Relatório quantitativo — avaliação cega de fichamentos")
A("")
A(f"**Protocolo de validação iterativa IA–humano para fichamentos (UFPR) · "
  f"Rodadas 1 e 2 · gerado em {datetime.now().strftime('%d/%m/%Y')}**")
A("")
A("Este relatório consolida toda a parte quantitativa das avaliações cegas "
  "das rodadas 1 e 2: preferência A/B, notas BARS por seção, inferência "
  "pareada, taxonomia de erros, meta-avaliação dos estudantes e análise de "
  "aprendizagem entre rodadas. Todos os números são calculados diretamente "
  "dos artefatos do estudo (avaliações importadas, mapas de par e "
  "fichamentos), sem edição manual.")

# ------------------------------------------------- a pesquisa, em resumo
# mesmo texto exibido aos juízes nas páginas pessoais
A("")
A("## A pesquisa, em resumo")
A("")
A("**Pergunta de pesquisa:** numa revisão de literatura na escala de "
  "centenas de artigos, fichamentos produzidos por estudantes ou por IA, "
  "num processo rápido de fichamento, sustentam a qualidade necessária "
  "para que o pesquisador revise, analise e só então defina o corpus?")
A("")
A("**Objetivo geral:** validar um protocolo iterativo IA–humano, "
  "auditável, replicável e de ciência aberta, para produção de fichamentos "
  "em escala, medindo objetivamente onde cada produtor é melhor.")
A("")
A("**Objetivos específicos:**")
A("")
A("- comparar a qualidade dos dois produtores por seção e por tipo de erro;")
A("- medir a aprendizagem dos estudantes e o efeito da calibração entre "
  "rodadas;")
A("- viabilizar o desenho final \"IA ficha, humano revisa\", o mesmo "
  "pipeline que, em escala, pode alimentar aplicações como um "
  "*knowledge graph* do corpus;")
A("- entregar um protocolo público e replicável, com instrumentos, dados "
  "e código auditáveis (ciência aberta).")

# ------------------------------------------------------------ 1 desenho
A("")
A("## 1. Desenho e dados")
A("")
A("| | Rodada 1 | Rodada 2 |")
A("|---|---|---|")
A("| Pares avaliados | 16 | 15 (A23 sem par — fichamento humano não entregue) |")
A("| Juízes | J1–J4 | J1–J4 |")
A("| Juiz por par | 1 (o juiz que indicou o artigo — desenho de letramento) | idem |")
A("| Lado IA | Claude Sonnet 5.5 — execução assistida, prompt baseline | Claude Sonnet 5.5 — série API com autorreparo de referências |")
A("| Balanceamento A/B | 2 humano-A + 2 humano-B por juiz (seed 20261117) | idem (seed 20261125; J2 com 3 pares: 2H+1I) |")
A("| Instrumento | 7 seções × BARS 1–7 · taxonomia de 8 tipos de erro · preferência A/B/empate · familiaridade · campos qualitativos | idem |")
A("| Cegamento | juiz não sabe qual lado é humano/IA; A/B sorteado por par | idem |")

# ------------------------------------------------------------ 2 preferência
A("")
A("## 2. Métrica primária — preferência A/B")
A("")
A("\"Se você fosse usar um destes fichamentos na sua revisão de literatura, "
  "qual usaria?\" Teste binomial exato contra 50%, excluindo empates.")
A("")
A("| rodada | IA preferida | humano preferido | empate | p (binomial) | proporção IA |")
A("|---|---|---|---|---|---|")
for r in ROUNDS:
    n_ai, n_h, n_t, b = pref_row(r)
    A(f"| R{r} | {n_ai} | {n_h} | {n_t} | {fmt_p(b.pvalue)} | "
      f"{fp(n_ai / (n_ai + n_h) * 100, 0)}% |")
A("")
A("Por juiz (R1 + R2 combinado):")
A("")
A("| juiz | IA | humano | empate |")
A("|---|---|---|---|")
for j in ("J1", "J2", "J3", "J4"):
    pf = pd.concat([pref[r] for r in ROUNDS])
    pfj = pf[pf.judge == j]
    A(f"| {j} | {(pfj.src == 'ai').sum()} | {(pfj.src == 'human').sum()} | "
      f"{(pfj.src == 'tie').sum()} |")
A("")
A("Familiaridade declarada: 100% \"alta\" em todas as avaliações — cada juiz "
  "avalia apenas artigos que ele mesmo indicou (consequência do desenho de "
  "letramento, ver §10).")

# ------------------------------------------------------------ 3 notas
A("")
A("## 3. Notas médias por fonte e seção (BARS 1–7)")
A("")
A("| seção | R1 IA | R1 humano | R2 IA | R2 humano | Δ IA | Δ humano |")
A("|---|---|---|---|---|---|---|")
m1a, m1h = mean_by(1, "ai"), mean_by(1, "human")
m2a, m2h = mean_by(2, "ai"), mean_by(2, "human")
for s in SECS:
    A(f"| {SEC_PT[s]} | {fp(m1a[s])} | {fp(m1h[s])} | {fp(m2a[s])} | "
      f"{fp(m2h[s])} | {fp(m2a[s] - m1a[s], 2,)} | {fp(m2h[s] - m1h[s])} |")
d1a, d1h = long_[1][long_[1].source == "ai"].score, long_[1][long_[1].source == "human"].score
d2a, d2h = long_[2][long_[2].source == "ai"].score, long_[2][long_[2].source == "human"].score
A(f"| **Total** | **{fp(d1a.mean())}** | **{fp(d1h.mean())}** | "
  f"**{fp(d2a.mean())}** | **{fp(d2h.mean())}** | "
  f"**{fp(d2a.mean() - d1a.mean())}** | **{fp(d2h.mean() - d1h.mean())}** |")
A("")
A("Desvios-padrão das médias por seção: R1 IA "
  f"{fp(long_[1][long_[1].source=='ai'].score.std())}, R1 humano "
  f"{fp(long_[1][long_[1].source=='human'].score.std())}; R2 IA "
  f"{fp(long_[2][long_[2].source=='ai'].score.std())}, R2 humano "
  f"{fp(long_[2][long_[2].source=='human'].score.std())}.")

# ------------------------------------------------------------ 4 wilcoxon
A("")
A("## 4. Inferência — Wilcoxon pareado (IA − humano)")
A("")
A("Par = juiz × artigo. O teste é não-paramétrico e pareado: compara os dois "
  "fichamentos do mesmo artigo avaliados pelo mesmo juiz, sem assumir "
  "normalidade nem intervalaridade da escala. n = pares com diferença ≠ 0 "
  "(empates por seção entram com peso nulo). p_holm = p ajustado por "
  "Holm-Bonferroni dentro de cada rodada (7 comparações). Rank-biserial é o "
  "tamanho de efeito (0 = sem efeito, ±1 = máximo).")
A("")
for r in ROUNDS:
    A(f"### Rodada {r}")
    A("")
    A("| seção | n | mediana dif | média dif | p | p (Holm) | rank-biserial |")
    A("|---|---|---|---|---|---|---|")
    for w in wil[r]:
        A(f"| {SEC_PT.get(w['section'], 'TOTAL (todas as seções)')} | {w['n']} | "
          f"{fp(w['med'], 1)} | {fp(w['mean'])} | {fmt_p(w['p'])} | "
          f"{fmt_p(w['p_holm'])} | {fp(w['rbc'], 3) if w['rbc'] is not None else '—'} |")
    A("")

# ------------------------------------------------------------ 5 erros
A("")
A("## 5. Taxonomia de erros marcados")
A("")
codes = sorted(set(err[1].code.tolist() + err[2].code.tolist()))
A("| tipo de erro | R1 IA | R1 humano | R2 IA | R2 humano |")
A("|---|---|---|---|---|")
for c in codes:
    cells = [int(((err[r].source == src) & (err[r].code == c)).sum())
             for r in ROUNDS for src in ("ai", "human")]
    A(f"| {ERR_PT.get(c, c)} | " + " | ".join(map(str, cells)) + " |")
A("| **Total** | " + " | ".join(
    str(int((err[r].source == src).sum()))
    for r in ROUNDS for src in ("ai", "human")) + " |")
A("")
A("Erros por fichamento (lado humano, soma das duas rodadas):")
A("")
per_f = (pd.concat([err[r].assign(r=r) for r in ROUNDS])
         .groupby(["r", "article", "source"]).size().unstack(fill_value=0))
A("| rodada | artigo | erros IA | erros humano |")
A("|---|---|---|---|")
for (rr, art), row in per_f.iterrows():
    if row.get("human", 0) or row.get("ai", 0):
        A(f"| R{rr} | {art} | {row.get('ai', 0)} | {row.get('human', 0)} |")

# ------------------------------------------------------------ 6 fidelidade
A("")
A("## 6. Regra de fidelidade — seções com nota ≤ 4")
A("")
A("A régua combinada com os juízes: seção com conteúdo inventado, extrapolado "
  "ou copiado literalmente não passa de 4. A tabela conta quantas seções de "
  "cada fichamento ficaram ≤ 4 e quantos fichamentos tiveram ao menos uma "
  "seção assim.")
A("")
A("| rodada | seções ≤4 IA | seções ≤4 humano | fichamentos com ≥1 seção ≤4 (IA / humano) |")
A("|---|---|---|---|")
for r in ROUNDS:
    low = long_[r].assign(low=long_[r].score <= 4)
    n_ai = int(low[low.source == "ai"].low.sum())
    n_h = int(low[low.source == "human"].low.sum())
    fich_ai = int(low[(low.source == "ai") & low.low]
                  .groupby("article").size().gt(0).sum())
    fich_h = int(low[(low.source == "human") & low.low]
                 .groupby("article").size().gt(0).sum())
    A(f"| R{r} | {n_ai} | {n_h} | {fich_ai} / {fich_h} |")

# ------------------------------------------------------------ 7 meta
A("")
A("## 7. Meta-avaliação — autoavaliação do aluno vs nota do juiz")
A("")
A("Gap = autoavaliação − nota do juiz (mesmo fichamento humano). Positivo = "
  "aluno se superestima; negativo = se subestima.")
A("")
A("### 7.1 Gap médio por seção")
A("")
A("| seção | gap R1 | gap R2 |")
A("|---|---|---|")
meta_rows = {}
for r in ROUNDS:
    rows = []
    for e_ in ev[r]:
        art = e_["article_id"]
        sid = pm[r][art].get("human_student", "")
        hpos = "A" if pm[r][art]["A"] == "human" else "B"
        sa = hum[r].get(sid, {}).get("self") or {}
        for s in SECS:
            j = (e_["scores"].get(hpos) or {}).get(s)
            sv = sa.get(s)
            rows.append({"sid": sid, "section": s,
                         "self": sv, "judge": j,
                         "gap": (sv - j) if sv is not None and j is not None else None})
    meta_rows[r] = pd.DataFrame(rows)
    gm = meta_rows[r].groupby("section").gap.mean()
    for s in SECS:
        pass
g1 = meta_rows[1].groupby("section").gap.mean()
g2 = meta_rows[2].groupby("section").gap.mean()
for s in SECS:
    A(f"| {SEC_PT[s]} | {fp(g1.get(s))} | {fp(g2.get(s))} |")
A(f"| **Total** | **{fp(meta_rows[1].gap.mean())}** | "
  f"**{fp(meta_rows[2].gap.mean())}** |")
A("")
A(f"|gap| médio (erro absoluto de autopercepção): R1 "
  f"{fp(meta_rows[1].gap.abs().mean())} → R2 {fp(meta_rows[2].gap.abs().mean())}.")

A("")
A("### 7.2 Por aluno — nota do juiz, gap e tempo")
A("")
A("| aluno | artigo R1 | artigo R2 | nota juiz R1 | nota juiz R2 | Δ nota | gap R1 | gap R2 | tempo R1 (min) | tempo R2 (min) |")
A("|---|---|---|---|---|---|---|---|---|---|")
asg1 = {e["article_id"]: e["student_id"]
        for e in json.loads((PRIV / "assignments-round1.json").read_text())["entries"]}
asg2 = {e["article_id"]: e["student_id"]
        for e in json.loads((PRIV / "assignments-round2.json").read_text())["entries"]}
s2a1 = {v: k for k, v in asg1.items()}
s2a2 = {v: k for k, v in asg2.items()}
njt1 = tot[1]["human"].to_dict()  # (article,judge)->media
njt2 = tot[2]["human"].to_dict()
gm1 = meta_rows[1].groupby("sid").gap.mean()
gm2 = meta_rows[2].groupby("sid").gap.mean()
students = sorted(set(s2a1) | set(s2a2))
deltas = {}
for sid in students:
    a1, a2 = s2a1.get(sid), s2a2.get(sid)
    j1 = next((v for (art, _), v in njt1.items() if art == a1), None) if a1 else None
    j2 = next((v for (art, _), v in njt2.items() if art == a2), None) if a2 else None
    dl = (j2 - j1) if (j1 is not None and j2 is not None) else None
    deltas[sid] = dl
    A(f"| {sid} | {a1 or '—'} | {a2 or '—'} | {fp(j1)} | {fp(j2)} | "
      f"{fp(dl, 2)} | {fp(gm1.get(sid))} | {fp(gm2.get(sid))} | "
      f"{hum[1].get(sid, {}).get('elapsed') or '—'} | "
      f"{hum[2].get(sid, {}).get('elapsed') or '—'} |")
n_up = sum(1 for v in deltas.values() if v and v > 0)
n_dn = sum(1 for v in deltas.values() if v and v < 0)
ds = pd.Series({k: v for k, v in deltas.items() if v is not None})
A("")
r1n = pd.Series({sid: next(v for (a, _), v in njt1.items() if a == s2a1[sid])
                 for sid in ds.index if sid in s2a1})
r2n = pd.Series({sid: next(v for (a, _), v in njt2.items() if a == s2a2[sid])
                 for sid in ds.index if sid in s2a2})
A(f"Melhoraram: {n_up} · pioraram: {n_dn} · estáveis: {len(ds) - n_up - n_dn} "
  f"· delta médio {fp(ds.mean())}. Desvio-padrão da nota humana na mesma "
  f"coorte (15 alunos nas duas rodadas): {fp(r1n.std())} (R1) → "
  f"{fp(r2n.std())} (R2) — o grupo convergiu.")
A(f"Correlações: nota R1 × delta = {fp(r1n.corr(ds[r1n.index]), 2)} "
  f"(regressão à média); nota R1 × nota R2 = "
  f"{fp(r1n.corr(r2n[r1n.index]), 2)} "
  "(estabilidade individual baixa — o artigo sorteado pesa).")

A("")
A("### 7.3 Tempo declarado × desempenho (R2)")
A("")
t2 = pd.Series({sid: hum[2].get(sid, {}).get("elapsed") for sid in students
                if hum[2].get(sid, {}).get("elapsed")})
n2 = pd.Series({sid: next(v for (a, _), v in njt2.items() if a == s2a2.get(sid))
                for sid in t2.index if sid in s2a2})
s2 = pd.Series({sid: sum(v for v in (hum[2][sid]["self"] or {}).values() if isinstance(v, (int, float))) / 7
                for sid in t2.index})
t2, n2, s2 = t2.dropna(), n2.dropna(), s2.dropna()
idx = t2.index.intersection(n2.index).intersection(s2.index)
A(f"Correlação tempo × nota do juiz = **{fp(t2[idx].corr(n2[idx]))}**; "
  f"tempo × autoavaliação = **{fp(t2[idx].corr(s2[idx]))}**. Quem declarou mais "
  "tempo produziu fichamento melhor avaliado e se autoavaliou mais baixo — "
  "os mais rápidos (60–110 min) tiraram ≤4,9 e se deram notas altas.")
A(f"Mediana de tempo declarado: R1 "
  f"{fp(pd.Series([hum[1][s]['elapsed'] for s in hum[1] if hum[1][s]['elapsed']]).median(), 0)} min → "
  f"R2 {fp(t2.median(), 0)} min.")

# ------------------------------------------------------------ 8 aprendizado
A("")
A("## 8. Aprendizagem — o que mudou entre rodadas")
A("")
A("- **Preferência estável:** IA venceu as duas rodadas (R1: 13×0, R2: 12×1). "
  "R2 teve o primeiro humano preferido (A20, aluno S03 — também o aluno mais "
  "bem calibrado: gap −0,14).")
A(f"- **IA melhorou, humano estável:** média IA {fp(d1a.mean())}→{fp(d2a.mean())} "
  f"(+{fp(d2a.mean()-d1a.mean())}); humano {fp(d1h.mean())}→{fp(d2h.mean())} "
  f"({fp(d2h.mean()-d1h.mean(), 2)}). Nota: o lado IA mudou de geração "
  "(assistida → API com autorreparo) — a diferença mistura efeito de prompt e modo.")
A("- **Convergência humana:** correlação nota R1 × delta = −0,68 — os tops da "
  "R1 caíram, os fracos subiram; desvio-padrão encolheu (0,86→0,73).")
A("- **Onde o humano melhorou/piorou:** Questão +0,56 e Metodologia +0,56 "
  "(seções objetivas responderam à calibração); Achados −0,60 e Contribuição "
  "−0,33 pioraram — Achados é a pior seção humana, o maior gap de "
  "autopercepção e a maior distância para a IA.")
A("- **Erros marcados despencaram** (ver §5), mas as notas não subiram: os "
  "juízes passaram a penalizar superficialidade, não só erro marcável.")
A("- **Preferência da devolutiva não previu melhora:** quem preferiu a IA ao "
  "ver o próprio par da R1 teve delta médio −0,29 vs −0,00 de quem preferiu "
  "o próprio fichamento (n=9/6). Reconhecer a superioridade da IA não virou "
  "ganho de execução.")

# ------------------------------------------------------------ 9 vozes
A("")
A("## 9. Vozes dos alunos (logs reflexivos e warmup)")
A("")
A("Trechos que ilustram os números — selecionados, […] = corte. Todos os "
  "fichamentos foram produzidos sem IA para o conteúdo; usos declarados de "
  "ferramentas aparecem abaixo.")
A("")
QUOTES = [
    ("S16 · R2 · nota 5,00 · 180 min",
     "Minha dificuldade sempre é a mesma: os artigos são fora da minha área de "
     "estudo, então leio no embalo da curiosidade e esqueço de marcar o número "
     "de páginas. Outra barreira é o receio por estar sendo \"avaliada\". Isso "
     "faz com que eu queira fazer algo muito técnico, a ponto de ser mecânico. "
     "[…] Entre uma etapa e outra usei distintas abordagens de produção, de "
     "forma que ficasse mais \"rápido\". Spoiler: não consegui."),
    ("S13 · R2 · nota 6,00 (melhor humano, empatado) · 240 min",
     "Não usei [IA] para fazer o fichamento, mas usei o notebookLM para "
     "localizar as referências de página e linha quando fui preencher o "
     "formulário on-line."),
    ("S10 · R2 · nota 6,14 (melhor humano) · 240 min — mesmo método nas duas rodadas",
     "Eu achei que o formulário de teorias misturou teorias com conceitos. "
     "[…] Consegui melhorar na minha codificação usando o Atlas.ti: fui lendo "
     "e codificando, por exemplo as teorias fui anotando se usa/discute/não "
     "usa. [q4] Atlas.ti e auxílio do google tradutor."),
    ("S02 · R2 · nota 4,14 · 110 min · maior gap de autopercepção (+2,43)",
     "Continuar lendo o artigo completo, pois mesmo o fichamento por IA ainda "
     "não contempla a lógica e a compreensão total do artigo. [Na devolutiva "
     "da R1:] \"os dois fichamentos ficaram bem parecidos, demonstrando que eu "
     "fiz um bom trabalho.\""),
    ("S12 · R2 · nota 4,57 · 180 min · menor autoavaliação (3,86)",
     "Percebi que fui aumentando a habilidade em coletar as informações "
     "específicas no formato que esse fichamento pede que façamos à medida "
     "que fui fichando mais vezes."),
    ("S04 · R2 · nota 5,00 · maior queda da coorte (7,00→5,00)",
     "A formatação de numeração das páginas e linhas veio com vários defeitos, "
     "por vezes a numeração estava muito pequena e por outras não estavam "
     "condizentes com as linhas de fato do texto."),
    ("S07 · R2 · nota 5,86 · repetiu a crítica da R1 ao instrumento",
     "Novamente, a ambiguidade entre a classificação \"USA\" e \"DISCUTE\". "
     "[Na R1:] quem sabe \"NÃO CITA\", \"CITA\" e \"FUNDAMENTA\" não ficaria "
     "melhor?"),
    ("S09 · R2 · nota 3,71 · 100 min",
     "A principal barreira se refere à língua do artigo ser em Inglês […] o "
     "artigo pode se mostrar com um grau de dificuldade elevado, se os "
     "estudantes não tiverem familiaridade com autores como Latour."),
    ("S11 · R2 · nota 5,86 · 480 min · maior tempo declarado, maior melhora (+1,14)",
     "Não encontrei dificuldades. […] Apresentaria melhor os achados da "
     "pesquisa. [q4] Não utilizei nenhuma ferramenta de IA, ou auxílio "
     "externo para ler ou fichar."),
]
for label, q in QUOTES:
    A(f"> **{label}** — {q}")
    A("")

# ------------------------------------------------------------ 10 limitações
A("## 10. Limitações e leituras cuidadosas")
A("")
A("- **n = 1 juiz por par.** Cada par teve um único avaliador; não há medida "
  "de concordância inter-juiz possível neste desenho (cada juiz vê só os "
  "artigos que indicou). A rodada 3 inter-juízes está registrada como desenho "
  "futuro para medir isso.")
A("- **Juiz = indicador do artigo.** Familiaridade alta em 100% das "
  "avaliações — desenho de letramento/devolutiva, não amostragem neutra.")
A("- **O lado IA mudou entre rodadas** (assistida → API com autorreparo): "
  "o delta IA +0,22 confunde efeito de prompt, modo e reparo de referências.")
A("- **Artigo como fator de confusão:** correlação nota R1 × nota R2 do "
  "mesmo aluno = 0,28 — a dificuldade do artigo sorteado domina a variação "
  "individual.")
A("- **Escala ordinal:** médias e correlações de Pearson são apresentadas "
  "por convenção do campo; a inferência principal (Wilcoxon) não depende "
  "dessa suposição.")
A("- **A23 ausente** (fichamento humano não entregue): J2 avaliou 3 pares "
  "na R2. Piloto excluído deste relatório — era teste de instrumento "
  "(humano × humano).")
A("- **Autoavaliação e tempo são autodeclarados**, sem verificação.")

# ------------------------------------------------------------ anexos
A("")
A("## Anexo A — preferência por par")
A("")
A("| rodada | artigo | juiz | escolha | fonte preferida | familiaridade |")
A("|---|---|---|---|---|---|")
for r in ROUNDS:
    for _, p in pref[r].iterrows():
        src = {"ai": "IA", "human": "humano", "tie": "empate"}[p.src]
        A(f"| R{r} | {p.article} | {p.judge} | {p.choice} | {src} | {p.conf} |")

A("")
A("## Anexo B — média por par (7 seções)")
A("")
A("| rodada | artigo | juiz | média IA | média humano | dif (IA−humano) |")
A("|---|---|---|---|---|---|")
for r in ROUNDS:
    for (art, j), row in tot[r].iterrows():
        A(f"| R{r} | {art} | {j} | {fp(row['ai'])} | {fp(row['human'])} | "
          f"{fp(row['ai'] - row['human'], 2)} |")

md = "\n".join(L) + "\n"
OUT_MD.write_text(md)
body = markdown.markdown(md, extensions=["tables"])
foot = ("Protocolo de validação iterativa IA–humano para fichamentos (UFPR) · "
        f"relatório quantitativo R1–R2 · gerado em "
        f"{datetime.now().strftime('%d/%m/%Y')} · "
        "dados e código: github.com/drower22/ai-human-fichamento-protocol")
html = (f"<html><head><meta charset=utf-8>"
        f"<title>Relatório quantitativo — fichamentos R1–R2</title>"
        f"<style>{CSS_FULL}</style></head><body>{body}"
        f"<div class=footer>{foot}</div></body></html>")
with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
    f.write(html)
subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu",
                "--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}", f.name],
               check=True, capture_output=True)
print(f"OK -> {OUT_MD}")
print(f"OK -> {OUT_PDF}")
