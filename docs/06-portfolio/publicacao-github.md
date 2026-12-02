# Plano de publicação no GitHub

[Central](../index.md) · [Roadmap](../01-planejamento/roadmap.md) · [Auditoria](../04-engenharia/auditoria-tecnica.md)

**Status:** roteiro da Fase 7, não declaração de publicação concluída. Repositório remoto configurado, mas esta etapa não inclui commit nem push. O README existente não foi alterado nesta fase.

## Antes de publicar nova versão

- [ ] Conferir `git status` e diff, preservar trabalho anterior; não adicionar `AGENTS.md` sem decisão explícita. `.obsidian/` deve continuar ignorado; Markdown em `docs/` deve ser rastreável.
- [ ] Revisar README: distinguir ETL implementado de BI planejado, revisar alegação “Completed” e licença MIT; adicionar licença apenas se for a licença escolhida e aplicável.
- [ ] Validar instruções de ambiente, comandos, versões, execução e testes em etapa autorizada; publicar evidência datada de qualidade sem dados inventados.
- [ ] Confirmar licença/termos das fontes externas e remover segredos, arquivos locais, dados gerados e logs da seleção para publicação.
- [ ] Verificar navegação Markdown/Mermaid no GitHub e legibilidade de exemplos sem plugins do Obsidian.
- [ ] Se houver PBIP, revisar quais partes são apropriadas para Git e excluir estado local/credenciais.

**Aceite:** alguém consegue identificar escopo, fontes, arquitetura, como reproduzir verificações e limitações; links funcionam; somente material autorizado é publicado. Ver [checklist](../01-planejamento/checklist.md).
