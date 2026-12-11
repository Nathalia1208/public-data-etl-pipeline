-- Pergunta: quais UFs concentram mais municípios e qual sua posição na região/país?
WITH uf AS (
    SELECT regiao, sigla_uf, COUNT(DISTINCT id_municipio) AS municipios
    FROM municipios_ibge
    GROUP BY regiao, sigla_uf
)
SELECT regiao, sigla_uf, municipios,
       RANK() OVER (ORDER BY municipios DESC) AS posicao_brasil,
       DENSE_RANK() OVER (PARTITION BY regiao ORDER BY municipios DESC) AS posicao_regiao,
       ROUND(100.0 * municipios / NULLIF(SUM(municipios) OVER (), 0), 2)
           AS participacao_brasil_pct,
       ROUND(100.0 * municipios /
             NULLIF(SUM(municipios) OVER (PARTITION BY regiao), 0), 2)
           AS participacao_regiao_pct
FROM uf
ORDER BY posicao_brasil, sigla_uf;

-- Pergunta: como se posicionam as regiões no total nacional?
WITH regioes AS (
    SELECT regiao, COUNT(DISTINCT id_municipio) AS municipios
    FROM municipios_ibge
    GROUP BY regiao
)
SELECT regiao, municipios,
       RANK() OVER (ORDER BY municipios DESC) AS posicao,
       ROUND(100.0 * municipios / NULLIF(SUM(municipios) OVER (), 0), 2)
           AS participacao_brasil_pct
FROM regioes
ORDER BY posicao, regiao;
