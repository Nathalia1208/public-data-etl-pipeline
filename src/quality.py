"""Contratos mínimos das duas fontes municipais, sem deduplicação implícita."""

import json
import re
from numbers import Integral
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


COLUNAS_IBGE = (
    "id_municipio", "municipio", "regiao_imediata",
    "regiao_intermediaria", "uf", "sigla_uf", "regiao",
)
COLUNAS_COMPLEMENTARES = (
    "id_municipio", "municipio_complementar", "capital", "codigo_uf",
    "siafi_id", "ddd", "fuso_horario",
)
GEOGRAFIA_OBRIGATORIA = ("municipio", "uf", "sigla_uf", "regiao")
LIMITE_BIGINT = 2**63 - 1


class QualityError(ValueError):
    """Falha crítica com dados de diagnóstico e métricas parciais."""

    def __init__(self, mensagem: str, detalhes: dict | None = None):
        super().__init__(mensagem)
        self.detalhes = detalhes or {}


def validar_colunas(dataframe: pd.DataFrame, colunas: tuple[str, ...], nome: str) -> None:
    ausentes = [coluna for coluna in colunas if coluna not in dataframe.columns]
    if ausentes:
        raise QualityError(f"{nome}: colunas obrigatórias ausentes: {ausentes}",
                           {"colunas_ausentes": ausentes})


def _id_valido(valor: object) -> bool:
    if valor is None or valor is pd.NA or isinstance(valor, bool):
        return False
    if isinstance(valor, Integral):
        return 0 < int(valor) <= LIMITE_BIGINT
    if isinstance(valor, str):
        return bool(re.fullmatch(r"[0-9]+", valor)) and 0 < int(valor) <= LIMITE_BIGINT
    return False


def validar_municipios(
    dataframe: pd.DataFrame, nome: str, *, ibge: bool, metricas: dict | None = None,
) -> pd.DataFrame:
    """Valida schema, chave e geografia; devolve cópia com ID Int64.

    Não impõe domínio ou nulidade a atributos complementares ainda não
    inspecionados. A coluna de chave deve ser lida sem inferência numérica.
    """
    info = metricas if metricas is not None else {}
    info["registros"] = len(dataframe)
    if dataframe.empty:
        raise QualityError(f"{nome}: fonte vazia", {"registros": 0})
    validar_colunas(dataframe, COLUNAS_IBGE if ibge else COLUNAS_COMPLEMENTARES, nome)

    chave = dataframe["id_municipio"]
    invalidos = ~chave.map(_id_valido)
    info["ids_invalidos"] = int(invalidos.sum())
    if invalidos.any():
        amostra = [{"linha": int(i) + 1, "valor": str(chave.loc[i])}
                   for i in chave.index[invalidos][:5]]
        raise QualityError(f"{nome}: {info['ids_invalidos']} IDs inválidos/nulos",
                           {"ids_invalidos": info["ids_invalidos"], "amostra": amostra})

    resultado = dataframe.copy()
    resultado["id_municipio"] = pd.Series(
        [int(valor) for valor in chave], index=chave.index, dtype="Int64"
    )
    info["ids_distintos"] = int(resultado["id_municipio"].nunique())
    repetidos = resultado["id_municipio"].duplicated(keep=False)
    info["ids_duplicados"] = int(resultado.loc[repetidos, "id_municipio"].nunique())
    info["linhas_duplicadas_excedentes"] = len(resultado) - info["ids_distintos"]
    if repetidos.any():
        raise QualityError(f"{nome}: IDs duplicados impedem publicação",
                           {"ids_duplicados": info["ids_duplicados"],
                            "linhas_duplicadas_excedentes": info["linhas_duplicadas_excedentes"],
                            "amostra_ids": resultado.loc[repetidos, "id_municipio"].unique()[:5].tolist()})

    if ibge:
        faltantes = {}
        for coluna in GEOGRAFIA_OBRIGATORIA:
            serie = resultado[coluna]
            # Strings vazias, só espaços e valores de tipo inesperado não são geografia.
            mascara = serie.map(lambda valor: not isinstance(valor, str) or not valor.strip())
            if mascara.any():
                faltantes[coluna] = {
                    "quantidade": int(mascara.sum()),
                    "amostra_ids": resultado.loc[mascara, "id_municipio"].head(5).tolist(),
                }
        info["campos_geograficos_invalidos"] = {
            coluna: valor["quantidade"] for coluna, valor in faltantes.items()
        }
        if faltantes:
            raise QualityError(f"{nome}: campos geográficos essenciais inválidos",
                               {"campos_geograficos_invalidos": faltantes})
    else:
        info["atributos_complementares_nulos"] = {
            coluna: int(resultado[coluna].isna().sum())
            for coluna in COLUNAS_COMPLEMENTARES if coluna != "id_municipio"
        }
        # Nulo continua permitido; código não nulo deve manter a representação
        # textual da fonte, inclusive zeros iniciais. Nunca preenchê-los aqui.
        codigos = resultado["siafi_id"]
        invalidos_siafi = codigos.map(
            lambda valor: not pd.isna(valor) and (
                not isinstance(valor, str) or re.fullmatch(r"[0-9]{4}", valor) is None
            )
        )
        info["siafi_invalidos"] = int(invalidos_siafi.sum())
        if invalidos_siafi.any():
            raise QualityError(
                f"{nome}: siafi_id deve ter quatro dígitos quando preenchido",
                {"siafi_invalidos": info["siafi_invalidos"],
                 "amostra_ids": resultado.loc[invalidos_siafi, "id_municipio"].head(5).tolist()},
            )
    return resultado


def registrar_execucao(caminho: Path, registro: dict) -> None:
    """Adiciona um objeto por linha; o diretório pode ser substituído nos testes."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(registro, ensure_ascii=False, default=str) + "\n")


def instante_utc() -> str:
    return datetime.now(timezone.utc).isoformat()
