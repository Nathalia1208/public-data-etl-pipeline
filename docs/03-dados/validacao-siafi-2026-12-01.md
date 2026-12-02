# Validação de SIAFI e segunda coleta — síntese pública (2026-12-01)

[Central](../index.md) · [Primeira coleta, síntese](perfilamento-2026-12-01.md) · [Método de comparação de nomes](divergencias-nomes-2026-12-01.md)

Esta síntese descreve os **contratos e resultados agregados**, sem transcrever IDs de municípios, amostras raw/processed, JSONL ou resultados por linha. O relatório integral anterior à publicação desta síntese foi preservado em `docs-private/`, ignorado pelo Git. Não há confirmação das condições de redistribuição de dados IBGE; nenhuma das duas coletas é versionada.

## Método e resultados

Uma segunda coleta isolada, autorizada em 2026-12-01, verificou o erro identificado na primeira: a inferência de tipo numérico eliminava zeros iniciais de `siafi_id`. O CSV complementar deve ser lido como texto, admitindo apenas campo vazio como nulo; cada código não nulo deve satisfazer `[0-9]{4}`. A carga usa `VARCHAR`, sem aplicar `LPAD` para esconder perdas anteriores.

O teste compara multiconjuntos `(id_municipio, siafi_id)` desde raw até processed; confere processed ↔ DuckDB, integridade do LEFT JOIN e DuckDB ↔ Parquet com `EXCEPT ALL` nos dois sentidos para todos os 13 atributos. Unicidade de ID e cardinalidade são verificações críticas; municípios sem complemento ficam na base IBGE e recebem campos opcionais nulos. A leitura posterior do Parquet verifica o arquivo realmente produzido.

| Observação da segunda coleta | Resultado agregado |
| --- | ---: |
| Linhas por fonte e no consolidado | 5.571 |
| Códigos SIAFI raw com zero inicial | 998 |
| Diferenças SIAFI após a correção nas camadas verificadas | 0 |
| Diferenças DuckDB ↔ Parquet nos 13 atributos, ambos os sentidos | 0 |
| Partições Parquet | 27 |
| Diferenças de grafia entre nomes comparáveis | 32 |

**Exemplo exclusivamente sintético:** para o ID fictício `9000001`, `siafi_id="0401"` deve permanecer `"0401"` em raw, CSV processado, DuckDB e Parquet. `"401"` não é equivalente; um nulo opcional verdadeiro pode permanecer nulo. Estes valores não representam registros de qualquer coleta.

Após a execução real, um teste offline adicional para os textos `NULL`/`NA` elevou a suíte de 23 para 24 testes, sem terceira coleta. As métricas acima não são constantes nem limiares para novas execuções. As verificações não comprovam transação global, durabilidade após crash, estabilidade futura das fontes, disponibilidade Linux ou autorização para publicar arquivos derivados.
