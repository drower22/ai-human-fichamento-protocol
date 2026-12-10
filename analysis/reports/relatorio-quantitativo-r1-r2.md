# Relatório quantitativo — avaliação cega de fichamentos

**Protocolo de validação iterativa IA–humano para fichamentos (UFPR) · Rodadas 1 e 2 · gerado em 10/12/2026**

Este relatório consolida toda a parte quantitativa das avaliações cegas das rodadas 1 e 2: preferência A/B, notas BARS por seção, inferência pareada, taxonomia de erros, meta-avaliação dos estudantes e análise de aprendizagem entre rodadas. Todos os números são calculados diretamente dos artefatos do estudo (avaliações importadas, mapas de par e fichamentos), sem edição manual.

## A pesquisa, em resumo

**Pergunta de pesquisa:** numa revisão de literatura na escala de centenas de artigos, fichamentos produzidos por estudantes ou por IA, num processo rápido de fichamento, sustentam a qualidade necessária para que o pesquisador revise, analise e só então defina o corpus?

**Objetivo geral:** validar um protocolo iterativo IA–humano, auditável, replicável e de ciência aberta, para produção de fichamentos em escala, medindo objetivamente onde cada produtor é melhor.

**Objetivos específicos:**

- comparar a qualidade dos dois produtores por seção e por tipo de erro;
- medir a aprendizagem dos estudantes e o efeito da calibração entre rodadas;
- viabilizar o desenho final "IA ficha, humano revisa", o mesmo pipeline que, em escala, pode alimentar aplicações como um *knowledge graph* do corpus;
- entregar um protocolo público e replicável, com instrumentos, dados e código auditáveis (ciência aberta).

## 1. Desenho e dados

| | Rodada 1 | Rodada 2 |
|---|---|---|
| Pares avaliados | 16 | 15 (A23 sem par — fichamento humano não entregue) |
| Juízes | J1–J4 | J1–J4 |
| Juiz por par | 1 (o juiz que indicou o artigo — desenho de letramento) | idem |
| Lado IA | Claude Sonnet 5.5 — execução assistida, prompt baseline | Claude Sonnet 5.5 — série API com autorreparo de referências |
| Balanceamento A/B | 2 humano-A + 2 humano-B por juiz (seed 20261117) | idem (seed 20261125; J2 com 3 pares: 2H+1I) |
| Instrumento | 7 seções × BARS 1–7 · taxonomia de 8 tipos de erro · preferência A/B/empate · familiaridade · campos qualitativos | idem |
| Cegamento | juiz não sabe qual lado é humano/IA; A/B sorteado por par | idem |

## 2. Métrica primária — preferência A/B

"Se você fosse usar um destes fichamentos na sua revisão de literatura, qual usaria?" Teste binomial exato contra 50%, excluindo empates.

| rodada | IA preferida | humano preferido | empate | p (binomial) | proporção IA |
|---|---|---|---|---|---|
| R1 | 13 | 0 | 3 | 0,0002 | 100% |
| R2 | 12 | 1 | 2 | 0,0034 | 92% |

Por juiz (R1 + R2 combinado):

| juiz | IA | humano | empate |
|---|---|---|---|
| J1 | 4 | 1 | 3 |
| J2 | 7 | 0 | 0 |
| J3 | 6 | 0 | 2 |
| J4 | 8 | 0 | 0 |

Familiaridade declarada: 100% "alta" em todas as avaliações — cada juiz avalia apenas artigos que ele mesmo indicou (consequência do desenho de letramento, ver §10).

## 3. Notas médias por fonte e seção (BARS 1–7)

