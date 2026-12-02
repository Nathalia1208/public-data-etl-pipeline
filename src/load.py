"""Integração municipal: preflight, carga isolada e publicação verificada."""

import os
import logging
import shutil
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pandas as pd

from config import (
    CURATED_PATH, DUCKDB_PATH, MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH,
    MUNICIPIOS_CONSOLIDADOS_PARQUET_PATH, MUNICIPIOS_IBGE_PROCESSED_PATH,
)
from logging_config import configurar_logger
from quality import COLUNAS_COMPLEMENTARES, COLUNAS_IBGE, QualityError, validar_municipios

logger = logging.getLogger(__name__)


class LoadError(Exception):
    """Falha de carga ou publicação, sem aprovação de saída nova."""


def validar_arquivo_entrada(caminho_arquivo: Path, descricao: str) -> None:
    if not caminho_arquivo.is_file() or caminho_arquivo.stat().st_size == 0:
        raise LoadError(f"Arquivo de {descricao} ausente ou vazio: {caminho_arquivo}")


def converter_caminho_sql(caminho: Path) -> str:
    return caminho.resolve().as_posix().replace("'", "''")


def _comparar_siafi_csv(raw: Path, processed: Path, metricas: dict) -> None:
    """Compara multiconjuntos por chave, sem completar códigos ou perder nulos."""
    from collections import Counter

    def ler(caminho, chave):
        with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            if not {chave, "siafi_id"}.issubset(leitor.fieldnames or []):
                raise QualityError("CSV sem chave ou siafi_id", {"arquivo": str(caminho)})
            return Counter((linha[chave], linha["siafi_id"] or None) for linha in leitor)

    bruto = ler(raw, "codigo_ibge")
    tratado = ler(processed, "id_municipio")
    metricas["siafi_raw_processed_diferencas"] = sum((bruto - tratado).values()) + sum(
        (tratado - bruto).values()
    )
    if metricas["siafi_raw_processed_diferencas"]:
        raise QualityError("siafi_id diverge entre raw e processed", {
            "siafi_raw_processed_diferencas": metricas["siafi_raw_processed_diferencas"]
        })


def _comparar_sql(banco, esquerda: str, direita: str, colunas: str, nome: str, metricas: dict):
    a = banco.execute(f"SELECT COUNT(*) FROM ((SELECT {colunas} FROM {esquerda}) "
                      f"EXCEPT ALL (SELECT {colunas} FROM {direita}))").fetchone()[0]
    b = banco.execute(f"SELECT COUNT(*) FROM ((SELECT {colunas} FROM {direita}) "
                      f"EXCEPT ALL (SELECT {colunas} FROM {esquerda}))").fetchone()[0]
    metricas[f"{nome}_diferencas"] = {"ida": a, "volta": b}
    if a or b:
        raise QualityError(f"Reconciliação {nome} divergente", metricas[f"{nome}_diferencas"])


