import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from config import LOG_FILE, LOG_LEVEL, LOGS_PATH


def configurar_logger(nome: str, arquivo: "Path | None" = None) -> logging.Logger:
    """Configura um logger para terminal e arquivo.

    Args:
        nome: Nome do módulo que utilizará o logger.

    Returns:
        Logger configurado.
    """

    logger = logging.getLogger(nome)

    destino = arquivo or LOG_FILE
    arquivos = [handler for handler in logger.handlers if isinstance(handler, RotatingFileHandler)]
    if len(arquivos) == 1 and len(logger.handlers) == 2 and arquivos[0].baseFilename == str(destino.resolve()):
        return logger
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    nivel_log = getattr(logging, LOG_LEVEL.upper(), logging.INFO)

    logger.setLevel(nivel_log)
    logger.propagate = False

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(nivel_log)
    console_handler.setFormatter(formato)

    destino.parent.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        destino,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(nivel_log)
    file_handler.setFormatter(formato)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
