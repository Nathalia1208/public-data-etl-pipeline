# Brasil em Dados — central do projeto

ETL de dados públicos de municípios brasileiros: coleta de duas fontes, transformação com Pandas, integração em DuckDB e exportação Parquet. Há um dashboard Power BI **local**, aprovado visual e funcionalmente pela responsável na Fase 6; o PBIP e os dados não são distribuídos neste repositório.

**Objetivo profissional:** apresentar competências para vagas júnior em Análise de Dados, Business Intelligence e Engenharia de Dados, com decisões e limitações verificáveis.

> [!IMPORTANT]
> **Estado em 11/12/2026:** Fases 4 e 5 aprovadas após [CI Ubuntu offline verde](04-engenharia/integracao-continua.md) e [SQL `read_only` 01–10](../sql/README.md). **Fase 6 aprovada visual e funcionalmente pela responsável no Power BI Desktop**: PBIP local com cinco páginas, 50 medidas e mapa por UF; [guia 06.1](05-business-intelligence/guia-modelagem-06-1.md) preserva a reconciliação inicial. Fase 7.1 aprovada (backup, auditoria e testes); 07.2 consolidou a documentação; 07.5 inventariou materiais visuais privados; 07.6.1 auditou licenças e foi aprovada; 07.6.2 prepara a [MIT do código autoral](../LICENSE) e [créditos de terceiros](06-portfolio/creditos-fontes-e-licencas.md), sem publicar PBIP, dados ou imagens. Aceite manual não certifica exaustivamente as 50 medidas sob todos os filtros nem valida ETL real Linux; republicação do dump IBGE segue pendente de esclarecimento.

| Campo | Estado |
| --- | --- |
| Fase atual | Fase 7.6.2 — revisão para publicação, sem commit, push ou divulgação de imagens/dados |
| Concluídas | Fases 1–6 aprovadas nos respectivos escopos; Fase 6 validada no Desktop pela responsável |
| Parcial | Fase 0 — instalação limpa Windows verificada; Linux/outra máquina não verificados |
| Próxima atividade | Conferir seleção pública e obter autorização para commit/push; não incluir PBIP, dados locais ou imagens |
| Stack no código | Python, Requests, Pandas, SQL, DuckDB, Parquet; Power BI Desktop local |

## Roadmap e progresso

| Fase | Estado | Referência |
| --- | --- | --- |
| 0 — Configuração do ambiente | Parcial: Windows e CI Ubuntu offline verificados; ETL real Linux pendente | [Reprodutibilidade](04-engenharia/reprodutibilidade.md) |
| 1 — Auditoria técnica | Concluída (estática) | [Auditoria](04-engenharia/auditoria-tecnica.md) |
| 2 — Documentação | Aprovada | [Checklist](01-planejamento/checklist.md) |
| 3 — Qualidade de dados | Aprovada e encerrada na Etapa 04.1 | [Nova validação](03-dados/validacao-siafi-2026-12-01.md) |
| 4 — Testes e engenharia | Aprovada: CI Ubuntu offline verde; sem ETL real Linux | [Integração contínua](04-engenharia/integracao-continua.md) |
| 5 — Análise exploratória | Aprovada no escopo da segunda coleta | [Consultas](../sql/README.md) |
| 6 — Business Intelligence | Aprovada visual e funcionalmente pela responsável; PBIP e evidências reais somente locais | [Guia de modelagem](05-business-intelligence/guia-modelagem-06-1.md) |
| 7 — Publicação e portfólio | 07.1–07.5 aprovadas; 07.6.1 aprovada; 07.6.2 em preparação, publicação ainda não autorizada | [Plano de publicação](06-portfolio/publicacao-github.md) |

**Auditoria 07.1:** 5 páginas, 146 visuais, 50 medidas DAX, 23 segmentações dropdown e 5 cards HTML no PBIP privado; 27 chaves geográficas validadas estruturalmente. Passaram 154 validações de schema PBIR, 41 testes offline do pipeline, 11 testes sintéticos do PBIP e `pip check`. Backup integral local conferido por SHA-256; isso não é uma execução nova das fontes. [Arquitetura e fluxos Mermaid](02-arquitetura/arquitetura-atual.md) · [Inventário DAX](05-business-intelligence/inventario-medidas.md) · [Páginas e filtros](05-business-intelligence/dashboard.md). Node.js 20 nas actions gera aviso de descontinuação, manutenção futura, sem invalidar o CI.

