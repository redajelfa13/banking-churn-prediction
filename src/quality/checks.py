import pandas as pd

from src.ingestion.schema import (
    FOREIGN_KEYS,
    PRIMARY_KEYS,
)

from .result import RuleResult



class PrimaryKeyNullCheck:

    name = "primary_key_null_check"

    def validate(
        self,
        table_name,
        df,
    ) -> RuleResult:

        if table_name not in PRIMARY_KEYS:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="PASS",
                severity="INFO",
                failed_rows=0,
                message="No primary key configured.",
                execution_time=0.0,
            )

        pk_columns = PRIMARY_KEYS[table_name]

        null_rows = int(
            df[pk_columns]
            .isnull()
            .any(axis=1)
            .sum()
        )

        if null_rows > 0:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="FAIL",
                severity="CRITICAL",
                failed_rows=null_rows,
                message=f"{null_rows} rows contain NULL primary key values.",
                execution_time=0.0,
            )

        return RuleResult(
            table=table_name,
            rule=self.name,
            status="PASS",
            severity="INFO",
            failed_rows=0,
            message="Primary key NULL check passed.",
            execution_time=0.0,
        )

class PrimaryKeyCheck:

    name = "primary_key_uniqueness"

    def validate(
        self,
        table_name,
        df,
    ) -> RuleResult:

        if table_name not in PRIMARY_KEYS:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="PASS",
                severity="INFO",
                failed_rows=0,
                message="No primary key configured.",
                execution_time=0.0,
            )

        pk_columns = PRIMARY_KEYS[table_name]

        duplicates = int(
            df.duplicated(
                subset=pk_columns
            ).sum()
        )

        if duplicates > 0:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="FAIL",
                severity="CRITICAL",
                failed_rows=duplicates,
                message=f"{duplicates} duplicate primary keys found.",
                execution_time=0.0,
            )

        return RuleResult(
            table=table_name,
            rule=self.name,
            status="PASS",
            severity="INFO",
            failed_rows=0,
            message="Primary key uniqueness validated.",
            execution_time=0.0,
        )

class HighCardinalityCheck:

    name = "high_cardinality_check"

    threshold = 0.95

    def validate(
        self,
        table_name,
        df,
    ) -> RuleResult:

        high_cardinality_columns = []

        ignored_columns = PRIMARY_KEYS.get(
            table_name,
            []
        )

        for column in df.columns:

            if column in ignored_columns:
                continue

            unique_ratio = (
                df[column].nunique(dropna=False)
                /
                len(df)
            )

            if unique_ratio >= self.threshold:
                high_cardinality_columns.append(
                    column
                )

        if high_cardinality_columns:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="WARNING",
                severity="WARNING",
                failed_rows=len(high_cardinality_columns),
                message=(
                    "High cardinality columns: "
                    + ", ".join(high_cardinality_columns)
                ),
                execution_time=0.0,
            )

        return RuleResult(
            table=table_name,
            rule=self.name,
            status="PASS",
            severity="INFO",
            failed_rows=0,
            message="No high cardinality columns detected.",
            execution_time=0.0,
        )

class FutureDateCheck:

    name = "future_date_check"

    def validate(
        self,
        table_name,
        df,
    ) -> RuleResult:

        future_rows = 0
        future_columns = []

        today = pd.Timestamp.today().normalize()

        for column in df.columns:

            if pd.api.types.is_datetime64_any_dtype(df[column]):

                count = int(
                    (df[column] > today).sum()
                )

                if count > 0:
                    future_rows += count
                    future_columns.append(
                        f"{column}:{count}"
                    )

        if future_rows > 0:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="FAIL",
                severity="WARNING",
                failed_rows=future_rows,
                message=(
                    "Future dates detected: "
                    + ", ".join(future_columns)
                ),
                execution_time=0.0,
            )

        return RuleResult(
            table=table_name,
            rule=self.name,
            status="PASS",
            severity="INFO",
            failed_rows=0,
            message="No future dates detected.",
            execution_time=0.0,
        )

class ForeignKeyCheck:

    name = "foreign_key_integrity"

    def validate(
        self,
        table_name,
        df,
        datasets,
    ) -> RuleResult:

        if table_name not in FOREIGN_KEYS:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="PASS",
                severity="INFO",
                failed_rows=0,
                message="No foreign keys configured.",
                execution_time=0.0,
            )

        total_failures = 0
        messages = []

        for column, ref_table, ref_column in FOREIGN_KEYS[table_name]:

            reference_df = datasets[ref_table]

            missing = int(
                (~df[column].isin(reference_df[ref_column]))
                .sum()
            )

            if missing > 0:
                total_failures += missing
                messages.append(
                    f"{column}->{ref_table}.{ref_column}: {missing}"
                )

        if total_failures > 0:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="FAIL",
                severity="CRITICAL",
                failed_rows=total_failures,
                message="; ".join(messages),
                execution_time=0.0,
            )

        return RuleResult(
            table=table_name,
            rule=self.name,
            status="PASS",
            severity="INFO",
            failed_rows=0,
            message="Foreign key integrity validated.",
            execution_time=0.0,
        )

class DuplicateRowsCheck:

    name = "duplicate_rows_check"

    def validate(
        self,
        table_name,
        df,
    ) -> RuleResult:

        duplicates = int(
            df.duplicated().sum()
        )

        if duplicates > 0:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="FAIL",
                severity="WARNING",
                failed_rows=duplicates,
                message=f"{duplicates} duplicate rows found.",
                execution_time=0.0,
            )

        return RuleResult(
            table=table_name,
            rule=self.name,
            status="PASS",
            severity="INFO",
            failed_rows=0,
            message="No duplicate rows found.",
            execution_time=0.0,
        )

class ConstantColumnCheck:

    name = "constant_column_check"

    def validate(
        self,
        table_name,
        df,
    ) -> RuleResult:

        constant_columns = []

        for column in df.columns:

            if df[column].nunique(dropna=False) <= 1:
                constant_columns.append(column)

        if constant_columns:
            return RuleResult(
                table=table_name,
                rule=self.name,
                status="FAIL",
                severity="WARNING",
                failed_rows=len(constant_columns),
                message=(
                    "Constant columns found: "
                    + ", ".join(constant_columns)
                ),
                execution_time=0.0,
            )

        return RuleResult(
            table=table_name,
            rule=self.name,
            status="PASS",
            severity="INFO",
            failed_rows=0,
            message="No constant columns found.",
            execution_time=0.0,
        )
