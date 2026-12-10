# Decisões pendentes — fechamento da pesquisa

Registro consolidado para a reunião de entrega de resultados (11/12) e
para o fechamento formal do estudo. Cada item traz contexto, opções e
recomendação quando há. Itens já resolvidos em 10/12 estão no fim.

## 1. Dados e desenho

### 1.1 S01 / A23 — incluir tarde ou excluir
- **Contexto**: único fichamento humano que nunca chegou (S01, A23/J2).
  A23 não teve par cego; R2 fechou com 15/15 pares avaliados.
- **Opções**: (a) declarar exclusão documentada no relatório (A23 sem
  par — já é o que o relatório diz); (b) aceitar entrega tardia e montar
  o par post-hoc para o juiz (quebra a janela e o protocolo).
- **Recomendação**: (a). O S01 já foi contatado; a janela encerrou
  29/11. Registrar a exclusão como desvio de coleta, não de desenho.

### 1.2 R3 inter-juízes (confiabilidade)
- **Contexto**: ideia madura desde 25/11 — ~8 pares estratificados × 4
  juízes (32 avaliações) para ICC/Krippendorff, efeito-juiz e
  consistência intra. Condicionada aos resultados da R2 — agora em mãos.
- **Decidir**: fazer ou não; se sim, desenho (quais pares, reblindagem
  A/B, pares já vistos vs novos, carga por juiz).
- **Insumo novo**: J3 segue como suspeito de avaliação superficial
  (calibração questionável na R1: empates "por similaridade", zero erros
  marcados); Natália (J1) foi a única a preferir humano/empatar na R2.

### 1.3 Pré-registro OSF
- **Contexto**: mencionado como pendente em 12–13/10, nunca executado.
- **Opções**: (a) registrar agora declarando data tardia (pre-registration
  a posteriori perde valor mas mantém transparência); (b) documentar
  conscientemente a não-realização no relatório/limitações.
- **Recomendação**: (b) — o desenho evoluiu durante a execução
  (warm-up R2, mesmo juiz por aluno); um pré-registro tardio fingiria
  precedência. Honestidade > carimbo.

## 2. Qualidade de dados

### 2.1 A26 — numeração defeituosa (CONFIRMADO 10/12)
- **Achado**: a queixa do S04 é real. A camada de texto do PDF-fonte do
  A26 fragmenta palavras justificadas em "linhas" individuais: 258/1096
  linhas do .md têm ≤2 palavras, com 15 sequências de ≥4 palavras-linha
  consecutivas (pior: 10). Os rótulos `p.N Lnnn` ficam empilhados na
  margem sem correspondência visual com as linhas impressas.
- **Mitigação parcial**: a paridade md↔PDF é exata (1096↔1096) — toda
  referência resolve; o problema é de navegação visual, não de dados.
- **Mesmo fenômeno, mais leve**: A18 (20 sequências), A29 (10), A30 (8,
  uma de 35 — provável lista de referências).
- **Opções**: (a) aceitar como limitação operacional e registrar
  (impacto possível na queda do S04: 7,00→5,00); (b) regenerar o
  A26-numerado fundindo fragmentos em linhas (requer re-emitir para
  juiz/S04 — inviável retroativamente); (c) incluir nota na devolutiva
  do S04.
- **Recomendação**: (a)+(c).

### 2.2 Curadoria dos gabaritos de teoria
- **Contexto**: gabaritos R1 (`theory-gabarito-round1.json`,
  `curated:false`) e R2 (`r2-pool-build.json`) foram produzidos por
  leitura integral assistida por IA; revisão humana pendente desde
  07/11. Vereditos limítrofes marcados em 17/11: T11/A03, T18/A12,
  T5/A16, T10 e T14/A01.
- **Opções**: (a) curadoria humana agora (trabalhoso, revisa o
  instrumento e não o resultado — os juízes já julgaram fichamentos, não
  o gabarito); (b) declarar como limitação no relatório.
- **Recomendação**: (b) para fechamento; a curadoria continua válida
  como trabalho futuro se o instrumento for reutilizado.

### 2.3 Formato das avaliações × schema `Evaluation`
- **Contexto**: os `E-R*.json` do form usam `judge_id`=slug,
  `scores`, sem `preference` top-level — não validam contra o schema
  (`fichamento validate`: 47 erros restantes, todos dessa classe).
