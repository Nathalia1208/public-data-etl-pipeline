# Análise exploratória — primeira coleta e próximos estudos

[Central](../index.md) · [Qualidade](qualidade-de-dados.md) · [Perguntas de BI](../05-business-intelligence/perguntas-e-indicadores.md)

Uma análise preliminar de **uma coleta real isolada em 2026-12-01** foi realizada, com SQL, resultados e limites na [síntese pública](perfilamento-2026-12-01.md). A **Fase 5 foi aceita pela responsável na Etapa 06.1**: [SQL numerado](../../sql/README.md) `read_only` na segunda coleta corrigida cobre catálogo, grão, nulos, distribuições, rankings, cobertura bidirecional, nomes, completude e domínios exploratórios, com nove reconciliações. Saídas reais detalhadas ficam apenas em `docs-private/` (ignorado pelo Git), sem links públicos para arquivos privados; os artefatos não são fixtures.

1. Registrar data, versão do código, URLs e identificadores de extração. Distinguir data de coleta de período de referência (se existir).
2. Descrever cardinalidade por `id_municipio`, nulos por coluna, distribuição por `regiao`/`sigla_uf` e diferença entre nomes nas duas fontes.
3. Examinar domínios reais de `capital`, `fuso_horario`, `ddd` e `codigo_uf`; conferir consistência geográfica e granularidade.
4. Comparar contagens de entrada, saída e chaves distintas; investigar casos sem JOIN nos dois sentidos, sem inventar explicação.
5. Registrar consulta/artefato reproduzível, achado, limitação e decisão para cada análise; somente então selecionar gráficos e medidas.

**Achados preliminares:** cinco regiões e 27 siglas no recorte IBGE; 510 grupos (UF, nome) de regiões imediatas e 133 intermediárias; cobertura de 100% nesta coleta; `capital` 0/1 em 5.544/27 linhas; quatro fusos observados; 32 nomes textualmente diferentes entre fontes pelo mesmo ID. Esses valores não são metas nem constantes históricas.

**Aceite e limite posterior:** Fase 5 aceita com consultas reproduzíveis e agregados históricos; discrepâncias seguem o [contrato de qualidade](qualidade-de-dados.md). As checagens sintáticas de capital, DDD e fuso **não** atestam domínio oficial. O [dashboard local](../05-business-intelligence/dashboard.md) foi concluído depois da EDA; suas medidas são dinâmicas e não tratam esses resultados preliminares como estatística permanente. Não inferir conclusões socioeconômicas do cadastro municipal.
