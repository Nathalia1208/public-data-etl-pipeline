"""Executa o pipeline em data/processed/isolated-runs/, sem saídas definitivas."""

import sys
from uuid import uuid4

import config


def configurar_isolamento(raiz):
    """Redireciona constantes antes que os módulos irmãos sejam importados."""
    config.RAW_PATH = raiz / "raw"
    config.PROCESSED_PATH = raiz / "processed"
    config.CURATED_PATH = raiz / "curated"
    config.LOGS_PATH = raiz / "logs"
    config.LOG_FILE = config.LOGS_PATH / "pipeline.log"
    config.DUCKDB_PATH = raiz / "etl.db"
    config.MUNICIPIOS_IBGE_RAW_PATH = config.RAW_PATH / "municipios_ibge.json"
    config.MUNICIPIOS_COMPLEMENTARES_RAW_PATH = config.RAW_PATH / "municipios_complementares.csv"
    config.MUNICIPIOS_IBGE_PROCESSED_PATH = config.PROCESSED_PATH / "municipios_tratados.csv"
    config.MUNICIPIOS_COMPLEMENTARES_PROCESSED_PATH = (
        config.PROCESSED_PATH / "municipios_complementares_tratados.csv"
    )
    config.MUNICIPIOS_CONSOLIDADOS_PARQUET_PATH = (
        config.CURATED_PATH / "municipios_consolidados"
    )


def main():
    raiz = config.PROCESSED_PATH / "isolated-runs" / str(uuid4())
    configurar_isolamento(raiz)
    # logging_config, extract, transform, load e main importam caminhos de
    # config no import: somente importar após configurar o diretório isolado.
    from main import executar_pipeline

    print(f"Diretório isolado (ignorado pelo Git): {raiz}", flush=True)
    try:
        executar_pipeline(preservar_staging_falha=True, publicar=False)
    except KeyboardInterrupt:
        return 130
    except RuntimeError:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
