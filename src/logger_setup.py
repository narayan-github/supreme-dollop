"""
src/logger_setup.py — Shared logger for the banking pipeline.
"""
import logging
import os

os.makedirs("output", exist_ok=True)


def get_logger(name: str) -> logging.Logger:
    """Return a logger writing to both console and output/pipeline.log."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s — %(message)s")
        fh = logging.FileHandler("output/pipeline.log")
        fh.setFormatter(fmt)
        logger.addHandler(fh)
        ch = logging.StreamHandler()
        ch.setFormatter(fmt)
        logger.addHandler(ch)
    return logger
