# Plano de publicação no GitHub

[Central](../index.md) · [Roadmap](../01-planejamento/roadmap.md) · [Auditoria](../04-engenharia/auditoria-tecnica.md)

**Status:** roteiro da Fase 7, não declaração de publicação concluída. Etapa 07.6.1 auditada e aprovada; na 07.6.2 a responsável autorizou MIT para o código autoral e foi preparada a revisão pública, **sem** `git add`, commit, push, dados reais, PBIP ou imagens.

## Antes de publicar nova versão

- [ ] Conferir `git status` e diff, preservar trabalho anterior; `AGENTS.md` foi revisado na 07.6.2, mas só deve entrar na seleção após conferência do diff. `.obsidian/` deve continuar ignorado; Markdown em `docs/` deve ser rastreável.
- [x] Atualizar o README com o PBIP local aprovado, badge Power BI textual e escopo da [licença MIT autoral](../../LICENSE), distinto das [licenças de terceiros](creditos-fontes-e-licencas.md).
- [ ] Validar instruções de ambiente, comandos, versões, execução e testes em etapa autorizada; publicar evidência datada de qualidade sem dados inventados.
- [ ] Confirmar o alcance da redistribuição da API IBGE **antes de incluir o dump ou bases reais**; manter segredos, arquivos locais, dados gerados e logs fora da seleção. Para indicadores agregados, avaliar o material específico e suas atribuições, sem supor proibição geral.
- [ ] Verificar navegação Markdown/Mermaid no GitHub e legibilidade de exemplos sem plugins do Obsidian.
- [ ] Manter PBIP, caches e capturas originais privados; qualquer publicação futura de imagens ou de parte do PBIP requer revisão e autorização próprias. Nenhuma imagem entra nesta etapa.

**Aceite:** alguém consegue identificar escopo, fontes, arquitetura, como reproduzir verificações e limitações; links funcionam; somente material autorizado é publicado. Ver [checklist](../01-planejamento/checklist.md).
