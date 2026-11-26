import pandas as pd
from pandas.api.types import (
    is_bool_dtype,
    is_datetime64_any_dtype,
    is_numeric_dtype,
)
from pandas.api.types import (
    is_string_dtype,
)

class DataProfiler:

    @staticmethod
    def get_column_category(
        column: pd.Series,
    ) -> str:
        if is_bool_dtype(column):
            return "boolean"
        if is_numeric_dtype(column):
            return "numeric"

        if is_datetime64_any_dtype(column):
            return "datetime"
        if is_string_dtype(column):
            return "categorical"

        return "unknown"

    @classmethod
    def profile_by_category(
        cls,
        category: str,
        column: pd.Series,
    ) -> dict:

        if category == "numeric":
            return cls.profile_numeric(column)

        if category == "datetime":
            return cls.profile_datetime(column)

        if category == "categorical":
            return cls.profile_categorical(column)

        return {}

    @staticmethod
    def profile_numeric(
        column: pd.Series,
    ) -> dict:

        valid = column.dropna()
        if valid.empty:
            return{
                "is_constant": False,
                "empty_numeric_column": True,
            }
        total = len(valid)

        positive = int((valid > 0).sum())
        negative = int((valid < 0).sum())
        zeros = int((valid == 0).sum())

        minimum = valid.min()
        maximum = valid.max()

        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)
        iqr = q3 - q1
        p95 = valid.quantile(0.95)
        p99 = valid.quantile(0.99)
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = (
        (valid < lower_bound)
        |
        (valid > upper_bound)
        ).sum()
        return {
        "min": float(minimum),
        "max": float(maximum),
        "range": float(maximum - minimum),

        "mean": float(round(valid.mean(), 2)),
        "median": float(round(valid.median(), 2)),
        "std": float(round(valid.std(), 2)),
        "variance": float(round(valid.var(), 2)),
        "sum": float(round(valid.sum(), 2)),

        "q1": float(round(q1, 2)),
        "q3": float(round(q3, 2)),
        "iqr": float(round(iqr, 2)),

        "p95": float(round(p95, 2)),
        "p99": float(round(p99, 2)),

        "positive_values": positive,
        "positive_pct": float(
            round(positive / total * 100, 2)
        ),

        "negative_values": negative,
        "negative_pct": float(
            round(negative / total * 100, 2)
        ),

        "zeros": zeros,
        "zero_pct": float(
            round(zeros / total * 100, 2)
        ),
        "outliers": int(outliers),
        "outlier_pct": float(
            round(outliers / total * 100, 2)
        ),  
        "is_constant": bool(
            valid.nunique(dropna=True) == 1
        ),

        "skewness": float(
            round(valid.skew(), 2)
        ),

        "kurtosis": float(
            round(valid.kurt(), 2)
        ),
    }
    @staticmethod
    def profile_datetime(
        column: pd.Series,
    ) -> dict:

        valid = column.dropna()
        if valid.empty:
            return {
                "empty_datetime_column": True,
            }

        minimum = valid.min()
        maximum = valid.max()
        span = (maximum - minimum).days
        today = pd.Timestamp.today().normalize()

        future_dates = int(
            (valid > today).sum()
        )

        weekend_dates = int(
        (valid.dt.dayofweek >= 5).sum()
        )

        total = len(valid)
        return {
            "min_date": minimum.date().isoformat(),
            "max_date": maximum.date().isoformat(),
            "date_span_days": int(span),
            "unique_dates": int(
                valid.dt.normalize().nunique()
            ),

            "oldest_year": int(
             minimum.year
            ),

            "most_recent_year": int(
            maximum.year
            ),

            "unique_years": int(
            valid.dt.year.nunique()
            ),

            "unique_months": int(
            valid.dt.to_period("M").nunique()
            ),
            "future_dates": future_dates,

            "future_date_pct": float(
            round(future_dates / total * 100, 2)
            ),

            "weekend_dates": weekend_dates,

            "weekend_date_pct": float(
            round(weekend_dates / total * 100, 2)
            ),

        }

    @staticmethod
    def profile_categorical(
        column: pd.Series,
    ) -> dict:

        valid = column.dropna()
        if valid.empty:
            return{
                "empty_categorical_column": True,
            }
        
        total = len(valid)

        mode_values = valid.mode()

        most_frequent = (
            mode_values.iloc[0]
            if not mode_values.empty
            else None
        )

        most_frequent_count = int(
            (valid == most_frequent).sum()
        )

        empty_strings = int(
            valid.astype(str)
            .str.strip()
            .eq("")
            .sum()
        )
        return {
             "unique_values": int(valid.nunique()),

            "most_frequent_value": str(most_frequent),

            "most_frequent_count": most_frequent_count,

            "most_frequent_pct": float(
                round(most_frequent_count / total * 100, 2)
            ),

            "empty_strings": empty_strings,

            "empty_string_pct": float(
                round(empty_strings / total * 100, 2)
            ),

            "is_constant": bool(
                valid.nunique() == 1
            ),

            "top_10_values": (
                valid.value_counts()
                .head(10)
                .to_dict()
            ),
        }

    @classmethod
    def profile_columns(
        cls,
        df: pd.DataFrame,
    ) -> dict:

        profiles = {}

        for column in df.columns:

            series = df[column]
            category = cls.get_column_category(series)

            profiles[column] = {
                "dtype": str(series.dtype),
                "category": category,
                "nulls": int(series.isna().sum()),
                "null_pct": float(
                    round(series.isna().mean() * 100, 2)
                ),
                "distinct": int(
                    series.nunique(dropna=True)
                ),
            }

            profiles[column].update(
                cls.profile_by_category(
                    category,
                    series,
                )
            )

        return profiles

    @classmethod
    def profile_table(
        cls,
        table_name: str,
        df: pd.DataFrame,
    ) -> dict:

        return {
            "table": table_name,
            "rows": len(df),
            "columns": len(df.columns),
            "memory_mb": float(
                round(
                    df.memory_usage(deep=True).sum() / (1024 ** 2),
                    2,
                )
            ),
            "duplicate_rows": int(
                df.duplicated().sum()
            ),
            "column_profiles": cls.profile_columns(df),
        }