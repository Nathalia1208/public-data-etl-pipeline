# Arquitetura implementada — ETL e BI local

[Central](../index.md) · [Fontes](../03-dados/fontes-de-dados.md) · [Qualidade](../03-dados/qualidade-de-dados.md) · [Publicação coordenada](../04-engenharia/publicacao-coordenada.md)

**Entrada suportada:** `python src/main.py` a partir da raiz; os módulos usam imports irmãos (`from config import ...`), não `python -m src.main`. A implementação geracional foi testada com **dados sintéticos**; as duas execuções com fontes reais de 2026-12-01 ficaram **isoladas**, sem selecionar `data/current.json`. O PBIP aprovado visual e funcionalmente usa os artefatos corrigidos de uma dessas execuções isoladas, não um leitor automático de `current.json`. Não executar o pipeline real para reproduzir a documentação.

## Componentes e fronteiras

```mermaid
flowchart LR
  IBGE["API IBGE · JSON"] --> EX["Requests · extração"]
  CSV["CSV complementar · GitHub"] --> EX
  EX --> RAW["Geração UUID · raw"]
  RAW --> PD["Pandas · normalizar e tipar"]
  PD --> QUAL{"Contratos de qualidade"}
  QUAL -- "reprovado" --> ERR["Erro e diagnóstico · sem nova seleção"]
  QUAL -- "aprovado" --> PROC["CSV processed"]
  PROC --> DB[("DuckDB · 2 fontes + LEFT JOIN")]
  DB --> PARQ["Parquet particionado por UF"]
  DB --> VALID["Grão e SIAFI conferidos"]
  PARQ --> VALID
  VALID --> MAN["JSONL + manifesto com SHA-256"]
  MAN --> PTR["data/current.json · seleção validada"]
  EX -. "logs texto" .-> LOG["Console + log rotativo"]
  PD -. "logs texto" .-> LOG
  DB -. "logs texto" .-> LOG
  ISO["Coleta corrigida isolada · histórico local"] --> BI["Power Query M · modelo Power BI local"]
  BI --> DAX["50 medidas DAX · 5 páginas"]
  DAX --> MAP["Mapa UF · TopoJSON Natural Earth"]
  PTR -. "integração futura não automatizada" .-> BI
  DB -. "SQL 01–10 read_only na coleta isolada" .-> SQL["Análise exploratória"]
  CI["GitHub Actions · Ubuntu/Python 3.13"] -. "41 testes offline + pip check" .-> QUAL
```

| Componente | Implementação e limite verificado |
| --- | --- |
| `src/config.py`, `extract.py` | Caminhos, URLs, timeout de 30 s; valida resposta HTTP, corpo e schema básico antes da substituição do raw. Fonte complementar padrão `main` mutável; SHA de commit pode ser configurado. |
| `transform.py`, `quality.py` | Pandas seleciona/normaliza campos, conserva `siafi_id` como **texto** e valida schema, ID, grão e geografia essencial; críticos bloqueiam, ausência de match vira alerta sem limiar artificial. |
| `load.py` | Preflight de ambos os CSVs, staging do banco e Parquet, `LEFT JOIN` do IBGE por `id_municipio`; confere cardinalidade, formato de SIAFI, multiconjuntos e leitura de volta do Parquet antes de promover. O banco legado, se existente, é copiado antes de substituir as três tabelas do pipeline; outras tabelas podem permanecer nele. Não há PK declarada: unicidade é checada no código. |
| `logging_config.py`, `main.py` | Console e log rotativo de texto (1 MB, três backups), além de JSON Lines por execução com horários, URLs, status, hashes, métricas e falhas. Importar módulos **não** abre arquivos de log. |
| `publication.py` | Em execução normal, cria `data/generations/<uuid>/` com raw, processed, DuckDB, Parquet, logs e manifesto; valida hashes e seleciona geração por `data/current.json` sob lock local. Consulta/seleção anterior só aceitam geração íntegra. Testes com sintéticos, não coleta real geracional. |
| `sql/01`–`10` | Consultas exploratórias sobre DuckDB histórico aberto em modo `read_only`; catálogo, grão, nulos, geografia, cobertura, rankings, grafias, completude e domínios. Não fazem parte do dashboard publicado. |
| Power BI local | Parquet + CSV de chaves da **mesma** coleta corrigida; `Municipios` e `ControleQualidade` sem relação física. Cinco páginas, 50 medidas, 23 segmentações dropdown, cinco cards HTML e mapa personalizado. PBIP/cache/consultas com parâmetros locais são privados. |
| `.github/workflows/ci.yml` | CI (não CD): Ubuntu 24.04/Python 3.13, instalação com constraints, `pip check` e 41 testes offline com HTTP simulado; execução remota aprovada no commit `4f1c19a`. Não executa ETL real, não publica artefatos. |

## Fluxo e decisão de publicação

```mermaid
flowchart TD
  START["python src/main.py · lock local"] --> NEW["Criar pasta de geração UUID"]
  NEW --> E["Extract · duas fontes → raw"]
  E --> T["Transform · Pandas → processed"]
  T --> Q{"Schema, IDs, SIAFI e geografia válidos?"}
  Q -- "não" --> FAIL["Registrar falha · manter referência anterior"]
  Q -- "sim" --> L["Load · preflight, DuckDB, LEFT JOIN"]
  L --> C{"Grão, cobertura medida e Parquet relido conferem?"}
  C -- "não" --> FAIL
  C -- "sim" --> M["JSONL, manifesto e hashes"]
  M --> V{"Geração validada integralmente?"}
  V -- "não" --> FAIL
  V -- "sim" --> P["Trocar somente current.json"]
  P --> READ["Leitor resolve ponteiro uma vez por leitura"]
  ISO["src/run_isolated.py · fluxo histórico"] --> NOP["Saída ignorada · não troca current.json"]
```

**Limites:** `os.replace` troca um arquivo/ponteiro, **não** estabelece transação global ou durabilidade absoluta entre raw, DB, Parquet, logs e leitores. O lock é local; restauração exige revalidar a geração, e um lock órfão requer inspeção humana. Scripts individuais `src/extract.py`, `src/transform.py` e `src/load.py` usam caminhos legados e **não** publicam gerações coordenadas. O CI valida lógica offline no Linux, não ETL real Linux ou disponibilidade futura das fontes. Ver [falhas e recuperação](../04-engenharia/publicacao-coordenada.md) e [dashboard](../05-business-intelligence/dashboard.md).
