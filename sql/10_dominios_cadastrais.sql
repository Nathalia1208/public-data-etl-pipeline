-- Pergunta: há valores inesperados em campos cadastrais da complementar?
-- São checagens de plausibilidade/documentação, não uma lista oficial de códigos.
SELECT COUNT(*) AS registros,
       COUNT(*) FILTER (WHERE capital IS NULL) AS capital_nulo,
       COUNT(*) FILTER (WHERE capital IS NOT NULL AND capital NOT IN (0, 1))
           AS capital_fora_0_1,
       COUNT(*) FILTER (WHERE ddd IS NULL) AS ddd_nulo,
       COUNT(*) FILTER (WHERE ddd IS NOT NULL AND (ddd < 11 OR ddd > 99))
           AS ddd_fora_faixa_exploratoria,
       COUNT(DISTINCT ddd) AS ddds_distintos,
       COUNT(*) FILTER (WHERE siafi_id IS NULL) AS siafi_nulo,
       COUNT(*) FILTER (WHERE siafi_id IS NOT NULL AND
                              NOT REGEXP_FULL_MATCH(siafi_id, '[0-9]{4}'))
           AS siafi_formato_invalido,
       COUNT(*) FILTER (WHERE siafi_id IS NOT NULL AND siafi_id LIKE '0%')
           AS siafi_com_zero_inicial,
       COUNT(*) FILTER (WHERE fuso_horario IS NULL OR TRIM(fuso_horario) = '')
           AS fuso_ausente,
       COUNT(*) FILTER (WHERE fuso_horario IS NOT NULL AND
                              TRIM(fuso_horario) <> '' AND
                              (fuso_horario <> TRIM(fuso_horario) OR
                               STRPOS(fuso_horario, '/') = 0))
           AS fuso_formato_suspeito,
       COUNT(DISTINCT fuso_horario) AS fusos_distintos
FROM municipios_complementares;

-- Conferir frequência de valores SEM afirmar que fuso/DDD/capital estão
-- semanticamente corretos: isso depende de documentação externa da fonte.
SELECT capital, COUNT(*) AS municipios
FROM municipios_complementares
GROUP BY capital
ORDER BY capital;

SELECT fuso_horario, COUNT(*) AS municipios
FROM municipios_complementares
GROUP BY fuso_horario
ORDER BY fuso_horario;
