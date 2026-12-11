# Modelo Power BI — implementação local e limites

[Central](../index.md) · [Dashboard](dashboard.md) · [Inventário das 50 medidas](inventario-medidas.md) · [Guia histórico 06.1](guia-modelagem-06-1.md)

**Implementado e aprovado visual/funcionalmente na Fase 6:** Power Query M importa Parquet consolidado por UF e CSV complementar de chaves da **mesma coleta isolada corrigida**; `Municipios` tem grão de um `id_municipio`, e `ControleQualidade` é desconectada para examinar exclusivos da fonte complementar. O PBIP permanece local e ignorado. Não há leitura automática de `data/current.json`; o DuckDB histórico é referência SQL em modo `read_only`, não fonte de atualização do PBIP.

| Objeto | Contrato/uso | Limite |
| --- | --- | --- |
| `Municipios` | Chave municipal, geografia, atributos complementares, `tem_complemento` por existência da chave direita; `siafi_id` é **texto** para preservar zeros iniciais. | LEFT JOIN mantém universo IBGE; atributos nulos não comprovam ausência de match. |
| `ControleQualidade` | Chaves complementares isoladas, sem relacionamento físico; suporta anti-join inverso e medida global de excedentes. | Não aplicar automaticamente filtros da tabela `Municipios` sobre a tabela desconectada. |
| Power Query M | Nome divergente comparado ordinalmente antes de carregar; distingue não comparável. | Diferença de grafia não implica erro oficial. |
| DAX de apresentação | 17 medidas de base + 33 V2, incluindo narrativas dinâmicas e três colunas auxiliares de busca/status. | Aceite no Desktop e 11 testes sintéticos BI não certificam as 50 medidas sob todas as combinações de filtros. |

**Cobertura:** calcular match por chave, não por `capital` ou nome nulo; [SQL 07 e anti-joins](../../sql/README.md) reconciliam as duas direções. Totais de 5.571 IDs, 27 UFs, 5 regiões, 32 grafias ordinais divergentes e 998 códigos SIAFI com zero inicial são **históricos** daquela coleta; nunca constantes de medidas ou previsão para nova fonte.

**Reprodução e privacidade:** os [templates M/DAX públicos](../../powerbi/medidas.dax) registram o ponto de partida 06.1; o inventário V2 documenta nomes e funções, **não** publica o TMDL/PBIP privado. Parâmetros M locais e cache não devem ser versionados ou expostos. Para dados anuais futuros, modelar fato por chave+período e dimensão temporal, após verificar fonte, licença e grão; não somar cadastros como série temporal.