def validar_tabelas(banco: duckdb.DuckDBPyConnection, metricas: dict,
                   *, consolidado: bool = False) -> None:
    """Revalida grão e atributos críticos após a inferência de tipos do CSV."""
    for tabela, nome in (("municipios_ibge", "ibge"),
                         ("municipios_complementares", "complementares")):
        linhas, distintos, nulos = banco.execute(
            f"SELECT COUNT(*), COUNT(DISTINCT id_municipio), "
            f"COUNT(*) - COUNT(id_municipio) FROM {tabela}"
        ).fetchone()
        metricas[f"total_municipios_{nome}"] = linhas
        metricas[f"ids_distintos_{nome}"] = distintos
        duplicados = banco.execute(
            f"SELECT COUNT(*) FROM (SELECT id_municipio FROM {tabela} "
            "GROUP BY id_municipio HAVING COUNT(*) > 1)"
        ).fetchone()[0]
        metricas[f"duplicados_{nome}"] = duplicados
        if not linhas or nulos or duplicados or linhas != distintos:
            raise QualityError(f"{tabela}: chave ausente ou duplicada após carga",
                               {"tabela": tabela, "linhas": linhas,
                                "ids_distintos": distintos, "ids_nulos": nulos,
                                "ids_duplicados": duplicados})

    invalidos_geo = banco.execute("""
        SELECT COUNT(*) FROM municipios_ibge
        WHERE municipio IS NULL OR TRIM(CAST(municipio AS VARCHAR)) = ''
           OR uf IS NULL OR TRIM(CAST(uf AS VARCHAR)) = ''
           OR sigla_uf IS NULL OR TRIM(CAST(sigla_uf AS VARCHAR)) = ''
           OR regiao IS NULL OR TRIM(CAST(regiao AS VARCHAR)) = ''
    """).fetchone()[0]
    if invalidos_geo:
        raise QualityError("IBGE: geografia essencial inválida no DuckDB",
                            {"campos_geograficos_invalidos": invalidos_geo})
    for tabela in (("municipios_complementares", "municipios_consolidados")
                   if consolidado else ("municipios_complementares",)):
        tipo = banco.execute(f"SELECT typeof(siafi_id) FROM {tabela} LIMIT 1").fetchone()[0]
        metricas[f"tipo_siafi_{tabela}"] = tipo
        if tipo != "VARCHAR":
            raise QualityError(f"{tabela}: siafi_id não é VARCHAR")
        invalidos = banco.execute(
            f"SELECT COUNT(*) FROM {tabela} WHERE siafi_id IS NOT NULL "
            "AND NOT regexp_full_match(siafi_id, '[0-9]{4}')"
        ).fetchone()[0]
        if invalidos:
            raise QualityError(f"{tabela}: siafi_id inválido", {"invalidos": invalidos})


def integrar_municipios(banco: duckdb.DuckDBPyConnection, metricas: dict) -> None:
    """Mantém LEFT JOIN e reprova cardinalidade incompatível com o grão."""
    banco.execute("""
        CREATE OR REPLACE TABLE municipios_consolidados AS
        SELECT i.id_municipio, i.municipio, c.municipio_complementar,
               i.regiao_imediata, i.regiao_intermediaria, i.uf,
               i.sigla_uf, i.regiao, c.capital, c.codigo_uf,
               c.siafi_id, c.ddd, c.fuso_horario
        FROM municipios_ibge AS i
        LEFT JOIN municipios_complementares AS c
          ON i.id_municipio = c.id_municipio
    """)
    linhas, distintos = banco.execute(
        "SELECT COUNT(*), COUNT(DISTINCT id_municipio) FROM municipios_consolidados"
    ).fetchone()
    metricas["total_registros_consolidados"] = linhas
    metricas["ids_distintos_consolidados"] = distintos
    metricas["multiplicacao_linhas"] = linhas - metricas["total_municipios_ibge"]
    if linhas != metricas["total_municipios_ibge"] or linhas != distintos:
        raise QualityError("JOIN multiplicou registros ou violou o grão",
                            {"linhas_ibge": metricas["total_municipios_ibge"],
                             "linhas_consolidadas": linhas, "ids_distintos": distintos})
    comparaveis, iguais, diferentes = banco.execute("""
        SELECT COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL),
               COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL
                 AND i.municipio IS NOT DISTINCT FROM c.municipio_complementar),
               COUNT(*) FILTER (WHERE c.id_municipio IS NOT NULL
                 AND i.municipio IS DISTINCT FROM c.municipio_complementar)
        FROM municipios_ibge i LEFT JOIN municipios_complementares c USING (id_municipio)
    """).fetchone()
    metricas["nomes"] = {
        "comparaveis": comparaveis, "iguais": iguais, "diferentes": diferentes,
        "percentual_divergencia": round(100 * diferentes / comparaveis, 4) if comparaveis else None,
        "sem_correspondencia": linhas - comparaveis,
        "amostra": [dict(zip(("id_municipio", "sigla_uf", "ibge", "complementar"), row))
                   for row in banco.execute("""SELECT i.id_municipio, i.sigla_uf,
                       i.municipio, c.municipio_complementar FROM municipios_ibge i
                       JOIN municipios_complementares c USING (id_municipio)
                       WHERE i.municipio IS DISTINCT FROM c.municipio_complementar
                       ORDER BY i.id_municipio LIMIT 5""").fetchall()],
    }


