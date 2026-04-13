# LabGP-Web

Interface web inicial para gestao governada de projetos de pesquisa, derivada
das bases de dominio de `LabGestao` e `LabGP`.

## Escopo do primeiro MVP

Este MVP traduz para web quatro bases centrais:

- portfolio de projetos de pesquisa;
- trilha operacional `ADR` e `DAI`;
- rodadas governadas (`Intencao`, `Pacote de Especificacao`, `Plano de Execucao`, `Evidencias`, `Feedback`);
- perfil de governanca com leitura institucional e de manutencao.

## Stack

- `Django 5.2`
- `SQLite` para persistencia inicial
- `PostgreSQL` com opcao de `pgvector` via Podman
- templates server-side
- CSS proprio
- `Django Admin` para operacao de backoffice

## Como executar

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

Se quiser popular o ambiente com dados de demonstracao, rode opcionalmente:

```bash
.venv/bin/python manage.py seed_labgp_web_demo
```

## PostgreSQL com pgvector via Podman no Silverblue

No `Fedora Silverblue`, a estrategia recomendada para este projeto e usar
`Podman` no host e manter o desenvolvimento Python dentro de uma `toolbox`.

Sugestao de fluxo:

1. Criar uma toolbox para desenvolvimento:

```bash
toolbox create labgp-web
toolbox enter labgp-web
```

2. Dentro da toolbox, instalar utilitarios de desenvolvimento:

```bash
sudo dnf install -y python3 python3-pip python3-virtualenv
```

3. No host Silverblue, usar `podman` como runtime de containers.

## PostgreSQL com pgvector via Podman

O projeto agora pode usar `PostgreSQL` com a extensao `pgvector` em container,
mantendo persistencia dos dados em pasta local, sem depender de Compose no
host.

Fluxo recomendado no Silverblue:

- `host`: subir e operar o container com `podman`
- `toolbox`: rodar Python, Django, migracoes e servidor web

Os comandos abaixo assumem essa separacao.

1. Copie o arquivo de exemplo:

```bash
cp .env.example .env
```

2. No host Silverblue, suba o banco com o script do projeto:

```bash
./scripts/db-container.sh up
```

3. Entre na `toolbox`, va ate o diretorio do projeto e exporte as variaveis
   para a sessao atual:

```bash
set -a
. ./.env
set +a
```

4. Ainda na `toolbox`, rode as migracoes no PostgreSQL:

```bash
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
```

5. Ainda na `toolbox`, inicie a aplicacao:

```bash
.venv/bin/python manage.py runserver
```

Se quiser popular o ambiente com dados de demonstracao, rode opcionalmente:

```bash
.venv/bin/python manage.py seed_labgp_web_demo
```

Persistencia local:

- dados do PostgreSQL: `docker/postgres/data/`
- scripts de inicializacao: `docker/postgres/init/`

Comandos uteis no host:

```bash
./scripts/db-container.sh status
./scripts/db-container.sh ps
./scripts/db-container.sh logs
./scripts/db-container.sh stop
./scripts/db-container.sh down
```

Observacao importante:

- o script `01-enable-pgvector.sql` so roda quando a pasta de dados do
  PostgreSQL esta vazia; se quiser recriar a base do zero, pare o container e
  limpe `docker/postgres/data/`.

Abrir:

- `http://127.0.0.1:8000/` para o dashboard
- `http://127.0.0.1:8000/admin/` para o admin
- `http://127.0.0.1:8000/accounts/login/` para autenticação

## Testes

```bash
.venv/bin/python manage.py test
```

## Perfis de acesso

Os grupos padrao do projeto sao criados ou atualizados automaticamente apos
`migrate`. Se quiser sincronizar manualmente:

```bash
.venv/bin/python manage.py sync_labgp_groups
```

Perfis iniciais:

- `Leitura`: consulta dashboard e detalhe dos projetos;
- `Coordenadores`: cria projetos pela interface principal e edita apenas os
  projetos pelos quais e responsavel;
- `Governanca`: opera rodadas, ADRs, itens DAI e perfil de governanca;
- `Administradores`: acesso total ao portfolio e ao admin Django.

Observacao:

- para entrar no admin, o usuario precisa estar no grupo `Administradores` e
  tambem estar marcado como `staff`, ou ser `superuser`.
- quando um projeto e criado pela interface web, o usuario autenticado passa a
  ser registrado como `responsavel web` daquele projeto.
- projetos agora podem ter equipe local com papeis de `Lideranca`, `Edicao` e
  `Acompanhamento`; membros com `Lideranca` ou `Edicao` podem colaborar na
  manutencao do portfolio daquele projeto.

## Situacao atual da persistencia

Hoje o projeto pode operar de duas formas:

- `SQLite` como fallback simples para desenvolvimento rapido
- `PostgreSQL` com `pgvector` como caminho principal para evolucao do sistema

No fluxo atual em Silverblue, a combinacao recomendada e:

- `Podman` no host para o banco
- `toolbox` para Python, Django e operacao do projeto

## Estrutura inicial

- `config/`
  Configuracao Django.
- `portfolio/`
  Dominio inicial, views e admin do MVP.
- `templates/`
  Templates base da interface.
- `docs/architecture/DDD.md`
  Traducao do dominio para o contexto web.
- `docs/architecture/LABGP_PHILOSOPHY.md`
  Diretrizes para desenvolver o projeto segundo a filosofia `LabGP`.
- `docs/architecture/BACKLOG_PHASE_1.md`
  Backlog executavel da primeira fase do roadmap.
- `docs/architecture/ROADMAP.md`
  Roadmap de evolucao do produto com alinhamento as bases de governanca e ao
  `GSDD`.
- `docs/adr/`
  Decisoes arquiteturais e de evolucao do proprio repositorio.
- `docs/dai/`
  Registro operacional de decisoes, acoes e impedimentos do desenvolvimento.
- `CONTRIBUTING.md`
  Regras minimas para manter o repositorio alinhado a filosofia `LabGP`.

## Leitura arquitetural

O `LabGP-Web` nao nasce como dashboard passivo. Ele nasce como camada web de
um fluxo governado de projeto, para depois se integrar ao `Sister`.

Documentos de referencia:

- `docs/architecture/DDD.md`
- `docs/architecture/LABGP_PHILOSOPHY.md`
- `docs/architecture/BACKLOG_PHASE_1.md`
- `docs/architecture/ROADMAP.md`
- `docs/adr/`
- `docs/dai/`

## Evolucao do MVP

Nesta rodada, o sistema ja inclui:

- autenticacao padrao do Django;
- dashboard e detalhe protegidos por login;
- criacao e edicao de projetos pela interface;
- abertura de rodadas pela interface web;
- admin como backoffice complementar.
