"""
Central logging setup for the Mental Health Chatbot backend.

- UTF-8 everywhere so emoji log messages never raise UnicodeEncodeError
  (which previously produced the "--- Logging error ---" traceback spam on Windows).
- Idempotent: safe to call multiple times (uvicorn reload re-executes main.py),
  so handlers are never attached twice and lines are never duplicated.
"""

import logging
import os
import sys
from logging.handlers import RotatingFileHandler

LOGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
MAIN_LOG_FILE = os.path.join(LOGS_DIR, "app.log")
QUERY_LOG_FILE = os.path.join(LOGS_DIR, "queries.log")

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Third-party loggers that are too chatty at INFO level
NOISY_LOGGERS = ("httpx", "httpcore", "openai")

_configured = False


def _force_utf8_streams() -> None:
    """Make console streams UTF-8 so emojis don't crash on Windows (cp1252)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            # Stream doesn't support reconfigure (e.g. already wrapped) - ignore
            pass


def setup_logging() -> None:
    """Configure root + query loggers exactly once per process."""
    global _configured
    if _configured:
        return

    os.makedirs(LOGS_DIR, exist_ok=True)
    _force_utf8_streams()

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Console handler (INFO level)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # Main app log file (all logs)
    app_file_handler = RotatingFileHandler(
        MAIN_LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    app_file_handler.setLevel(logging.DEBUG)
    app_file_handler.setFormatter(formatter)
    root_logger.addHandler(app_file_handler)

    # Query-specific log file (detailed pipeline trace)
    query_file_handler = RotatingFileHandler(
        QUERY_LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    query_file_handler.setLevel(logging.DEBUG)
    query_file_handler.setFormatter(formatter)
    logging.getLogger("query").addHandler(query_file_handler)

    # Silence noisy third-party INFO logs (warnings/errors still shown)
    for name in NOISY_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)

    # Presidio warns at startup about every non-English recognizer it skips
    # (es/it/pl...). Harmless - only show real errors.
    logging.getLogger("presidio-analyzer").setLevel(logging.ERROR)

    _configured = True
