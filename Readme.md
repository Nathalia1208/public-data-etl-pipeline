# Brasil em Dados

**Engenharia de Dados · Análise de Dados · Business Intelligence**

![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-ETL-150458?logo=pandas&logoColor=white) ![DuckDB](https://img.shields.io/badge/DuckDB-SQL-FFF000?logo=duckdb&logoColor=black) ![Parquet](https://img.shields.io/badge/Parquet-colunar-455A64) ![Power BI local (texto)](https://img.shields.io/badge/Power%20BI-local-F2C811) [![MIT — código autoral](https://img.shields.io/badge/licen%C3%A7a-MIT-2ea44f)](LICENSE) [![CI offline — run aprovado](https://img.shields.io/badge/CI%20offline-run%20aprovado-2ea44f?logo=githubactions&logoColor=white)](https://github.com/Nathalia1208/public-data-etl-pipeline/actions/runs/48847278935)

Portfólio de **Engenharia de Dados, Análise de Dados e BI** sobre municípios brasileiros. Um ETL em Python integra duas fontes por identificador, verifica a qualidade da carga em DuckDB e gera Parquet; consultas SQL e um dashboard Power BI **local** exploram território, cadastro e cobertura das fontes. O painel não é publicado e os dados não representam população nem uma série temporal.

## Em números — recorte histórico, não metas

| Evidência | Resultado e alcance |
| --- | --- |
| Coleta corrigida isolada de **01/12/2026** | **5.571** IDs municipais únicos, **27** UFs e **5** regiões; **100%** de cobertura por chave entre as duas fontes *naquela coleta*. |
| Qualidade cadastral | **998** códigos SIAFI com zero inicial preservados como texto após a correção; **32** divergências ordinais de nomes entre fontes, sem presumir erro oficial. |
| Power BI **local** | **5** páginas, **50** medidas DAX, **146** visuais; inventário estrutural e aceite visual/funcional, **não** certificação das medidas sob todos os filtros. |
| [CI Ubuntu 24.04 / Python 3.13](https://github.com/Nathalia1208/public-data-etl-pipeline/actions/runs/48847278935) | Execução #2 **Success** no commit `5b3a923`: **41** testes offline e `pip check`; não executa o ETL real nem valida coleta em Linux. |

**O que está disponível aqui:** código, testes, SQL, templates M/DAX e documentação; **não** o PBIP, capturas ou dados reais. [Resultados e validação detalhados](docs/04-engenharia/testes-e-validacao.md) · [Escopo de licença e créditos](docs/06-portfolio/creditos-fontes-e-licencas.md).

## Objetivos e perguntas analíticas

- Construir um fluxo ETL verificável, com proveniência, contratos de qualidade e separação entre extração, transformação, carga e consumo.
- Responder quantos municípios distintos aparecem por UF e região, como se distribuem os atributos complementares e qual é a cobertura da integração **por chave**.
- Identificar lacunas de cadastro e diferenças ordinais de grafia sem classificá-las automaticamente como erros oficiais.
- Demonstrar SQL exploratório, modelagem analítica, DAX e visualização com limites explícitos: a base **não** contém população, renda, PIB ou séries temporais.

## Arquitetura e fluxo ETL

```mermaid
flowchart TB
  subgraph fontes["1 · Fontes"]
    direction LR
    I["API IBGE · JSON"]
    C["CSV complementar · GitHub"]
  end
  subgraph pipeline["2 · ETL geracional · validado com sintéticos"]
    direction LR
    E["Extrair · Requests"] --> R["raw · UUID"] --> T["Transformar · Pandas"] --> Q{"IDs, schema e geografia válidos?"}
    Q -->|não| F["Falha · sem nova seleção"]
    Q -->|sim| P["processed · CSV"] --> D["DuckDB · LEFT JOIN"] --> V["Validar SIAFI, grão e Parquet relido"]
  end
  subgraph saidas["3 · Saídas e seleção"]
    direction LR
    A["Parquet por UF · manifesto · logs"] --> S["current.json · geração validada"]
  end
  subgraph bi["BI local · fluxo histórico separado"]
    direction LR
    H["Coleta corrigida isolada"] --> B["Power Query + DAX · cinco páginas"]
  end
  I --> E
  C --> E
  V --> A
```

O comando normal `python src/main.py` cria uma pasta por execução em `data/generations/<uuid>/`, com entradas raw, CSVs processados, DuckDB, Parquet, logs e manifesto. Só após validação seleciona a geração por `data/current.json` sob lock local. **Essa publicação coordenada foi testada com dados sintéticos; as duas coletas reais históricas foram isoladas e não selecionaram uma geração.** O Power BI usa manualmente os artefatos da coleta isolada corrigida, não lê o ponteiro automaticamente. Não há transação global/crash-safe entre arquivos, banco e leitores. [Arquitetura completa e fluxo Mermaid](docs/02-arquitetura/arquitetura-atual.md) · [Contrato de publicação e recuperação](docs/04-engenharia/publicacao-coordenada.md).

## Stack e responsabilidades

| Ferramenta | Papel neste projeto |
| --- | --- |
| Python 3.13 + Requests | Orquestração e requisições HTTP às duas fontes; timeout e validação de resposta. |
| Pandas | Normalização, seleção de campos e tipagem explícita de códigos antes de salvar CSV. |
| DuckDB + SQL | Tabelas de origem/consolidada, `LEFT JOIN` por `id_municipio`, verificações de cardinalidade e análise exploratória somente leitura. |
| Parquet / PyArrow | Saída colunar particionada por `sigla_uf`, lida de volta para conferência antes da promoção. |
| `logging` + JSON Lines | Diagnóstico em console/arquivo rotativo e registro por execução de status, horários, fonte, hashes e métricas. |
| Power Query M + Power BI + DAX | Modelo cadastral local, medidas e cinco páginas interativas; não é leitor automático das gerações. |
| `unittest` + GitHub Actions | Regressões com HTTP simulado/arquivos temporários e CI offline em Ubuntu; sem deploy ou execução das fontes no workflow. |

## Qualidade, rastreabilidade e publicação

| Contrato | Tratamento implementado |
| --- | --- |
| Chaves e grão | Schema, IDs municipais estritos, geografia essencial e unicidade por fonte; duplicados e IDs inválidos bloqueiam novas saídas. |
| Integração | `LEFT JOIN` preserva o universo IBGE; match é verificado pela chave da fonte complementar, não pela presença de atributos opcionais. Sem match é medido como alerta, **sem exigir cobertura de 100%**. |
| SIAFI | `siafi_id` é **texto de quatro dígitos quando preenchido**: zeros iniciais são preservados desde o CSV bruto até o Parquet. Códigos inválidos, perdidos ou alterados reprovam; não se usa `LPAD` para esconder conversão numérica. |
| Reconciliação | Pares por ID entre raw e processed, formato e cardinalidade na carga, comparação DuckDB ↔ Parquet com `EXCEPT ALL` nos dois sentidos. Divergências de grafia são informativas; nulos opcionais são permitidos. |
| Evidência da execução | JSONL guarda proveniência e resultados; o manifesto geracional indexa arquivos por caminhos relativos e SHA-256. Logs de texto são rotativos e imports não criam logs. |
| Seleção de versão | Ponteiro para geração validada e possibilidade de consultar/restaurar uma geração anterior íntegra; scripts individuais de estágio usam caminhos legados e **não** publicam gerações coordenadas. |

[Regras de transformação](docs/03-dados/regras-de-transformacao.md) · [Contratos de qualidade](docs/03-dados/qualidade-de-dados.md) · [Evolução e limites da arquitetura](docs/02-arquitetura/arquitetura-proposta.md).

## Análise exploratória e Power BI

As [consultas SQL 01–10](sql/README.md) investigam catálogo, grão, nulos, geografia, atributos complementares, rankings, cobertura nos dois sentidos, comparação de nomes, completude e domínios. Foram aplicadas ao DuckDB da **coleta corrigida** em modo `read_only`; resultados detalhados ficam fora do repositório. [Método e limites da EDA](docs/03-dados/analise-exploratoria.md).

O PBIP local, aprovado visual e funcionalmente no Desktop, contém **5 páginas, 146 visuais, 50 medidas DAX, 23 instâncias de segmentação dropdown e 5 cards HTML** (inventário estrutural 07.1):

| Página | Pergunta principal e recursos |
| --- | --- |
| **Visão Executiva** | Volume municipal, distribuição e cobertura no recorte. |
| **Análise Geográfica** | Regiões/UFs, hierarquias territoriais e mapa Shape Map com TopoJSON de 27 UFs; malha generalizada Natural Earth, não delimitação oficial. |
| **Análise Cadastral** | SIAFI, DDD, fuso e marcador de capital, com cuidado para nulos e sem inferir semântica oficial desses atributos. |
| **Data Quality** | Match por chave, nomes comparáveis/divergentes e atributos ausentes; complemento exclusivo é avaliado em tabela desconectada. |
| **Explorador Municipal** | Busca desambiguada por ID, detalhamento contextual e **drill-through** por município. |

Há um card HTML narrativo em cada página; as 23 segmentações são **instâncias de filtros**, não 23 atributos distintos. A aprovação do dashboard não é certificação exaustiva das 50 medidas sob todas as combinações de filtros. [Páginas e interações](docs/05-business-intelligence/dashboard.md) · [Inventário das medidas](docs/05-business-intelligence/inventario-medidas.md) · [Modelo e fontes](docs/05-business-intelligence/modelo-power-bi.md).

### Imagens do dashboard — espaço reservado

Capturas poderão ser incluídas **em etapa futura**, após autorização e revisão de dados, licenças, caminhos e informações visíveis. Nenhuma imagem ou link de imagem é publicado nesta etapa.

## Resultados e validação — observações datadas

| Evidência | Resultado e alcance |
| --- | --- |
| Duas coletas reais **isoladas** em 01/12/2026 | Ambas registraram **5.571 IDs municipais, 27 UFs e cobertura por chave de 100%**; são observações daquela data, não constantes para execuções futuras. |
| Correção de SIAFI | Na primeira coleta, **998** códigos com zero inicial perderam o zero antes da carga; na segunda, **998** códigos com zero inicial foram preservados como texto. |
| Comparação de nomes | **32** diferenças ordinais entre grafias na coleta corrigida; não representam necessariamente erros oficiais. |
| Reconciliação inicial do modelo | Responsável conferiu no Desktop e no DuckDB **5.571 IDs únicos, 27 UFs e 5 regiões** na coleta corrigida; resultados sob filtros individuais não são certificados exaustivamente. |
| Testes offline e auditoria 07.1 | **41 testes** do pipeline e `pip check` aprovados também no [CI #2](https://github.com/Nathalia1208/public-data-etl-pipeline/actions/runs/48847278935); **11 testes sintéticos BI**, 154 validações de schema PBIR e integridade de backup por SHA-256 são evidências **locais**, não parte do job. |

O erro de SIAFI não aparecia na conferência DuckDB ↔ Parquet porque ambas as saídas já continham o valor convertido; comparar **desde o raw** revelou a perda. [Síntese histórica e correção](docs/03-dados/validacao-siafi-2026-12-01.md) · [Testes e escopo](docs/04-engenharia/testes-e-validacao.md) · [CI offline](docs/04-engenharia/integracao-continua.md).

## Estrutura do repositório

```text
src/                    extração, transformação, qualidade, carga, publicação e orquestração
tests/                  testes offline com dados sintéticos
sql/                    consultas exploratórias read_only
powerbi/                templates públicos de Power Query M e DAX (não o dashboard)
docs/                   documentação técnica e de portfólio, navegável no GitHub/Obsidian
LICENSE                 MIT para código e documentação autorais
requirements.txt        dependências diretas fixadas
constraints.txt         limites de versões transitivas verificados na instalação
.github/workflows/ci.yml  instalação, pip check e testes offline no Ubuntu
data/ e logs/            saídas locais ignoradas pelo Git; não são fixtures
```

O dashboard, seu cache e evidências reais detalhadas permanecem **privados e ignorados pelo Git**. Os arquivos de `powerbi/` são templates públicos, não uma cópia do PBIP final. [Central da documentação](docs/index.md) · [Guia de modelagem 06.1](docs/05-business-intelligence/guia-modelagem-06-1.md).

## Instalação, testes e execução

**Pré-requisitos:** Python 3.13, acesso ao índice de pacotes para instalar dependências e execução dos comandos **a partir da raiz do repositório**. O ambiente Windows foi validado localmente; o CI instalou e testou offline em Ubuntu. Não usar `python -m src.main`: os módulos têm imports irmãos e a entrada suportada é `src/main.py` como script.

**Windows / PowerShell:**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

**Linux / terminal (equivalente para instalar e testar; ETL real não validado em Linux):**

```bash
python3.13 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt -c constraints.txt
./.venv/bin/python -m pip check
./.venv/bin/python -B -m unittest discover -s tests -v
```

Os testes simulam HTTP, bloqueiam transporte real e usam arquivos/bancos temporários; **não** baixam dados municipais. Somente **com autorização explícita e acesso à rede**, o comando normal abaixo consulta as fontes reais e pode criar/selecionar uma geração; **não é necessário nem recomendado para validar este README**:

```powershell
.\.venv\Scripts\python.exe -B src/main.py
```

As execuções históricas reais usaram `src/run_isolated.py`, que não seleciona `data/current.json`. Os scripts de estágio isolados não substituem a execução geracional coordenada. A fonte complementar usa a referência mutável `main` por padrão; `MUNICIPIOS_COMPLEMENTARES_REF` permite solicitar um commit SHA de 40 caracteres, mas **não congela o IBGE**. O projeto não lê `.env` automaticamente. [Preparação e portabilidade](docs/04-engenharia/reprodutibilidade.md) · [Fontes e proveniência](docs/03-dados/fontes-de-dados.md).

## Limitações e próximos passos

- **Distribuição:** a [licença MIT do projeto](LICENSE) cobre o código autoral e a documentação autoral, incluindo exemplos SQL e templates M/DAX, **não** concede direitos sobre dados brutos, tabelas reais derivadas, marcas, mapas ou visuais de terceiros. A [fonte complementar tem sua própria MIT](https://github.com/kelvins/Municipios-Brasileiros/blob/main/LICENSE), com aviso/licença a preservar em cópias ou partes substanciais; Natural Earth declara seus mapas em domínio público. A documentação da API IBGE consultada não apresentou licença explícita para republicar o dump integral; manter dumps e artefatos reais fora do Git enquanto se esclarece esse alcance. Indicadores agregados e imagens exigem avaliação individual de fonte, composição e atribuição. [Créditos, fontes e licenças](docs/06-portfolio/creditos-fontes-e-licencas.md).
- **Engenharia:** fontes remotas podem mudar; o mecanismo de gerações só foi testado com dados sintéticos. Lock local e troca do ponteiro não garantem transação entre artefatos, lock distribuído ou durabilidade após interrupção abrupta. ETL real Linux e atualização automática do BI a partir do ponteiro continuam não demonstrados.
- **BI:** aprovação visual/funcional não equivale a auditoria exaustiva de DAX sob filtros; semântica oficial de `capital`, DDD e fuso, edição/segurança do visual HTML e precisão cartográfica da malha não foram certificadas.
- **Evolução:** ampliar a reconciliação sob filtros, validar execução real geracional quando autorizada e definir política de retenção. A publicação de código/documentação **não** autoriza distribuir dados ou imagens; CI existe, **CD não**. [Roadmap](docs/01-planejamento/roadmap.md) · [Aprendizados técnicos](docs/06-portfolio/aprendizados.md).

## Sobre a autora

**Nathalia Dias Felipe** — autora do Brasil em Dados. Este portfólio reúne práticas de **Engenharia de Dados, Análise de Dados e Business Intelligence** com ênfase em qualidade, rastreabilidade, SQL, visualização e comunicação responsável de resultados e limitações.