| seção | R1 IA | R1 humano | R2 IA | R2 humano | Δ IA | Δ humano |
|---|---|---|---|---|---|---|
| Resumo executivo | 6,50 | 5,81 | 6,80 | 5,87 | 0,30 | 0,05 |
| Questão de pesquisa | 6,62 | 5,44 | 6,87 | 6,00 | 0,24 | 0,56 |
| Teorias | 5,81 | 5,38 | 6,20 | 5,33 | 0,39 | -0,04 |
| Conceitos-chave | 5,94 | 5,06 | 6,60 | 5,07 | 0,66 | 0,00 |
| Metodologia | 6,44 | 4,38 | 6,40 | 4,93 | -0,04 | 0,56 |
| Achados principais | 6,31 | 4,94 | 6,27 | 4,33 | -0,05 | -0,60 |
| Contribuição | 6,50 | 5,12 | 6,53 | 4,80 | 0,03 | -0,33 |
| **Total** | **6,30** | **5,16** | **6,52** | **5,19** | **0,22** | **0,03** |

Desvios-padrão das médias por seção: R1 IA 0,98, R1 humano 1,62; R2 IA 0,81, R2 humano 1,44.

## 4. Inferência — Wilcoxon pareado (IA − humano)

Par = juiz × artigo. O teste é não-paramétrico e pareado: compara os dois fichamentos do mesmo artigo avaliados pelo mesmo juiz, sem assumir normalidade nem intervalaridade da escala. n = pares com diferença ≠ 0 (empates por seção entram com peso nulo). p_holm = p ajustado por Holm-Bonferroni dentro de cada rodada (7 comparações). Rank-biserial é o tamanho de efeito (0 = sem efeito, ±1 = máximo).

### Rodada 1

| seção | n | mediana dif | média dif | p | p (Holm) | rank-biserial |
|---|---|---|---|---|---|---|
| Resumo executivo | 12 | 1,0 | 0,69 | 0,0383 | 0,1532 | 0,654 |
| Questão de pesquisa | 10 | 0,5 | 1,19 | 0,1002 | 0,2005 | 0,582 |
| Teorias | 9 | 0,0 | 0,44 | 0,1003 | 0,2005 | 0,600 |
| Conceitos-chave | 11 | 0,5 | 0,88 | 0,0546 | 0,1638 | 0,636 |
| Metodologia | 13 | 2,0 | 2,06 | 0,0013 | 0,0094 | 1,000 |
| Achados principais | 12 | 1,0 | 1,38 | 0,0019 | 0,0113 | 1,000 |
| Contribuição | 13 | 1,5 | 1,38 | 0,0053 | 0,0264 | 0,868 |
| TOTAL (todas as seções) | 80 | 1,0 | 1,14 | <0,0001 | <0,0001 | 0,796 |

### Rodada 2

| seção | n | mediana dif | média dif | p | p (Holm) | rank-biserial |
|---|---|---|---|---|---|---|
| Resumo executivo | 9 | 1,0 | 0,93 | 0,0065 | 0,0323 | 1,000 |
| Questão de pesquisa | 8 | 0,0 | 0,87 | 0,0278 | 0,0505 | 0,861 |
| Teorias | 8 | 0,0 | 0,87 | 0,0226 | 0,0505 | 0,889 |
| Conceitos-chave | 14 | 1,0 | 1,53 | 0,0020 | 0,0134 | 0,924 |
| Metodologia | 13 | 2,0 | 1,47 | 0,0168 | 0,0505 | 0,736 |
| Achados principais | 13 | 2,0 | 1,93 | 0,0075 | 0,0323 | 0,835 |
| Contribuição | 12 | 1,0 | 1,73 | 0,0019 | 0,0134 | 1,000 |
| TOTAL (todas as seções) | 77 | 1,0 | 1,33 | <0,0001 | <0,0001 | 0,849 |


## 5. Taxonomia de erros marcados

| tipo de erro | R1 IA | R1 humano | R2 IA | R2 humano |
|---|---|---|---|---|
| Extrapolação | 2 | 2 | 2 | 1 |
| Invenção | 3 | 13 | 0 | 3 |
| Atribuição errada | 1 | 0 | 0 | 1 |
| Interp. errada | 5 | 8 | 1 | 2 |
| Omissão | 5 | 18 | 2 | 6 |
| Outro | 5 | 6 | 0 | 3 |
| Terminologia | 1 | 2 | 0 | 1 |
| **Total** | 22 | 49 | 5 | 17 |

