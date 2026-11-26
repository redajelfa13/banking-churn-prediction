import subprocess
import sys

import psutil

from simulator.run import main as simulator_main

from src.ingestion.run import main as ingestion_pipeline
from src.cleaning.run import main as cleaning_pipeline
from src.quality.run import main as quality_pipeline
from src.splitter.run import main as splitter_pipeline
from src.business_rules.run import main as business_rules_pipeline
from src.features.run import main as features_pipeline
from src.utils.pipeline import PipelineStage
from src.utils.logger import get_logger
from scenario_engine.run import main as scenario_engine_pipeline
from models.churn.run import main as models_pipeline
from explainability.run import main as explainability_pipeline
from inference.predictor import main as inference_pipeline
from mlops.run import main as mlops_pipeline


logger = get_logger("pipeline")


def log_memory(stage: str) -> None:
    ram = psutil.virtual_memory()

    logger.info(
        "MEMORY | %-15s | %.2f GB / %.2f GB (%.1f%%)",
        stage,
        ram.used / (1024 ** 3),
        ram.total / (1024 ** 3),
        ram.percent,
    )


def launch_dashboard() -> None:
    print("\nLaunching dashboard...")

    subprocess.Popen(
        [
            sys.executable,
            "-m",
            "dashboard.app",
        ]
    )

    print("Dashboard launched ✓")


def run_pipeline():

    print("Starting Banking AI Pipeline...\n")

    try:

        with PipelineStage(logger, "Simulator"):
            summary = simulator_main()

        logger.info(
            "Simulator summary: %s",
            summary,
        )

        log_memory("After Simulator Cleanup")

        print("\nRunning ingestion...")
        ingestion_pipeline()
        print("Ingestion completed ✓")

        print("\nRunning quality checks...")
        quality_pipeline()
        print("Quality checks completed ✓")

        print("\nRunning splitting...")
        splitter_pipeline()
        print("Splitting completed ✓")

        print("\nRunning cleaning...")
        cleaned_data = cleaning_pipeline()
        print("Cleaning completed ✓")

        print("\nRunning business rules...")
        business_rules_pipeline()
        print("Business Rules completed ✓")

        print("\nRunning scenario engine...")
        scenario_engine_pipeline()
        print("Scenario Engine completed ✓")

        print("\nRunning feature engineering...")
        features_pipeline()
        print("Feature Engineering completed ✓")

        print("\nRunning model training...")
        with PipelineStage(logger, "Models"):
            models_pipeline()
        print("Model Training completed ✓")

        print("\nRunning explainability...")
        with PipelineStage(logger, "Explainability"):
            explainability_pipeline()
        print("Explainability completed ✓")

        print("\nRunning inference...")
        with PipelineStage(logger, "Inference"):
            inference_pipeline()
        print("Inference completed ✓")

        print("\nRunning MLOps...")
        with PipelineStage(logger, "MLOps"):
            mlops_pipeline()
        print("MLOps completed ✓")

        print("\nFULL MLOPS PIPELINE FINISHED SUCCESSFULLY ✓")

        launch_dashboard()

    except Exception as e:
        logger.exception(
            "Pipeline crashed: %s",
            e,
        )
        raise


if __name__ == "__main__":
    run_pipeline()
