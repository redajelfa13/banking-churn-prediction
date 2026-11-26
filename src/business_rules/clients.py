import pandas as pd


class ClientRules:

    REFERENCE_DATE = pd.Timestamp("2025-01-01")

    def __init__(
        self,
        clients: pd.DataFrame,
    ):
        self.clients = clients

    def run(self) -> list[str]:

        results = []

        results.extend(
            self.check_client_age()
        )

        results.extend(
            self.check_opening_age()
        )

        results.extend(
            self.check_relationship_years()
        )

        results.extend(
            self.check_company_information()
        )

        results.extend(
            self.check_company_creation_date()
        )

        return results

    def check_client_age(self) -> list[str]:

        invalid_age = self.clients[
            (self.clients["age"] < 18)
            |
            (self.clients["age"] > 100)
        ]

        return [
            f"Client age rule: {len(invalid_age)} invalid ages found"
        ]

    def check_opening_age(self) -> list[str]:

        opening_dates = pd.to_datetime(
            self.clients["dt_ouverture"],
            errors="coerce",
        )

        birth_dates = pd.to_datetime(
            self.clients["dt_naissance"],
            errors="coerce",
        )

        opening_age = (
            opening_dates - birth_dates
        ).dt.days / 365.25

        invalid_opening = self.clients[
            opening_age < 18
        ]

        return [
            f"Client opening age rule: {len(invalid_opening)} accounts opened before age 18"
        ]

    def check_relationship_years(self) -> list[str]:

        opening_dates = pd.to_datetime(
            self.clients["dt_ouverture"],
            errors="coerce",
        )

        expected_years = (
            self.REFERENCE_DATE - opening_dates
        ).dt.days / 365.25

        inconsistent = self.clients[
            (
                self.clients["relationship_years"]
                -
                expected_years
            ).abs() > 0.01
        ]

        return [
            f"Relationship years rule: {len(inconsistent)} inconsistent relationship durations"
        ]

    def check_company_information(self) -> list[str]:

        company_without_date = self.clients[
            (self.clients["has_company"] == 1)
            &
            (self.clients["dt_creation_entreprise"].isna())
        ]

        non_company_with_date = self.clients[
            (self.clients["has_company"] == 0)
            &
            (self.clients["dt_creation_entreprise"].notna())
        ]

        return [
            f"Company information rule: {len(company_without_date)} companies without creation date, {len(non_company_with_date)} non-companies with creation date"
        ]

    def check_company_creation_date(self) -> list[str]:

        companies = self.clients[
            self.clients["has_company"] == 1
        ].copy()

        companies["dt_creation_entreprise"] = pd.to_datetime(
            companies["dt_creation_entreprise"],
            errors="coerce",
        )

        companies["dt_naissance"] = pd.to_datetime(
            companies["dt_naissance"],
            errors="coerce",
        )

        before_adulthood = companies[
            companies["dt_creation_entreprise"]
            <
            companies["dt_naissance"] + pd.DateOffset(years=18)
        ]

        future_creation = companies[
            companies["dt_creation_entreprise"]
            >
            self.REFERENCE_DATE
        ]

        return [
            f"Company creation date rule: {len(before_adulthood)} companies created before adulthood, {len(future_creation)} companies created in the future"
        ]