Erros por fichamento (lado humano, soma das duas rodadas):

| rodada | artigo | erros IA | erros humano |
|---|---|---|---|
| R1 | A05 | 5 | 9 |
| R1 | A06 | 5 | 15 |
| R1 | A07 | 2 | 7 |
| R1 | A08 | 1 | 8 |
| R1 | A13 | 1 | 1 |
| R1 | A14 | 2 | 4 |
| R1 | A15 | 3 | 2 |
| R1 | A16 | 3 | 3 |
| R2 | A20 | 2 | 0 |
| R2 | A21 | 1 | 7 |
| R2 | A22 | 1 | 3 |
| R2 | A24 | 0 | 1 |
| R2 | A29 | 1 | 4 |
| R2 | A30 | 0 | 1 |
| R2 | A31 | 0 | 1 |

## 6. Regra de fidelidade — seções com nota ≤ 4

A régua combinada com os juízes: seção com conteúdo inventado, extrapolado ou copiado literalmente não passa de 4. A tabela conta quantas seções de cada fichamento ficaram ≤ 4 e quantos fichamentos tiveram ao menos uma seção assim.

| rodada | seções ≤4 IA | seções ≤4 humano | fichamentos com ≥1 seção ≤4 (IA / humano) |
|---|---|---|---|
| R1 | 7 | 34 | 5 / 11 |
| R2 | 2 | 35 | 1 / 12 |

## 7. Meta-avaliação — autoavaliação do aluno vs nota do juiz

Gap = autoavaliação − nota do juiz (mesmo fichamento humano). Positivo = aluno se superestima; negativo = se subestima.

### 7.1 Gap médio por seção

| seção | gap R1 | gap R2 |
|---|---|---|
| Resumo executivo | -1,19 | -1,13 |
| Questão de pesquisa | 0,31 | -0,13 |
| Teorias | 0,00 | 0,13 |
| Conceitos-chave | 0,25 | 0,87 |
| Metodologia | 1,00 | 0,80 |
| Achados principais | 0,19 | 1,33 |
| Contribuição | 0,00 | 0,40 |
| **Total** | **0,08** | **0,32** |

|gap| médio (erro absoluto de autopercepção): R1 1,53 → R2 1,49.

### 7.2 Por aluno — nota do juiz, gap e tempo

| aluno | artigo R1 | artigo R2 | nota juiz R1 | nota juiz R2 | Δ nota | gap R1 | gap R2 | tempo R1 (min) | tempo R2 (min) |
|---|---|---|---|---|---|---|---|---|---|
| S01 | A06 | A23 | 2,14 | — | — | 2,71 | — | 260 | — |
| S02 | A05 | A21 | 3,57 | 4,14 | 0,57 | 3,00 | 2,43 | 120 | 110 |
| S03 | A02 | A20 | 6,57 | 5,29 | -1,29 | -2,00 | -0,14 | 360 | 300 |
| S04 | A11 | A26 | 7,00 | 5,00 | -2,00 | -2,00 | 1,71 | 180 | 180 |
| S05 | A16 | A32 | 5,00 | 4,86 | -0,14 | -0,14 | 1,00 | 75 | 60 |
| S06 | A07 | A24 | 5,14 | 6,00 | 0,86 | -0,43 | -1,00 | 300 | 270 |
| S07 | A08 | A22 | 5,00 | 5,86 | 0,86 | 0,57 | 0,14 | 300 | 240 |
| S08 | A04 | A19 | 4,43 | 5,29 | 0,86 | 0,71 | -0,29 | 300 | 300 |
| S09 | A10 | A25 | 5,14 | 3,71 | -1,43 | 0,57 | 2,29 | 154 | 100 |
| S10 | A09 | A27 | 6,14 | 6,14 | 0,00 | -0,71 | -0,57 | 300 | 240 |
| S11 | A15 | A30 | 4,71 | 5,86 | 1,14 | 0,57 | -0,43 | 400 | 480 |
| S12 | A13 | A31 | 5,14 | 4,57 | -0,57 | -0,86 | -0,71 | 215 | 180 |
| S13 | A03 | A17 | 5,86 | 6,00 | 0,14 | -1,43 | -0,57 | 315 | 240 |
| S14 | A12 | A28 | 5,71 | 4,57 | -1,14 | 0,00 | 0,86 | 120 | 100 |
| S15 | A01 | A18 | 5,86 | 5,57 | -0,29 | -0,43 | -0,43 | 120 | 60 |
| S16 | A14 | A29 | 5,14 | 5,00 | -0,14 | 1,14 | 0,57 | 260 | 180 |

