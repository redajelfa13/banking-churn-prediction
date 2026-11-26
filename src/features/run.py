import pandas as pd
import time
import threading
import itertools
from pathlib import Path

from .builder import FeatureBuilder
from .filters.market_filter import MarketFilter
from .filters.logger import logger
from .scenario_labels import ScenarioLabelBuilder


class FeaturePipeline:

    def loading_animation(self, message="Processing"):

        stop_event = threading.Event()

        def animate():
            for dots in itertools.cycle([".", "..", "..."]):
                if stop_event.is_set():
                    break

                print(
                    f"\r{message}{dots}",
                    end="",
                    flush=True
                )

                time.sleep(0.5)

        thread = threading.Thread(target=animate)
        thread.start()

        return stop_event, thread


    def __init__(self):

        self.data_dir = Path("outputs/cleaned")
        self.output_dir = Path("outputs/features")

        self.splits = [
            "train",
            "validation",
            "test",
        ]


    def load_data(self, split):

        split_dir = self.data_dir / split

        print(
            f"Loading {split} data from:",
            split_dir
        )

        datasets = {}

        for file in split_dir.glob("*.csv"):

            datasets[file.stem] = pd.read_csv(
                file
            )

        return datasets


    def process_split(self, split):

        datasets = self.load_data(split)

        stop, thread = self.loading_animation(
            f"{split}: Applying market filter"
        )

        datasets = MarketFilter().apply(
            datasets,
            market="PARTICULIERS"
        )

        stop.set()
        thread.join()

        print(
            f"\n{split}: Market filter applied."
        )

        features = FeatureBuilder().build(
            datasets
        )

        labels = ScenarioLabelBuilder().build(
            features[["id_client"]],
            datasets,
        )

        features = features.merge(
            labels[
                [
                    "id_client",
                    "is_churn",
                    "is_churn_inactivity_3_months",
                    "is_churn_relationship_weakening_balance_drop",
                    "is_churn_profitability_loss_pnb_drop",
                ]
            ],
            on="id_client",
            how="left",
        )

        split_output = (
            self.output_dir
            /
            split
        )

        split_output.mkdir(
            parents=True,
            exist_ok=True
        )

        output_file = (
            split_output
            /
            "features.parquet"
        )

        features.to_parquet(
            output_file,
            index=False
        )

        print(
            f"{split}: Features saved to {output_file}"
        )

        return features


    def run(self):

        results = {}

        for split in self.splits:

            logger.info(
                "Processing split: %s",
                split
            )

            results[split] = self.process_split(
                split
            )

        print(
            "\nFeature pipeline completed."
        )

        return results



def main():

    pipeline = FeaturePipeline()

    return pipeline.run()


if __name__ == "__main__":
    main()
