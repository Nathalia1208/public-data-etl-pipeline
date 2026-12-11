# Evolução da arquitetura — não confundir com a implementação

[Central](../index.md) · [Arquitetura implementada](arquitetura-atual.md) · [Publicação coordenada](../04-engenharia/publicacao-coordenada.md)

**Já implementado:** Python/Requests/Pandas, contratos de qualidade, DuckDB/SQL, Parquet, logs de texto e JSONL, gerações selecionáveis por ponteiro, testes sintéticos offline, CI Ubuntu executado com sucesso e PBIP local aprovado visual e funcionalmente pela responsável. A [arquitetura vigente](arquitetura-atual.md) descreve o fluxo, não esta lista de evolução.

**Ainda por demonstrar ou construir:**

1. Autorizar e testar uma execução **real** no layout geracional (inclusive Linux quando relevante); não importar automaticamente as duas coletas históricas isoladas.
2. Conectar um leitor BI que resolva e valide `data/current.json` e mantenha a geração escolhida durante uma leitura completa. Hoje o PBIP aponta manualmente para arquivos de uma coleta isolada; não há atualização automática nem CD.
3. Estudar falhas abruptas, sincronização/durabilidade do filesystem, concorrência entre leitores e publicadores e locks em rede antes de alegar operação crash-safe ou multi-host.
4. Definir retenção/limpeza de candidatos e backups sem apagar evidências ou invalidar referências; formalizar recuperação de lock órfão.
5. Conciliar cenários adicionais de DAX sob combinações de filtros, acessibilidade, versão/licença do visual HTML e geometrias; um aceite manual do dashboard não certifica todos os cálculos.
6. Confirmar termos de redistribuição do IBGE e licença do repositório antes de publicar dados/artefatos derivados. Fontes socioeconômicas ou séries temporais exigiriam período, grão, chave e licença próprios.

```mermaid
flowchart LR
  G["Gerações validadas · já implementado"] --> R["Leitor geracional BI · futuro"]
  R --> B["Atualização controlada do BI · futuro"]
  T["Testes offline + CI · executados"] --> V["Testes reais Linux e falhas abruptas · futuros"]
  P["PBIP local aprovado · já existe"] --> B
  L["Termos das fontes e licença · pendentes"] --> PUB["Publicação pública autorizada · futura"]
  V --> PUB
```

**Critério para alegações futuras:** registrar entrada, versão, saída, cenários de falha e evidência antes de chamar uma execução reproduzível, uma atualização automática ou uma publicação transacional. Ausência de duplicatas bloqueia a carga; cobertura abaixo de 100% é medida e investigada, não reprovada por limiar inventado.
