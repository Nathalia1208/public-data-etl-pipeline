-- Pergunta: quantas grafias diferem por UF sem confundir falta de match com diferença?
-- CASE separa ausência de chave, nome nulo, igualdade literal, só caixa/espaços e outros.
WITH classificados AS (
    SELECT i.sigla_uf, i.id_municipio,
           CASE
               WHEN c.id_municipio IS NULL THEN 'sem_complemento'
               WHEN c.municipio_complementar IS NULL THEN 'nome_complementar_nulo'
               WHEN i.municipio = c.municipio_complementar THEN 'iguais'
               WHEN LOWER(TRIM(i.municipio)) = LOWER(TRIM(c.municipio_complementar))
                   THEN 'apenas_caixa_ou_espacos'
               ELSE 'outra_divergencia'
           END AS classe
    FROM municipios_ibge AS i
    LEFT JOIN municipios_complementares AS c
        ON c.id_municipio = i.id_municipio
)
SELECT sigla_uf, COUNT(*) AS municipios_ibge,
       COUNT(*) FILTER (WHERE classe = 'iguais') AS nomes_iguais,
       COUNT(*) FILTER (WHERE classe = 'apenas_caixa_ou_espacos') AS caixa_ou_espacos,
       COUNT(*) FILTER (WHERE classe = 'outra_divergencia') AS outras_divergencias,
       COUNT(*) FILTER (WHERE classe = 'nome_complementar_nulo') AS nome_nulo,
       COUNT(*) FILTER (WHERE classe = 'sem_complemento') AS sem_complemento
FROM classificados
GROUP BY sigla_uf
ORDER BY sigla_uf;

-- Totais sem nomes/IDs: conferir com o relatório histórico, sem divulgar linhas.
WITH classificados AS (
    SELECT CASE
               WHEN c.id_municipio IS NULL THEN 'sem_complemento'
               WHEN c.municipio_complementar IS NULL THEN 'nome_complementar_nulo'
               WHEN i.municipio = c.municipio_complementar THEN 'iguais'
               WHEN LOWER(TRIM(i.municipio)) = LOWER(TRIM(c.municipio_complementar))
                   THEN 'apenas_caixa_ou_espacos'
               ELSE 'outra_divergencia'
           END AS classe
    FROM municipios_ibge AS i
    LEFT JOIN municipios_complementares AS c
        ON c.id_municipio = i.id_municipio
)
SELECT classe, COUNT(*) AS municipios
FROM classificados
GROUP BY classe
ORDER BY classe;
