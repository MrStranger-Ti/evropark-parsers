import sys
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import os.path
import configparser


# Main

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent.parent

_config = configparser.ConfigParser()
_config.read(BASE_DIR / "config.ini", encoding="utf-8")


# Logging

os.makedirs(BASE_DIR / "logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    handlers=[
        RotatingFileHandler(
            BASE_DIR / "logs/log",
            mode="a",
            backupCount=5,
            maxBytes=1000000,
            encoding="utf-8",
        )
    ],
    datefmt="%d.%m.%Y-%H:%M:%S",
    format="[%(levelname)s | %(asctime)s | %(module)s:%(lineno)s] %(message)s",
)

log = logging.getLogger(__name__)


# Requests

XML_URL = _config.get("required", "XML_URL")
if not XML_URL:
    log.error("Параметр XML_URL не указан. Установите параметр XML_URL в config.ini")
    raise ValueError("Параметр XML_URL является обязательным")

TIMEOUT = _config.get("optional", "TIMEOUT")
if TIMEOUT.isdigit():
    TIMEOUT = int(TIMEOUT)
else:
    TIMEOUT = 10


# Formatting

PREV_DATA_PATH = BASE_DIR / "prev_data"
os.makedirs(PREV_DATA_PATH, exist_ok=True)


# Excel

TEMPLATE_PATH = BASE_DIR / "templates/template.xlsx"

if not os.path.exists(TEMPLATE_PATH):
    msg = f"Пути {TEMPLATE_PATH!r} не существует."
    log.error(msg)
    raise FileNotFoundError(msg)

RESULT_FILE_NAME = _config.get("optional", "RESULT_FILE_NAME") or "result.xlsx"

RESULT_FILE_DIR = _config.get("optional", "RESULT_FILE_DIR")
RESULT_FILE_DIR = (
    Path(RESULT_FILE_DIR) / RESULT_FILE_NAME
    if RESULT_FILE_DIR
    else BASE_DIR / RESULT_FILE_NAME
)

SHEET_NAME = _config.get("optional", "SHEET_NAME") or "Ассортимент"

START_ROW = 5
START_COL = 2
