# Public Data ETL Pipeline — central do projeto

ETL de dados públicos de municípios brasileiros: coleta de duas fontes, transformação com Pandas, integração em DuckDB e exportação Parquet. O dashboard Power BI é **planejado**, não implementado.

**Objetivo profissional:** apresentar competências para vagas júnior em Análise de Dados, Business Intelligence e Engenharia de Dados, com decisões e limitações verificáveis.

> [!IMPORTANT]
> **Estado:** Fase 3 e Etapas 04.3–04.5 aceitas no escopo local Windows. A [04.5](04-engenharia/integracao-continua.md) criou CI Ubuntu offline, **ainda sem execução GitHub**. Gerações seguem somente testadas com sintéticos; nenhuma coleta/publicação real nova ocorreu. Linux e termos de redistribuição IBGE continuam pendentes.

| Campo | Estado |
| --- | --- |
| Fase atual | Fase 4 — 04.5 aceita localmente; CI remoto e aceite final pendentes |
| Concluídas | Fases 1, 2 e 3 (Fase 3 aprovada na Etapa 04.1) |
| Parcial | Fase 0 — instalação limpa Windows verificada; Linux/outra máquina não verificados |
| Próxima atividade | Autorizar versionamento dos arquivos necessários e observar [CI Ubuntu](04-engenharia/integracao-continua.md); não executar ETL |
| Stack no código | Python, Requests, Pandas, SQL, DuckDB, Parquet; Power BI previsto |

## Roadmap e progresso

| Fase | Estado | Referência |
| --- | --- | --- |
| 0 — Configuração do ambiente | Parcial: instalação limpa Windows verificada; Linux pendente | [Reprodutibilidade](04-engenharia/reprodutibilidade.md) |
| 1 — Auditoria técnica | Concluída (estática) | [Auditoria](04-engenharia/auditoria-tecnica.md) |
| 2 — Documentação | Aprovada | [Checklist](01-planejamento/checklist.md) |
| 3 — Qualidade de dados | Aprovada e encerrada na Etapa 04.1 | [Nova validação](03-dados/validacao-siafi-2026-12-01.md) |
| 4 — Testes e engenharia | Em andamento: 04.4 aceita; CI criado, ainda sem resultado remoto | [Integração contínua](04-engenharia/integracao-continua.md) |
| 5 — Análise exploratória | Pendente | [Análise exploratória](03-dados/analise-exploratoria.md) |
| 6 — Business Intelligence | Pendente | [Dashboard](05-business-intelligence/dashboard.md) |
| 7 — Publicação e portfólio | Pendente | [Publicação](06-portfolio/publicacao-github.md) |

**Próximos passos:** revisar segurança antes de versionar workflow/código/testes e observar CI Linux; só então avaliar aceite final da Fase 4 e iniciar EDA com SQL separadamente. BI permanece futuro. Ver [checklist](01-planejamento/checklist.md).

**Riscos:** fonte `main` mutável; demais atributos não chave ainda inferidos, mas SIAFI explicitamente textual. A referência única melhora a leitura por geração, mas não há transação/durabilidade global nem lock distribuído. Ver [limites](04-engenharia/publicacao-coordenada.md).

**Pendências:** validar condições específicas da API IBGE antes de redistribuir, semântica de `capital`, reprodução Linux, uso real das gerações quando autorizado e Power BI. As métricas são observações das [duas coletas](03-dados/validacao-siafi-2026-12-01.md), não constantes.

**Conclusão do projeto:** contrato e verificações aprovados; ETL reproduzível; dashboard com indicadores reconciliados ao DuckDB; documentação e repositório revisados; publicação sem dados/segredos locais. Critérios detalhados por fase no [roadmap](01-planejamento/roadmap.md).

## Navegação

- Planejamento: [objetivos e escopo](01-planejamento/objetivos-e-escopo.md) · [roadmap](01-planejamento/roadmap.md) · [checklist](01-planejamento/checklist.md)
- Arquitetura: [atual](02-arquitetura/arquitetura-atual.md) · [proposta](02-arquitetura/arquitetura-proposta.md)
- Dados: [fontes](03-dados/fontes-de-dados.md) · [dicionário](03-dados/dicionario-de-dados.md) · [regras de transformação](03-dados/regras-de-transformacao.md) · [qualidade](03-dados/qualidade-de-dados.md) · [perfilamento histórico](03-dados/perfilamento-2026-12-01.md) · [validação corrigida](03-dados/validacao-siafi-2026-12-01.md) · [32 nomes](03-dados/divergencias-nomes-2026-12-01.md) · [análise exploratória](03-dados/analise-exploratoria.md)
- Engenharia: [auditoria](04-engenharia/auditoria-tecnica.md) · [reprodutibilidade](04-engenharia/reprodutibilidade.md) · [publicação coordenada](04-engenharia/publicacao-coordenada.md) · [CI](04-engenharia/integracao-continua.md) · [testes](04-engenharia/testes-e-validacao.md) · [decisões](04-engenharia/decisoes-tecnicas.md) · [erros e soluções](04-engenharia/erros-e-solucoes.md)
- BI: [perguntas e indicadores](05-business-intelligence/perguntas-e-indicadores.md) · [modelo](05-business-intelligence/modelo-power-bi.md) · [dashboard](05-business-intelligence/dashboard.md)
- Portfólio: [aprendizados técnicos](06-portfolio/aprendizados.md) · [GitHub](06-portfolio/publicacao-github.md) · [LinkedIn](06-portfolio/publicacao-linkedin.md)

Links Markdown relativos funcionam no GitHub e no Obsidian sem plugins adicionais. Diagramas são Mermaid; os avisos usam sintaxe de callout também legível como citação no GitHub.
