# Backlog - Fase 1

## Proposito

Este documento transforma a Fase 1 do roadmap do `LabGP-Web` em backlog
executavel.

Ele serve para trazer o roadmap para dentro do desenvolvimento cotidiano do
projeto, evitando que a evolucao continue guiada apenas por intuicao local.

## Escopo da fase

Objetivo da Fase 1:

- fechar o MVP operacional;
- consolidar o detalhe do projeto como centro da operacao;
- comecar a aplicar explicitamente a filosofia `LabGP` no desenvolvimento do
  produto.

## Regras de uso

Cada entrega desta fase deve explicitar:

- problema que resolve;
- impacto no fluxo do usuario;
- atributo do `GSDD` que fortalece;
- evidencia minima de que foi concluida.

## Epico 1 - Rodadas como unidade forte de operacao

### Intencao

Hoje o sistema cria rodadas, mas ainda nao as trata com a forca operacional que
o produto promete.

### Atributos do GSDD reforcados

- fluxo de trabalho observavel;
- rastreabilidade de decisoes;
- separacao entre operacao e leitura institucional.

### Tarefas

- criar fluxo de edicao de rodadas;
- permitir atualizar status da rodada apos a criacao;
- melhorar a apresentacao das rodadas no detalhe do projeto;
- destacar proximo gate e situacao da rodada ativa;
- tornar artefatos de rodada mais legiveis e navegaveis;
- ampliar testes para criacao e edicao de rodadas.

### Evidencias esperadas

- rota de edicao de rodada funcionando;
- tela de detalhe exibindo melhor o estado operacional das rodadas;
- testes cobrindo o fluxo principal.

## Epico 2 - Bloco de situacao atual do projeto

### Intencao

O detalhe do projeto precisa deixar claro o estado atual do trabalho, e nao
apenas listar registros.

### Atributos do GSDD reforcados

- legibilidade institucional;
- fluxo de trabalho observavel;
- suporte a manutencao e continuidade.

### Tarefas

- criar bloco de sintese no topo ou miolo do detalhe do projeto;
- exibir rodada ativa ou ultima rodada relevante;
- exibir impedimentos abertos e seus responsaveis;
- exibir proximos passos de governanca;
- exibir proximo gate quando houver;
- exibir sinais principais de risco ou ausencia de cobertura.

### Evidencias esperadas

- detalhe do projeto com leitura sintetica de situacao;
- reducao da dependencia de leitura dispersa de varios blocos para entender o
  estado do projeto.

## Epico 3 - Estados vazios e chamadas para acao

### Intencao

O sistema precisa orientar o usuario sobre o que fazer em seguida quando ainda
nao ha dados suficientes.

### Atributos do GSDD reforcados

- governanca explicita;
- legibilidade institucional;
- suporte a manutencao e continuidade.

### Tarefas

- revisar estados vazios do dashboard;
- revisar estados vazios do detalhe do projeto;
- adicionar chamadas para acao coerentes com permissao do usuario;
- orientar criacao de perfil de governanca, rodada, ADR ou DAI quando faltarem;
- tornar mais claras as diferencas entre falta de dados e falta de permissao.

### Evidencias esperadas

- telas menos opacas para novos projetos ou projetos incompletos;
- proximas acoes sugeridas de forma contextual.

## Epico 4 - Permissoes e navegacao orientada a acao

### Intencao

O frontend precisa comunicar melhor o que cada usuario pode fazer e onde cada
fluxo continua.

### Atributos do GSDD reforcados

- governanca explicita;
- separacao entre operacao, analise e decisao;
- legibilidade institucional.

### Tarefas

- explicitar melhor acoes disponiveis por perfil;
- revisar textos de botoes e links de acao;
- consolidar o detalhe do projeto como hub principal da operacao;
- reduzir caminhos confusos ou sem retorno claro;
- revisar consistencia entre dashboard, formularios e detalhe.

### Evidencias esperadas

- fluxo mais claro entre ver, editar, registrar e voltar;
- menor ambiguidade sobre o que cada papel pode operar.

## Epico 5 - Consistencia e cobertura de testes

### Intencao

Fechar o MVP operacional exige mais consistencia visual, textual e de
comportamento testado.

### Atributos do GSDD reforcados

- rastreabilidade;
- suporte a manutencao e continuidade;
- prontidao para memoria institucional.

### Tarefas

- revisar consistencia textual entre telas principais;
- revisar labels, CTAs e mensagens de sucesso;
- ampliar testes dos fluxos centrais da Fase 1;
- garantir que as principais permissoes estejam cobertas por testes;
- registrar gaps remanescentes de cobertura.

### Evidencias esperadas

- menor friccao na interface;
- testes refletindo os fluxos que o produto afirma suportar.

## Ordem recomendada de implementacao

1. Epico 1 - Rodadas como unidade forte de operacao
2. Epico 2 - Bloco de situacao atual do projeto
3. Epico 3 - Estados vazios e chamadas para acao
4. Epico 4 - Permissoes e navegacao orientada a acao
5. Epico 5 - Consistencia e cobertura de testes

## Definicao de pronto da fase

A Fase 1 pode ser considerada concluida quando:

- a rodada deixar de ser apenas registro e passar a ser unidade operavel;
- o detalhe do projeto permitir leitura rapida do estado atual;
- os principais vazios do sistema orientarem acao de forma contextual;
- a interface comunicar melhor governanca e permissao;
- os fluxos principais da fase estiverem cobertos por testes suficientes.