Melhoraram: 6 · pioraram: 8 · estáveis: 1 · delta médio -0,17. Desvio-padrão da nota humana na mesma coorte (15 alunos nas duas rodadas): 0,86 (R1) → 0,73 (R2) — o grupo convergiu.
Correlações: nota R1 × delta = -0,68 (regressão à média); nota R1 × nota R2 = 0,28 (estabilidade individual baixa — o artigo sorteado pesa).

### 7.3 Tempo declarado × desempenho (R2)

Correlação tempo × nota do juiz = **0,59**; tempo × autoavaliação = **-0,23**. Quem declarou mais tempo produziu fichamento melhor avaliado e se autoavaliou mais baixo — os mais rápidos (60–110 min) tiraram ≤4,9 e se deram notas altas.
Mediana de tempo declarado: R1 260 min → R2 180 min.

## 8. Aprendizagem — o que mudou entre rodadas

- **Preferência estável:** IA venceu as duas rodadas (R1: 13×0, R2: 12×1). R2 teve o primeiro humano preferido (A20, aluno S03 — também o aluno mais bem calibrado: gap −0,14).
- **IA melhorou, humano estável:** média IA 6,30→6,52 (+0,22); humano 5,16→5,19 (0,03). Nota: o lado IA mudou de geração (assistida → API com autorreparo) — a diferença mistura efeito de prompt e modo.
- **Convergência humana:** correlação nota R1 × delta = −0,68 — os tops da R1 caíram, os fracos subiram; desvio-padrão encolheu (0,86→0,73).
- **Onde o humano melhorou/piorou:** Questão +0,56 e Metodologia +0,56 (seções objetivas responderam à calibração); Achados −0,60 e Contribuição −0,33 pioraram — Achados é a pior seção humana, o maior gap de autopercepção e a maior distância para a IA.
- **Erros marcados despencaram** (ver §5), mas as notas não subiram: os juízes passaram a penalizar superficialidade, não só erro marcável.
- **Preferência da devolutiva não previu melhora:** quem preferiu a IA ao ver o próprio par da R1 teve delta médio −0,29 vs −0,00 de quem preferiu o próprio fichamento (n=9/6). Reconhecer a superioridade da IA não virou ganho de execução.

## 9. Vozes dos alunos (logs reflexivos e warmup)

Trechos que ilustram os números — selecionados, […] = corte. Todos os fichamentos foram produzidos sem IA para o conteúdo; usos declarados de ferramentas aparecem abaixo.

> **S16 · R2 · nota 5,00 · 180 min** — Minha dificuldade sempre é a mesma: os artigos são fora da minha área de estudo, então leio no embalo da curiosidade e esqueço de marcar o número de páginas. Outra barreira é o receio por estar sendo "avaliada". Isso faz com que eu queira fazer algo muito técnico, a ponto de ser mecânico. […] Entre uma etapa e outra usei distintas abordagens de produção, de forma que ficasse mais "rápido". Spoiler: não consegui.

> **S13 · R2 · nota 6,00 (melhor humano, empatado) · 240 min** — Não usei [IA] para fazer o fichamento, mas usei o notebookLM para localizar as referências de página e linha quando fui preencher o formulário on-line.

