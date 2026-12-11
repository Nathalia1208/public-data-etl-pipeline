# Etapa 06.1 — guia de modelagem local no Power BI Desktop

[Central](../index.md) · [Modelo](modelo-power-bi.md) · [Indicadores](perguntas-e-indicadores.md) · [SQL](../../sql/README.md)

**Registro histórico da Etapa 06.1:** modelagem manual e reconciliação global informadas pela responsável; templates públicos atualizados. A redação original deste guia precedeu as páginas visuais: **depois da 06.1, a Fase 6 foi aprovada visual e funcionalmente no Desktop**, com [cinco páginas](dashboard.md) e [50 medidas inventariadas](inventario-medidas.md). A aprovação posterior não revalida retrospectivamente cada fórmula deste guia sob filtros. A Fase 5 foi aceita; o ETL não foi reexecutado na auditoria 07.1/07.2. Fontes do modelo: saídas **da mesma segunda coleta isolada corrigida**; `etl.db` em modo `read_only=True` para conferência SQL; Parquet consolidado para o fato e CSV complementar processado para chaves do controle. Não juntar coletas. O PBIP e evidências detalhadas ficam **somente no acervo privado ignorado pelo Git**.

## Modelo mínimo e limites

| Objeto | Grão, campos e tipo | Papel / relacionamento |
| --- | --- | --- |
| `Municipios` (carregada) | 1 linha por `id_municipio` (`Int64`); nomes/geografia/`siafi_id` `text`; `capital`, `codigo_uf`, `ddd` `Int64`; `sigla_uf` recuperada da pasta de partição como `text`; `tem_complemento` `logical`; `nome_divergente` `nullable logical`. | Tabela central derivada de Parquet, com flag **pela existência da chave** complementar e comparação ordinal dos nomes **antes do carregamento**. Filtros de região/UF atuam nela. |
| `ControleQualidade` (carregada) | 1 linha por ID do conjunto das duas fontes; `id_municipio` `Int64`, `sigla_uf` texto ou nulo, `status_chave` texto (`ambas`, `so_ibge`, `so_complementar`). | **Desconectada**, sem relacionamento físico: exclusivos da complementar não possuem UF IBGE e não podem ser filtrados por região. Para indicadores por UF, usar flag de `Municipios`; exclusivos da complementar são KPI global. Evita relação ambígua/bidirecional. |
| `BaseParquet`, `ChavesComplementares` | Consultas intermediárias da mesma execução; desabilitar carregamento. | São dependências M, não tabelas do modelo. Não adicionar dimensões, relações ou fonte DuckDB/ODBC sem necessidade. |

**Chave:** usar `id_municipio`, nunca nome nem SIAFI. Parquet físico não possui `sigla_uf`: DuckDB a reconstrói com `hive_partitioning=true`; a [consulta M](../../powerbi/01_BaseParquet.m) extrai `sigla_uf=` do caminho e recusa arquivo sem exatamente uma partição. `siafi_id` é `string` no Parquet e permanece `text` no M; não aplicar inferência numérica, `LPAD` ou correção silenciosa. As saídas são cadastros municipais, não população nem série temporal.

## Verificação de instalação e projeto

O aplicativo da Microsoft Store `Microsoft.MicrosoftPowerBIDesktop` **2.149.1252.0** foi detectado. A responsável validou manualmente o modelo no Desktop e mantém um PBIP em `docs-private/bi-local/`, ignorado pelo Git. Este guia **não** edita nem distribui o PBIP. [Documentação Microsoft sobre PBIP](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview). Não versionar caminhos, cache ou dados locais.

## Procedimento de manutenção manual (sem editar PBIP por script)

1. Abra o PBIP local no Power BI Desktop apenas para manutenção autorizada; não publique no serviço nem copie o projeto para fora de `docs-private/bi-local/`.
2. Crie dois **parâmetros de texto** no Power Query: `pPastaParquet` apontando para a pasta local `curated/municipios_consolidados` da coleta corrigida e `pArquivoComplementar` apontando para seu `processed/municipios_complementares_tratados.csv`. Escolha caminhos no computador; **não os coloque** em arquivos públicos. Não usar caminhos de outra coleta.
3. Em **Transformar dados → Nova fonte → Consulta em branco → Editor avançado**, crie as consultas com os **nomes exatos e nessa ordem**, copiando os arquivos M: [`BaseParquet`](../../powerbi/01_BaseParquet.m), [`ChavesComplementares`](../../powerbi/02_ChavesComplementares.m), [`Municipios`](../../powerbi/03_Municipios.m) e [`ControleQualidade`](../../powerbi/04_ControleQualidade.m). Não colocar o comentário inicial no meio de outra expressão M.
4. Desabilite **Habilitar carregamento** de `BaseParquet` e `ChavesComplementares`; habilite das outras duas. Inspecione `sigla_uf`, `siafi_id` como texto (inclusive zeros iniciais), `tem_complemento` como lógico e `nome_divergente` como lógico anulável. A comparação `Comparer.Ordinal` ocorre em [`Municipios`](../../powerbi/03_Municipios.m) antes do modelo, com nulo para nomes não comparáveis. Em erro de coluna, partição, tipo ou chave, **pare**; não deduplique silenciosamente.
5. Em **Modelo**, mantenha as duas tabelas carregadas **sem relação entre si** e sem relacionamento automático; desative autodetecção se necessário. Use região/UF de `Municipios` para filtrar indicadores locais. `ControleQualidade` fornece o exclusivo complementar **global**, sem UF atribuível. Revise cardinalidade se decidir criar outra relação em etapa posterior.
6. Em **Modelagem → Nova medida**, copie **uma medida por vez** de [`medidas.dax`](../../powerbi/medidas.dax), sob `Municipios` (inclusive as que consultam a tabela desconectada). Formate taxas como **Porcentagem**, não multiplique DAX por 100. **Não usar `EXACT` em DAX para conferir grafia original**: contar `nome_divergente`. As 15 medidas principais e duas auxiliares propostas no arquivo público não representam uma verificação de cada fórmula na instalação. Se a interface usar separadores DAX localizados, adapte a sintaxe, não a regra de cálculo.
7. Para manutenção, concilie medidas **sem filtro** e com filtros de uma região/UF com o SQL `read_only` da **mesma** execução: `01` schema/partição; `02` linhas/IDs; `03` nulos; `04` distribuição; `05` capital/DDD/fuso (se houver chaves exclusivas da complementar, restringir SQL aos IDs com match); `06` ranking/participação sem outros filtros; `07` cobertura e anti-joins; `08` nomes via coluna M ordinal; `09` completude SIAFI; `10` domínio sintático. O ranking é relativo à seleção; verificar escopo dos filtros. Não avançar para visuais diante de divergência não explicada.
8. Salve o projeto **somente no local ignorado** e confirme com `git status --short`/`git check-ignore` que PBIP/PBIX, cache, parâmetros privados e dados não serão versionados. **Não** criar páginas, publicar ou editar o banco histórico nesta etapa 06.1.

