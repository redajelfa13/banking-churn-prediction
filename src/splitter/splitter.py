import pandas as pd
from sklearn.model_selection import train_test_split

from src.splitter.context import SplitContext


class DataSplitter:
    """
    Splits banking datasets into train, validation and test sets
    based on customer IDs.
    """

    def __init__(
        self,
        train_size=0.70,
        validation_size=0.15,
        test_size=0.15,
        random_state=42,
    ):
        if abs(train_size + validation_size + test_size - 1.0) > 1e-9:
            raise ValueError(
                "train_size + validation_size + test_size must equal 1.0"
            )

        self.train_size = train_size
        self.validation_size = validation_size
        self.test_size = test_size
        self.random_state = random_state

    def split(self, context):

        train_ids, validation_ids, test_ids = self._split_customer_ids(
            context.clients["id_client"]
        )

        return {
            "train": self._build_context(
                context,
                train_ids,
                "train",
            ),
            "validation": self._build_context(
                context,
                validation_ids,
                "validation",
            ),
            "test": self._build_context(
                context,
                test_ids,
                "test",
            ),
        }

    def _split_customer_ids(self, customer_ids):

        customer_ids = customer_ids.drop_duplicates()

        train_ids, temp_ids = train_test_split(
            customer_ids,
            train_size=self.train_size,
            random_state=self.random_state,
            shuffle=True,
        )

        validation_ratio = (
            self.validation_size
            / (self.validation_size + self.test_size)
        )

        validation_ids, test_ids = train_test_split(
            temp_ids,
            train_size=validation_ratio,
            random_state=self.random_state,
            shuffle=True,
        )

        return train_ids, validation_ids, test_ids

    def _filter_dataset(self, dataframe, customer_ids):

        if dataframe is None:
            return None

        return dataframe[
            dataframe["id_client"].isin(customer_ids)
        ]

    def _build_context(self, context, customer_ids, split_name):

        return SplitContext(
            split_name=split_name,
            clients=self._filter_dataset(
                context.clients,
                customer_ids,
            ),
            accounts=self._filter_dataset(
                context.accounts,
                customer_ids,
            ),
            balances=self._filter_dataset(
                context.balances,
                customer_ids,
            ),
            transactions_clients=self._filter_dataset(
                context.transactions_clients,
                customer_ids,
            ),
            transactions_monetique=self._filter_dataset(
                context.transactions_monetique,
                customer_ids,
            ),
            credits=self._filter_dataset(
                context.credits,
                customer_ids,
            ),
            credits_avec_libelle=self._filter_dataset(
                context.credits_avec_libelle,
                customer_ids,
            ),
            pnb=self._filter_dataset(
                context.pnb,
                customer_ids,
            ),
        )
