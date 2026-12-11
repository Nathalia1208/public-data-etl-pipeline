-- Pergunta: entre os municípios COM chave complementar, quantos atributos faltam por UF?
-- Denominador de taxa = IDs com match; sem match é informado em coluna separada.
-- NULL e texto vazio após TRIM contam como falta em nomes/fusos; não imputar valores.
WITH resumo AS (
    SELECT i.sigla_uf,
           COUNT(*) AS municipios_ibge,
           COUNT(c.id_municipio) AS com_complemento,
           COUNT(*) - COUNT(c.id_municipio) AS sem_complemento,
           COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL AND
                                  (c.municipio_complementar IS NULL OR
                                   TRIM(c.municipio_complementar) = '')) AS nome_faltante,
           COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL AND
                                  c.capital IS NULL) AS capital_nulo,
           COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL AND
                                  c.codigo_uf IS NULL) AS codigo_uf_nulo,
           COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL AND
                                  (c.siafi_id IS NULL OR TRIM(c.siafi_id) = ''))
                                  AS siafi_faltante,
           COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL AND
                                  c.ddd IS NULL) AS ddd_nulo,
           COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL AND
                                  (c.fuso_horario IS NULL OR
                                   TRIM(c.fuso_horario) = '')) AS fuso_faltante
    FROM municipios_ibge AS i
    LEFT JOIN municipios_complementares AS c
        ON c.id_municipio = i.id_municipio
    GROUP BY i.sigla_uf
)
SELECT *, ROUND(100.0 * (com_complemento - siafi_faltante) /
                NULLIF(com_complemento, 0), 2) AS completude_siafi_pct
FROM resumo
ORDER BY sigla_uf;