## Reconciliação global 06.1

**Evidência:** a responsável informou validação no Desktop; os agregados abaixo também foram conferidos no DuckDB da segunda coleta em modo `read_only`, sem reexecutar ETL. **Não** implica validação de cada medida DAX, filtro ou visual no Desktop.

| Verificação | Resultado informado e conferido |
| --- | ---: |
| Registros / IDs distintos | 5.571 / 5.571 |
| UFs / regiões / marcador `capital = 1` | 27 / 5 / 27 |
| Chaves com correspondência IBGE → complementar; exclusivas de cada fonte | 100%; zero / zero |
| SIAFI com zeros à esquerda preservados como texto | 998 (verificação informada pela responsável; não recalculada nesta revisão) |
| Nomes divergentes / iguais / não comparáveis | 32 / 5.539 / zero |
| Relacionamentos físicos `Municipios` ↔ `ControleQualidade` | nenhum (validado manualmente) |

**Causa provável do desvio anterior (33 em DAX `EXACT` × 32 no DuckDB):** a inspeção privada de dois municípios homônimos em UFs diferentes encontrou grafias diferentes apenas em caixa no nome complementar de um deles, mas iguais no outro. CSV processado, DuckDB e Parquet conservam as grafias originais. O [dicionário textual case-insensitive do VertiPaq](https://www.sqlbi.com/articles/letter-case-sensitivity-in-dax-power-bi-and-analysis-services/) pode reter uma grafia da coluna complementar para ambas as linhas; assim, `EXACT` após o carregamento pode classificar a linha originalmente igual como divergente. A evidência prática é a reconciliação manual informada após calcular a flag com [`Comparer.Ordinal`](https://learn.microsoft.com/en-us/powerquery-m/comparer-ordinal) **antes** do carregamento. Não atribuir uma ordem de processamento garantida ao VertiPaq. Não publicar as linhas reais.

**15 indicadores principais** em [`medidas.dax`](../../powerbi/medidas.dax). A tabela abaixo lista **origem lógica**, não obriga a tabela onde armazenar a definição da medida. Esperado **sem filtros**; medidas condicionadas à seleção precisam de prova adicional no Desktop.

| Medida | Origem | Esperado global |
| --- | --- | ---: |
| `Municipios` | `Municipios` | 5.571 |
| `Com complemento` | `Municipios` | 5.571 |
| `Sem complemento` | `Municipios` | zero |
| `Cobertura (%)` | `Municipios` | 100% |
| `Participacao Brasil (%)` | `Municipios` | 100% no total; por UF = municípios da UF / 5.571, sem outros filtros |
| `Participacao regiao (%)` | `Municipios` | 100% no total da região; por UF = municípios da UF / total da região |
| `Marcador capital 1` | `Municipios` | 27 |
| `DDDs distintos` | `Municipios` | 67 (DuckDB; conferência individual no Desktop pendente) |
| `Fusos distintos` | `Municipios` | 4 (DuckDB; conferência individual no Desktop pendente) |
| `Com SIAFI preenchido` | `Municipios` | 5.571 |
| `Completude SIAFI (%)` | `Municipios` | 100% |
| `Nomes comparaveis` | `Municipios.nome_divergente` | 5.571 |
| `Nomes divergentes` | `Municipios.nome_divergente` | 32 |
| `Nomes divergentes (%)` | `Municipios.nome_divergente` | 32/5.571 ≈ 0,5744% |
| `Complementares sem IBGE (global)` | `ControleQualidade` desconectada | zero |

`Ranking UF (selecao)` e `Excedentes no modelo` são **dois diagnósticos adicionais preservados** no arquivo DAX (17 definições ao todo): posição variável por seleção e zero no total, respectivamente. Não foram apresentados como parte dos 15 indicadores principais.

**Limites:** taxas, rankings, domínios DDD/fuso e resultados sob filtros não foram individualmente atestados no Desktop por esta revisão. Codificação oficial de `capital`, validade dos DDDs/fusos e termos de redistribuição IBGE continuam não confirmados. Não subir resultados por linha nem PBIP com caminhos/dados privados ao Git.