> **S10 · R2 · nota 6,14 (melhor humano) · 240 min — mesmo método nas duas rodadas** — Eu achei que o formulário de teorias misturou teorias com conceitos. […] Consegui melhorar na minha codificação usando o Atlas.ti: fui lendo e codificando, por exemplo as teorias fui anotando se usa/discute/não usa. [q4] Atlas.ti e auxílio do google tradutor.

> **S02 · R2 · nota 4,14 · 110 min · maior gap de autopercepção (+2,43)** — Continuar lendo o artigo completo, pois mesmo o fichamento por IA ainda não contempla a lógica e a compreensão total do artigo. [Na devolutiva da R1:] "os dois fichamentos ficaram bem parecidos, demonstrando que eu fiz um bom trabalho."

> **S12 · R2 · nota 4,57 · 180 min · menor autoavaliação (3,86)** — Percebi que fui aumentando a habilidade em coletar as informações específicas no formato que esse fichamento pede que façamos à medida que fui fichando mais vezes.

> **S04 · R2 · nota 5,00 · maior queda da coorte (7,00→5,00)** — A formatação de numeração das páginas e linhas veio com vários defeitos, por vezes a numeração estava muito pequena e por outras não estavam condizentes com as linhas de fato do texto.

> **S07 · R2 · nota 5,86 · repetiu a crítica da R1 ao instrumento** — Novamente, a ambiguidade entre a classificação "USA" e "DISCUTE". [Na R1:] quem sabe "NÃO CITA", "CITA" e "FUNDAMENTA" não ficaria melhor?

> **S09 · R2 · nota 3,71 · 100 min** — A principal barreira se refere à língua do artigo ser em Inglês […] o artigo pode se mostrar com um grau de dificuldade elevado, se os estudantes não tiverem familiaridade com autores como Latour.

> **S11 · R2 · nota 5,86 · 480 min · maior tempo declarado, maior melhora (+1,14)** — Não encontrei dificuldades. […] Apresentaria melhor os achados da pesquisa. [q4] Não utilizei nenhuma ferramenta de IA, ou auxílio externo para ler ou fichar.

## 10. Limitações e leituras cuidadosas

- **n = 1 juiz por par.** Cada par teve um único avaliador; não há medida de concordância inter-juiz possível neste desenho (cada juiz vê só os artigos que indicou). A rodada 3 inter-juízes está registrada como desenho futuro para medir isso.
- **Juiz = indicador do artigo.** Familiaridade alta em 100% das avaliações — desenho de letramento/devolutiva, não amostragem neutra.
- **O lado IA mudou entre rodadas** (assistida → API com autorreparo): o delta IA +0,22 confunde efeito de prompt, modo e reparo de referências.
- **Artigo como fator de confusão:** correlação nota R1 × nota R2 do mesmo aluno = 0,28 — a dificuldade do artigo sorteado domina a variação individual.
- **Escala ordinal:** médias e correlações de Pearson são apresentadas por convenção do campo; a inferência principal (Wilcoxon) não depende dessa suposição.
- **A23 ausente** (fichamento humano não entregue): J2 avaliou 3 pares na R2. Piloto excluído deste relatório — era teste de instrumento (humano × humano).
- **Autoavaliação e tempo são autodeclarados**, sem verificação.

## Anexo A — preferência por par

