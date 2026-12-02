# Auditoria técnica — síntese da Fase 1

[Central](../index.md) · [Arquitetura atual](../02-arquitetura/arquitetura-atual.md) · [Roadmap](../01-planejamento/roadmap.md)

**Escopo:** leitura estática de `AGENTS.md`, `Readme.md`, `requirements.txt`, `.gitignore` e seis módulos `src/*.py`. Auditoria aprovada pela responsável. Não houve instalação, execução do ETL nem contagens reais: “implementado” significa presente no código, não resultado operacional demonstrado.

| Criticidade | Achado e referência | Próxima decisão |
| --- | --- | --- |
| Alta | Duplicados só geram warning (`src/transform.py`, `src/load.py`); LEFT JOIN pode multiplicar linhas. | Aprovar grão e política de unicidade antes do BI. |
| Alta | Sem testes automatizados; execução das fontes atuais não verificada. | Construir testes com fixtures sintéticas e validação autorizada. |
| Alta | Parquet usa `OVERWRITE_OR_IGNORE TRUE` sem limpeza/publicação integral explicitada. | Testar reexecução e falha parcial antes de consumir. |
| Média | `read_csv_auto` e Pandas inferem tipos não chave; `capital` não tem semântica confirmada. | Inspecionar fonte e fixar contratos. |
| Média | URLs externas mutáveis; dependências sem versões; CSV raw pode ser gravado antes de falhar a validação. | Controlar proveniência/versões e decidir política de saída parcial. |
| Baixa | README exibe badge “Completed” e “MIT” sem arquivo `LICENSE` encontrado; logging é texto formatado, não JSON estruturado. | Corrigir narrativa e conferir licença na fase apropriada, sem editar README agora. |
| Baixa | `src/load.py` contém import de `duckdb` e `mkdir` duplicados. | Limpeza apenas em futura etapa de código autorizada. |

**Controles existentes:** timeout, validação de arquivos/colunas/IDs, mensagens de exceção, logs com rotação, contagens de duplicados e de não correspondência, três tabelas DuckDB e exportação particionada. **Ausentes ou não confirmados:** contratos completos, bloqueio de duplicados, retry, publicação atômica, teste de reexecução, testes/CI, BI e métricas de qualidade persistidas por execução.

**Estado local observado antes desta documentação:** `Readme.md` marcado como modificado, sem diferença textual no `git diff` (aviso de finais de linha); `AGENTS.md` e `.obsidian/` não rastreados. Esses arquivos foram preservados; a regra `.obsidian/` foi adicionada ao `.gitignore` na Fase 2. Ver [decisões](decisoes-tecnicas.md) e [testes](testes-e-validacao.md).
