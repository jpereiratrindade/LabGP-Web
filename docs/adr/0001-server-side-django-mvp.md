# ADR 0001 - Django server-side como base do MVP

## Status

Aceito

## Contexto

O `LabGP-Web` nasceu como interface web inicial para um fluxo governado de
projetos de pesquisa. Na fase atual, o objetivo principal e validar o dominio,
as trilhas operacionais e a experiencia institucional com baixa complexidade de
infraestrutura.

## Decisao

Adotar `Django` com templates server-side, `Django Admin` e CSS proprio como
base do MVP.

## Consequencias

- reduz complexidade inicial de frontend;
- acelera a traducao do dominio para interface utilizavel;
- favorece backoffice forte com pouco custo adicional;
- mantem espaco para evolucao futura sem exigir SPA desde o inicio.