def _promover(saida: Path, parquet: Path, banco_novo: Path, banco_final: Path,
              diretorio_temporario: Path) -> None:
    """Restaura Parquet anterior se uma troca falhar; não promete atomicidade global."""
    backup_parquet = diretorio_temporario / "parquet_anterior"
    anterior = parquet.exists()
    novo_publicado = False
    try:
        if anterior:
            os.replace(parquet, backup_parquet)
        os.replace(saida, parquet)
        novo_publicado = True
        banco_final.parent.mkdir(parents=True, exist_ok=True)
        os.replace(banco_novo, banco_final)
    except OSError:
        if novo_publicado:
            # Nunca apagar a saída antiga: recuperar diretório anterior quando possível.
            os.replace(parquet, saida)
        if anterior and backup_parquet.exists():
            os.replace(backup_parquet, parquet)
        raise


def carregar_dados(
    caminho_municipios: Path | None = None,
    caminho_complementares: Path | None = None,
    banco_destino: Path | None = None,
    parquet_destino: Path | None = None,
    metricas: dict | None = None,
    caminho_raw_complementares: Path | None = None,
) -> dict[str, int | float]:
    """Valida antes de tocar nas saídas finais; mantém LEFT JOIN do IBGE."""
    caminho_municipios = caminho_municipios or MUNICIPIOS_IBGE_PROCESSED_PATH
    caminho_complementares = caminho_complementares or MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH
    banco_destino = banco_destino or DUCKDB_PATH
    parquet_destino = parquet_destino or MUNICIPIOS_CONSOLIDADOS_PARQUET_PATH
    info = metricas if metricas is not None else {}
    try:
        if caminho_raw_complementares is not None:
            validar_arquivo_entrada(caminho_raw_complementares, "raw complementares")
            _comparar_siafi_csv(caminho_raw_complementares, caminho_complementares, info)
        for caminho, nome, ibge in (
            (caminho_municipios, "ibge", True),
            (caminho_complementares, "complementares", False),
        ):
            validar_arquivo_entrada(caminho, nome)
            # Preserva a grafia da chave antes da validação, sem coerção silenciosa.
            entrada = pd.read_csv(caminho, dtype={"id_municipio": "string", "siafi_id": "string"},
                                  keep_default_na=False, na_values=[""])
            validar_municipios(entrada, nome, ibge=ibge,
                               metricas=info.setdefault(f"preflight_{nome}", {}))

        parquet_destino.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="carga-", dir=parquet_destino.parent) as pasta:
            temporario = Path(pasta)
            banco_novo = temporario / "etl.db"
            if banco_destino.exists():
                shutil.copy2(banco_destino, banco_novo)
            saida = temporario / "municipios_consolidados"
            with duckdb.connect(str(banco_novo)) as banco:
                for tabela, caminho in (
                    ("municipios_ibge", caminho_municipios),
                    ("municipios_complementares", caminho_complementares),
                ):
                    leitura = (f"read_csv_auto('{converter_caminho_sql(caminho)}', "
                               "HEADER = TRUE, types = {'id_municipio': 'VARCHAR'"
                               + (", 'siafi_id': 'VARCHAR'" if tabela == "municipios_complementares" else "")
                               + "})")
                    banco.execute(
                        f"CREATE OR REPLACE TABLE {tabela} AS "
                        "SELECT CAST(id_municipio AS BIGINT) AS id_municipio, "
                        f"* EXCLUDE (id_municipio) FROM {leitura}"
                    ).fetchall()
                validar_tabelas(banco, info)
                # Segunda leitura explícita do arquivo processed; sem inferência de SIAFI.
                origem_sql = (f"(SELECT CAST(id_municipio AS BIGINT) AS id_municipio, siafi_id "
                              f"FROM read_csv_auto('{converter_caminho_sql(caminho_complementares)}', "
                              "HEADER = TRUE, types = {'id_municipio': 'VARCHAR', 'siafi_id': 'VARCHAR'}))")
                _comparar_sql(banco, origem_sql, "municipios_complementares",
                              "id_municipio, siafi_id", "processed_duckdb_siafi", info)
                # Chaves únicas: EXISTS mede correspondência sem multiplicar linhas.
                sem_match = banco.execute("""
                    SELECT COUNT(*) FROM municipios_ibge AS i
                    WHERE NOT EXISTS (SELECT 1 FROM municipios_complementares AS c
                                      WHERE c.id_municipio = i.id_municipio)
                """).fetchone()[0]
                so_complementar = banco.execute("""
                    SELECT COUNT(*) FROM municipios_complementares AS c
                    WHERE NOT EXISTS (SELECT 1 FROM municipios_ibge AS i
                                      WHERE i.id_municipio = c.id_municipio)
                """).fetchone()[0]
                info["sem_correspondencia"] = sem_match
                info["complementares_sem_ibge"] = so_complementar
                info["taxa_cobertura"] = (
                    (info["total_municipios_ibge"] - sem_match) / info["total_municipios_ibge"]
                )
                if sem_match or so_complementar:
                    logger.warning("Sem correspondência: IBGE=%s; complementar=%s",
                                   sem_match, so_complementar)

                integrar_municipios(banco, info)
                validar_tabelas(banco, info, consolidado=True)
                _comparar_sql(banco, "municipios_consolidados", "municipios_ibge",
                              "id_municipio", "ibge_consolidado_ids", info)
                _comparar_sql(banco, "(SELECT i.id_municipio, c.siafi_id FROM municipios_ibge i "
                              "LEFT JOIN municipios_complementares c USING (id_municipio))",
                              "municipios_consolidados", "id_municipio, siafi_id",
                              "join_consolidado_siafi", info)
                linhas = info["total_registros_consolidados"]
                distintos = info["ids_distintos_consolidados"]

                banco.execute(
                    f"COPY municipios_consolidados TO '{converter_caminho_sql(saida)}' "
                    "(FORMAT PARQUET, PARTITION_BY (sigla_uf))"
                )
                arquivos = list(saida.rglob("*.parquet"))
                if not arquivos:
                    raise QualityError("Exportação Parquet não gerou arquivos")
                leitor_parquet = (
                    f"read_parquet('{converter_caminho_sql(saida)}/**/*.parquet', "
                    "hive_partitioning = true)"
                )
                contagem, ids_parquet = banco.execute(
                    f"SELECT COUNT(*), COUNT(DISTINCT id_municipio) FROM {leitor_parquet}"
                ).fetchone()
                if (contagem, ids_parquet) != (linhas, distintos):
                    raise QualityError("Parquet divergente da tabela consolidada",
                                       {"linhas_parquet": contagem, "ids_parquet": ids_parquet})
                colunas_parquet = {linha[0] for linha in banco.execute(
                    f"DESCRIBE SELECT * FROM {leitor_parquet}"
                ).fetchall()}
                if colunas_parquet != set(COLUNAS_IBGE + COLUNAS_COMPLEMENTARES):
                    raise QualityError("Schema do Parquet divergente da tabela consolidada",
                                        {"colunas_parquet": sorted(colunas_parquet)})
                tipo_parquet = banco.execute(
                    f"SELECT typeof(siafi_id) FROM {leitor_parquet} LIMIT 1"
                ).fetchone()[0]
                info["tipo_siafi_parquet"] = tipo_parquet
                if tipo_parquet != "VARCHAR":
                    raise QualityError("Parquet: siafi_id não é VARCHAR")
                colunas = ", ".join(COLUNAS_IBGE + tuple(
                    coluna for coluna in COLUNAS_COMPLEMENTARES if coluna != "id_municipio"))
                _comparar_sql(banco, "municipios_consolidados", leitor_parquet,
                              colunas, "duckdb_parquet", info)
                info["arquivos_parquet"] = len(arquivos)
                info["particoes_parquet"] = len({p.parent.name for p in arquivos})

            _promover(saida, parquet_destino, banco_novo, banco_destino, temporario)
            logger.info("Carga verificada: %s linhas; cobertura %.4f", linhas, info["taxa_cobertura"])
            return info
    except (duckdb.Error, OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as erro:
        logger.exception("Falha na carga ou publicação")
        raise LoadError("Falha ao carregar/publicar dados; verifique o diagnóstico") from erro


if __name__ == "__main__":
    configurar_logger(__name__)
    carregar_dados()
