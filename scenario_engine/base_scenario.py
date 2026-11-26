from abc import ABC, abstractmethod


class BaseScenario(ABC):
    """
    Base contract for all churn definition scenarios.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Unique scenario identifier.
        Example: inactivity_3_months
        """
        pass

    @abstractmethod
    def evaluate(self, context):

        transactions = context.transactions.copy()

        transactions["dco"] = pd.to_datetime(
            transactions["dco"]
        )

        last_month = (
            transactions["dco"]
            .max()
            .to_period("M")
        )

        observation_months = pd.period_range(
            end=last_month,
            periods=3,
            freq="M",
        )

        activity = (
            transactions.assign(
                month=transactions["dco"].dt.to_period("M")
            )
            .groupby(
                ["id_client", "month"]
            )
            .size()
            .unstack(fill_value=0)
            .reindex(
                columns=observation_months,
                fill_value=0,
            )
        )

        labels = (
            (activity == 0)
            .all(axis=1)
            .astype(int)
            .rename("is_churn")
            .reset_index()
        )

        labels["scenario"] = self.name

        return labels.rename(
            columns={
                "id_client": "ID_CLIENT",
            }
        )