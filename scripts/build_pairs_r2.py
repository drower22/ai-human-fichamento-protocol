"""Monta os pares cegos A/B da R2 em site/juizes/pairs/A{nn}-{slug}.json.

Mesmo desenho da R1 (build_pairs_r1.py):
- Um arquivo por juiz×artigo: o form busca pairs/{art}-{slug}.json e o
  link ?j={slug}&r=2&a={art} carrega o par daquele juiz na rodada 2.
- Orientação A/B balanceada por juiz (metade humano no lado A; com 3
  artigos, 2H+1I) — seed registrada no mapa privado, nunca no site.
- Juiz = o mesmo da R1 para cada artigo (nominated_by no registry) —
  desenho de letramento: o juiz reavalia o mesmo "território".
- Lado humano: data/fichamentos/round2/human/F-R2-Axx-HUM.json
  (conteúdo no topo do JSON, sem wrapper). A23 não tem fichamento
  humano (S01 pendente) — par não é gerado e fica marcado no mapa.
- Lado IA: data/fichamentos/round2/ai-api/F-R2-Axx-AI.json — a série
  100% Claude API (claude-sonnet-5-5, autorreparo registrado), NÃO a
  assistida: é ela que vai aos juízes na R2.
- Só as 8 chaves de conteúdo vão ao par: nada de participant_id,
  full_name, r2_warmup, generator, api_repair, self_assessment etc.

Mapa privado: data/private/pair-map-round2.json (quem está em A e em B).

Uso:  .venv/bin/python scripts/build_pairs_r2.py
"""
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITE = ROOT / "site"

SEED = 20261125
JUDGE_SLUG = {"J1": "nz4f", "J2": "bq8w", "J3": "mv3r", "J4": "gx6t"}
CONTENT_KEYS = ("executive_summary", "research_question", "theories",
                "theory_verdicts", "key_concepts", "methodology",
                "main_findings", "contribution")


def content_only(d: dict) -> dict:
    return {k: d.get(k) for k in CONTENT_KEYS}


def human_content(art: str) -> tuple[dict | None, str]:
    """Retorna (content, student_id) ou (None, '-') se ainda não enviado."""
    p = DATA / "fichamentos" / "round2" / "human" / f"F-R2-{art}-HUM.json"
    if not p.exists():
        return None, "-"
    d = json.loads(p.read_text())
    return content_only(d), d.get("participant_id", "?")


def ai_content(art: str) -> dict:
    d = json.loads(
        (DATA / "fichamentos" / "round2" / "ai-api"
         / f"F-R2-{art}-AI.json").read_text())
    return content_only(d["content"])


def build() -> None:
    arts = [json.loads(l) for l in
            (DATA / "articles" / "registry.jsonl").read_text().splitlines()
            if l.strip() and json.loads(l)["round"] == 2]
    arts.sort(key=lambda a: a["article_id"])

    rng = random.Random(SEED)
    side_by_art: dict[str, str] = {}
    by_judge: dict[str, list[str]] = {}
    for a in arts:
        # só entra no sorteio de lados quem tem fichamento humano —
        # senão o par pendente "come" uma flag e desbalanceia o juiz
        if human_content(a["article_id"])[0] is not None:
            by_judge.setdefault(a["nominated_by"], []).append(a["article_id"])
    for j, ids in by_judge.items():
        ids.sort()
        n_h = math.ceil(len(ids) / 2)  # 4 -> 2H/2I (igual R1); 3 -> 2H/1I
        flags = ["H"] * n_h + ["I"] * (len(ids) - n_h)
        rng.shuffle(flags)
        side_by_art.update(dict(zip(ids, flags)))

    outdir = SITE / "juizes" / "pairs"
    outdir.mkdir(parents=True, exist_ok=True)
    entries, pending = [], []
    for a in arts:
        art = a["article_id"]
        hum, sid = human_content(art)
        if hum is None:
            pending.append({"article_id": art, "nominated_by": a["nominated_by"],
                            "reason": "fichamento humano ainda não recebido"})
            print(f"{art} [{a['nominated_by']}]: SEM PAR (humano pendente)")
            continue
        ai = ai_content(art)
        human_on_a = side_by_art[art] == "H"
        pair = {
            "demo": False,
            "article_id": art,
            "round": 2,
            "title": a["title"],
            "authors": ", ".join(a.get("authors") or []),
            "year": a.get("year"),
            "venue": a.get("venue", ""),
            "A": hum if human_on_a else ai,
            "B": ai if human_on_a else hum,
        }
        slug = JUDGE_SLUG[a["nominated_by"]]
        blob = json.dumps(pair, ensure_ascii=False, indent=1)
        # guarda anti-vazamento: identificadores nunca podem entrar no par
        for bad in ("participant_id", "full_name", "generator", "elapsed_minutes",
                    "self_assessment", "reflection_log", "r2_warmup", "api_repair",
                    "claude", "openai", "sonnet", "S0", "S1"):
            assert bad not in blob, f"{art}: '{bad}' vazou no par"
        (outdir / f"{art}-{slug}.json").write_text(blob + "\n")
        entries.append({
            "article_id": art,
            "nominated_by": a["nominated_by"],
            "pair_file": f"{art}-{slug}.json",
            "A": "human" if human_on_a else "ai",
            "B": "ai" if human_on_a else "human",
            "human_student": sid,
        })
        print(f"{art}-{slug} [{a['nominated_by']}] "
              f"A={'HUM' if human_on_a else 'IA '} "
              f"B={'IA ' if human_on_a else 'HUM'} humano={sid}")

    mp = DATA / "private" / "pair-map-round2.json"
    mp.write_text(json.dumps({
        "seed": SEED,
        "rule": "orientação A/B balanceada por juiz (metade humano-A, "
                "arredondando para cima; random.Random(seed).shuffle)",
        "ai_source": "round2/ai-api (série 100% Claude sonnet-5-5, "
                     "autorreparo em api_repair[]; assistidos em ai/ "
                     "não vão aos juízes nesta rodada)",
        "judge_rule": "juiz do par = mesmo juiz da R1 daquele aluno "
                      "(nominated_by; desenho de letramento)",
        "pending_pairs": pending,
        "pairs": entries,
    }, ensure_ascii=False, indent=1) + "\n")
    print(f"\n{len(entries)} pares -> {outdir} | pendentes: "
          f"{[p['article_id'] for p in pending]}")
    print(f"mapa privado -> {mp}")


if __name__ == "__main__":
    build()