**Riscos:** fonte `main` mutável; demais atributos não chave ainda inferidos, mas SIAFI explicitamente textual. A referência única melhora a leitura por geração, mas não há transação/durabilidade global nem lock distribuído. Ver [limites](04-engenharia/publicacao-coordenada.md).

**Pendências:** esclarecer o alcance de redistribuição do dump da API IBGE antes de incluir dados reais ou tabelas reconstituíveis; avaliar indicadores agregados caso a caso. A MIT autoral não cobre fontes, marcas nem visuais de terceiros. Confirmar a edição do visual HTML instalado antes de distribuir o PBIP; não divulgar PBIP, capturas ou imagens sem autorização separada. Semântica oficial de `capital`, ETL real Linux, uso de gerações reais e validação exaustiva de medidas sob todos os filtros continuam não demonstrados. As métricas são observações das [duas coletas](03-dados/validacao-siafi-2026-12-01.md), não constantes.

**Critério de conclusão do portfólio (ainda pendente):** documentação definitiva consistente com o código, MIT autoral e créditos claros, revisão de segurança e publicação autorizada **sem** PBIP privado, dados reais, segredos, imagens não aprovadas ou caminhos pessoais. A pendência IBGE não impede publicar somente código/documentação, mas impede incluir o dump sem esclarecimento. Critérios detalhados por fase no [roadmap](01-planejamento/roadmap.md).

## Navegação

- Planejamento: [objetivos e escopo](01-planejamento/objetivos-e-escopo.md) · [roadmap](01-planejamento/roadmap.md) · [checklist](01-planejamento/checklist.md)
- Arquitetura: [implementada (dois diagramas Mermaid)](02-arquitetura/arquitetura-atual.md) · [evolução futura](02-arquitetura/arquitetura-proposta.md)
- Dados: [fontes](03-dados/fontes-de-dados.md) · [dicionário](03-dados/dicionario-de-dados.md) · [regras de transformação](03-dados/regras-de-transformacao.md) · [qualidade](03-dados/qualidade-de-dados.md) · [perfilamento histórico](03-dados/perfilamento-2026-12-01.md) · [validação corrigida](03-dados/validacao-siafi-2026-12-01.md) · [método de comparação de nomes](03-dados/divergencias-nomes-2026-12-01.md) · [análise exploratória](03-dados/analise-exploratoria.md) · [SQL básico](../sql/README.md)
- Engenharia: [auditoria](04-engenharia/auditoria-tecnica.md) · [reprodutibilidade](04-engenharia/reprodutibilidade.md) · [publicação coordenada](04-engenharia/publicacao-coordenada.md) · [CI](04-engenharia/integracao-continua.md) · [testes](04-engenharia/testes-e-validacao.md) · [decisões](04-engenharia/decisoes-tecnicas.md) · [erros e soluções](04-engenharia/erros-e-solucoes.md)
- BI: [cinco páginas, filtros, HTML e mapa](05-business-intelligence/dashboard.md) · [inventário das 50 medidas](05-business-intelligence/inventario-medidas.md) · [modelo](05-business-intelligence/modelo-power-bi.md) · [indicadores](05-business-intelligence/perguntas-e-indicadores.md) · [guia histórico 06.1](05-business-intelligence/guia-modelagem-06-1.md)
- Portfólio: [aprendizados técnicos](06-portfolio/aprendizados.md) · [créditos, fontes e licenças](06-portfolio/creditos-fontes-e-licencas.md) · [licença MIT autoral](../LICENSE) · [GitHub](06-portfolio/publicacao-github.md) · [LinkedIn](06-portfolio/publicacao-linkedin.md)

Links Markdown relativos funcionam no GitHub e no Obsidian sem plugins adicionais. Diagramas são Mermaid; os avisos usam sintaxe de callout também legível como citação no GitHub.
