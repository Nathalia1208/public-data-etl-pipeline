# Perguntas e indicadores — BI implementado e limites

[Central](../index.md) · [Dicionário](../03-dados/dicionario-de-dados.md) · [Modelo](modelo-power-bi.md)

**Objetivo analítico:** apresentar distribuição territorial de municípios e confiabilidade da integração entre fontes. Público: avaliadores técnicos, recrutadores e pessoas interessadas em dados territoriais brasileiros. As [consultas SQL 01–10](../../sql/README.md) sustentam definições e reconciliação local; o [dashboard de cinco páginas](dashboard.md) foi aprovado visual e funcionalmente pela responsável. [Inventário das 50 medidas](inventario-medidas.md). A reconciliação global 06.1 e os testes sintéticos não certificam cada medida sob todas as combinações de filtros. Resultados reais por linha/grupo ficam apenas no acervo privado, nunca nesta página pública.

| Pergunta | Indicador e definição proposta | Fonte necessária |
| --- | --- | --- |
| Quantos municípios distintos há por UF e região? | `COUNT(DISTINCT id_municipio)` no IBGE/consolidado validado, filtrado pela geografia. | Atual, após conferir grão. |
| Qual parcela dos IDs IBGE encontra complemento? | `100 × quantidade de IDs distintos IBGE com correspondência / quantidade de IDs distintos IBGE`; contar correspondência por chave na fonte direita, não por atributo que pode ser nulo. | Ambas atuais; validar unicidade e cobertura. |
| Há problemas de integração? | IDs duplicados por fonte; IDs IBGE sem match; linhas consolidadas menos/mais que IDs distintos; registrar medidas separadas. | Atual; definir política e semântica. |
| Como se distribuem atributos adicionais? | Municípios distintos por `fuso_horario`, `ddd`; capitais somente depois de validar os valores de `capital`. | Atual, após conferir domínios. |
| Como evoluem população, PIB ou renda? | Definir indicador, unidade, período, denominador e fonte antes de propor cálculo. | **Exige fonte socioeconômica adicional** e compatibilidade temporal/municipal. |

## KPIs conceituais e correspondência com as cinco páginas implementadas

| Página | KPI e fórmula conceitual | Grão / denominador e limite |
| --- | --- | --- |
| **Visão Executiva** | Municípios distintos, cobertura por chave e participação do recorte. | Universo IBGE; match por chave, não por atributo opcional. |
| **Análise Geográfica** | Municípios por UF/região, participação, ranking e concentração Top 5 UFs no recorte. | Denominadores nacional/seleção/região são diferentes; contagens municipais não representam população. |
| **Análise Cadastral** | Marcador `capital=1`, DDD/fuso distintos e completude SIAFI entre IDs com match. | DDDs/fusos distintos não são número de municípios; não validar semântica oficial com esses marcadores. |
| **Data Quality** | Sem correspondência, exclusivos da complementar (global), comparação ordinal de nomes e campos ausentes. | Tabela de controle desconectada; distinguir sem match, nulo e grafia diferente. Metadados de execução não são série temporal. |
| **Explorador Municipal** | Campos e rótulos do ID selecionado via drill-through e busca desambiguada. | Não publicar linhas reais/IDs na documentação; sem ID único não afirmar leitura de município específico. |

**Reconciliação e filtros:** SQL `02` confere grão, `06` território/participação, `07` duas direções da cobertura, `08` classificação dos nomes, `09` completude e `10` domínios exploratórios. O modelo já tem flag de match por chave e tabela de controle separada; uma tabela consolidada sozinha não prova match quando atributos são nulos. A auditoria confirmou **23 instâncias dropdown**, não 23 variáveis diferentes; filtros cruzados, denominadores e casos vazios ainda requerem testes dirigidos para certificação completa. Não inferir causalidade, certificação de domínio ou histórico temporal a partir de uma coleta. Ver [dashboard](dashboard.md).
