import logging
from pathlib import Path


LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


def get_logger(name: str) -> logging.Logger:

    logger = logging.getLogger(name.upper())

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    # Module log (quality.log, cleaning.log, etc.)
    module_handler = logging.FileHandler(
        LOG_DIR / f"{name}.log"
    )
    module_handler.setFormatter(formatter)

    # Global pipeline log
    pipeline_handler = logging.FileHandler(
        LOG_DIR / "latest.log"
    )
    pipeline_handler.setFormatter(formatter)

    logger.addHandler(module_handler)
    logger.addHandler(pipeline_handler)

    return logger
def log_separator(
    logger: logging.Logger,
) -> None:
    logger.info("=" * 70)
def log_stage_start(
    logger: logging.Logger,
    stage: str,
) -> None:

    log_separator(logger)
    logger.info("STAGE  : %s", stage.upper())
    logger.info("STATUS : STARTED")
    log_separator(logger)
def log_stage_end(
    logger: logging.Logger,
    stage: str,
    duration: float,
    status: str = "SUCCESS",
) -> None:

    log_separator(logger)
    logger.info("STAGE    : %s", stage.upper())
    logger.info("STATUS   : %s", status.upper())
    logger.info("DURATION : %.2f s", duration)
    log_separator(logger)
    