# Roadmap oficial

[Central](../index.md) · [Checklist consolidado](checklist.md)

Status manual: **concluída** = evidência disponível; **em revisão** = entrega produzida aguardando aceite; **pendente** = não demonstrada. Fases podem ser realizadas fora de ordem, mas não se deve presumir conclusão por existência de código.

## Fase 0 — Configuração do ambiente

- **Objetivo:** tornar o ambiente Windows reproduzível.
- **Atividades:** documentar versão Python, criar ambiente isolado, instalar dependências e verificar acesso às fontes quando autorizado; preservar arquivos locais.
- **Dependências:** Python, rede e repositório local.
- **Entregáveis:** instruções de preparação e versões efetivamente utilizadas.
- **Aceite:** nova instalação segue instruções e consegue validar importação/ambiente; não exige afirmar execução do pipeline.
- **Checklist:** [x] Python 3.13.7 registrado · [x] Dependências instaladas/importadas em `.venv` · [x] `pip check` sem conflitos · [x] Duas coletas isoladas históricas · [x] [Instalação limpa em venv separada Windows](../04-engenharia/reprodutibilidade.md) · [x] Instalação/testes offline CI Ubuntu · [ ] ETL real Linux/outra máquina.
- **Status:** parcial; instalação limpa Windows e CI Ubuntu offline verificados, ETL real Linux não demonstrado.

**Etapa 04.2:** dependências diretas fixadas em `requirements.txt`, transitivas em `constraints.txt`; instalar com `.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt`. Uma venv nova temporária, separada da principal, validou versões/imports, `pip check` e 24 testes offline; removida após a verificação. Comandos antigos sem constraints são históricos. [Comandos atuais e limites](../04-engenharia/reprodutibilidade.md).

| Componente | Versão verificada no `.venv` |
| --- | --- |
| Python | 3.13.7 |
| pip | 25.2 |
| pandas | 3.1.2 |
| requests | 2.34.2 |
| duckdb | 2.0.1 |
| pyarrow | 26.0.1 |

As quatro distribuições e versões efetivas foram verificadas na venv principal e em venv limpa Windows; `pip check` retornou `No broken requirements found.` em ambas. Isso **não** valida Linux. As duas coletas reais anteriores permanecem [isoladas](../03-dados/validacao-siafi-2026-12-01.md); nenhuma saída definitiva foi publicada.

## Fase 1 — Auditoria técnica

- **Objetivo:** mapear estado atual e riscos sem alterar o pipeline.
- **Atividades:** ler README, AGENTS.md, módulos, dependências, Git e arquitetura; diferenciar fatos de hipóteses.
- **Dependências:** acesso de leitura ao repositório.
- **Entregável:** [auditoria técnica](../04-engenharia/auditoria-tecnica.md).
- **Aceite:** diagnóstico e riscos priorizados aprovados, sem alegação de métricas reais.
- **Checklist:** [x] Inspeção estática · [x] Riscos identificados · [x] Auditoria aprovada pela responsável.
- **Status:** concluída (auditoria estática; execução não comprovada).

## Fase 2 — Documentação

- **Objetivo:** central navegável para Obsidian e GitHub.
- **Atividades:** criar docs Markdown, diagramas, dicionário, contratos propostos, plano de BI e roadmap; ignorar `.obsidian/`.
- **Dependências:** auditoria aprovada.
- **Entregáveis:** `docs/` e regra de exclusão das configurações locais.
- **Aceite:** arquivos e links conferidos, conteúdo consistente com código, revisão/aceite da responsável.
- **Checklist:** [x] Conteúdo e navegação preparados · [x] `.obsidian/` incluído no `.gitignore` · [x] Revisão e aceite da responsável.
- **Status:** concluída; documentação aprovada antes do início da Etapa 03.2.1.

## Fase 3 — Qualidade de dados

