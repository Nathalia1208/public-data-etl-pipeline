# Regras de transformação e integração

[Central](../index.md) · [Dicionário](dicionario-de-dados.md) · [Qualidade](qualidade-de-dados.md)

```mermaid
flowchart TD
  A["JSON IBGE + CSV complementar em raw"] --> V["Validar existência, conteúdo e colunas obrigatórias"]
  V --> N["Normalizar JSON; selecionar/renomear colunas"]
  N --> K["Converter id_municipio; rejeitar IDs nulos/invalidáveis"]
  K --> C["Rejeitar duplicados; exigir geografia essencial no IBGE"]
  C --> D["CSV processed em staging; ID BIGINT, SIAFI VARCHAR explícito"]
  D --> J["LEFT JOIN IBGE → complementar; verificar grão e cobertura"]
  J --> P["Parquet particionado temporário; reler antes de promover"]
```

**Etapa 03.6:** ler `siafi_id` como string no raw complementar e no processed (inclusive no preflight), validar `[0-9]{4}` somente se preenchido; não completar zeros, não normalizar nomes. Comparar multiconjuntos `(id_municipio, siafi_id)` entre raw e processed e depois CSV ↔ DuckDB via `EXCEPT ALL` nos dois sentidos. Confirmar `VARCHAR` em complemento/consolidado/Parquet; reconciliar JOIN e os 13 atributos consolidados ↔ Parquet antes da promoção. LEFT JOIN preserva IBGE sem match, atributos complementares nulos. [Evidências da nova execução](validacao-siafi-2026-12-01.md).

**Implementação:** `src/transform.py` verifica arquivos/JSON não vazios, normaliza/seleciona colunas; CSV complementar é lido com a chave como texto. `src/quality.py` rejeita IDs nulos, não inteiros, fora da faixa BIGINT ou duplicados e confere `municipio`, `uf`, `sigla_uf`, `regiao` como textos não vazios no IBGE. Depois converte a chave a `Int64` e grava CSV UTF-8 sem índice por troca de arquivo temporário. Demais atributos complementares nulos são alertas, não bloqueios.

**Carga:** `src/load.py` revalida ambos os CSVs antes de abrir o banco; copia o banco anterior para staging (se houver), cria/substitui nele as três tabelas, convertendo a chave a BIGINT. Reprova nulidade/duplicidade após importação e diferença entre linhas IBGE, linhas consolidadas e IDs distintos. `NOT EXISTS` mede ausências nos dois sentidos; LEFT JOIN mantém municípios IBGE sem complemento. São registradas tanto contagem de grupos de IDs duplicados quanto linhas excedentes: conceitos distintos.

**Exportação:** `COPY ... (FORMAT PARQUET, PARTITION_BY (sigla_uf))` produz uma pasta temporária; leitura Parquet reconcilia linhas/IDs antes da promoção. No teste isolado, a reexecução substituiu a pasta sem conservar partição antiga. Em `src/main.py`, raw/processed são preparados em staging e promovidos após a carga. **Não há transação global** entre todos os arquivos e o DuckDB; falhas no meio da promoção/concorrência ainda são limites. Sem match, atributos complementares permanecem nulos.

**Não implementado por decisão:** deduplicação automática ou percentual mínimo de cobertura. **Pendente de dados reais:** domínios dos atributos não chave, semântica de `capital` e validação operacional. Ver [qualidade](qualidade-de-dados.md).
