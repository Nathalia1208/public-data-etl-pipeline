# Objetivos e escopo

[Central](../index.md) · [Roadmap](roadmap.md)

## Objetivo

Evoluir um ETL cadastral de municípios para uma demonstração End-to-End de engenharia e BI, com proveniência, qualidade verificável, documentação didática e visualizações honestas. Público: recrutadores, avaliadores técnicos e profissionais de dados; a documentação também apoia estudo.

## Escopo implementado e evolução

**Implementado:** download do JSON IBGE e CSV complementar; Pandas com validação de schema/IDs/geografia e SIAFI textual; JOIN no DuckDB, Parquet por UF, JSONL/log rotativo e seleção de gerações validadas por ponteiro. Duas coletas reais foram executadas **isoladamente** em 2026-12-01, sem seleção geracional. SQL exploratório 01–10 e Power BI local com cinco páginas foram aprovados nos respectivos escopos; CI Ubuntu executou apenas testes offline. [Arquitetura](../02-arquitetura/arquitetura-atual.md) · [Dashboard](../05-business-intelligence/dashboard.md).

**Ainda pendente:** ETL real Linux e real no layout geracional, integração automática leitor BI/ponteiro, testes exaustivos de todas as medidas sob filtros, termos IBGE/licença do projeto e autorização de publicação. Sem população, PIB, renda ou séries temporais na base atual; incluir outra fonte somente com pergunta, chave, período, licença e granularidade compatíveis.

## Princípios de decisão

1. Distinguir dado comprovado, comportamento previsto pelo código e proposta.
2. Preservar um município por `id_municipio` como grão **implementado e verificado** nas coletas históricas e testes sintéticos; revalidar em cada execução nova.
3. Priorizar simplicidade e reprodução: sem Airflow, Docker ou incremental por obrigação curricular.
4. Não publicar números sem execução registrada, nem apresentar dashboard como pronto antes da validação.

**Fora do escopo por enquanto:** monitoramento em produção, orquestração distribuída, atualização histórica e análise socioeconômica sem nova fonte. Ver [arquitetura proposta](../02-arquitetura/arquitetura-proposta.md).
