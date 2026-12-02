# Perguntas e indicadores — proposta para BI

[Central](../index.md) · [Dicionário](../03-dados/dicionario-de-dados.md) · [Modelo](modelo-power-bi.md)

**Objetivo analítico:** apresentar a distribuição territorial de municípios e a confiabilidade da integração entre fontes. Público: avaliadores técnicos, recrutadores e pessoas interessadas em dados territoriais brasileiros. O código atual não inclui dashboard nem resultados medidos.

| Pergunta | Indicador e definição proposta | Fonte necessária |
| --- | --- | --- |
| Quantos municípios distintos há por UF e região? | `COUNT(DISTINCT id_municipio)` no IBGE/consolidado validado, filtrado pela geografia. | Atual, após conferir grão. |
| Qual parcela dos IDs IBGE encontra complemento? | `100 × quantidade de IDs distintos IBGE com correspondência / quantidade de IDs distintos IBGE`; contar correspondência por chave na fonte direita, não por atributo que pode ser nulo. | Ambas atuais; validar unicidade e cobertura. |
| Há problemas de integração? | IDs duplicados por fonte; IDs IBGE sem match; linhas consolidadas menos/mais que IDs distintos; registrar medidas separadas. | Atual; definir política e semântica. |
| Como se distribuem atributos adicionais? | Municípios distintos por `fuso_horario`, `ddd`; capitais somente depois de validar os valores de `capital`. | Atual, após conferir domínios. |
| Como evoluem população, PIB ou renda? | Definir indicador, unidade, período, denominador e fonte antes de propor cálculo. | **Exige fonte socioeconômica adicional** e compatibilidade temporal/municipal. |

**Cuidados de cálculo:** `COUNT(*)` mede linhas, não municípios se o JOIN for muitos-para-muitos. A taxa de cobertura só é interpretável após definir denominador e chave, e não substitui avaliação de registros exclusivos da complementar. Comparar resultados com SQL independente antes de criar cartões ou mapas. Ver [plano do dashboard](dashboard.md).
