# Inventário das 50 medidas DAX do PBIP local

[Central](../index.md) · [Dashboard](dashboard.md) · [Modelo](modelo-power-bi.md) · [Templates públicos 06.1](../../powerbi/medidas.dax)

Inventário **estrutural** da auditoria 07.1: 17 medidas em `_Medidas` e 33 em `_MedidasV2`. Nomes e funções são descritos aqui; as fórmulas completas da V2 e o PBIP permanecem privados. O sufixo `(%)` indica proporções (formatação percentual), **não** números históricos fixos. Os testes sintéticos cobrem cenários selecionados, não as 50 medidas em todos os filtros. As colunas calculadas de busca e status **não** estão incluídas nas 50.

## Base — 17 medidas

| Medida (nome no modelo) | Função |
| --- | --- |
| `Municipios` | IDs municipais distintos no contexto. |
| `Com complemento` | IDs com chave correspondente na fonte complementar. |
| `Sem complemento` | Diferença entre IDs do universo IBGE e IDs com match. |
| `Cobertura (%)` | Matches divididos pelo total de municípios do contexto. |
| `Marcador capital 1` | IDs cujo atributo complementar `capital` tem valor 1; não valida semântica oficial. |
| `DDDs distintos` | Quantidade de códigos DDD não nulos distintos. |
| `Fusos distintos` | Quantidade de fusos não nulos distintos. |
| `Com SIAFI preenchido` | IDs com campo SIAFI preenchido no contexto. |
| `Completude SIAFI (%)` | Preenchimento SIAFI dividido por municípios do contexto; distinguir da versão só para matches. |
| `Nomes comparaveis` | IDs com ambas as grafias passíveis de comparação. |
| `Nomes divergentes` | IDs com diferença ordinal entre nomes comparáveis. |
| `Nomes divergentes (%)` | Divergentes divididos por comparáveis. |
| `Complementares sem IBGE (global)` | Chaves só na fonte complementar, na tabela desconectada, em âmbito global. |
| `Participacao Brasil (%)` | Parte do recorte em relação ao total nacional sem filtros da tabela. |
| `Participacao regiao (%)` | Parte do contexto em relação às regiões atuais. |
| `Ranking UF (selecao)` | Posição da UF no universo selecionado; requer UF única no contexto. |
| `Excedentes no modelo` | Linhas em `Municipios` além dos IDs distintos, diagnóstico de duplicação. |

## V2 — território, cadastro e qualidade (21 medidas)

| Medida (nome no modelo) | Função |
| --- | --- |
| `UFs no recorte` | UFs distintas visíveis. |
| `Regioes no recorte` | Regiões distintas visíveis. |
| `Participacao regional no recorte (%)` | Participação no contexto regional selecionado. |
| `Concentracao Top 5 UFs (%)` | Fração dos municípios nas cinco UFs com maior volume no recorte. |
| `Media municipios por UF` | Média de municípios por UF do recorte. |
| `Regioes intermediarias` | Combinações distintas UF + região intermediária. |
| `Regioes imediatas` | Combinações distintas UF + região intermediária + imediata. |
| `Municipios com DDD` | IDs com DDD informado. |
| `Media municipios por DDD` | Média no universo de DDDs avaliáveis do recorte. |
| `Participacao por fuso no recorte (%)` | Parte correspondente ao fuso no contexto selecionado. |
| `SIAFI com zero inicial` | IDs com match e SIAFI textual começando em zero. |
| `SIAFI preenchido nos matches` | IDs com match e código preenchido. |
| `Completude SIAFI nos matches (%)` | Preenchidos divididos por IDs com match. |
| `Nomes concordantes` | IDs comparáveis com grafia ordinal igual. |
| `Concordancia nomes (%)` | Concordantes divididos pelos comparáveis. |
| `Taxa divergencias UF (%)` | Divergências divididas pelos comparáveis na UF, removendo filtros da flag/status de grafia. |
| `Nome complementar ausente` | IDs com match e nome complementar vazio/nulo; sem avaliáveis retorna ausência de resultado. |
| `SIAFI ausente` | IDs com match sem código preenchido; sem avaliáveis retorna ausência de resultado. |
| `DDD ausente` | IDs com match sem DDD; sem avaliáveis retorna ausência de resultado. |
| `Fuso ausente` | IDs com match sem fuso preenchido; sem avaliáveis retorna ausência de resultado. |
| `Capital ausente` | IDs com match sem marcador de capital; sem avaliáveis retorna ausência de resultado. |

## V2 — narrativas, HTML e perfil (12 medidas)

| Medida (nome no modelo) | Função |
| --- | --- |
| `Insight executivo` | Texto dinâmico de volume, UFs e cobertura. |
| `Insight geografico` | Texto dinâmico sobre recorte e hierarquias geográficas. |
| `Insight cadastral` | Texto dinâmico de completude SIAFI e perfil cadastral. |
| `Insight qualidade` | Texto dinâmico de comparação de nomes e cobertura. |
| `Insight municipal` | Texto contextual de um ID municipal; trata recorte sem município único. |
| `HTML executivo` | Card HTML da visão executiva, ligado ao insight e KPIs. |
| `HTML geografico` | Card HTML da página geográfica. |
| `HTML cadastral` | Card HTML da página cadastral. |
| `HTML qualidade` | Card HTML da página de qualidade. |
| `HTML municipal` | Card HTML do explorador municipal; exige contexto de ID único para detalhes. |
| `Com complemento (Sim/Não)` | Rótulo de match por chave para um município selecionado. |
| `Grafia divergente (Sim/Não)` | Rótulo de divergência ordinal ou não comparável para um município selecionado. |

**Leitura crítica:** cobertura é por chave, `SIAFI` é código textual (zeros preservados), nulo não é zero, e divergência ordinal não é julgamento oficial do nome. `Complementares sem IBGE (global)` não acompanha filtros em `Municipios` porque a tabela de controle é desconectada. Totais de uma coleta anterior não são valores codificados nas fórmulas. Para denominadores e evidência histórica, ver [indicadores](perguntas-e-indicadores.md) e [guia 06.1](guia-modelagem-06-1.md).
