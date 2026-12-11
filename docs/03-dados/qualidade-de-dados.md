# Qualidade de dados — decisões aprovadas e pendências

[Central](../index.md) · [Auditoria](../04-engenharia/auditoria-tecnica.md) · [Testes](../04-engenharia/testes-e-validacao.md)

**Fase 3 aprovada pela responsável na Etapa 04.1:** a [segunda coleta isolada e reconciliação](validacao-siafi-2026-12-01.md) preservou `siafi_id` como texto de quatro dígitos quando não nulo; nulos opcionais seguem permitidos. A leitura raw/processed usa dtype textual; a carga declara VARCHAR, compara pares por ID e reconcilia todas as colunas no Parquet com `EXCEPT ALL` bidirecional. Código inválido/alterado/ausente/duplicado reprova; nunca usar `LPAD` para ocultar erro. As [diferenças de nomes](divergencias-nomes-2026-12-01.md) geram contagens, taxa e amostra limitada nos logs locais, não bloqueiam; sem match não é divergência. Cobertura de 100% foi observada, não é limiar. Uma microrregião ausente não elimina registro cuja geografia essencial esteja presente. Não há publicação atômica entre artefatos nem permissão de redistribuição IBGE confirmada.

**Decisões aprovadas na Etapa 03.1 e implementadas na Etapa 03.3:** (1) um registro por `id_municipio` no consolidado; (2) investigar duplicados e bloquear publicação inválida sem removê-los automaticamente; (3) exigir `municipio`, `uf`, `sigla_uf` e `regiao` preenchidos no IBGE; (4) registrar municípios sem correspondência como alertas, sem mínimo arbitrário. Foram implementadas métricas por execução em **JSON Lines**. Na Etapa 03.4, uma execução real **isolada** verificou esses contratos; [evidências datadas](perfilamento-2026-12-01.md), sem publicação nos destinos definitivos.

| Critério | Implementado no código | Pendente / limite |
| --- | --- | --- |
| Disponibilidade | HTTP status, timeout, corpo/arquivo não vazio; gravação raw após validação inicial. | Nesta coleta: HTTP 200 nas duas fontes; futuras coletas e falha de I/O em produção não garantidas. |
| Schema | Colunas selecionadas verificadas na transformação e no preflight da carga. | Evolução futura da fonte não validada. |
| Chave | ID textual não nulo, só dígitos positivos e dentro de BIGINT; convertido a `Int64` no Pandas e BIGINT no DuckDB. | Domínio/codificação oficial e formatos reais a conferir. |
| Duplicidade | Reprova ID repetido em qualquer entrada ou consolidado; registra amostra, grupos e excedentes; não elimina linhas. | Nenhum ID repetido observado nesta coleta; 32 divergências de **nomes** por mesmo ID requerem análise, não deduplicação. |
| Geografia | IBGE exige texto não vazio (nem espaços) em `municipio`, `uf`, `sigla_uf`, `regiao`; revalidação SQL. | Domínios e atributos restantes ainda não fixados. |
| Complementares | Nulos por atributo geram warning/métrica; falta de match não elimina município IBGE. | Interpretar `capital`, DDD, fuso e códigos com dados reais. |
| JOIN | Conta linhas e IDs distintos nas três tabelas; rechaça multiplicação; mede IDs sem match nos dois sentidos e cobertura por IDs distintos do IBGE. | Nesta coleta: 5.571 IDs de cada lado, 5.571 linhas/IDs consolidados, 0 sem match, 100% de cobertura; nenhum mínimo para outras coletas. |
| Parquet/reexecução | Exporta em staging, relê e compara linhas/IDs; substitui a pasta de partições, removendo as antigas em teste local. | Troca conjunta de banco/Parquet/raw/processed não é transação global; investigar interrupção e concorrência. |

**Métricas implementadas:** após 04.4, `data/generations/<uuid>/logs/execucoes.jsonl` na execução normal (testada apenas offline), ou `<diretorio-isolado>/logs/execucoes.jsonl` em `run_isolated.py`; o caminho legado `logs/execucoes.jsonl` se aplica somente ao modo direto não geracional anterior. Registro por execução com UUID, início/fim UTC, duração, URLs, HTTP, tamanhos/hashes raw, versões efetivas, contagens, nomes divergentes, alertas e erros. Em falha pós-validação pode haver uma segunda linha de falha para o mesmo UUID. A taxa `taxa_cobertura = (linhas IBGE − IDs IBGE sem match) / linhas IBGE` depende de origem não vazia/única. Métricas não calculadas são `null`. Na [primeira coleta histórica](perfilamento-2026-12-01.md), status `sucesso`, duração 1,596 s, 0 duplicados e 0 sem match; seu SHA-256 foi calculado no perfilamento, **não** registrado naquele JSONL. Na [segunda coleta](validacao-siafi-2026-12-01.md), os hashes raw foram registrados no JSONL; não atribuir hash HTTP IBGE à primeira.

**Consultas exemplificativas (executadas com banco real isolado, entre outras do relatório):**

```sql
SELECT id_municipio, COUNT(*) AS ocorrencias
FROM municipios_consolidados
GROUP BY id_municipio
HAVING COUNT(*) > 1;

SELECT COUNT(*) AS linhas,
       COUNT(DISTINCT id_municipio) AS municipios_distintos
FROM municipios_consolidados;

SELECT COUNT(*) AS sem_complemento
FROM municipios_ibge AS i
LEFT JOIN municipios_complementares AS c USING (id_municipio)
WHERE c.id_municipio IS NULL;
```

**Aceite Fase 3 e evolução posterior:** duas coletas isoladas, contrato e grão verificados, 32 divergências documentadas e SIAFI reconciliado; aprovação explícita da responsável na Etapa 04.1. A Etapa 04.2 validou instalação limpa em Windows ([evidências](../04-engenharia/reprodutibilidade.md)). Depois, a publicação coordenada foi **implementada e testada apenas com sintéticos**, e o CI Ubuntu offline foi aprovado; **nenhuma geração real foi publicada**. Continuam pendentes as condições IBGE, ETL real Linux e semântica oficial de outros domínios, sem invalidar o aceite de qualidade. Ver [roadmap](../01-planejamento/roadmap.md).
