# Roadmap - LabGP-Web

## Proposito

Este documento registra a evolucao desejada do `LabGP-Web` como camada web de
um fluxo governado de projetos de pesquisa.

Ele existe para evitar um descolamento entre:

- o que o frontend atual entrega;
- o que o projeto promete institucionalmente;
- e as bases conceituais que estao sendo desenvolvidas no `GSDD`.

O `LabGP-Web` nao deve evoluir apenas como cadastro web de projetos. Ele deve
incorporar, de modo progressivo, as bases de governanca, legibilidade
operacional, rastreabilidade, leitura institucional e conducao por fluxos que
estao sendo consolidadas no `GSDD`.

## Diagnostico atual

Hoje o sistema ja entrega uma parte importante do MVP:

- autenticacao;
- dashboard protegido;
- cadastro e edicao de projetos;
- equipe local por projeto;
- cadastro de `ADR`, `DAI` e `Round`;
- perfil de governanca;
- admin como backoffice complementar.

Esse conjunto sustenta um MVP funcional, mas ainda nao materializa por
completo a promessa de um sistema de operacao governada. Em especial, ainda
faltam:

- leitura mais orientada a fluxo do que a entidades isoladas;
- navegacao mais clara entre estado atual, pendencias e proximos passos;
- rodadas tratadas como unidade forte de operacao;
- evidencias e artefatos navegaveis;
- historico e auditabilidade mais fortes;
- separacao mais nitida entre leitura executiva e leitura operacional.

## Norte de produto

O `LabGP-Web` deve cumprir quatro papeis complementares:

1. ser portfolio web de projetos de pesquisa;
2. ser trilha operacional observavel de governanca;
3. ser interface de leitura institucional e manutencao;
4. preparar a integracao futura com `Sister` e outras camadas do ecossistema.

## Conexao com o GSDD

As bases em desenvolvimento no `GSDD` precisam aparecer concretamente neste
projeto. Como diretriz, toda evolucao relevante do frontend deve ser avaliada
contra os seguintes atributos:

- governanca explicita;
- fluxo de trabalho observavel;
- rastreabilidade de decisoes;
- legibilidade institucional;
- separacao entre operacao, analise e decisao;
- suporte a manutencao e continuidade;
- prontidao para memoria institucional.

Se uma funcionalidade nova melhora apenas cadastro, mas nao fortalece nenhum
desses atributos, ela deve ser revista antes de entrar como prioridade alta.

## Roadmap

### Fase 1 - Fechar o MVP operacional

Objetivo: consolidar o que ja existe para que o sistema cumpra de ponta a ponta
o ciclo basico de acompanhamento governado.

Itens:

- permitir editar rodadas e atualizar seu status operacional;
- melhorar a visualizacao das rodadas no detalhe do projeto;
- criar um bloco de "situacao atual" no projeto com pendencias, impedimentos e
  proximo gate;
- melhorar estados vazios e chamadas para acao nas telas principais;
- explicitar melhor as permissoes na interface;
- revisar a consistencia textual e visual entre dashboard, detalhe e formularios;
- ampliar os testes dos fluxos principais do frontend server-side.

Resultado esperado:

- um MVP coerente, utilizavel e alinhado com a promessa atual do repositorio.

### Fase 2 - Virar ferramenta de trabalho

Objetivo: transformar a interface em apoio real para decisao e operacao, e nao
apenas em camada de registro.

Itens:

- criar timeline unificada de projeto com `Rounds`, `ADR`, `DAI` e eventos
  relevantes;
- separar melhor a leitura executiva da leitura operacional;
- tornar o perfil de governanca mais explicativo, com riscos, interpretacao e
  recomendacoes;
- transformar artefatos em referencias navegaveis;
- introduzir navegacao contextual entre telas;
- reorganizar formularios longos em secoes com melhor legibilidade;
- enriquecer o dashboard com sinais de risco e cobertura de governanca.

Resultado esperado:

- uma interface que ajuda usuarios a entender, decidir e agir.

### Fase 3 - Materializar atributos do GSDD

Objetivo: incorporar no produto os atributos estruturantes que estao sendo
desenvolvidos como base metodologica e arquitetural.

Itens:

- registrar historico de alteracoes e trilha de auditoria;
- apresentar evolucao temporal de maturidade e governanca;
- estruturar melhor evidencias por rodada e por projeto;
- criar paines por papel institucional;
- preparar conectores para memoria institucional e busca semantica;
- fortalecer a nocao de fluxo governado como linguagem central da interface.

Resultado esperado:

- um sistema com memoria, continuidade institucional e leitura analitica mais
  forte.

## Criterios de priorizacao

Ao decidir a proxima entrega, usar esta ordem:

1. funcionalidades que fecham lacunas da promessa ja publicada;
2. funcionalidades que transformam dados existentes em fluxo e leitura;
3. funcionalidades que reforcam atributos do `GSDD`;
4. funcionalidades exploratorias ou de conveniencia.

## Proximo ciclo recomendado

Para a proxima rodada de desenvolvimento, a recomendacao e priorizar:

1. edicao e melhor leitura de rodadas;
2. bloco de situacao atual no detalhe do projeto;
3. estados vazios e navegacao orientada a acao;
4. consolidacao do detalhe do projeto como centro da operacao;
5. preparacao da timeline unificada.

Backlog executavel desta fase:

- `docs/architecture/BACKLOG_PHASE_1.md`

## Observacao final

Este roadmap deve ser lido em conjunto com:

- `docs/architecture/DDD.md`
- `docs/architecture/LABGP_PHILOSOPHY.md`

Sempre que uma nova base conceitual do `GSDD` ganhar maturidade suficiente,
ela deve ser traduzida aqui em impacto de produto, fluxo de interface ou regra
de evolucao.
