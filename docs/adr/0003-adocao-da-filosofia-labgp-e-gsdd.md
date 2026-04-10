# ADR 0003 - Adocao da filosofia LabGP e do GSDD

## Status

Aceito

## Contexto

O `LabGP-Web` incorporou parte do vocabulario do `LabGP` no produto, mas seu
desenvolvimento ainda ocorreu com forte componente de iteracao intuitiva. Isso
criou distancia entre o metodo que se deseja consolidar e o processo real de
evolucao do repositorio.

## Decisao

Assumir explicitamente que o `LabGP-Web` deve ser desenvolvido segundo a
filosofia `LabGP`, integrando `DDD`, `ADR`, `DAI`, `AI governance`, `SDD` e a
perspectiva de `GSDD` como base de evolucao do projeto.

## Consequencias

- backlog e roadmap passam a ser avaliados por atributos de governanca;
- mudancas estruturais tornam-se elegiveis a `ADR`;
- impedimentos relevantes passam a exigir rastreabilidade como `DAI`;
- o produto passa a funcionar tambem como campo de prova do metodo.
