# DDD - LabGP-Web

## Objetivo

Traduzir para web a base combinada de `LabGestao` e `LabGP`, preservando
seguranca, governanca e legibilidade operacional.

## Contextos delimitados iniciais

### 1. PortfolioResearch

Responsavel pelo ciclo de vida do projeto de pesquisa.

- Entidade raiz: `ResearchProject`
- Estados:
  - `lifecycle_status`: proposta, revisao, aprovado, execucao, analise, publicacao, encerrado
  - `board_status`: backlog, em andamento, revisao, concluido, pausado

### 2. GovernanceTrail

Responsavel por trilhas estruturadas de decisao e execucao curta.

- Entidades:
  - `AdrRecord`
  - `DaiEntry`
  - `RoundRecord`

### 3. GovernanceProfile

Responsavel pela leitura persistida de governanca do projeto.

- Entidade:
  - `ProjectGovernanceProfile`

Sinais iniciais:

- `ADR`
- `DDD`
- `DAI`
- `politicas`
- `contratos de ferramenta`
- `matriz de aprovacao`
- `auditoria/evidencias`

### 4. ReportingView

Responsavel por projetar o dominio para a interface web.

- dashboard
- lista de projetos
- detalhe do projeto

## Regras de dominio iniciais

- um projeto pode existir sem round, mas nao pode ser considerado governado sem trilha observavel;
- `Impedimento` aberto pesa mais do que `Acao` ou `Decisao` na leitura operacional;
- `GovernanceProfile` e separado do projeto para permitir evolucao analitica futura;
- `RoundRecord` conecta intencao, especificacao, plano, evidencia e feedback em um mesmo objeto rastreavel;
- `lifecycle_status` e `board_status` nao sao a mesma coisa: fase e operacao precisam continuar separadas.

## Projecoes do MVP

- cards executivos no dashboard;
- tabela de projetos com score e impedimentos;
- detalhe do projeto com trilhas de governanca;
- admin como backoffice.