- **Objetivo:** definir e medir contratos antes de usar dados no BI.
- **Atividades:** aprovar grão, unicidade, tipos, nulos, domínios e cobertura do JOIN; coletar perfil e proveniência quando a execução for autorizada.
- **Dependências:** documentação revisada, ambiente preparado e fontes acessíveis para medir dados reais.
- **Entregáveis:** [contrato de qualidade](../03-dados/qualidade-de-dados.md) aprovado e relatório datado das verificações.
- **Aceite:** critérios de aprovação/reprovação explícitos; desvios medidos e tratados ou justificados, sem contagens supostas.
- **Checklist:** [x] Etapa 03.1: decisões/JSON Lines aprovados · [x] 24 testes sintéticos ao final (23 antes da coleta) · [x] Duas coletas isoladas, histórica e [corrigida](../03-dados/validacao-siafi-2026-12-01.md) · [x] Reconciliação raw → Parquet · [x] [32 nomes investigados](../03-dados/divergencias-nomes-2026-12-01.md) · [x] Revisão e aceite da responsável na Etapa 04.1.
- **Status:** **concluída por aceite da responsável na Etapa 04.1**. Relatórios datados conservam o estado histórico anterior ao aceite; não houve terceira coleta.

## Fase 4 — Testes e melhorias de engenharia

- **Objetivo:** reproduzir resultados e evitar saídas parciais.
- **Atividades:** testes locais sintéticos, falhas/reexecução, versões de dependências, melhorias proporcionais e eventual CI sem rede.
- **Dependências:** contrato da Fase 3; testes sintéticos podem começar em paralelo.
- **Entregáveis:** suíte de testes e procedimento de execução reprodutível.
- **Aceite:** casos sintéticos de sucesso, erro, reexecução e seleção anterior passam; leitores resolvem uma referência por geração; não prometer recuperação absoluta após crash.
- **Checklist:** [x] 04.2: instalação limpa Windows · [x] 04.3: aceite explícito · [x] 04.4: seleção e recuperação testadas com sintéticos · [x] 04.5: [CI Ubuntu offline](../04-engenharia/integracao-continua.md), 41 testes e `pip check` aprovados no GitHub no commit `4f1c19a` · [x] Aceite explícito da responsável na Etapa 05.1.
- **Status:** **concluída por aceite da responsável**; workflow Ubuntu offline validado, sem afirmar execução real do ETL em Linux, publicação de gerações reais ou durabilidade global. Aviso de descontinuação Node.js 20 nas actions permanece como manutenção futura. [Fluxo/limites](../04-engenharia/publicacao-coordenada.md) · [CI](../04-engenharia/integracao-continua.md).

## Fase 5 — Análise exploratória

- **Objetivo:** compreender distribuição, completude e limites das fontes.
- **Atividades:** consultas e visualizações exploratórias, comparação de nomes/códigos, registro de achados com data.
- **Dependências:** dados verificados nas Fases 3 e 4.
- **Entregável:** [plano e método público de EDA](../03-dados/analise-exploratoria.md), [SQL numerado 01–10](../../sql/README.md) e [definições dos KPIs](../05-business-intelligence/perguntas-e-indicadores.md); evidências reais somente em `docs-private/` (local, ignorado pelo Git).
- **Aceite:** cada observação tem fonte, data, consulta reproduzível e limitação; sem estatística inventada.
- **Checklist:** [x] 05.1 aceita · [x] 05.2: rankings/participação, cobertura bidirecional, nomes, completude e domínios exploratórios em SQL `read_only` · [x] Nove reconciliações com 05.1 e evidências reais privadas · [x] Fórmulas/grão/limites dos KPIs das quatro páginas **inicialmente propostas** (o dashboard final tem cinco páginas) · [x] Aceite explícito e encerramento da Fase 5 pela responsável na Etapa 06.1.
- **Status:** **concluída por aceite da responsável** no escopo da EDA sobre a segunda coleta; sem declarar semântica oficial de capital/DDD/fuso, histórico temporal ou ETL real Linux.

## Fase 6 — Business Intelligence

