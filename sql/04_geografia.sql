-- Uma linha por região; COUNT(*) é município somente após confirmar o grão.
SELECT regiao, COUNT(*) AS municipios
FROM municipios_ibge
GROUP BY regiao
ORDER BY regiao;

-- Uma linha por UF; grupo NULL aparece se algum valor não foi preenchido.
SELECT sigla_uf, COUNT(*) AS municipios
FROM municipios_ibge
GROUP BY sigla_uf
ORDER BY sigla_uf;
