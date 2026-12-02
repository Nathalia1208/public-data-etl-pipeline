# Arquitetura atual — constatada no código

[Central](../index.md) · [Fontes](../03-dados/fontes-de-dados.md) · [Regras](../03-dados/regras-de-transformacao.md)

Entrada suportada: `python src/main.py`; imports entre módulos são diretos (`from config import ...`). Desde 04.4, a execução normal cria geração e seleciona `data/current.json` após validá-la; não foi executada com fontes reais nesta etapa. Scripts de estágios ainda escrevem nos caminhos legados e não devem ser usados como publicadores geracionais.

```mermaid
flowchart LR
  IBGE["IBGE: municípios JSON"] --> EX["extract.py: Requests"]
  CSV["GitHub de terceiros: CSV"] --> EX
  EX --> ST["Geração UUID: raw e processed"]
  ST --> TR["transform.py + quality.py: contratos"]
  TR --> LOAD["load.py: preflight + DuckDB temporário + SQL"]
  LOAD --> CHECK["Validar grão, cobertura e Parquet temporário"]
  CHECK --> DB[("generations/UUID/etl.db: 3 tabelas")]
  CHECK --> OUT["generations/UUID/curated/: Parquet por UF"]
  CHECK --> MET["generations/UUID/logs/execucoes.jsonl"]
  MET --> MAN["manifest.json: hashes + métricas resumidas"]
  MAN --> PTR["data/current.json: referência única"]
  EX --> LOG["generations/UUID/logs/pipeline.log + console"]
  TR --> LOG
  LOAD --> LOG
  PTR -. "BI futuro" .-> BI["Power BI"]
```

| Componente | Responsabilidade observada |
| --- | --- |
| `src/config.py` | Caminhos absolutos relativos à raiz, URLs, timeout de 30 s e nível INFO. |
| `src/logging_config.py` | Logger com horário, nível, nome e mensagem; console e arquivo rotativo (1 MB; três backups). Texto formatado, não JSON. |
| `src/extract.py` | Requisições HTTP, verifica conteúdo e formato básico antes de substituir arquivo raw. |
| `src/transform.py` e `src/quality.py` | Normalizam, validam IDs/geografia e colunas, rejeitam duplicados e salvam CSV após validação. |
| `src/load.py` | Preflight dos dois CSVs; tabelas e Parquet em staging; verifica JOIN, grão e exportação antes de promover. |
| `src/main.py` | Orquestra execução geracional normal; modo isolado antigo sem seleção de `current.json`; JSONL e status 0/1/130. |
| `src/publication.py` | Lock local, manifesto, validação por hash, troca da referência, consulta/seleção anterior. |

**Persistência:** dentro da geração, *raw* conserva formatos recebidos, *processed* os campos escolhidos, `etl.db` duas tabelas processadas e a consolidada, e *curated* Parquet particionado. `read_csv_auto` infere atributos não chave; `id_municipio` vira BIGINT. Exportação é relida/conferida antes da seleção. Tabelas não têm PK declarada: a unicidade é verificada pelo código. [Caminhos/consulta](../04-engenharia/publicacao-coordenada.md).

**Integração:** IBGE à esquerda, complementar à direita em `id_municipio`; campos complementares podem ser nulos sem match. Duplicidades/multiplicação bloqueiam seleção; ausências são alertas. **Limite:** `os.replace` do ponteiro não é transação global nem garante durabilidade absoluta. As duas coletas reais são anteriores ao modelo geracional, preservadas em pastas isoladas. Ver [qualidade](../03-dados/qualidade-de-dados.md).

**CI localmente configurado em 04.5:** [workflow Ubuntu offline](../04-engenharia/integracao-continua.md) testa contratos e publicação com sintéticos; não chama `main.py` nem distribui artefatos. Sem resultado GitHub/Linux até versionamento e execução remota.
