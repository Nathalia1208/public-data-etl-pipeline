# Roadmap oficial

[Central](../index.md) · [Checklist consolidado](checklist.md)

Status manual: **concluída** = evidência disponível; **em revisão** = entrega produzida aguardando aceite; **pendente** = não demonstrada. Fases podem ser realizadas fora de ordem, mas não se deve presumir conclusão por existência de código.

## Fase 0 — Configuração do ambiente

- **Objetivo:** tornar o ambiente Windows reproduzível.
- **Atividades:** documentar versão Python, criar ambiente isolado, instalar dependências e verificar acesso às fontes quando autorizado; preservar arquivos locais.
- **Dependências:** Python, rede e repositório local.
- **Entregáveis:** instruções de preparação e versões efetivamente utilizadas.
- **Aceite:** nova instalação segue instruções e consegue validar importação/ambiente; não exige afirmar execução do pipeline.
- **Checklist:** [x] Python 3.13.7 registrado · [x] Dependências instaladas/importadas em `.venv` · [x] `pip check` sem conflitos · [x] Duas coletas isoladas históricas · [x] [Instalação limpa em venv separada Windows](../04-engenharia/reprodutibilidade.md) · [ ] Reprodução Linux/outra máquina.
- **Status:** parcial; instalação limpa nesta máquina Windows verificada, portabilidade Linux não demonstrada.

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
- **Checklist:** [x] 04.2: instalação limpa Windows · [x] 04.3: aceite explícito · [x] 04.4: gerações, lock/recuperação testados com sintéticos e aceite da responsável · [x] 04.5: [workflow Ubuntu offline](../04-engenharia/integracao-continua.md) criado e revisão pontual local · [ ] Workflow efetivamente versionado/executado no GitHub · [ ] Resultado Linux analisado · [ ] Aceite final da Fase 4.
- **Status:** **em andamento**; 04.4 e 04.5 aceitas localmente, CI remoto/Linux e aceite final da Fase 4 pendentes. Sem publicação real de gerações. [Fluxo/limites](../04-engenharia/publicacao-coordenada.md) · [Testes](../04-engenharia/testes-e-validacao.md).

## Fase 5 — Análise exploratória

- **Objetivo:** compreender distribuição, completude e limites das fontes.
- **Atividades:** consultas e visualizações exploratórias, comparação de nomes/códigos, registro de achados com data.
- **Dependências:** dados verificados nas Fases 3 e 4.
- **Entregável:** [plano e primeiros resultados de EDA](../03-dados/analise-exploratoria.md); [consultas datadas](../03-dados/perfilamento-2026-12-01.md).
- **Aceite:** cada observação tem fonte, data, consulta reproduzível e limitação; sem estatística inventada.
- **Checklist:** [x] Distribuições, nulos e duplicados preliminares · [x] Achados e limites de uma coleta registrados · [ ] EDA completa revisada.
- **Status:** parcial; exploração preliminar solicitada na Etapa 03.4, sem concluir a Fase 5.

## Fase 6 — Business Intelligence

- **Objetivo:** responder perguntas geográficas e de qualidade com modelo correto.
- **Atividades:** conectar dados validados, modelar, criar medidas, páginas e conferir filtros contra SQL.
- **Dependências:** perfil dos dados, contrato e EDA revisados.
- **Entregável:** [dashboard](../05-business-intelligence/dashboard.md) e documentação do modelo.
- **Aceite:** contagens reconciliadas com DuckDB, sem dupla contagem, data/fonte/limitações visíveis.
- **Checklist:** [ ] Modelo · [ ] Medidas · [ ] Páginas · [ ] Reconciliação.
- **Status:** pendente.

## Fase 7 — Publicação e portfólio

- **Objetivo:** apresentar trabalho reproduzível e comunicável.
- **Atividades:** revisar README/licença, documentação e segurança; publicar repositório e narrativa profissional baseada em evidência.
- **Dependências:** entregas anteriores aceitas; licença e termos das fontes verificados.
- **Entregáveis:** [plano GitHub](../06-portfolio/publicacao-github.md) e [plano LinkedIn](../06-portfolio/publicacao-linkedin.md).
- **Aceite:** instruções testadas, riscos honestos, links funcionais, nenhum arquivo local ou segredo publicado.
- **Checklist:** [ ] Revisão técnica · [ ] GitHub · [ ] LinkedIn.
- **Status:** pendente.
