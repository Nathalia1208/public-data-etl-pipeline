# Checklist operacional

[Central](../index.md) · [Critérios por fase](roadmap.md)

Este é um resumo manual para acompanhar trabalho; detalhes e aceite estão no roadmap. `[x]` só para fatos observados ou aprovados, não para resultados presumidos.

| Fase | Item | Evidência ou próximo passo |
| --- | --- | --- |
| 0 | [x] `.venv` Python 3.13.7 ignorado pelo Git | [Comandos e versões](roadmap.md) |
| 0 | [x] Dependências instaladas, importadas e `pip check` sem conflitos | Verificação local; não comprova ETL |
| 0 | [x] Uma execução real isolada nesta instalação | [Relatório datado](../03-dados/perfilamento-2026-12-01.md) |
| 0 | [x] Instalação limpa em venv separada Windows | [Versões/imports/pip check/24 testes](../04-engenharia/reprodutibilidade.md); venv removida |
| 0 | [ ] Reprodução Linux/outra máquina | Não demonstrada |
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
| 4 | [x] 04.5 — workflow CI criado e aceito localmente | [41 testes Windows e CI Ubuntu/Python 3.13](../04-engenharia/integracao-continua.md); **não executado no GitHub** |
| 4 | [ ] CI remoto/Linux e aceite final | Arquivos essenciais ainda não rastreados; resultado remoto não demonstrado; não alegar durabilidade global |
| 5 | [x] EDA preliminar desta coleta | [Resultados datados](../03-dados/perfilamento-2026-12-01.md); Fase 5 ainda não concluída |
| 6 | [ ] Power BI reconciliado | [Plano do dashboard](../05-business-intelligence/dashboard.md) |
| 7 | [ ] Publicação revisada | [GitHub](../06-portfolio/publicacao-github.md) · [LinkedIn](../06-portfolio/publicacao-linkedin.md) |

**Próxima decisão:** concluir auditoria de segurança para versionamento dos arquivos necessários; só após resultado remoto avaliar encerramento da Fase 4 e iniciar EDA com SQL. Sem ETL real ou BI nesta etapa.
