-- Para cada coluna, COUNT(*) - COUNT(coluna) = quantidade observada de NULL.
-- IBGE: chave e geografia essencial; regiões imediata/intermediária também medidas.
SELECT COUNT(*) - COUNT(id_municipio) AS id_municipio,
       COUNT(*) - COUNT(municipio) AS municipio,
       COUNT(*) - COUNT(regiao_imediata) AS regiao_imediata,
       COUNT(*) - COUNT(regiao_intermediaria) AS regiao_intermediaria,
       COUNT(*) - COUNT(uf) AS uf,
       COUNT(*) - COUNT(sigla_uf) AS sigla_uf,
       COUNT(*) - COUNT(regiao) AS regiao
FROM municipios_ibge;

-- Complementar: atributos opcionais não eliminam o município do IBGE.
SELECT COUNT(*) - COUNT(id_municipio) AS id_municipio,
       COUNT(*) - COUNT(municipio_complementar) AS municipio_complementar,
       COUNT(*) - COUNT(capital) AS capital,
       COUNT(*) - COUNT(codigo_uf) AS codigo_uf,
       COUNT(*) - COUNT(siafi_id) AS siafi_id,
       COUNT(*) - COUNT(ddd) AS ddd,
       COUNT(*) - COUNT(fuso_horario) AS fuso_horario
FROM municipios_complementares;

-- Consolidado: repetir nas 13 colunas para observar efeitos do LEFT JOIN.
SELECT COUNT(*) - COUNT(id_municipio) AS id_municipio,
       COUNT(*) - COUNT(municipio) AS municipio,
       COUNT(*) - COUNT(municipio_complementar) AS municipio_complementar,
       COUNT(*) - COUNT(regiao_imediata) AS regiao_imediata,
       COUNT(*) - COUNT(regiao_intermediaria) AS regiao_intermediaria,
       COUNT(*) - COUNT(uf) AS uf,
       COUNT(*) - COUNT(sigla_uf) AS sigla_uf,
       COUNT(*) - COUNT(regiao) AS regiao,
       COUNT(*) - COUNT(capital) AS capital,
       COUNT(*) - COUNT(codigo_uf) AS codigo_uf,
       COUNT(*) - COUNT(siafi_id) AS siafi_id,
       COUNT(*) - COUNT(ddd) AS ddd,
       COUNT(*) - COUNT(fuso_horario) AS fuso_horario
FROM municipios_consolidados;
