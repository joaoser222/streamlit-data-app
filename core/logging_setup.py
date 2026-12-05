import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from .settings import settings

_CONFIGURED = False

def setup_logging(level: str = "INFO", file_name: str = "app.log") -> None:
    """ Configura o logging global no projeto"""
    global _CONFIGURED
    if _CONFIGURED:
        return

    root = logging.getLogger()
    root.setLevel(level) 
    fmt = logging.Formatter(
        (
            "%(asctime)s.%(msecs)03d | "
            "%(levelname)-8s | "
            "%(name)s | "
            "%(pathname)s:%(lineno)d | "
            "%(funcName)s | "
            "process=%(process)d | "
            "thread=%(threadName)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    root.addHandler(console)

    log_path = settings.logs_dir / file_name

    file_handler = RotatingFileHandler(log_path, maxBytes=5_000_000, backupCount=3, encoding="utf-8")
    file_handler.setFormatter(fmt)
    root.addHandler(file_handler)

    _CONFIGURED = True