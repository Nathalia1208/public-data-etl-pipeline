# Objetivos e escopo

[Central](../index.md) · [Roadmap](roadmap.md)

## Objetivo

Evoluir um ETL cadastral de municípios para uma demonstração End-to-End de engenharia e BI, com proveniência, qualidade verificável, documentação didática e visualizações honestas. Público: recrutadores, avaliadores técnicos e profissionais de dados; a documentação também apoia estudo.

## Escopo atual e planejado

**Implementado no código:** download do JSON IBGE e CSV complementar; normalização, seleção de atributos, JOIN no DuckDB e exportação Parquet. **Ainda não validado nesta etapa:** funcionamento com as fontes atuais, resultados, tipos finais, integridade e reexecução.

**Planejado:** contratos de qualidade, testes, perfil de dados, dashboard Power BI e publicação com limites claros. Sem população, PIB, renda ou séries temporais na base atual; incluir uma fonte socioeconômica somente se uma pergunta analítica justificar e se houver chave, período, licença e granularidade compatíveis.

## Princípios de decisão

1. Distinguir dado comprovado, comportamento previsto pelo código e proposta.
2. Preservar um município por `id_municipio` como grão **proposto**, a confirmar com testes.
3. Priorizar simplicidade e reprodução: sem Airflow, Docker ou incremental por obrigação curricular.
4. Não publicar números sem execução registrada, nem apresentar dashboard como pronto antes da validação.

**Fora do escopo por enquanto:** monitoramento em produção, orquestração distribuída, atualização histórica e análise socioeconômica sem nova fonte. Ver [arquitetura proposta](../02-arquitetura/arquitetura-proposta.md).
