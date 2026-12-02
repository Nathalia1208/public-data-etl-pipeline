"""Orquestração do ETL com diagnóstico por execução em JSON Lines."""

import os
import logging
from logging.handlers import RotatingFileHandler
import shutil
import sys
from importlib.metadata import version
from contextlib import contextmanager
from pathlib import Path
from tempfile import mkdtemp
from time import perf_counter
from uuid import uuid4

from config import (
    DATA_DIR, IBGE_API_URL, LOGS_PATH, MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH,
    MUNICIPIOS_COMPLEMENTARES_RAW_PATH, MUNICIPIOS_COMPLEMENTARES_URL,
    MUNICIPIOS_IBGE_PROCESSED_PATH, MUNICIPIOS_IBGE_RAW_PATH, PROCESSED_PATH,
)
from extract import extrair_municipios_complementares, extrair_municipios_ibge
from load import carregar_dados
from logging_config import configurar_logger
from quality import QualityError, instante_utc, registrar_execucao
import publication
from transform import transformar_municipios, transformar_municipios_complementares

logger = logging.getLogger(__name__)


@contextmanager
def _staging(pasta_processada: Path, preservar_falha: bool):
    """No modo isolado conserva entradas coletadas em caso de falha."""
    pasta = Path(mkdtemp(prefix="execucao-", dir=pasta_processada))
    try:
        yield pasta
    except BaseException:
        if preservar_falha:
            logger.warning("Evidências de falha preservadas em: %s", pasta)
        else:
            shutil.rmtree(pasta)
        raise
    else:
        shutil.rmtree(pasta)


def _detalhes_erro(erro: BaseException) -> dict:
    atual = erro
    while atual is not None:
        if isinstance(atual, QualityError):
            return atual.detalhes
        atual = atual.__cause__
    return {}


def _novo_registro() -> dict:
    return {
        "id_execucao": str(uuid4()),
        "inicio_utc": instante_utc(),
        "fim_utc": None,
        "duracao_segundos": None,
        "origem": {"ibge": IBGE_API_URL, "complementar": MUNICIPIOS_COMPLEMENTARES_URL},
        "ambiente": {"python": sys.version.split()[0], "dependencias": {
            pacote: version(pacote) for pacote in ("pandas", "requests", "duckdb", "pyarrow")
        }},
        "etapa": "inicio",
        "status": "em_andamento",
        "extracao": {"ibge": {"registros": None},
                     "complementares": {"registros": None}},
        "transformacao": {"ibge": {"registros": None, "ids_distintos": None,
                                     "ids_invalidos": None},
                          "complementares": {"registros": None, "ids_distintos": None,
                                              "ids_invalidos": None}},
        "carga": {"total_municipios_ibge": None,
                  "total_municipios_complementares": None,
                  "total_registros_consolidados": None,
                  "sem_correspondencia": None, "taxa_cobertura": None},
        "alertas": [],
        "erros": [],
    }


def _executar_publicacao() -> Path:
    """Uma geração por execução; a única referência mutável é current.json."""
    inicio = perf_counter()
    registro = _novo_registro()
    pasta = None
    bloqueio = publication.bloqueio(DATA_DIR)
    adquirido = False
    try:
        bloqueio.__enter__()
        adquirido = True
        pasta = publication.criar_geracao(DATA_DIR, registro["id_execucao"])
        for nome in (__name__, "extract", "transform", "load"):
            configurar_logger(nome, pasta / "logs" / "pipeline.log")
        raw_ibge = pasta / "raw" / "municipios_ibge.json"
        raw_comp = pasta / "raw" / "municipios_complementares.csv"
        proc_ibge = pasta / "processed" / "municipios_tratados.csv"
        proc_comp = pasta / "processed" / "municipios_complementares_tratados.csv"
        registro["etapa"] = "extracao"
        extrair_municipios_ibge(raw_ibge, registro["extracao"]["ibge"])
        extrair_municipios_complementares(raw_comp, registro["extracao"]["complementares"])
        registro["etapa"] = "transformacao"
        transformar_municipios(raw_ibge, proc_ibge, registro["transformacao"]["ibge"])
        transformar_municipios_complementares(raw_comp, proc_comp,
                                              registro["transformacao"]["complementares"])
        nulos = registro["transformacao"]["complementares"].get("atributos_complementares_nulos", {})
        if any(nulos.values()):
            registro["alertas"].append({"tipo": "atributos_complementares_nulos", "por_coluna": nulos})
        registro["etapa"] = "carga"
        carregar_dados(proc_ibge, proc_comp, pasta / "etl.db",
                       pasta / "curated" / "municipios_consolidados",
                       registro["carga"], raw_comp)
        for chave in ("sem_correspondencia", "complementares_sem_ibge"):
            if registro["carga"].get(chave):
                registro["alertas"].append({"tipo": chave, "quantidade": registro["carga"][chave]})
        registro["etapa"] = "validacao"
        registro["status"] = "validada"
        registro["fim_utc"] = instante_utc()
        registro["duracao_segundos"] = round(perf_counter() - inicio, 3)
        registrar_execucao(pasta / "logs" / "execucoes.jsonl", registro)
        publication.escrever_manifesto(pasta, registro)
        registro["etapa"] = "publicacao"
        publication.publicar(DATA_DIR, registro["id_execucao"])
        return pasta
    except BaseException as erro:
        if (pasta is not None and registro["etapa"] == "publicacao"
                and publication.referencia_aponta(DATA_DIR, registro["id_execucao"])):
            # Não anexar falha no JSONL/log após a troca: isso invalidaria os
            # hashes do manifesto de uma geração já selecionada.
            raise RuntimeError("current.json já aponta para esta geração; publicação pode estar concluída") from erro
        registro["status"] = "interrompida" if isinstance(erro, KeyboardInterrupt) else "falha"
        registro["erros"].append({"tipo": type(erro).__name__, "mensagem": str(erro),
                                  "detalhes": _detalhes_erro(erro)})
        if pasta is not None:
            if isinstance(erro, KeyboardInterrupt):
                logger.warning("Execução interrompida na etapa %s", registro["etapa"])
            else:
                logger.exception("Falha na geração %s, etapa %s", pasta.name, registro["etapa"])
            registro["fim_utc"] = instante_utc()
            registro["duracao_segundos"] = round(perf_counter() - inicio, 3)
            try:
                registrar_execucao(pasta / "logs" / "execucoes.jsonl", registro)
            except OSError:
                logger.exception("Falha ao registrar erro na geração %s", pasta.name)
        if isinstance(erro, KeyboardInterrupt):
            raise
        raise RuntimeError("Não foi possível publicar a geração") from erro
    finally:
        try:
            if pasta is not None:
                arquivo = (pasta / "logs" / "pipeline.log").resolve()
                for nome in (__name__, "extract", "transform", "load"):
                    configurado = logging.getLogger(nome)
                    if any(isinstance(h, RotatingFileHandler) and
                           Path(h.baseFilename) == arquivo for h in configurado.handlers):
                        for handler in configurado.handlers[:]:
                            configurado.removeHandler(handler)
                            handler.close()
        finally:
            if adquirido:
                bloqueio.__exit__(None, None, None)