- **Objetivo:** responder perguntas geográficas e de qualidade com modelo correto.
- **Atividades:** conectar dados validados, modelar, criar medidas, páginas e conferir filtros contra SQL.
- **Dependências:** perfil dos dados, contrato e EDA revisados.
- **Entregável:** [guia de modelagem 06.1](../05-business-intelligence/guia-modelagem-06-1.md) e PBIP local com cinco páginas, mapa por UF e cinco cards HTML; a [documentação pública do dashboard](../05-business-intelligence/dashboard.md) foi atualizada na Fase 7, sem distribuir o PBIP.
- **Aceite:** contagens reconciliadas com DuckDB, sem dupla contagem, data/fonte/limitações visíveis.
- **Checklist:** [x] 06.1: fontes, M/DAX e tabelas preparados · [x] PBIP local e importação no Desktop confirmados pela responsável · [x] Contagens globais e nomes reconciliados (flag ordinal M: 32) · [x] Cinco páginas, mapa, filtros e interações aprovados visual e funcionalmente pela responsável · [ ] Certificação exaustiva das 50 medidas sob todas as combinações de filtros (fora do aceite visual).
- **Status:** **Fase 6 aprovada visual e funcionalmente pela responsável no Desktop**; PBIP definitivo privado/ignorado. A reconciliação inicial de 06.1 permanece histórica: 5.571 IDs, 27 UFs, 5 regiões, 100% de cobertura por chave e 32 divergências ordinais naquela coleta. Auditoria estática posterior identificou 50 medidas, 5 páginas, 146 visuais, 23 segmentações dropdown e 5 cards HTML, sem nova execução do ETL. Não afirmar certificação independente de cada cálculo sob filtros nem semântica oficial de atributos heurísticos. [Guia e reconciliação](../05-business-intelligence/guia-modelagem-06-1.md).

## Fase 7 — Publicação e portfólio

- **Objetivo:** apresentar trabalho reproduzível e comunicável.
- **Atividades:** revisar README/licença, documentação e segurança; publicar repositório e narrativa profissional baseada em evidência.
- **Dependências:** entregas anteriores aceitas; MIT autoral aprovada e escopo das fontes identificado. Esclarecimento adicional é necessário antes de incluir dumps, tabelas reais ou imagens.
- **Entregáveis:** [plano GitHub](../06-portfolio/publicacao-github.md), [plano LinkedIn](../06-portfolio/publicacao-linkedin.md), [créditos e licenças de terceiros](../06-portfolio/creditos-fontes-e-licencas.md) e [MIT autoral](../../LICENSE).
- **Aceite:** instruções testadas, riscos honestos, links funcionais, nenhum arquivo local ou segredo publicado.
- **Checklist:** [x] 07.1: backup integral local com hashes SHA-256 e auditoria PBIR/TMDL/recursos; 41 testes offline, 11 testes sintéticos BI e `pip check` aprovados · [x] Inventário preliminar de Git, licenças e itens sensíveis · [x] 07.2: documentação de arquitetura, BI e limites consolidada em `docs/` · [x] 07.5: inventário visual privado aprovado · [x] 07.6.1: auditoria de licenças aprovada e MIT autoral autorizada · [x] 07.6.2: LICENSE, README e créditos preparados · [ ] Aprovação do conjunto público sem dados ou caminhos privados · [ ] GitHub · [ ] LinkedIn.
- **Status:** **07.6.2 em preparação**, sem publicação, commit ou push nesta etapa. A MIT do projeto cobre código/documentação autorais, não dados ou recursos de terceiros. Fonte complementar sob sua própria MIT (aviso/licença em cópias ou partes substanciais); Natural Earth em domínio público, generalizada e não oficial. A documentação da API IBGE consultada não apresenta licença expressa para republicar o dump integral; manter dados reais fora do Git e avaliar agregados individualmente. PBIP privado, backups, cinco capturas e PNGs/SVGs permanecem locais. A edição do visual HTML ainda precisa ser confirmada antes de distribuir o PBIP.
