# Checklist operacional

[Central](../index.md) · [Critérios por fase](roadmap.md)

Este é um resumo manual para acompanhar trabalho; detalhes e aceite estão no roadmap. `[x]` só para fatos observados ou aprovados, não para resultados presumidos.

| Fase | Item | Evidência ou próximo passo |
| --- | --- | --- |
| 0 | [x] `.venv` Python 3.13.7 ignorado pelo Git | [Comandos e versões](roadmap.md) |
| 0 | [x] Dependências instaladas, importadas e `pip check` sem conflitos | Verificação local; não comprova ETL |
| 0 | [x] Uma execução real isolada nesta instalação | [Relatório datado](../03-dados/perfilamento-2026-12-01.md) |
| 0 | [x] Instalação limpa em venv separada Windows | [Versões/imports/pip check/24 testes](../04-engenharia/reprodutibilidade.md); venv removida |
| 0 | [x] Instalação/testes offline Ubuntu no GitHub | [Workflow aprovado](../04-engenharia/integracao-continua.md); ETL real Linux não validado |
| 1 | [x] Auditoria estática aprovada | [Diagnóstico](../04-engenharia/auditoria-tecnica.md) |
| 2 | [x] Estrutura Markdown preparada | [Índice](../index.md) e links relativos |
| 2 | [x] `.obsidian/` ignorado | `.gitignore` na raiz |
| 2 | [x] Documentação aprovada | Aprovação da responsável na Etapa 03.1 |
| 3 | [x] Planejamento 03.1 e decisões essenciais aprovados | [Contrato aprovado](../03-dados/qualidade-de-dados.md) |
| 3 | [x] Contratos implementados e testados localmente | [Testes sintéticos](../04-engenharia/testes-e-validacao.md); não prova qualidade real |
| 3 | [x] Fontes reais perfiladas e JOIN/Parquet reconciliados em coleta isolada | [Relatório 2026-12-01](../03-dados/perfilamento-2026-12-01.md) |
| 3 | [x] Correção SIAFI e [32 nomes investigados](../03-dados/divergencias-nomes-2026-12-01.md) | [Segunda execução isolada](../03-dados/validacao-siafi-2026-12-01.md); licença específica IBGE não confirmada; não redistribuir |
| 3 | [x] Revisão e aceite da responsável | Fase 3 encerrada por aprovação explícita na Etapa 04.1; relatórios históricos preservados |
| 4 | [x] 04.2 — dependências e organização | [Instalação limpa Windows](../04-engenharia/reprodutibilidade.md), 24 testes aprovados; Linux ainda não validado |
| 4 | [x] 04.3 — testes de falhas e isolamento | Aceite explícito da responsável; [33 testes sintéticos](../04-engenharia/testes-e-validacao.md) |
| 4 | [x] 04.4 — publicação coordenada sintética | [Gerações, lock e referência](../04-engenharia/publicacao-coordenada.md) aprovados pela responsável; sem coleta real |
| 4 | [x] CI remoto e aceite da Fase 4 | [Run `46922075625`](https://github.com/Nathalia1208/public-data-etl-pipeline/actions/runs/46922075625): Ubuntu/Python 3.13, `pip check` e 41 testes offline aprovados; ETL real Linux não validado |
| 4 | [ ] Manutenção Node.js 20 nas actions | Aviso de descontinuação informado; revisar versões em etapa futura, sem confundir com falha do CI |
| 5 | [x] EDA preliminar desta coleta | [Síntese pública datada](../03-dados/perfilamento-2026-12-01.md) |
| 5 | [x] 05.1 — SQL descritivo básico | [Consultas numeradas](../../sql/README.md) em DuckDB `read_only`; resultados completos somente em `docs-private/` |
| 5 | [x] 05.1 aceita e 05.2 implementada | [SQL 06–10](../../sql/README.md): rankings, cobertura, nomes, completude e domínios; resultados/reconciliações apenas em `docs-private/` |
| 5 | [x] KPIs das quatro páginas definidos | [Fórmulas, grão e limites](../05-business-intelligence/perguntas-e-indicadores.md); modelo mínimo agora validado manualmente no Desktop |
| 5 | [x] Aceite/encerramento da Fase 5 | Aprovação explícita na Etapa 06.1; codificação oficial de capital/DDD/fuso ainda requer fonte normativa |
| 6 | [x] 06.1 — PBIP e modelo carregados localmente | [Guia e reconciliação global](../05-business-intelligence/guia-modelagem-06-1.md); duas tabelas sem relação física, SIAFI texto e nomes comparados no M |
| 6 | [x] Contagens globais Power BI × DuckDB | 5.571 IDs, 100% cobertura, 32 nomes divergentes / 5.539 iguais; dados e PBIP ignorados pelo Git |
| 6 | [x] Cinco páginas, mapa por UF e cinco HTML aprovados no Desktop | Aceite visual e funcional explícito da responsável; 50 medidas, 23 segmentações e 146 visuais verificados estruturalmente, sem afirmar testes exaustivos de todas as medidas sob filtros |
| 6 | [ ] Certificação independente de todas as medidas sob combinações de filtros | Não exigida para o aceite visual; caso publicada como evidência, requer cenários e resultados reproduzíveis |
| 7 | [x] 07.1 — backup integral e auditoria estática privada | SHA-256 por arquivo, 154 schemas PBIR, M/TMDL/referências e 27 geometrias conferidos; PBIP e dados não publicados |
| 7 | [x] 07.2 — documentação profissional em `docs/` | [Arquitetura e diagramas](../02-arquitetura/arquitetura-atual.md), [cinco páginas](../05-business-intelligence/dashboard.md), [inventário de 50 medidas](../05-business-intelligence/inventario-medidas.md) e [aprendizados](../06-portfolio/aprendizados.md); publicação ainda pendente |
| 7 | [x] Testes offline e dependências sem conflitos nesta instalação | 41 testes do pipeline + 11 sintéticos BI + `pip check`; não é ETL real nem valida Linux com fontes |
| 7 | [x] 07.5 — inventário visual privado aprovado | Cinco capturas originais preservadas; nenhuma imagem publicada nesta etapa |
| 7 | [x] 07.6.1 — auditoria de licenciamento aprovada | Escopos de IBGE, complementar MIT, Natural Earth, Microsoft e HTML Content registrados em [créditos](../06-portfolio/creditos-fontes-e-licencas.md) |
| 7 | [x] 07.6.2 — MIT autoral autorizada; licença e README preparados | [LICENSE](../../LICENSE), badge sem logotipo Power BI e atribuições independentes; **não** libera dados reais, PBIP ou capturas |
| 7 | [ ] Esclarecer termos do dump da API IBGE antes de redistribuir | Documentação consultada sem licença expressa para o dump integral; indicadores agregados exigem avaliação individual; edição HTML Content não confirmada para distribuição do PBIP |
| 7 | [ ] Publicação revisada e autorizada | [GitHub](../06-portfolio/publicacao-github.md) · [LinkedIn](../06-portfolio/publicacao-linkedin.md); nenhum PBIP privado, cache, dados reais, imagens, caminhos pessoais ou credenciais |

**Na 07.6.2:** documentação, licença e README preparados para conferência; nenhuma seleção foi adicionada ao índice Git. PBIP, backups, materiais visuais e dados reais continuam apenas no acervo local ignorado. Fase 7 em andamento; a publicação depende de autorização própria e da conferência final do conjunto público.
