"""Настройка логирования: консоль и файл."""

import logging
from pathlib import Path

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настроить вывод логов в консоль и файл (режим дозаписи)."""
    logger = logging.getLogger("financecli")
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    formatter = logging.Formatter(LOG_FORMAT)
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, mode="a",
                                           encoding="utf-8")
    except OSError as error:
        logger.warning("Лог-файл недоступен: %s", error)
    else:
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    return logger
