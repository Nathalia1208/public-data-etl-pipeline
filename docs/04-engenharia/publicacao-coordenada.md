# Etapa 04.4 — publicação coordenada local

[Central](../index.md) · [Arquitetura](../02-arquitetura/arquitetura-atual.md) · [Testes](testes-e-validacao.md)

**Implementada e testada apenas com dados sintéticos Windows. Nenhuma geração real foi publicada.** A Etapa 04.3 foi aceita pela responsável; as duas coletas antigas sob `data/processed/isolated-runs/` continuam históricas e não são importadas automaticamente.

**Atualização após 07.1:** o CI Ubuntu executou os testes offline com sucesso; a auditoria confirmou que o PBIP final usa uma coleta corrigida **isolada**, não resolve `data/current.json`. A seleção geracional continua comprovada somente em cenários sintéticos e não é uma transação global/crash-safe. [Arquitetura e fluxos Mermaid](../02-arquitetura/arquitetura-atual.md).

## Layout e contrato do leitor

```text
data/generations/<uuid>/raw/{municipios_ibge.json,municipios_complementares.csv}
data/generations/<uuid>/processed/{municipios_tratados.csv,municipios_complementares_tratados.csv}
data/generations/<uuid>/curated/municipios_consolidados/sigla_uf=*/...parquet
data/generations/<uuid>/etl.db
data/generations/<uuid>/logs/{pipeline.log,execucoes.jsonl}
data/generations/<uuid>/manifest.json
data/current.json
data/publisher.lock  (somente enquanto há publicador ou se ficou órfão)
```

Ao autorizar uma **futura coleta real**, o comando normal `.\.venv\Scripts\python.exe -B src/main.py` extrai/transforma dentro de um UUID novo; `load.py` valida schema, unicidade, SIAFI, JOIN, cardinalidade e relê o Parquet. Depois grava JSONL, manifesto com caminhos relativos/bytes/SHA-256, origem e métricas resumidas, verifica os arquivos e troca **apenas** `current.json` via temporário no mesmo diretório e `os.replace`. O JSONL é o registro detalhado; o manifesto é índice e resumo, não uma segunda cópia integral da proveniência. `status=validada` significa candidata verificada; só a referência vigente a torna selecionada. Gerações anteriores não são sobrescritas ou removidas.

Os handlers de arquivo/console da execução geracional são fechados ao terminar; uma chamada posterior ao logger do mesmo processo não deve escrever no log já indexado por hash. A geração nova contém somente as tabelas deste pipeline; eventual banco legado com outras tabelas continua preservado no caminho legado, **não** é migrado implicitamente para o banco novo.

```powershell
# Consulta apenas; não faz downloads (Linux equivalente ainda NÃO validado: ./.venv/bin/python)
.\.venv\Scripts\python.exe -B src/publication.py
# Após inspeção da geração e dos logs, retorno explícito a uma geração validada:
.\.venv\Scripts\python.exe -B src/publication.py --selecionar <uuid-anterior>
```

Leitores devem resolver `current.json` **uma única vez** por leitura e usar somente os caminhos retornados na mesma pasta; não ler `data/raw`, `data/etl.db` ou `data/curated` legados nem reabrir `current.json` entre tabelas. A consulta revalida schema do manifesto e hashes dos arquivos; alteração, caminho inválido, UUID não canônico ou ausência bloqueia seleção. O retorno anterior verifica novamente o manifesto sob o lock, sem reexecutar o ETL; não recupera uma geração danificada. O modo `src/run_isolated.py` continua gravando somente em `data/processed/isolated-runs/<uuid>/` e não cria/troca `current.json`. Scripts de etapas isoladas (`src/extract.py`, `src/transform.py`, `src/load.py`) ainda usam caminhos legados; **não** são publicadores geracionais.

## Falhas, lock e limites

`data/publisher.lock` usa criação exclusiva (`O_EXCL`), registra PID/token e bloqueia segundo publicador/rollback no mesmo diretório enquanto ativo. O dono remove apenas seu próprio lock ao sair normalmente; **não há remoção automática por idade**. Se houver lock abandonado: parar novas tentativas, ler `data/publisher.lock`, confirmar que não há processo legítimo com aquele PID (inclusive execução remota no mesmo compartilhamento), inspecionar `current.json`/gerações, registrar a investigação, e **só então remover manualmente aquele arquivo específico**. O lock local não substitui lock distribuído nem assegura exclusão em todo filesystem de rede. Nunca apagar gerações para destravar.

- **Antes da troca:** falha de HTTP, I/O, qualidade, manifesto, JSONL ou `os.replace` deixa `current.json` anterior inalterado; a pasta candidata e logs disponíveis ficam para diagnóstico. Pode haver JSONL `validada` seguido de `falha` quando manifesto/ponteiro falha. Se nem o JSONL puder ser gravado, o log de texto/erro é a evidência disponível.
- **Depois da troca:** se o sistema reportar erro após substituir o ponteiro, o programa **não** altera arquivos da geração selecionada (preserva hashes) e avisa que a publicação pode estar concluída. Consultar `src/publication.py` para determinar o estado antes de nova ação. Um crash pode ocorrer antes de flush durável do diretório; `fsync` do temporário e `os.replace` **não garantem** durabilidade global em todos os filesystems.
- Diretórios de geração são imutáveis **por convenção**; não há permissões read-only ou proteção contra modificações externas. Hashes detectam alterações na consulta, não bloqueiam escritores maliciosos. O `load.py` pode fazer trocas internas enquanto a pasta ainda está invisível aos leitores; só o ponteiro é substituído individualmente. Não há transação global entre banco, arquivos, manifesto e sistemas externos. Não apagar automaticamente pastas falhas ou antigas.
- Testes são offline e locais; não houve coleta autorizada nesta etapa, execução Linux, CI ou teste de crash real. A fonte IBGE continua sem permissão de redistribuição confirmada.
