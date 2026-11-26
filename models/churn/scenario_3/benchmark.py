from ..common.experiment import Experiment
from ..common.registry import get_models

from .config import (
    ARTIFACTS_DIR,
    TARGET,
)
from .loader import Scenario3Loader
from .trainer import Scenario3Trainer


class Scenario3Benchmark:

    def run(self):

        datasets = Scenario3Loader().load_datasets()

        experiment = Experiment(
            scenario_name=TARGET,
            trainer=Scenario3Trainer(),
            models=get_models(),
            output_dir=ARTIFACTS_DIR,
        )

        return experiment.run(
            x_train=datasets["train"]["x"],
            y_train=datasets["train"]["y"],
            x_validation=datasets["validation"]["x"],
            y_validation=datasets["validation"]["y"],
        )
