from collections.abc import Mapping

import pandas as pd

from .logger import logger


class MarketFilter:

    def apply(
        self,
        datasets: Mapping[str, pd.DataFrame],
        market: str,
    ) -> dict[str, pd.DataFrame]:


        datasets = dict(datasets)
        row_counts = {}

        logger.info("=" * 50)
        logger.info("Market filtering started")
        logger.info("Selected market: %s", market)

        clients_before = len(datasets["clients"])

        clients = datasets["clients"]

        clients = clients[
            clients["id_marche"] == market
        ]

        client_ids = set(
            clients["id_client"]
        )

        datasets["clients"] = clients

        logger.info(
            "Clients: %s -> %s",
            clients_before,
            len(clients),
        )

        logger.info(
            "Client IDs kept: %s",
            len(client_ids),
        )

        for name, df in datasets.items():

            before = len(df)

            if (
                name == "clients"
                or "id_client" not in df.columns
            ):
                row_counts[name] = (
                    before,
                    before,
                )

                logger.info(
                    "%s: %s -> %s (not filtered)",
                    name,
                    before,
                    before,
                )

                continue

            filtered = df[
                df["id_client"].isin(client_ids)
            ]

            datasets[name] = filtered

            row_counts[name] = (
                before,
                len(filtered),
            )

            logger.info(
                "%s: %s -> %s (removed %s)",
                name,
                before,
                len(filtered),
                before - len(filtered),
            )

        logger.info("Market filtering completed")
        logger.info("=" * 50)

        return datasets
