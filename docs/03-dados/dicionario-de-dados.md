# Dicionário de dados — campos selecionados pelo código

[Central](../index.md) · [Fontes](fontes-de-dados.md) · [Qualidade](qualidade-de-dados.md)

**Atenção:** comparar [perfilamento histórico](perfilamento-2026-12-01.md) com a [nova validação](validacao-siafi-2026-12-01.md). `id_municipio` vira `Int64` no Pandas e BIGINT no DuckDB; `siafi_id` é explicitamente `string` na leitura e VARCHAR no banco/Parquet. Os demais tipos não chave continuam inferidos.

| Campo processado | Origem | Interpretação preliminar / validação necessária |
| --- | --- | --- |
| `id_municipio` | IBGE `id`; complementar `codigo_ibge` | Código municipal usado como chave de integração; verificar unicidade em ambas as fontes. |
| `municipio` | IBGE `nome` | Rótulo principal do município; não usar como chave única. |
| `regiao_imediata` | IBGE `regiao-imediata.nome` | Nome da região geográfica imediata. |
| `regiao_intermediaria` | IBGE `regiao-imediata.regiao-intermediaria.nome` | Nome da região geográfica intermediária. |
| `uf` | IBGE `regiao-imediata.regiao-intermediaria.UF.nome` | Nome da unidade federativa. |
| `sigla_uf` | IBGE `regiao-imediata.regiao-intermediaria.UF.sigla` | Sigla da UF; coluna de partição na exportação Parquet. |
| `regiao` | IBGE `regiao-imediata.regiao-intermediaria.UF.regiao.nome` | Nome da grande região. |
| `municipio_complementar` | CSV `nome` | Nome original complementar, preservado para rastreabilidade; [32 pares](divergencias-nomes-2026-12-01.md) distintos nesta coleta. |
| `capital` | CSV `capital` | Marcador de capital; codificação, nulos e valores possíveis a confirmar na fonte. |
| `codigo_uf` | CSV `codigo_uf` | Código da UF na fonte complementar; conferir correspondência com `uf`/`sigla_uf` do IBGE. |
| `siafi_id` | CSV `siafi_id` | Código opcional: não nulo deve ser **quatro dígitos ASCII**, sem completar zeros; preservar texto raw → processed → DuckDB VARCHAR → Parquet string. Valor `0401` não equivale textualmente a `401`. Semântica institucional detalhada ainda requer confirmação. |
| `ddd` | CSV `ddd` | Código de discagem; confirmar formato e casos com mais de um código. |
| `fuso_horario` | CSV `fuso_horario` | Valor de fuso na fonte; confirmar convenção antes de interpretar. |

**Tabelas DuckDB:** `municipios_ibge` contém as sete colunas IBGE acima; `municipios_complementares`, `id_municipio` e as seis complementares; `municipios_consolidados`, `id_municipio` + seis IBGE não chave + seis complementares, nessa ordem definida pelo `SELECT` de `src/load.py`. A tabela consolidada e o Parquet compartilham a projeção do `SELECT`. As tabelas são substituídas em cada carga e não possuem chave primária declarada.

**Contrato aprovado:** um registro por `id_municipio`, duplicidades bloqueiam publicação; `municipio`, `uf`, `sigla_uf`, `regiao` IBGE preenchidos. Latitude/longitude permanecem só no CSV bruto. Na coleta corrigida, `capital`, `codigo_uf`, `ddd` são BIGINT, `siafi_id` VARCHAR, fuso/nomes VARCHAR; não houve mudança física dos demais campos. Nulos opcionais e nulos gerados pelo LEFT JOIN são permitidos. Métricas ficam no JSON Lines isolado; nenhuma publicação definitiva. Ver [evidências](validacao-siafi-2026-12-01.md).
