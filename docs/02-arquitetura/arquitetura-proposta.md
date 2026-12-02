# Arquitetura proposta — parcialmente implementada

[Central](../index.md) · [Arquitetura atual](arquitetura-atual.md) · [Roadmap](../01-planejamento/roadmap.md)

Manter Python/Pandas/DuckDB/Parquet. **Implementado até 04.5:** contratos de qualidade, JSON Lines, testes offline, gerações com seleção por `current.json` (apenas sintéticos) e [workflow CI Ubuntu](../04-engenharia/integracao-continua.md) ainda sem execução remota. **Proposto:** validar resultado Linux real, leitor BI, durabilidade/crash e retenção; não há publicação globalmente atômica, dados reais sob o novo layout ou Power BI. [Arquitetura vigente](arquitetura-atual.md).

```mermaid
flowchart LR
  F["IBGE + CSV complementar"] --> E["Extrair e registrar URL/data/proveniência"]
  E --> R["Raw: entradas identificáveis por execução, se necessário"]
  R --> T["Transformar: tipos e domínios definidos"]
  T --> Q{"Contratos e testes aprovados?"}
  Q -- não --> ERR["Erro registrado; não publicar novo conjunto"]
  Q -- sim --> D[("DuckDB: origem + consolidado com grão conferido")]
  D --> P["Parquet: substituição controlada e conferência"]
  P --> BI["Power BI: medidas reconciliadas"]
  Q --> RES["Resumo datado de qualidade"]
```

**Decisões ainda abertas:** durabilidade e lock em filesystem de rede, política de retenção, leitura BI por geração; duplicados bloqueiam e cobertura não tem limiar arbitrário aprovado. Ver [contrato](../03-dados/qualidade-de-dados.md) e [publicação coordenada](../04-engenharia/publicacao-coordenada.md).

**Critério de aceite da evolução:** entrada idêntica produz conjunto lógico idêntico em reexecução; falha não publica resultado parcial; unicidade, tipos, nulos e cobertura têm evidência; medidas do BI conferem com SQL. Histórico e incremental só entram com fonte/período e motivação de uso.
