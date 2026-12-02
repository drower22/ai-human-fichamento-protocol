#!/usr/bin/env python3
"""Gera os fichamentos da R2 via API (Claude), em paralelo aos assistidos.

generate_article() grava em data/fichamentos/round2/ai/ — este script move
cada saída para data/fichamentos/round2/ai-api/F-R2-Axx-AI.json, mantendo
os fichamentos assistidos (SWE-2) intactos e separados para comparação.

Depois de rodar, reconstroi os assistidos com:
  for a in A17..A32: scripts/build_ai_fichamento.py $a --round 2
E verifica os da API com:
  scripts/verify_fichamento.py $a --round 2 --source ai-api

Uso: scripts/generate_r2_api.py [A17 A18 ...]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fichamento import paths  # noqa: E402
from fichamento.generate import generate_article  # noqa: E402

MODEL = sys.argv[1] if len(sys.argv) > 1 and "/" in sys.argv[1] \
    else "anthropic/claude-sonnet-5-5"
PROMPT = "1.1.0-calibrated"
VERDICTS = "1.1.0-theory-verdicts"
ARTS = [a for a in sys.argv[1:] if a.startswith("A")] or \
    [f"A{n:02d}" for n in range(17, 33)]

out_dir = paths.DATA / "fichamentos" / "round2" / "ai-api"
out_dir.mkdir(parents=True, exist_ok=True)

# desvia a escrita de generate_article (que usa source "ai") direto para
# ai-api/ — assim os fichamentos assistidos em round2/ai/ NÃO são tocados
_orig = paths.fichamento_path
def _patched(round_, article_id, source):
    if source == "ai" and round_ == 2:
        return out_dir / _orig(round_, article_id, source).name
    return _orig(round_, article_id, source)
paths.fichamento_path = _patched

for art in ARTS:
    f = None
    for attempt in range(3):
        try:
            f = generate_article(
                art, 2, MODEL, PROMPT, temperature=1.0,  # único valor suportado pelo sonnet-5-5
                verdicts_version=VERDICTS,
                force=(art == "A32"),  # OCR needs_review — override registrado
                overwrite=True,
            )
            break
        except Exception as e:
            if attempt == 2:
                print(f"{art}: FALHOU — {type(e).__name__}: {e}")
            else:
                print(f"{art}: retry {attempt + 1} após {type(e).__name__}")
    if f is None:
        print(f"{art}: não gerado (ver mensagens acima)")
        continue
    print(f"{art}: -> {(out_dir / (f'F-R2-{art}-AI.json')).relative_to(paths.ROOT)}")
