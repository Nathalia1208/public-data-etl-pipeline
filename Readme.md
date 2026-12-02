# Public Data ETL Pipeline

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![Fase 3](https://img.shields.io/badge/Fase%203-Aprovada-green)
![Fase 4](https://img.shields.io/badge/Fase%204-Em%20andamento-yellow)

Pipeline de estudo e portfólio para **integrar dados públicos de municípios brasileiros**. O projeto resolve um problema típico de Engenharia de Dados: obter duas fontes com chaves em comum, preservar identificadores textuais, validar a qualidade e gerar uma tabela analítica rastreável. Não há dashboard nem publicação pública de dados nesta fase.

> **Estado:** Fase 3 e Etapas 04.3–04.5 aceitas no escopo local Windows (41 testes na 04.5). O [CI offline Ubuntu](docs/04-engenharia/integracao-continua.md) **ainda não foi executado no GitHub**; Linux não foi validado. Não houve nova coleta nem publicação real. Não há transação global nem proteção absoluta contra crash. Fase 4 aguarda validação remota e aceite final.

## Arquitetura implementada

```text
API de localidades IBGE (JSON) ─┐
                                 ├─ extração → raw → Pandas/validação → CSV processed
CSV complementar (GitHub) ───────┘                               ↓
                                              DuckDB: LEFT JOIN por id_municipio
                                                               ↓
                                            Parquet por sigla_uf + métricas JSONL
                                                     ↓
                              geração validada → manifest.json → current.json
```

- **Base esquerda:** [API de municípios do IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/municipios), com geografia e nome principal.
- **Complemento:** [kelvins/Municipios-Brasileiros](https://github.com/kelvins/Municipios-Brasileiros), com nome de origem, capital, código UF, SIAFI, DDD e fuso. Seu CSV também possui latitude/longitude, que permanecem fora do consolidado.
- **Tecnologias:** Python 3.13, Requests (HTTP), Pandas (transformação), DuckDB/SQL (integração), Parquet (saída particionada), `unittest` (testes) e biblioteca padrão de logging/JSON Lines. Power BI é **planejado**, não implementado.
- **Qualidade implementada:** schemas/IDs válidos, duplicidades bloqueadas, geografia essencial IBGE obrigatória, `siafi_id` com quatro dígitos textuais **quando preenchido**, LEFT JOIN sem mínimo artificial de cobertura, nomes divergentes como métrica informativa, comparação SIAFI raw → processed → DuckDB → Parquet e `EXCEPT ALL` bidirecional entre banco e Parquet. Nulos complementares opcionais são permitidos.
- **Proveniência:** JSONL por execução com ID, horários UTC, URL solicitada/final, HTTP, tamanhos/hashes raw e versões efetivas. Na publicação geracional, `manifest.json` indexa os arquivos (caminhos relativos e SHA-256), aponta para o JSONL e resume métricas sem duplicar seu conteúdo completo. As duas coletas anteriores continuam históricas, sem manifesto novo.

## Estrutura

```text
src/                 config.py, extract.py, transform.py, quality.py,
                     load.py, main.py, publication.py, run_isolated.py, logging_config.py
tests/               testes sintéticos offline (unittest)
docs/                documentação para GitHub/Obsidian
docs-private/        relatórios integrais locais (ignorados pelo Git)
requirements.txt     quatro dependências diretas com versões fixas
constraints.txt      versões transitivas verificadas em Windows
.github/workflows/ci.yml  testes offline Linux (ainda sem execução remota)
data/raw/            JSON e CSV recebidos (gerados, ignorados pelo Git)
data/processed/      CSVs e isolated-runs/<uuid>/ (gerados, ignorados)
data/etl.db          DuckDB local (gerado, ignorado)
data/curated/        Parquet por UF (gerado, ignorado)
logs/                pipeline.log e execucoes.jsonl (gerados, ignorados)
data/generations/    saídas geracionais novas (geradas, ignoradas)
data/current.json    referência à geração vigente (gerada, ignorada)
```

## Preparação e testes

Pré-requisitos: Python **3.13** instalado, acesso ao índice de pacotes **somente para instalação** e espaço em disco. Execute a partir da raiz. As quatro dependências diretas são `pandas==3.1.2`, `requests==2.34.2`, `duckdb==2.0.1` e `pyarrow==26.0.1`; as transitivas verificadas ficam em `constraints.txt`. O comando de instalação usa **ambos** os arquivos. Não use `python -m src.main`: os imports do projeto são relativos ao diretório `src/` quando executado como script.

**Windows/PowerShell — instalação limpa validada localmente na Etapa 04.2:**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

**Linux — comandos equivalentes, ainda NÃO validados neste projeto:**

```bash
python3.13 -m venv .venv
./.venv/bin/python --version
./.venv/bin/python -m pip install -r requirements.txt -c constraints.txt
./.venv/bin/python -m pip check
./.venv/bin/python -B -m unittest discover -s tests -v
```

Os testes usam HTTP simulado, bloqueio explícito do transporte real e arquivos/bancos temporários; **não** invocam o ETL real. Em 04.2, uma venv Windows nova reproduziu versões, imports, `pip check` e **24 testes/0 falhas**; removida após a validação. A suíte ampliada da 04.3 passou primeiro a **31** e depois a **33 testes**, incluindo HTTP 404/500, interrupção durante gravação, JSONL e troca parcial; [resultados e limites](docs/04-engenharia/testes-e-validacao.md). Linux não foi validado e a consulta local não listou distribuição WSL utilizável.

## Coleta e execução isolada — somente quando autorizadas

O comando seguinte **acessa as duas fontes reais** e cria uma pasta ignorada por Git em `data/processed/isolated-runs/<uuid>/`; **não** o execute como parte da suíte offline. A Etapa 04.2 não o executou.

```powershell
.\.venv\Scripts\python.exe -B src/run_isolated.py
```

Equivalente Linux **não validado**: `./.venv/bin/python -B src/run_isolated.py`. `src/main.py` é o entrypoint geracional **com acesso às fontes reais** e não foi executado nesta etapa. O modo isolado não seleciona geração vigente. Para consultar/voltar a uma geração validada (sem HTTP), ver [comandos e inspeções](docs/04-engenharia/publicacao-coordenada.md). O [workflow CI](docs/04-engenharia/integracao-continua.md) executa apenas `pip check` e testes sintéticos, sem ETL/CD; aguarda commit/push autorizado para ter resultados no GitHub.

### Fonte complementar: versão móvel ou fixa

`MUNICIPIOS_COMPLEMENTARES_REF` usa `main` por padrão, isto é, **pode mudar** entre execuções. Para solicitar o commit cujo CSV foi verificado na coleta histórica (`975a51d6f2e7a9ee22a734a42ebd624263812f0c`), definir a variável **antes** de iniciar um futuro processo autorizado. Isso não modifica as duas coletas já feitas nem consulta a fonte por si só.

```powershell
# PowerShell: versão atual (ou remova a variável para usar o padrão)
$env:MUNICIPIOS_COMPLEMENTARES_REF = 'main'
# Alternativa: versão fixa
$env:MUNICIPIOS_COMPLEMENTARES_REF = '975a51d6f2e7a9ee22a734a42ebd624263812f0c'
```

```bash
# Linux (não validado aqui): versão atual
export MUNICIPIOS_COMPLEMENTARES_REF=main
# Alternativa: versão fixa
export MUNICIPIOS_COMPLEMENTARES_REF=975a51d6f2e7a9ee22a734a42ebd624263812f0c
```

O SHA identifica a versão solicitada do CSV complementar, mas não congela a API IBGE; guardar também os hashes raw e o horário da execução. O pipeline não carrega arquivos `.env` automaticamente.

## Resultados históricos — não são contratos para futuras coletas

| Execução isolada em 01/12/2026 | Primeira | Segunda, após correção SIAFI |
| --- | ---: | ---: |
| Municípios consolidados / partições Parquet | 5.571 / 27 | 5.571 / 27 |
| Códigos SIAFI raw com zero inicial | 998 | 998 |
| Códigos SIAFI com zero perdido no processed | **998** | **0** |
| Divergências DuckDB ↔ Parquet nos 13 campos | 0 | 0 |
| Nomes diferentes entre fontes | 32 | 32 |
| Cobertura do JOIN observada | 100% | 100% |

O erro histórico surgiu porque a inferência numérica transformava códigos de quatro dígitos em valores sem zeros iniciais **antes** da comparação banco–Parquet. A segunda coleta preservou SIAFI como texto nas quatro camadas. Foram aprovados 23 testes antes dela e 24 após o ajuste offline de `NULL`/`NA`; **não houve terceira coleta real**. Arquivos de dados e relatórios integrais permanecem locais e não são distribuídos. O Git contém apenas [síntese do perfilamento](docs/03-dados/perfilamento-2026-12-01.md), [síntese de SIAFI](docs/03-dados/validacao-siafi-2026-12-01.md) e [método para nomes](docs/03-dados/divergencias-nomes-2026-12-01.md), sem linhas reais. `docs-private/` fica acessível no vault Obsidian local quando a raiz do projeto é aberta, mas está ignorada pelo Git; não criar links públicos para esses arquivos.

## Limites, licenças e próximos passos

- A [fonte complementar tem licença MIT](https://github.com/kelvins/Municipios-Brasileiros/blob/main/LICENSE), com suas obrigações próprias. **Isso não licencia automaticamente este projeto nem a API IBGE**; nenhuma licença foi atribuída aqui ao repositório. As condições específicas de redistribuição dos dados de localidades do IBGE ainda não foram confirmadas: **não publicar esses dados ou artefatos derivados**.
- As coletas reais validam contratos daquelas datas, não disponibilidade ou contagens futuras. `main` é mutável; SHA da complementar não fixa o IBGE.
- A carga valida staged DuckDB/Parquet; a seleção por `current.json` evita que **leitores que resolvem uma vez** misturem gerações. Arquivos não têm transação global, lock distribuído nem garantia de durabilidade após crash; etapas CLI avulsas ainda usam caminhos legados.
- [Fase 4](docs/01-planejamento/roadmap.md): 04.2–04.5 aceitas localmente, workflow offline criado; Linux/CI **não validados remotamente**. Fase 5 (EDA com SQL) e Fase 6 (Power BI) permanecem futuras.

Documentação: [índice](docs/index.md) · [qualidade](docs/03-dados/qualidade-de-dados.md) · [decisões técnicas](docs/04-engenharia/decisoes-tecnicas.md) · [testes](docs/04-engenharia/testes-e-validacao.md) · [CI](docs/04-engenharia/integracao-continua.md) · [reprodutibilidade](docs/04-engenharia/reprodutibilidade.md).
