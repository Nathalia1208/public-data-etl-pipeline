# Dashboard Power BI — Fase 6 aprovada localmente

[Central](../index.md) · [Modelo](modelo-power-bi.md) · [Inventário DAX](inventario-medidas.md) · [Indicadores](perguntas-e-indicadores.md)

**Estado:** PBIP definitivo **privado**, aprovado visual e funcionalmente pela responsável no Desktop. Auditoria 07.1 confirmou estruturalmente **5 páginas, 146 visuais, 23 segmentações dropdown, 5 cards HTML, 50 medidas DAX** e mapa com 27 geometrias UF válidas. Estas contagens são do PBIP local auditado, não da versão pública; não equivalem à certificação individual das 50 medidas em todos os recortes. O painel descreve território, cadastro e qualidade de integração, **não** população, PIB, renda ou histórico municipal.

| Página | Visuais | Segmentações dropdown (quantidade e campos) | Narrativa HTML e uso |
| --- | ---: | --- | --- |
| **Visão Executiva** | 27 | 3: região, UF, busca municipal desambiguada por ID | `HTML executivo`: síntese de municípios, cobertura e distribuição no recorte. Cards nativos e barras complementam a leitura. |
| **Análise Geográfica** | 30 | 5: região, região imediata, região intermediária, UF, busca municipal | `HTML geografico`: leitura territorial; mapa Shape Map por UF com TopoJSON, treemap, matriz e gráficos. |
| **Análise Cadastral** | 31 | 6: fuso, DDD, UF, marcador `capital`, status SIAFI, região | `HTML cadastral`: perfil de atributos complementares, nulos e zeros iniciais; não atesta semântica oficial dos domínios. |
| **Data Quality** | 30 | 5: região, UF, status de grafia, presença de complemento, status SIAFI | `HTML qualidade`: cobertura por chave, nomes comparáveis/divergentes, ausências; matrizes e tabelas dão contexto. |
| **Explorador Municipal** | 28 | 4: ID municipal, busca municipal, UF, região | `HTML municipal`: narrativa de um município no contexto do recorte; página configurada para **drill-through** por município, com botão de retorno. |

**Interações:** segmentações filtram o contexto das medidas da página, e gráficos/tabelas permitem explorar seleções cruzadas; navegação por botões entre páginas e drill-through para o explorador são parte do PBIP local. Os botões de limpar segmentações atuam sobre as segmentações previstas da página, não garantem remover filtros do painel, contexto herdado ou seleções cruzadas. Os 23 são **instâncias** de segmentação, não 23 campos distintos nem o total de todas as condições de filtro do relatório. O drill-through requer contexto de ID; homônimos são desambiguados pelo identificador, não só pelo nome. A validação visual/funcional pela responsável não substitui matriz de testes de cada medida sob cada interação.

**Mapa:** recurso TopoJSON registrado no PBIR, proveniente de Natural Earth (domínio público), com 27 chaves de UF conferidas contra a referência local. A geometria é generalizada, não delimitação oficial; não usar o mapa para precisão cartográfica ou afirmação jurídica. Nem mapa nem PBIP privado são publicados aqui.

**Cards HTML:** cinco medidas `HTML *` usam cinco medidas `Insight *` para gerar narrativa dinâmica; visual personalizado HTML Content instalado no Desktop. São apresentação, não nova fonte ou prova de correção. Renderização pode depender da edição, configuração de segurança e disponibilidade do visual; versão/licença específica deve ser verificada antes de distribuir um PBIP. Manter alternativas nativas para a leitura dos indicadores. [Inventário das medidas](inventario-medidas.md).

**Fronteira de dados:** o modelo importa Parquet e CSV complementar da **mesma coleta isolada corrigida**. Não lê automaticamente `data/current.json` e não representa uma geração real publicada. Resultados individuais, PBIP, parâmetros com caminhos locais, cache e geometria ficam ignorados; esta página só descreve estrutura e agregados permitidos. [Reconciliação histórica 06.1](guia-modelagem-06-1.md).
