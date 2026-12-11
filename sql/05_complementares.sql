-- Marcador 0/1 conforme a fonte; não atribuir significado externo sem documentação.
SELECT capital, COUNT(*) AS municipios
FROM municipios_complementares
GROUP BY capital
ORDER BY capital;

-- DDD e fuso da fonte complementar; NULL forma grupo próprio quando presente.
SELECT ddd, COUNT(*) AS municipios
FROM municipios_complementares
GROUP BY ddd
ORDER BY ddd;

SELECT fuso_horario, COUNT(*) AS municipios
FROM municipios_complementares
GROUP BY fuso_horario
ORDER BY fuso_horario;
