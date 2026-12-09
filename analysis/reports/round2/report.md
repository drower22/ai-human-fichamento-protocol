# Relatório R2 — Avaliações dos juízes (15/15 pares)

Avaliações analisadas: 15 pares, 1 juiz por par. A23 sem par (fichamento humano do S01 não chegou). Lado IA = série ai-api (Claude sonnet-5-5).

## Preferência A/B (métrica primária)

- IA preferida: **12** | Humano preferido: **1** | Empate: 2
- Binomial (excl. empates, n=13): p = 0.0034 — proporção IA = 92%

## Notas médias por fonte e seção (BARS 1–7)

| seção | IA | humano |
|---|---|---|
| Resumo | 6.80 | 5.87 |
| Questão | 6.87 | 6.00 |
| Teorias | 6.20 | 5.33 |
| Conceitos | 6.60 | 5.07 |
| Metodologia | 6.40 | 4.93 |
| Achados | 6.27 | 4.33 |
| Contribuição | 6.53 | 4.80 |
| **Total** | **6.52** | **5.19** |

## Wilcoxon pareado (IA − humano; par = juiz×artigo)

| seção | n | mediana dif | média dif | p | rank-biserial |
|---|---|---|---|---|---|
| Resumo | 9 | 1.0 | 0.93 | 0.0065 | 1.0 |
| Questão | 8 | 0.0 | 0.87 | 0.0278 | 0.861 |
| Teorias | 8 | 0.0 | 0.87 | 0.0226 | 0.889 |
| Conceitos | 14 | 1.0 | 1.53 | 0.002 | 0.924 |
| Metodologia | 13 | 2.0 | 1.47 | 0.0168 | 0.736 |
| Achados | 13 | 2.0 | 1.93 | 0.0075 | 0.835 |
| Contribuição | 12 | 1.0 | 1.73 | 0.0019 | 1.0 |
| TOTAL (todas as seções) | 77 | 1.0 | 1.33 | 0.0 | 0.849 |

## Erros por tipo e fonte

| fonte | extrapolation | hallucination | misattribution | misinterpretation | omission | other | terminology | total |
|---|---|---|---|---|---|---|---|---|
| ai | 2 | 0 | 0 | 1 | 2 | 0 | 0 | 5 |
| human | 1 | 3 | 1 | 2 | 6 | 3 | 1 | 17 |

## Meta-avaliação dos alunos (autoavaliação vs juiz)

| aluno | artigo | média auto | média juiz | gap médio | |gap| médio |
|---|---|---|---|---|---|
| S02 | A21 | 6.57 | 4.14 | 2.43 | 2.43 |
| S03 | A20 | 5.14 | 5.29 | -0.14 | 0.43 |
| S04 | A26 | 6.71 | 5.0 | 1.71 | 1.71 |
| S05 | A32 | 5.86 | 4.86 | 1.0 | 2.14 |
| S06 | A24 | 5.0 | 6.0 | -1.0 | 1.29 |
| S07 | A22 | 6.0 | 5.86 | 0.14 | 1.29 |
| S08 | A19 | 5.0 | 5.29 | -0.29 | 1.14 |
| S09 | A25 | 6.0 | 3.71 | 2.29 | 2.29 |
| S10 | A27 | 5.57 | 6.14 | -0.57 | 0.86 |
| S11 | A30 | 5.43 | 5.86 | -0.43 | 0.71 |
| S12 | A31 | 3.86 | 4.57 | -0.71 | 1.0 |
| S13 | A17 | 5.43 | 6.0 | -0.57 | 1.14 |
| S14 | A28 | 5.43 | 4.57 | 0.86 | 2.0 |
| S15 | A18 | 5.14 | 5.57 | -0.43 | 2.43 |
| S16 | A29 | 5.57 | 5.0 | 0.57 | 1.43 |
