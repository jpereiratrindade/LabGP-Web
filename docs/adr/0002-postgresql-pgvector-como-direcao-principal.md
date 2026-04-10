# ADR 0002 - PostgreSQL com pgvector como direcao principal

## Status

Aceito

## Contexto

O projeto precisa de uma persistencia simples para desenvolvimento rapido, mas
tambem precisa manter uma direcao de evolucao compatível com memoria
institucional, busca semantica e expansao futura do sistema.

## Decisao

Manter `SQLite` como fallback leve de desenvolvimento, mas assumir
`PostgreSQL` com `pgvector` como caminho principal de evolucao.

## Consequencias

- permite comecar rapido sem bloquear o MVP;
- preserva uma base mais adequada para funcionalidades analiticas futuras;
- reduz retrabalho arquitetural quando a camada semantica e institucional ganhar
  prioridade;
- exige maior clareza documental sobre o fluxo local de execucao.
