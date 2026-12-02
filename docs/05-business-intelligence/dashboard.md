# Dashboard Power BI — plano de desenvolvimento

[Central](../index.md) · [Perguntas e medidas](perguntas-e-indicadores.md) · [Modelo](modelo-power-bi.md)

**Status:** planejado; não há arquivo Power BI, páginas ou visualizações implementadas. História inicial: panorama territorial e qualidade de integração, sem inferir indicadores socioeconômicos.

| Página proposta | Conteúdo e filtros sugeridos | Condição antes de construir |
| --- | --- | --- |
| Visão geral | Municípios distintos, distribuição por região/UF, cobertura; filtros região/UF. | IDs únicos e cobertura definida. |
| Território | Mapa ou gráfico por UF/região imediata/intermediária; filtros regionais. | Conferir nomes geográficos e comportamento do visual. |
| Atributos complementares | Distribuição de fuso e DDD; capital somente após conferir codificação. | Atributos, nulos e tipos verificados. |
| Qualidade e proveniência | Sem correspondência, duplicados, diferenças de cardinalidade, URL e data de coleta. | Evidência persistida por execução, sem fabricar histórico. |

**Sequência de trabalho:** (1) concluir qualidade e EDA; (2) confirmar conexão Power BI no Windows; (3) importar conjunto verificado e definir grão; (4) criar medidas e filtros; (5) conciliar medidas com consultas SQL, incluindo filtros cruzados e casos sem match; (6) conferir legibilidade, acessibilidade, fonte, data e limites; (7) decidir se vale versionar como PBIP. O plano pode ser reduzido se os dados não sustentarem alguma página.

**Aceite da Fase 6:** todas as páginas exibem apenas indicadores sustentados; resultados e filtros conciliam com referência SQL; limitações e proveniência estão visíveis; modo de atualização e publicação está documentado. Ver [roadmap](../01-planejamento/roadmap.md).
