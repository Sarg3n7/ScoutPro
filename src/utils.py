import logging
import os
import yaml
from logging.handlers import RotatingFileHandler

def get_logger(name: str, log_file: str = "logs/app.log", level=logging.INFO):
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(level)
    fh = RotatingFileHandler(log_file, maxBytes=10_000_000, backupCount=3)
    fmt = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)
    return logger

def load_yaml(path: str):
    with open(path, "r") as f:
        return yaml.safe_load(f)
