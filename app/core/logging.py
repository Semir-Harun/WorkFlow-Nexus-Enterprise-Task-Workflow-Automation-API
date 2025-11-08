from loguru import logger
import sys
import os

# Configure logger: console JSON for container logs + rotating file for local dev
logger.remove()

log_level = os.getenv("LOG_LEVEL", "INFO")
serialize = os.getenv("LOG_JSON", "true").lower() == "true"

# Stdout sink (serialized by default for structured logs)
logger.add(
    sys.stdout,
    level=log_level,
    serialize=serialize,
    backtrace=False,
    diagnose=False,
)

# Local file sink (non-serialized), only if running in a dev-like env
if os.getenv("ENABLE_FILE_LOG", "true").lower() == "true":
    logger.add(
        "logs/workflow_nexus.log",
        rotation="10 MB",
        retention="1 week",
        level=log_level,
        serialize=False,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )