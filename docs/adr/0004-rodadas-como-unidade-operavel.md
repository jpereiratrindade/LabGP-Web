# ADR 0004 - Rodadas como unidade operavel do fluxo governado

## Status

Aceito

## Contexto

O `LabGP-Web` ja permitia criar rodadas, mas ainda tratava esse objeto mais
como registro do que como unidade forte de operacao. Isso enfraquecia a
promessa do projeto de organizar o trabalho por fluxo governado.

## Decisao

Passar a tratar `RoundRecord` como unidade operavel do MVP, incluindo:

- fluxo de edicao;
- leitura destacada de rodada ativa;
- exibicao do proximo gate;
- melhor integracao entre rodada, impedimentos e leitura atual do projeto.

## Consequencias

- o detalhe do projeto passa a comunicar melhor estado atual e proximo passo;
- a rodada deixa de ser apenas historico e passa a orientar operacao;
- o backlog da Fase 1 ganha uma primeira materializacao concreta no produto.
