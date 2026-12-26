"""
Structured Logging Service for the SI Toolkit.

Provides dedicated loggers for:
- Application events (app)
- Engineering algorithm calculations (engineering)
- Errors and exceptions (error)
"""

import logging
from pathlib import Path
from typing import Optional


class SILoggerService:
    """
    Centralized logging service managing dedicated loggers for application,
    engineering, and error events.
    """

    def __init__(self, log_dir: Optional[Path] = None):
        if log_dir is None:
            log_dir = Path.home() / ".si_toolkit" / "logs"

        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.app_logger = self._setup_logger("si_app", self.log_dir / "app.log")
        self.engineering_logger = self._setup_logger("si_engineering", self.log_dir / "engineering.log")
        self.error_logger = self._setup_logger("si_error", self.log_dir / "error.log")

    def _setup_logger(self, name: str, log_file: Path, level: int = logging.INFO) -> logging.Logger:
        logger = logging.getLogger(name)
        logger.setLevel(level)
        logger.propagate = False

        if not logger.handlers:
            formatter = logging.Formatter(
                "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )

            # File handler
            fh = logging.FileHandler(log_file, encoding="utf-8")
            fh.setLevel(level)
            fh.setFormatter(formatter)
            logger.addHandler(fh)

            # Console handler
            ch = logging.StreamHandler()
            ch.setLevel(level)
            ch.setFormatter(formatter)
            logger.addHandler(ch)

        return logger

    def log_app(self, message: str, level: int = logging.INFO) -> None:
        self.app_logger.log(level, message)

    def log_engineering(self, message: str, level: int = logging.INFO) -> None:
        self.engineering_logger.log(level, message)

    def log_error(self, message: str, exc: Optional[Exception] = None) -> None:
        if exc:
            self.error_logger.error(f"{message}: {exc}", exc_info=True)
        else:
            self.error_logger.error(message)


# Global logger instance
logger_service = SILoggerService()
