# Filosofia LabGP no LabGP-Web

## Proposito

Este documento estabelece como o `LabGP-Web` deve ser desenvolvido a partir da
filosofia consolidada no `LabGP`.

Ele existe para reduzir a distancia entre:

- o metodo que estamos construindo;
- o produto que estamos entregando;
- e o modo concreto como decidimos, implementamos e evoluimos este repositorio.

## Diagnostico franco

O `LabGP-Web` ja incorpora parte do vocabulario do `LabGP` no produto:

- `DDD` nos contextos e entidades;
- `ADR`, `DAI` e `Round` no dominio e na interface;
- leitura de governanca no modelo e nas telas;
- expectativa de integracao institucional com `Sister`.

Mesmo assim, o desenvolvimento do projeto ainda foi conduzido em boa medida por
uma logica de iteracao intuitiva, com forte componente de exploracao local.

Em termos diretos: o projeto conversa com a filosofia `LabGP`, mas ainda nao
opera integralmente segundo ela.

## O que significa colocar o projeto dentro da filosofia LabGP

Significa assumir que o `LabGP-Web` nao sera evoluido apenas como software
funcional. Ele deve ser tambem um campo de aplicacao do proprio metodo.

Na pratica, isso implica que cada evolucao relevante do projeto deve:

- partir de uma leitura de dominio;
- explicitar a intencao da mudanca;
- registrar decisoes estruturais;
- manter trilha operacional observavel;
- fortalecer governanca, continuidade e legibilidade;
- deixar evidencias suficientes para manutencao futura.

## Bases integradas

### DDD

`DDD` entra como base para:

- nomear contextos delimitados;
- preservar linguagem ubica;
- evitar que a interface se organize apenas por telas ou formularios;
- manter o software aderente ao dominio institucional.

### ADR

`ADR` entra como memoria de decisao para:

- escolhas arquiteturais;
- mudancas estruturais de frontend e fluxo;
- definicoes de integracao, permissao, evidencias e governanca.

Mudancas relevantes nao devem permanecer apenas na memoria da conversa ou do
commit.

### DAI

`DAI` entra como trilha curta de operacao para:

- decisoes de implementacao;
- acoes necessarias;
- impedimentos que afetam o fluxo do projeto.

Sem isso, o trabalho volta a depender de memoria pessoal e de contexto tacito.

### AI Governance

A governanca de IA entra para:

- explicitar onde IA participa do fluxo;
- distinguir assistencia, automacao e decisao;
- exigir rastreabilidade minima de uso;
- reduzir improviso e opacidade no desenvolvimento assistido.

### SDD

`SDD` entra como disciplina de artefatos:

- intencao;
- especificacao;
- execucao;
- evidencia;
- feedback.

O objetivo nao e produzir documento por formalismo, e sim manter o
desenvolvimento verificavel e reutilizavel.

## Sintese operacional

No `LabGP-Web`, a filosofia `LabGP` passa a ser aplicada assim:

- `DDD` organiza o dominio;
- `ADR` registra decisoes relevantes;
- `DAI` acompanha acao e impedimento;
- `AI governance` qualifica o uso de IA no processo;
- `SDD` organiza o ciclo de entrega;
- `GSDD` emerge como costura dessas bases em um fluxo governado de desenvolvimento.

## Regras de evolucao daqui para frente

As seguintes regras passam a orientar a evolucao do projeto:

1. nenhuma funcionalidade relevante deve entrar apenas por impulso de tela ou
   conveniencia local;
2. toda entrega relevante deve declarar qual atributo de governanca, fluxo ou
   legibilidade ela fortalece;
3. toda mudanca estrutural deve ser elegivel a registro em `ADR`;
4. todo impedimento relevante deve ser visivel como `DAI`, e nao apenas dito em
   conversa;
5. toda rodada de desenvolvimento deve deixar ao menos rastro de intencao,
   implementacao e evidencias;
6. a interface deve evoluir por fluxo governado, nao apenas por acumulacao de
   formularios;
7. o backlog deve ser priorizado por coerencia metodologica, nao so por
   facilidade de implementacao.

## Como isso muda a pratica

Ao propor uma nova entrega, devemos responder:

1. qual problema institucional ou operacional ela resolve;
2. em que contexto de dominio ela se encaixa;
3. qual atributo do `GSDD` ela reforca;
4. que decisao precisa ser explicitada;
5. que evidencia mostrara que a entrega fez sentido.

Se nao houver resposta razoavel para essas perguntas, a entrega ainda nao esta
madura.

## Aplicacao imediata ao roadmap

O roadmap do projeto deve ser interpretado sob esta lente:

- Fase 1 fecha o MVP sob disciplina de fluxo;
- Fase 2 transforma a interface em instrumento de trabalho;
- Fase 3 materializa de forma mais forte os atributos do `GSDD`.

Isso significa que o roadmap nao e apenas lista de funcionalidades. Ele passa
a ser uma trilha de adocao da filosofia `LabGP` no proprio produto.

## Observacao final

Colocar o `LabGP-Web` dentro da filosofia `LabGP` nao significa burocratizar o
projeto. Significa reduzir improviso, aumentar coerencia e fazer com que o
produto sirva tambem como prova viva do metodo que estamos construindo.
