# Erros e soluções — registro de investigação

[Central](../index.md) · [Auditoria](auditoria-tecnica.md) · [Testes](testes-e-validacao.md)

Registro de riscos e incidentes reais. Para cada incidente: data, etapa, entrada reproduzível, causa confirmada, solução e teste de regressão; não incluir dados sensíveis nos logs. A coleta histórica permanece intacta.

**04.5 — corrida demonstrada por revisão/teste:** ao sair do `with bloqueio(...)`, a verificação `referencia_aponta` da falha pós-troca poderia ler ponteiro já modificado por outro publicador. Correção: manter lock até depois do diagnóstico e fechar handlers antes de liberá-lo. Teste força erro depois de `os.replace`, tenta novo lock durante a consulta e comprova que não altera logs da geração selecionada. Não extrapolar esse resultado para crash/processos remotos. [CI e limites](integracao-continua.md).

**04.4 — simulações, não incidentes reais:** manifesto ou ponteiro falhando antes da troca não alteram o seletor anterior; candidato e JSONL de falha permanecem. Falha *reportada após* a troca não permite afirmar rollback: código consulta o ponteiro sem escrever no log da geração selecionada (o hash do manifesto deixaria de conferir) e exige inspeção. Um lock preexistente bloqueia novo publicador/rollback; só investigar PID/token e remover manualmente após comprovar abandono, sem remoção automática. Hashes detectam alteração externa; não oferecem proteção física. [Detalhes](publicacao-coordenada.md).

**Etapa 04.2 — efeito colateral observado:** a venv Windows separada reproduziu as versões e passou em 24 testes, mas a importação inicial criou `logs/pipeline.log` **vazio** na raiz (sem chamada às APIs e sem executar ETL). O arquivo vazio criado nesta etapa foi removido; o vazamento anterior de mensagens sintéticas em 03.6 já havia sido corrigido nos testes. **Pendência 04.3:** isolar desde o import `logging_config` e suas configurações, testar ordem de descoberta e garantir que a suíte não crie nem abra o log real. Windows validado não prova Linux. Ver [reprodutibilidade](reprodutibilidade.md).

**Correção 04.3:** `logging_config.py` criava o diretório **no import**; `logger = configurar_logger(__name__)` em quatro módulos abria `RotatingFileHandler` no import. O stub `sys.modules["logging_config"]` temporário em `test_quality_pipeline.py` ocultava isso apenas quando importado antes de outros testes. Removidos stub e configuração implícita; agora os módulos obtêm `logging.getLogger`, a configuração ocorre somente na execução autorizada/entrada CLI e fecha destino isolado antes do início. Testes em subprocessos novos, duas ordens, checam ausência de arquivos. O registro de falha da etapa de publicação mostrou que a primeira entrada pode ser trocada antes de uma segunda falhar; se o JSONL falhar após sucesso, os dados já podem ter mudado. [Tabela de falhas](testes-e-validacao.md). **04.4:** projetar seleção coordenada de geração, recuperação/concorrência, sem prometer transação global.

**Complemento 04.3:** exceção sintética `OSError` ou `KeyboardInterrupt` em `os.replace` durante a gravação de raw/CSV remove o temporário; a versão anterior permanece quando a troca ainda não aconteceu. A interrupção durante a extração foi propagada e registrada no JSONL temporário. Em contrapartida, falha na segunda troca de entradas já deixa gerações mistas. Não confundir preservação de um arquivo com rollback do pipeline.

| Situação prevista | Diagnóstico e tratamento proposto |
| --- | --- |
| Timeout/HTTP/JSON inválido na extração | Ver URL, status, conectividade e corpo sem expor dados; o código registra exceção e encerra; decidir se retry limitado faz sentido. |
| CSV complementar malformado | A validação ocorre antes de substituir raw; inspecionar entrada e evitar reutilizar arquivo inválido. |
| Coluna obrigatória ausente | Conferir schema atual da fonte e mapa em `src/transform.py`; atualizar contrato conscientemente, não renomear às cegas. |
| ID inválido ou duplicado | Ambos bloqueiam; registrar amostra e preservar saídas anteriores. |
| Total consolidado diferente do IBGE | Checar duplicidade em ambas as fontes e cardinalidade do JOIN; não interpretar contagem de linhas como municípios distintos. |
| Parquet com partições antigas | Comparar arquivos e contagem lógica entre execuções iguais; definir publicação controlada depois de demonstrar o problema. |

**Aceite futuro:** cada incidente real tem evidência reproduzível e verificação após correção; hipóteses permanecem identificadas como hipóteses.

**Incidente comprovado — 2026-12-01, Etapa 03.5/03.6:** a leitura Pandas com inferência numérica transformava 998 valores `siafi_id` com zero inicial (`0401` → `401`) na primeira coleta. O `read_csv_auto` na carga também inferia número; a reconciliação banco ↔ Parquet sozinha não detectava perda já ocorrida no processed. Correção: dtype textual em extração/transformação/preflight, `VARCHAR` explícito no DuckDB, validação `[0-9]{4}` de não nulos, comparação por ID raw ↔ processed ↔ SQL ↔ Parquet antes da promoção. [Nova coleta](../03-dados/validacao-siafi-2026-12-01.md): 998 valores raw com zero inicial, zero diferenças em todas as fronteiras; 23 testes offline passaram antes da coleta, 24 ao final. Durante o desenvolvimento, o registro temporário de DataFrame na conexão DuckDB 2.0.1 gerou `ResourceInUseException`; substituído por segunda leitura SQL com tipos explícitos. Isso não ocorreu na coleta real. A afirmação anterior de que não havia incidente real era histórica, não descreve a Etapa 03.6.
