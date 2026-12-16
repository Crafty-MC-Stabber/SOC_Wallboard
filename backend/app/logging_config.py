"""
Structured logging configuration with secret redaction.
"""

import logging
import logging.config
import re


class SecretRedactingFormatter(logging.Formatter):
    """Custom formatter that redacts sensitive information from logs."""

    SECRETS_PATTERNS = [
        r"(?i)(api[_-]?key|token|password|secret|authorization|auth)\s*[:=]\s*([^\s,}]+)",
        r"(?i)bearer\s+([^\s]+)",
    ]

    def format(self, record: logging.LogRecord) -> str:
        """Format log record with secret redaction."""
        message = super().format(record)
        return self._redact_secrets(message)

    @staticmethod
    def _redact_secrets(text: str) -> str:
        """Redact sensitive data from text."""
        for pattern in SecretRedactingFormatter.SECRETS_PATTERNS:
            text = re.sub(pattern, r"\1=***REDACTED***", text, flags=re.IGNORECASE)
        return text


def setup_logging(log_level: str = "INFO") -> None:
    """Configure structured logging with secret redaction."""
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                },
                "detailed": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s",
                },
                "redacting": {
                    "()": SecretRedactingFormatter,
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "level": log_level,
                    "formatter": "redacting",
                    "stream": "ext://sys.stdout",
                },
            },
            "root": {
                "level": log_level,
                "handlers": ["console"],
            },
        }
    )
