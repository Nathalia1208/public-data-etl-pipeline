# Execução isolada e perfilamento — síntese pública (2026-12-01)

[Central](../index.md) · [Fontes](fontes-de-dados.md) · [Qualidade](qualidade-de-dados.md) · [EDA](analise-exploratoria.md)

Esta síntese descreve a **metodologia e resultados agregados** de uma coleta histórica autorizada, sem reproduzir linhas, amostras municipais, tabelas geográficas derivadas, JSONL ou arquivos raw/processed. O relatório integral foi preservado apenas localmente em `docs-private/` (pasta ignorada pelo Git). O acesso às fontes e a redistribuição de dados IBGE são assuntos distintos; **não há autorização de redistribuição confirmada**.

## Procedimento observado

Em 2026-12-01, uma execução isolada de `src/run_isolated.py` acessou a [API de municípios IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/municipios) e o [CSV complementar](https://github.com/kelvins/Municipios-Brasileiros). As saídas ficaram em `data/processed/isolated-runs/<uuid>/`, ignoradas pelo Git; nenhuma saída definitiva foi publicada. A execução real **não** faz parte da suíte offline nem deve ser repetida para validar CI. Naquele momento, 17 testes sintéticos haviam sido aprovados.

Para repetir uma auditoria **somente sobre dados locais cujo uso esteja autorizado**, ler JSON/CSV preservando identificadores textuais; medir schema, IDs nulos/inválidos/duplicados, geografia essencial e nulos por coluna. Conferir as três tabelas DuckDB, a cardinalidade do LEFT JOIN e a cobertura sem impor 100% como limite. Ler Parquet particionado e comparar os 13 atributos com `EXCEPT ALL` em ambos os sentidos, sem esquecer multiplicidades:

```sql
SELECT COUNT(*) AS linhas, COUNT(DISTINCT id_municipio) AS ids_distintos,
       COUNT(*) - COUNT(id_municipio) AS ids_nulos
FROM municipios_consolidados;

SELECT COUNT(*) AS grupos_duplicados FROM (
  SELECT id_municipio FROM municipios_consolidados
  GROUP BY id_municipio HAVING COUNT(*) > 1
);
```

**Conclusões técnicas observadas naquela coleta:** 5.571 entradas por fonte; 5.571 linhas e IDs distintos no consolidado; zero IDs inválidos, nulos ou duplicados; cobertura de JOIN de 100%; 27 partições Parquet; e nenhuma divergência DuckDB ↔ Parquet na comparação bidirecional. Encontraram-se 32 diferenças de grafia entre nomes ligados pelo mesmo ID. Uma leitura numérica de `siafi_id` perdeu zeros à esquerda em 998 códigos; a correção e a segunda coleta estão descritas na [síntese de validação](validacao-siafi-2026-12-01.md). Estes números são **observações datadas**, não contratos ou previsão para novas fontes.

**Exemplo exclusivamente sintético:** a chave fictícia `9000001` pode ter o código textual `0401`; convertê-lo em número produziria `401` e destruiria sua identidade, mesmo que DuckDB e Parquet continuassem concordando entre si. IDs e valores deste exemplo não são extraídos da coleta.

**Limites:** não houve teste de Linux, Power BI ou transação global. A licença da fonte complementar não autoriza presumir licença para o IBGE ou publicar dados/artefatos derivados. A análise de regiões, UFs e localidades do relatório integral permanece restrita ao acervo local.