def executar_pipeline(preservar_staging_falha: bool = False, *, publicar: bool = True) -> Path | None:
    """Modo normal publica geração; modo isolado mantém saída local sem current.json."""
    if publicar:
        return _executar_publicacao()
    inicio = perf_counter()
    registro = _novo_registro()
    try:
        # Imports não abrem logs; configurar apenas depois de escolher o destino
        # (inclusive em run_isolated) e antes de executar qualquer etapa.
        for nome in (__name__, "extract", "transform", "load"):
            configurar_logger(nome)
        PROCESSED_PATH.mkdir(parents=True, exist_ok=True)
        # O staging está em pasta ignorada pelo Git; saída antiga permanece intacta
        # se uma fonte ou transformação falhar.
        with _staging(PROCESSED_PATH, preservar_staging_falha) as base:
            raw_ibge = base / "municipios_ibge.json"
            raw_comp = base / "municipios_complementares.csv"
            proc_ibge = base / "municipios_tratados.csv"
            proc_comp = base / "municipios_complementares_tratados.csv"

            registro["etapa"] = "extracao"
            extrair_municipios_ibge(raw_ibge, registro["extracao"]["ibge"])
            extrair_municipios_complementares(raw_comp, registro["extracao"]["complementares"])

            registro["etapa"] = "transformacao"
            transformar_municipios(raw_ibge, proc_ibge, registro["transformacao"]["ibge"])
            transformar_municipios_complementares(
                raw_comp, proc_comp, registro["transformacao"]["complementares"]
            )
            nulos = registro["transformacao"]["complementares"].get(
                "atributos_complementares_nulos", {}
            )
            if any(nulos.values()):
                registro["alertas"].append({"tipo": "atributos_complementares_nulos",
                                           "por_coluna": nulos})

            registro["etapa"] = "carga"
            carregar_dados(proc_ibge, proc_comp, metricas=registro["carga"],
                           caminho_raw_complementares=raw_comp)
            for chave in ("sem_correspondencia", "complementares_sem_ibge"):
                if registro["carga"].get(chave):
                    registro["alertas"].append({"tipo": chave,
                                               "quantidade": registro["carga"][chave]})

            # Apenas entradas aprovadas; troca de vários arquivos não é transação.
            registro["etapa"] = "publicacao_entradas"
            for entrada, destino in (
                (raw_ibge, MUNICIPIOS_IBGE_RAW_PATH),
                (raw_comp, MUNICIPIOS_COMPLEMENTARES_RAW_PATH),
                (proc_ibge, MUNICIPIOS_IBGE_PROCESSED_PATH),
                (proc_comp, MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH),
            ):
                destino.parent.mkdir(parents=True, exist_ok=True)
                os.replace(entrada, destino)

        registro["etapa"] = "concluida"
        registro["status"] = "sucesso"
        logger.info("ETL concluído; execução %s", registro["id_execucao"])
    except KeyboardInterrupt:
        registro["status"] = "interrompida"
        registro["erros"].append({"tipo": "KeyboardInterrupt", "mensagem": "Execução interrompida"})
        logger.warning("Execução interrompida")
        raise
    except Exception as erro:
        registro["status"] = "falha"
        registro["erros"].append({"tipo": type(erro).__name__,
                                   "mensagem": str(erro),
                                   "detalhes": _detalhes_erro(erro)})
        logger.exception("ETL interrompido na etapa %s", registro["etapa"])
        raise RuntimeError("Não foi possível concluir o pipeline ETL") from erro
    finally:
        registro["fim_utc"] = instante_utc()
        registro["duracao_segundos"] = round(perf_counter() - inicio, 3)
        try:
            registrar_execucao(LOGS_PATH / "execucoes.jsonl", registro)
        except OSError:
            logger.exception("Falha ao gravar métricas da execução")
            if registro["status"] == "sucesso":
                registro["status"] = "falha"
                raise RuntimeError("Não foi possível registrar as métricas do pipeline")


if __name__ == "__main__":
    try:
        executar_pipeline()
    except KeyboardInterrupt:
        sys.exit(130)
    except RuntimeError:
        sys.exit(1)
    sys.exit(0)
