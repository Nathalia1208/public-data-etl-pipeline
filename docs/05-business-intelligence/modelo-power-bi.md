# Modelo Power BI — desenho inicial, não implementado

[Central](../index.md) · [Indicadores](perguntas-e-indicadores.md) · [Qualidade](../03-dados/qualidade-de-dados.md)

**Primeira versão:** uma tabela de municípios derivada de `municipios_consolidados`, com grão **proposto** de um registro por `id_municipio`. Importar dados validados e preferir medidas a colunas calculadas quando possível. Relações 1:1 ou 1:N **não devem ser declaradas** sem validar unicidade. Uma dimensão UF/região pode ser criada depois, se melhorar filtros e reutilização; a tabela única é suficiente para começar.

**Cobertura de integração:** para medir correspondência de modo robusto, conferir chaves da complementar antes de gerar uma flag `tem_complemento` (proposta) na tabela ou construir tabela de controle por ID; não inferir match por `capital` ou `municipio_complementar` nulos. Considerar uma tabela separada de resultados de qualidade se houver execução identificada; atualmente as métricas retornam só da função e são logadas.

**Possíveis medidas após aprovação do grão:** `Municipios = DISTINCTCOUNT(Municipios[id_municipio])`; `Com complemento = contagem distinta de IDs IBGE cuja chave existe na complementar`; `Cobertura (%) = DIVIDE([Com complemento], [Municipios])`. São fórmulas conceituais; nomes e DAX finais dependem da modelagem validada. Separar número de linhas, número de IDs e número de grupos duplicados.

**Novas fontes:** se houver estatística anual municipal, criar fato por `id_municipio` + período e dimensão de tempo, mantendo ano e unidade explícitos. Não juntar temporalidades incompatíveis nem multiplicar fatos pela tabela cadastral.

**Conexão e versionamento:** verificar na instalação local se a importação do Parquet particionado ou a conexão ao DuckDB atende à atualização; documentar procedimento escolhido. O formato PBIP pode favorecer revisão em Git por armazenar partes do projeto como texto, mas depende da versão do Power BI Desktop e da estrutura gerada. Verificar suporte, arquivos a ignorar e funcionamento antes de adotá-lo. Nenhum PBIP existe neste repositório por enquanto.

**Aceite:** IDs únicos no modelo, tipos/domínios conferidos, medidas conciliadas com SQL no DuckDB e sem dupla contagem após filtros.
