import time

from .result import RuleResult


class QualityEngine:

    def __init__(self):
        self.rules = []

    def register(self, rule) -> None:
        self.rules.append(rule)

    def run(
        self,
        table_name,
        df,
        datasets,
    ) -> list[RuleResult]:

        results = []

        for rule in self.rules:

            start = time.perf_counter()

            if rule.__class__.__name__ == "ForeignKeyCheck":
                result = rule.validate(
                    table_name,
                    df,
                    datasets,
                )
            else:
                result = rule.validate(
                    table_name,
                    df,
                )

            result.execution_time = (
                time.perf_counter() - start
            )

            results.append(result)

        return results