| rodada | artigo | juiz | escolha | fonte preferida | familiaridade |
|---|---|---|---|---|---|
| R1 | A01 | J1 | A | IA | alta |
| R1 | A02 | J1 | empate | empate | alta |
| R1 | A03 | J1 | B | IA | alta |
| R1 | A04 | J1 | B | IA | alta |
| R1 | A05 | J2 | A | IA | alta |
| R1 | A06 | J2 | A | IA | alta |
| R1 | A07 | J2 | B | IA | alta |
| R1 | A08 | J2 | B | IA | alta |
| R1 | A09 | J3 | empate | empate | alta |
| R1 | A10 | J3 | B | IA | alta |
| R1 | A11 | J3 | empate | empate | alta |
| R1 | A12 | J3 | A | IA | media |
| R1 | A13 | J4 | B | IA | alta |
| R1 | A14 | J4 | A | IA | alta |
| R1 | A15 | J4 | B | IA | alta |
| R1 | A16 | J4 | A | IA | alta |
| R2 | A17 | J1 | A | IA | alta |
| R2 | A18 | J1 | empate | empate | alta |
| R2 | A19 | J1 | empate | empate | alta |
| R2 | A20 | J1 | A | humano | alta |
| R2 | A21 | J2 | B | IA | alta |
| R2 | A22 | J2 | B | IA | alta |
| R2 | A24 | J2 | A | IA | alta |
| R2 | A25 | J3 | A | IA | alta |
| R2 | A26 | J3 | B | IA | alta |
| R2 | A27 | J3 | A | IA | alta |
| R2 | A28 | J3 | B | IA | alta |
| R2 | A29 | J4 | B | IA | alta |
| R2 | A30 | J4 | A | IA | alta |
| R2 | A31 | J4 | A | IA | alta |
| R2 | A32 | J4 | B | IA | alta |

## Anexo B — média por par (7 seções)

| rodada | artigo | juiz | média IA | média humano | dif (IA−humano) |
|---|---|---|---|---|---|
| R1 | A01 | J1 | 7,00 | 5,86 | 1,14 |
| R1 | A02 | J1 | 7,00 | 6,57 | 0,43 |
| R1 | A03 | J1 | 6,57 | 5,86 | 0,71 |
| R1 | A04 | J1 | 6,71 | 4,43 | 2,29 |
| R1 | A05 | J2 | 6,14 | 3,57 | 2,57 |
| R1 | A06 | J2 | 5,71 | 2,14 | 3,57 |
| R1 | A07 | J2 | 6,71 | 5,14 | 1,57 |
| R1 | A08 | J2 | 6,86 | 5,00 | 1,86 |
| R1 | A09 | J3 | 6,43 | 6,14 | 0,29 |
| R1 | A10 | J3 | 6,29 | 5,14 | 1,14 |
| R1 | A11 | J3 | 6,86 | 7,00 | -0,14 |
| R1 | A12 | J3 | 5,86 | 5,71 | 0,14 |
| R1 | A13 | J4 | 6,29 | 5,14 | 1,14 |
| R1 | A14 | J4 | 6,00 | 5,14 | 0,86 |
| R1 | A15 | J4 | 5,14 | 4,71 | 0,43 |
| R1 | A16 | J4 | 5,29 | 5,00 | 0,29 |
| R2 | A17 | J1 | 7,00 | 6,00 | 1,00 |
| R2 | A18 | J1 | 6,29 | 5,57 | 0,71 |
| R2 | A19 | J1 | 6,29 | 5,29 | 1,00 |
| R2 | A20 | J1 | 5,43 | 5,29 | 0,14 |
| R2 | A21 | J2 | 6,86 | 4,14 | 2,71 |
| R2 | A22 | J2 | 6,57 | 5,86 | 0,71 |
| R2 | A24 | J2 | 6,86 | 6,00 | 0,86 |
| R2 | A25 | J3 | 7,00 | 3,71 | 3,29 |
| R2 | A26 | J3 | 6,57 | 5,00 | 1,57 |
| R2 | A27 | J3 | 6,86 | 6,14 | 0,71 |
| R2 | A28 | J3 | 7,00 | 4,57 | 2,43 |
| R2 | A29 | J4 | 5,71 | 5,00 | 0,71 |
| R2 | A30 | J4 | 6,43 | 5,86 | 0,57 |
| R2 | A31 | J4 | 6,71 | 4,57 | 2,14 |
| R2 | A32 | J4 | 6,29 | 4,86 | 1,43 |
