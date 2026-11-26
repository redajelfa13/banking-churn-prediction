from ..common.experiment import Experiment
from ..common.registry import get_models

from .config import (
    ARTIFACTS_DIR,
    TARGET,
)
from .loader import Scenario2Loader
from .trainer import Scenario2Trainer


class Scenario2Benchmark:

    def run(self):

        datasets = Scenario2Loader().load_datasets()

        experiment = Experiment(
            scenario_name=TARGET,
            trainer=Scenario2Trainer(),
            models=get_models(),
            output_dir=ARTIFACTS_DIR,
        )

        return experiment.run(
            x_train=datasets["train"]["x"],
            y_train=datasets["train"]["y"],
            x_validation=datasets["validation"]["x"],
            y_validation=datasets["validation"]["y"],
        )
