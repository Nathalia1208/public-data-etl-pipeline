# Investigação de divergências de nomes — síntese pública

[Central](../index.md) · [Validação SIAFI](validacao-siafi-2026-12-01.md) · [Fontes](fontes-de-dados.md)

Esta versão pública preserva o **método e as conclusões**, não a listagem dos 32 pares observados nas coletas. O relatório integral permanece apenas no acervo local ignorado pelo Git; não é necessário para compreender ou executar o pipeline. As condições de redistribuição dos dados IBGE continuam não confirmadas.

## Método

Comparar as duas grafias **somente após** vincular registros pela chave `id_municipio`; ausência de correspondência é outra métrica, não divergência de texto. A consulta de auditoria em uma base local autorizada é:

```sql
SELECT id_municipio, sigla_uf, municipio, municipio_complementar
FROM municipios_consolidados
WHERE municipio IS DISTINCT FROM municipio_complementar
ORDER BY id_municipio;
```

Registrar o total comparável, grafias iguais e diferentes e eventual ausência de match. Classificar diferenças como caixa, acento, hífen, grafia, nome alternativo ou possível atualização toponímica; consultar fontes oficiais antes de atribuir uma causa. Diferenças de nomes não alteram a chave e são **alertas informativos**, nunca motivo para sobrescrever silenciosamente uma fonte.

| ID fictício | Nome IBGE fictício | Nome complementar fictício | Tratamento ilustrativo |
| --- | --- | --- | --- |
| 9000001 | Vila Exemplo | Vila-Exemplo | Diferença de hífen; manter as duas grafias. |
| 9000002 | Serra Imaginária | Serra Imaginaria | Diferença de acento; investigar antes de padronizar. |

**Exemplos exclusivamente sintéticos:** IDs e municípios da tabela são inventados e não representam linhas das fontes. Nas duas coletas históricas foram observadas **32 diferenças textuais**; não são regra fixa nem prova de alteração legal. O rótulo principal permanece o nome IBGE da coleta, enquanto o nome complementar é preservado para rastreabilidade. O código não modifica nomes em função dessa análise.