- **Opções**: (a) script de normalização E-R* → schema (ratings/
  preference/J#); (b) flexibilizar o schema para aceitar o formato real
  do form; (c) deixar como está e desligar essa classe no CI.
- **Recomendação**: (a) — mantém o schema como contrato canônico e dá
  trilha de normalização auditável.

## 3. Infra e segurança

### 3.1 `ANTHROPIC_API_KEY` — rotacionar
- Pendente desde 25/11: a chave apareceu em log. Custo baixo, risco real.
- **Ação**: rotacionar no console Anthropic + atualizar `.env` local.

### 3.2 `import_eval.py` — `--round` ausente
- O import chama `build_judge_pages.py` sem `--round` e regera as
  páginas para a rodada errada (bug observado em 09/12).
- **Ação**: passar `--round` do argumento do import. Trivial.

### 3.3 `protocol/cronograma.md` desatualizado
- Apontado em 17/11 e 23/11; ainda marca R1 em 13/11.
- **Ação**: atualizar com as datas reais ou arquivar com nota
  "planejado × realizado" (útil para o relatório de desvios).

## 4. Publicação / ciência aberta

### 4.1 Anonimização — estado e o que falta
- **Feito em 10/12**: `full_name`/demografia removidos dos 32 packs
  públicos (`site/r{1,2}/students/*.json`); nomes de estudantes e juízes
  pseudonimizados nos diários (S##/J#); os 15 fichamentos brutos da R2
  envelopados (nomes saíram do working tree de `data/fichamentos/`).
- **NÃO resolvido — histórico git**: nomes permanecem no histórico
  (diários antigos, packs antigos, fichamentos brutos R2 commitados
  02–09/12, fichamento R1 antigo em 51269ff). Pseudonimizar arquivos não
  reescreve o passado.
- **Opções para abrir o repo**: (a) `git filter-repo` reescrevendo
  histórico antes de tornar público (mantém história, quebra hashes de
  commits citados nestes diários); (b) publicar snapshot limpo sem
  história em repo novo (perde trilha de auditoria de commits); (c)
  manter privado e publicar só os artefatos (dados/código via Zenodo ou
  anexo).
- **Recomendação**: (a) filter-repo na véspera da publicação, citando
  hashes pré-reescrita em apêndice; (b) é o fallback simples.
- **Vetores restantes a conferir antes de abrir**: `data/private/`
  (gitignored — verificar que nada vazou), e-mails `.eml` e pastas
  Desktop (fora do repo), commits automáticos "avaliação recebida",
  arquivos de análise com quotes (já atribuídos por S## — ok).

### 4.2 Blinding maps e descegamento
- `data/private/` deve abrir só após publicação (mapas A/B, links,
  participants.csv). Confirmar data e forma (Zenodo com embargo?).
- **Piloto**: não há registro de que os juízes foram formalmente
  informados de que ambos os lados do par-piloto eram de estudantes
  (pendente desde 06/11). Confirmar se já foi dito; senão, incluir na
  devolutiva/nota final.

### 4.3 Inventário final de artefatos
- Falta um manifesto do que compõe o pacote público: dados anonimizados
  (fichamentos, avaliações normalizadas, CSVs de análise), código,
  protocolo/rubrica, diários pseudonimizados. Sugerido: `MANIFESTO.md`
  na raiz + tag de release.

## 5. Comunicação e devolutivas

### 5.1 Devolutiva sessão 2 (pós-R2) aos estudantes
- O desenho (`letramento-e-extensoes.md`) prevê julgamento do próprio
  par em 2 sessões e revelação em etapas; a sessão 1 foi o warm-up da
  R2. **As páginas de devolutiva da R2 não existem** — decidir formato
  e gerar (inclui a revelação da preferência A/B do juiz, adiada para
  discussão em grupo).
- Incluir nota ao S04 sobre o A26 (ver 2.1).

### 5.2 Reunião de 19/11 — sem ata
- `letramento-e-extensoes.md` foi à pauta; nenhuma decisão registrada
  em diário. **Ação**: registrar retroativamente o que foi decidido
  (consultar pesquisador) — R3, triagem por estudantes, Delphi de
  corpus, pacote de indicadores.

### 5.3 `checklist-students.md` — vazio
- Prometido como contrapartida humana do prompt calibrado; a calibração
  ocorreu de fato via warm-up/devolutiva, mas o artefato nunca foi
  preenchido.
- **Opções**: (a) preencher retroativamente a partir de
  `errors_by_source.csv` R1+R2 (omissão e invenção dominam — itens de
  checagem óbvios); (b) declarar não aplicado no relatório.
- **Recomendação**: (a) — fecha o ciclo documental prometido.

### 5.4 Relatório de divergências aos juízes (cronograma 23/11)
- Previsto por escrito após o prazo da R1; não há registro de envio.
  O relatório quantitativo R1+R2 pode cumprir esse papel se enviado.

## 6. Artefatos prometidos pendentes

- **Diff assistido × ai-api** (séries R2): prometido em 02/12 — os
  números comparativos básicos estão no relatório (§1, §6); o diff
  textual detalhado falta.
- **Relatório de cobertura de páginas** da extração IA: idem.
- **Análise de trajetória do Módulo C** em `fichamento analyze`
  (pendente de 16/10): a análise R1×R2 já cobre nota/gap/tempo por
  aluno; a "trajetória" formal por módulo não foi implementada.

---

## Resolvido em 10/12 (para referência)

- **Preservação**: 6 fichamentos brutos da R1 (A01/S15, A02/S03,
  A06/S01, A07/S06, A12/S14, A13/S12) que só existiam em `~/Downloads`
  importados como envelope; os 15 brutos da R2 também envelopados —
  repo autocontido, sem nomes em `data/fichamentos/`.
- **`pending_validation` formalizado**: a regra "veredito positivo exige
  source_ref" passou a valer só para `source=="ai"` (era o gate de
  geração IA; no braço humano, ausência de refs é dado observado).
  `r2_warmup` incorporado ao schema (`HumanGenerator`).
- **`fichamento validate`**: 62 → 47 erros (restantes = formato dos
  `E-R*.json`, item 2.3).
- **A26**: verificado — queixa do S04 confirmada (ver 2.1).
- **Anonimização pontual**: nomes fora dos packs públicos e dos diários
  (histórico git pendente — ver 4.1).
