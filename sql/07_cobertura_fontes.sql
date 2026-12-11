-- Pergunta: que fração dos IDs do IBGE encontra uma chave na complementar em cada UF?
-- Unicidade em cada fonte deve ser verificada antes; nulos de atributos NÃO definem match.
WITH cobertura AS (
    SELECT i.sigla_uf,
           COUNT(DISTINCT i.id_municipio) AS municipios_ibge,
           COUNT(DISTINCT c.id_municipio) AS com_complemento,
           COUNT(DISTINCT i.id_municipio)
               FILTER (WHERE c.id_municipio IS NULL) AS sem_complemento
    FROM municipios_ibge AS i
    LEFT JOIN municipios_complementares AS c
        ON c.id_municipio = i.id_municipio
    GROUP BY i.sigla_uf
)
SELECT sigla_uf, municipios_ibge, com_complemento, sem_complemento,
       ROUND(100.0 * com_complemento / NULLIF(municipios_ibge, 0), 2)
           AS cobertura_pct
FROM cobertura
ORDER BY sigla_uf;

-- Anti-join IBGE -> complementar: contar chaves à esquerda sem match (não excluir IBGE).
SELECT COUNT(DISTINCT i.id_municipio) AS ibge_sem_complemento
FROM municipios_ibge AS i
LEFT JOIN municipios_complementares AS c
    ON c.id_municipio = i.id_municipio
WHERE c.id_municipio IS NULL;

-- Anti-join complementar -> IBGE: contar exclusivas à direita, fora do LEFT JOIN final.
SELECT COUNT(DISTINCT c.id_municipio) AS complementares_sem_ibge
FROM municipios_complementares AS c
LEFT JOIN municipios_ibge AS i
    ON i.id_municipio = c.id_municipio
WHERE i.id_municipio IS NULL;
