# Contribuindo no LabGP-Web

## Proposito

Este repositorio deve evoluir segundo a filosofia `LabGP` e os principios do
`GSDD`.

Contribuir aqui nao significa apenas alterar codigo. Significa manter
rastreabilidade minima entre intencao, decisao, implementacao e evidencia.

## Regras minimas

- mudancas relevantes devem se conectar ao roadmap ou backlog ativo;
- mudancas estruturais devem considerar registro em `ADR`;
- impedimentos e acoes relevantes devem aparecer em `DAI`;
- toda entrega deve explicitar que atributo de governanca, fluxo ou
  legibilidade esta fortalecendo;
- testes devem acompanhar alteracoes de comportamento sempre que aplicavel.

## Quando considerar um ADR

Considere `ADR` quando a mudanca afetar:

- arquitetura e organizacao do sistema;
- fluxos centrais de frontend;
- permissoes e governanca;
- persistencia e infraestrutura;
- integracoes e regras de evolucao do repositorio.

## Quando considerar um DAI

Considere `DAI` quando houver:

- impedimento que afeta a rodada atual;
- acao necessaria para destravar a fase;
- decisao operacional que nao cabe em `ADR`, mas precisa ser lembrada.

## Documentos de referencia

- `docs/architecture/LABGP_PHILOSOPHY.md`
- `docs/architecture/ROADMAP.md`
- `docs/architecture/BACKLOG_PHASE_1.md`
- `docs/adr/`
- `docs/dai/`
