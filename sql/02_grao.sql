-- COUNT(*) inclui todas as linhas; COUNT(DISTINCT ...) ignora NULL e repetição.
SELECT 'municipios_ibge' AS tabela, COUNT(*) AS linhas,
       COUNT(DISTINCT id_municipio) AS municipios_distintos,
       COUNT(*) - COUNT(id_municipio) AS ids_nulos
FROM municipios_ibge
UNION ALL
SELECT 'municipios_complementares', COUNT(*), COUNT(DISTINCT id_municipio),
       COUNT(*) - COUNT(id_municipio)
FROM municipios_complementares
UNION ALL
SELECT 'municipios_consolidados', COUNT(*), COUNT(DISTINCT id_municipio),
       COUNT(*) - COUNT(id_municipio)
FROM municipios_consolidados;

-- GROUP BY forma um grupo por ID; HAVING retém somente chaves repetidas.
-- Retornar apenas totais evita expor identificadores reais na saída resumida.
SELECT 'municipios_ibge' AS tabela, COUNT(*) AS grupos_duplicados,
       COALESCE(SUM(ocorrencias - 1), 0) AS linhas_excedentes
FROM (SELECT id_municipio, COUNT(*) AS ocorrencias FROM municipios_ibge
      GROUP BY id_municipio HAVING COUNT(*) > 1)
UNION ALL
SELECT 'municipios_complementares', COUNT(*), COALESCE(SUM(ocorrencias - 1), 0)
FROM (SELECT id_municipio, COUNT(*) AS ocorrencias FROM municipios_complementares
      GROUP BY id_municipio HAVING COUNT(*) > 1)
UNION ALL
SELECT 'municipios_consolidados', COUNT(*), COALESCE(SUM(ocorrencias - 1), 0)
FROM (SELECT id_municipio, COUNT(*) AS ocorrencias FROM municipios_consolidados
      GROUP BY id_municipio HAVING COUNT(*) > 1);
