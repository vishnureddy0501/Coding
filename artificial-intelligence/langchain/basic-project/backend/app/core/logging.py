"""Small logging helpers that keep request diagnostics consistent."""

import logging


def configure_logging(level: str) -> None:
    """Configure process-wide logs without exposing chat message contents."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        force=True,
    )

