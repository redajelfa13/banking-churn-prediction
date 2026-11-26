import time
import logging
import psutil

from .logger import (
    log_stage_start,
    log_stage_end,
)


class PipelineStage:

    def __init__(
        self,
        logger: logging.Logger,
        stage: str,
    ) -> None:

        self.logger = logger
        self.stage = stage
        self.start = 0.0
    def memory(self) -> None:

        ram = psutil.virtual_memory()

        self.logger.info(
            "MEMORY | %.2f GB / %.2f GB (%.1f%%)",
            ram.used / (1024 ** 3),
            ram.total / (1024 ** 3),
            ram.percent,
        )
    def __enter__(self):

        log_stage_start(
            self.logger,
            self.stage,
        )

        self.start = time.perf_counter()

        return self

    def __exit__(
        self,
        exc_type,
        exc,
        tb,
    ):

        duration = (
            time.perf_counter()
            - self.start
        )

        status = (
            "FAILED"
            if exc_type
            else "SUCCESS"
        )
        if exc is not None:
            self.logger.exception(
                "Stage '%s' failed.",
                self.stage,
            )
        log_stage_end(
            self.logger,
            self.stage,
            duration,
            status,
        )

        return False