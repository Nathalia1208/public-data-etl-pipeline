# Reprodutibilidade local — Etapa 04.2

[Central](../index.md) · [Roadmap](../01-planejamento/roadmap.md) · [Testes](testes-e-validacao.md) · [Fontes](../03-dados/fontes-de-dados.md)

## Escopo e evidência

Em 2026-12-01, `./.venv` principal no Windows: **Python 3.13.7**, `pip check`: `No broken requirements found.`. A Etapa 04.2 fixou quatro dependências diretas em [`requirements.txt`](../../requirements.txt) e sete transitivas em [`constraints.txt`](../../constraints.txt), sem instalar ou alterar pacotes da `.venv` principal. Criou uma `.venv` **temporária separada fora do repositório**, com o Python 3.13 da `.venv` principal, instalou via `-r ... -c ...`, comparou versões, confirmou imports/pip check e passou em **24 testes offline, 0 falhas**. A pasta temporária específica foi removida após a verificação; não contém artefatos do pipeline. Nenhuma API de dados nem ETL foram executados.

| Papel | Distribuição | Versão na `.venv` principal e na instalação limpa Windows |
| --- | --- | --- |
| Direta: transformação | pandas | 3.1.2 |
| Direta: HTTP | requests | 2.34.2 |
| Direta: banco/SQL e exportação | duckdb | 2.0.1 |
| Direta: ambiente/formato Parquet, versão registrada na execução | pyarrow | 26.0.1 |
| Transitiva: pandas | numpy | 2.5.5 |
| Transitiva: pandas | python-dateutil | 4.0.0 |
| Transitiva: pandas/dateutil neste Windows | tzdata | 2026.6 |
| Transitiva: requests | certifi | 2026.11.20 |
| Transitiva: requests | charset-normalizer | 3.5.3 |
| Transitiva: requests | idna | 3.20 |
| Transitiva: requests | urllib3 | 2.8.0 |

`pip` 25.2 está presente nos dois ambientes como **ferramenta de instalação**, não em `requirements.txt` nem `constraints.txt`. Comparação de `pip list --format=freeze`: as onze bibliotecas da aplicação e a versão de pip coincidiram. Os quatro imports retornaram as versões esperadas. O `pip install` utilizou pacotes em cache conforme a saída do instalador; isso não demonstra disponibilidade futura de pacotes/rodas no índice.

**Diferenças conceituais:** *dependência direta* é escolhida explicitamente pelo projeto; *transitiva* é exigida por uma direta. `requirements.txt` pede **instalação** das quatro diretas fixadas. `constraints.txt` **limita a versão** das transitivas durante a resolução, mas sozinho não solicita sua instalação. Um pin controla a resolução de versões, não congela sistema operacional, ABI, disponibilidade de wheels nem as fontes externas. **Atualização posterior:** instalação, `pip check` e 41 testes offline foram aprovados no CI Ubuntu; isso não valida ETL real Linux nem instalação multiplataforma em qualquer versão, e `tzdata` pode ser resolvido conforme marcadores de plataforma.

## Comandos de reprodução (raiz do repositório)

PowerShell/Windows, **validado** com Python 3.13.7:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt
.\.venv\Scripts\python.exe -m pip list --format=freeze
.\.venv\Scripts\python.exe -c "import pandas, requests, duckdb, pyarrow; print(pandas.__version__, requests.__version__, duckdb.__version__, pyarrow.__version__)"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

Linux, **instruções de execução manual real ainda não testadas** (somente instalação e testes offline executados no CI):

```bash
python3.13 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt -c constraints.txt
./.venv/bin/python -m pip check
./.venv/bin/python -B -m unittest discover -s tests -v
```

Os testes usam entradas sintéticas, HTTP simulado e pastas/bancos temporários. **Limite observado:** durante a verificação 04.2 a ordem de imports criou `logs/pipeline.log` vazio na raiz; o arquivo criado foi removido e o isolamento do logger ficou para a Etapa 04.3. Nenhum ETL ou chamada às APIs ocorreu. A coleta autorizada anteriormente está descrita em [relatório isolado](../03-dados/validacao-siafi-2026-12-01.md), **não** é parte da instalação/teste. `python -m src.main` não é entrada suportada; usar `python src/main.py` **somente quando autorizada** execução com dados reais e saídas definitivas locais. O lançador `src/run_isolated.py` também acessa as APIs reais e não deve integrar CI offline.

## Fonte complementar e limites

`MUNICIPIOS_COMPLEMENTARES_REF` em `src/config.py` é opcional e seu padrão **não foi alterado**: `main`, potencialmente mutável. Para outra execução real autorizada, a referência fixa verificada foi `975a51d6f2e7a9ee22a734a42ebd624263812f0c`. É uma versão solicitada do **CSV complementar**, não congela IBGE. O JSON Lines da execução guarda URL e SHA-256 do raw; não atribuir o hash dos bytes HTTP recentes à coleta histórica anterior.

```powershell
$env:MUNICIPIOS_COMPLEMENTARES_REF = 'main'
# OU, em outra execução futura:
$env:MUNICIPIOS_COMPLEMENTARES_REF = '975a51d6f2e7a9ee22a734a42ebd624263812f0c'
```

```bash
export MUNICIPIOS_COMPLEMENTARES_REF=main
# OU, em outra execução futura:
export MUNICIPIOS_COMPLEMENTARES_REF=975a51d6f2e7a9ee22a734a42ebd624263812f0c
```

Git: `.gitignore` protege ambientes locais, `.env`, dados, Parquet, bancos, logs, arquivos temporários e chaves; `.gitattributes` indica LF para arquivos de texto de projeto, **sem `git add --renormalize`**. Ignorar não remove arquivos já rastreados; revisar `git ls-files` antes de futura publicação. Arquivos `docs/`, `tests/`, `src/quality.py` e outros ainda não rastreados devem ser incluídos apenas mediante autorização de `git add`/commit. Não há workflow CI criado nesta etapa. O README não atribui licença MIT ao projeto ou ao IBGE; a licença da [fonte complementar](../03-dados/fontes-de-dados.md) não autoriza afirmar licença específica da API IBGE.

**Registro histórico — 04.3:** imports não abrem mais arquivos; logging é configurado explicitamente quando há execução. A suíte passou de 24 para 31 e depois 33 testes offline, incluindo falhas HTTP/I/O, interrupção e duas ordens de imports em subprocessos. `wsl --list --quiet` não listou distribuição utilizável (ajuda exibida, código 1). **Posteriormente**, gerações com `current.json` e lock foram implementadas e testadas com sintéticos, e o CI Ubuntu passou 41 testes offline. ETL real Linux, concorrência distribuída e recuperação após crash **não** foram demonstrados. [Falhas e resultados](testes-e-validacao.md).
