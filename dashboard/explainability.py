from pathlib import Path

import numpy as np
import pandas as pd

from PySide6.QtCore import QThread, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class ShapComputationWorker(QThread):
    """Compute production SHAP values off the UI thread."""

    computed = Signal(object, object, object)
    failed = Signal(str)

    def __init__(
        self,
        model_path,
        features_path,
        top_features,
        parent=None,
    ):
        super().__init__(parent)

        self.model_path = model_path
        self.features_path = features_path
        self.top_features = top_features

    def run(self):
        try:
            import joblib

            import shap

            model = joblib.load(self.model_path)

            feature_names = list(
                model.feature_names_in_
            )

            df = pd.read_parquet(
                self.features_path
            )

            X = df[
                feature_names
            ].copy()

            if len(X) > 100:
                X = X.head(100).copy()

            explainer = shap.TreeExplainer(
                model
            )

            raw_values = (
                explainer.shap_values(
                    X,
                    check_additivity=False,
                )
            )

            if isinstance(
                raw_values,
                list,
            ):
                values = raw_values[1]

            elif raw_values.ndim == 3:
                values = raw_values[:, :, 1]

            else:
                values = raw_values

            self.computed.emit(
                X,
                values,
                self.top_features,
            )

        except Exception as error:
            self.failed.emit(
                str(error)
            )


class ExplainabilityPage(QFrame):
    """Model explainability and SHAP analysis page."""

    def __init__(self, explainability):
        super().__init__()

        self.explainability = explainability or {}

        self.project_root = (
            Path(__file__).resolve().parents[1]
        )

        self.artifacts_dir = (
            self.project_root
            / "explainability"
            / "artifacts"
        )

        self.setObjectName(
            "explainabilityPage"
        )

        self._build_interface()

    # =========================================================
    # Interface
    # =========================================================

    def _build_interface(self):
        outer_layout = QVBoxLayout(self)

        outer_layout.setContentsMargins(
            24,
            22,
            24,
            22,
        )

        outer_layout.setSpacing(
            16
        )

        # -----------------------------------------------------
        # Header
        # -----------------------------------------------------

        header_row = QHBoxLayout()

        title_block = QVBoxLayout()

        title = QLabel(
            "MODEL EXPLAINABILITY"
        )

        title.setObjectName(
            "explainabilityTitle"
        )

        title_block.addWidget(
            title
        )

        subtitle = QLabel(
            "SHAP drivers, directional effects and scenario-level interpretation"
        )

        subtitle.setObjectName(
            "explainabilitySubtitle"
        )

        title_block.addWidget(
            subtitle
        )

        header_row.addLayout(
            title_block
        )

        header_row.addStretch()

        production = (
            self.explainability.get(
                "production"
            )
            or {}
        )

        production_model = production.get(
            "model",
            "Unknown",
        )

        production_version = production.get(
            "version",
            "Unknown",
        )

        badge = QLabel(
            f"PRODUCTION  •  {production_model}  •  {production_version}"
        )

        badge.setObjectName(
            "explainabilityBadge"
        )

        badge.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        header_row.addWidget(
            badge
        )

        outer_layout.addLayout(
            header_row
        )

        # -----------------------------------------------------
        # KPI cards
        # -----------------------------------------------------

        global_importance = (
            self._load_global_importance()
        )

        directional = (
            self._load_directional_analysis()
        )

        scenario_summary = (
            self._load_scenario_summary()
        )

        top_feature = (
            str(global_importance.iloc[0]["feature"])
            if not global_importance.empty
            else "Unavailable"
        )

        top_shap = (
            float(
                global_importance.iloc[0][
                    "mean_abs_shap"
                ]
            )
            if not global_importance.empty
            else 0.0
        )

        positive_drivers = 0

        if not directional.empty:
            positive_drivers = int(
                (
                    directional["mean_shap"] > 0
                ).sum()
            )

        negative_drivers = 0

        if not directional.empty:
            negative_drivers = int(
                (
                    directional["mean_shap"] < 0
                ).sum()
            )

        metrics_grid = QGridLayout()

        metrics_grid.setHorizontalSpacing(
            14
        )

        metrics_grid.setVerticalSpacing(
            14
        )

        metric_cards = [
            (
                "TOP DRIVER",
                self._format_feature(
                    top_feature
                ),
                "Highest mean |SHAP| contribution",
            ),
            (
                "TOP |SHAP|",
                f"{top_shap:.4f}",
                "Global feature influence",
            ),
            (
                "POSITIVE DRIVERS",
                f"{positive_drivers:,}",
                "Features with positive mean SHAP",
            ),
            (
                "NEGATIVE DRIVERS",
                f"{negative_drivers:,}",
                "Features with negative mean SHAP",
            ),
            (
                "FEATURES ANALYZED",
                f"{len(global_importance):,}",
                "Global SHAP feature set",
            ),
        ]

        for column, (
            label_text,
            value_text,
            detail_text,
        ) in enumerate(metric_cards):

            metrics_grid.addWidget(
                self._build_metric_card(
                    label_text,
                    value_text,
                    detail_text,
                ),
                0,
                column,
            )

        outer_layout.addLayout(
            metrics_grid
        )

        # -----------------------------------------------------
        # Scrollable analysis content
        # -----------------------------------------------------

        scroll = QScrollArea()

        scroll.setWidgetResizable(
            True
        )

        scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        scroll_widget = QWidget()

        scroll_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )

        scroll_layout = QVBoxLayout(
            scroll_widget
        )

        scroll_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        scroll_layout.setSpacing(
            16
        )

        # -----------------------------------------------------
        # Global importance
        # -----------------------------------------------------

        scroll_layout.addWidget(
            self._build_global_importance_card(
                global_importance
            )
        )

        # -----------------------------------------------------
        # Directional analysis
        # -----------------------------------------------------

        scroll_layout.addWidget(
            self._build_directional_card(
                directional
            )
        )

        # -----------------------------------------------------
        # Scenario analysis
        # -----------------------------------------------------

        scroll_layout.addWidget(
            self._build_scenario_card(
                scenario_summary
            )
        )

        # -----------------------------------------------------
        # Dependence analysis
        # -----------------------------------------------------

        scroll_layout.addWidget(
            self._build_dependence_card()
        )

        scroll_layout.addStretch()

        scroll.setWidget(
            scroll_widget
        )

        outer_layout.addWidget(
            scroll,
            1,
        )

        # -----------------------------------------------------
        # Footer
        # -----------------------------------------------------

        footer = QLabel(
            "Explainability artifacts generated from the production SHAP analysis pipeline"
        )

        footer.setObjectName(
            "explainabilityFooter"
        )

        footer.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        outer_layout.addWidget(
            footer
        )

    # =========================================================
    # Metric card
    # =========================================================

    def _build_metric_card(
        self,
        label_text,
        value_text,
        detail_text,
    ):
        card = QFrame()

        card.setObjectName(
            "performanceMetricCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            16,
            13,
            16,
            13,
        )

        layout.setSpacing(
            4
        )

        label = QLabel(
            label_text
        )

        label.setObjectName(
            "performanceMetricLabel"
        )

        layout.addWidget(
            label
        )

        value = QLabel(
            value_text
        )

        value.setObjectName(
            "performanceMetricValue"
        )

        value.setWordWrap(
            True
        )

        layout.addWidget(
            value
        )

        detail = QLabel(
            detail_text
        )

        detail.setObjectName(
            "performanceMetricDetail"
        )

        detail.setWordWrap(
            True
        )

        layout.addWidget(
            detail
        )

        return card

    # =========================================================
    # Global importance
    # =========================================================

    def _build_global_importance_card(
        self,
        dataframe,
    ):
        card = QFrame()

        card.setObjectName(
            "explainabilityCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            15,
            18,
            15,
        )

        layout.setSpacing(
            10
        )

        title = QLabel(
            "GLOBAL SHAP IMPORTANCE"
        )

        title.setObjectName(
            "explainabilityCardTitle"
        )

        layout.addWidget(
            title
        )

        description = QLabel(
            "Top behavioral drivers ranked by their average absolute SHAP contribution across the analyzed population."
        )

        description.setObjectName(
            "explainabilityCardDescription"
        )

        description.setWordWrap(
            True
        )

        layout.addWidget(
            description
        )

        if dataframe.empty:
            empty = QLabel(
                "Global SHAP artifact unavailable."
            )

            empty.setObjectName(
                "explainabilityEmpty"
            )

            layout.addWidget(
                empty
            )

            return card

        top = (
            dataframe[
                [
                    "feature",
                    "mean_abs_shap",
                ]
            ]
            .head(12)
            .iloc[::-1]
            .copy()
        )

        features = [
            self._format_feature(
                feature
            )
            for feature in top["feature"]
        ]

        values = [
            float(value)
            for value in top["mean_abs_shap"]
        ]

        figure = Figure(
            figsize=(7.5, 4.8),
            dpi=100,
        )

        figure.patch.set_facecolor(
            "#0a1711"
        )

        axis = figure.add_subplot(
            111
        )

        axis.set_facecolor(
            "#0a1711"
        )

        bars = axis.barh(
            features,
            values,
            height=0.62,
            alpha=0.9,
        )

        axis.set_xlabel(
            "Mean absolute SHAP value"
        )

        axis.set_xlim(
            0,
            max(values) * 1.18,
        )

        axis.tick_params(
            colors="#70877a",
            labelsize=8,
        )

        axis.xaxis.label.set_color(
            "#70877a"
        )

        axis.yaxis.label.set_color(
            "#70877a"
        )

        for spine in axis.spines.values():
            spine.set_color(
                "#173b2a"
            )

        axis.grid(
            axis="x",
            alpha=0.12,
        )

        axis.set_axisbelow(
            True
        )

        for bar, value in zip(
            bars,
            values,
        ):
            axis.text(
                value,
                bar.get_y()
                + bar.get_height() / 2,
                f" {value:.4f}",
                va="center",
                ha="left",
                fontsize=8,
                color="#9fb5a8",
            )

        figure.tight_layout(
            pad=1.2
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            390
        )

        layout.addWidget(
            canvas,
            1,
        )

        return card

    # =========================================================
    # Directional analysis
    # =========================================================

    def _build_directional_card(
        self,
        dataframe,
    ):
        card = QFrame()

        card.setObjectName(
            "explainabilityCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            15,
            18,
            15,
        )

        layout.setSpacing(
            10
        )

        title = QLabel(
            "DIRECTIONAL SHAP ANALYSIS"
        )

        title.setObjectName(
            "explainabilityCardTitle"
        )

        layout.addWidget(
            title
        )

        description = QLabel(
            "Positive SHAP values push predictions toward churn; negative values push them away from churn."
        )

        description.setObjectName(
            "explainabilityCardDescription"
        )

        description.setWordWrap(
            True
        )

        layout.addWidget(
            description
        )

        if dataframe.empty:
            empty = QLabel(
                "Directional SHAP artifact unavailable."
            )

            empty.setObjectName(
                "explainabilityEmpty"
            )

            layout.addWidget(
                empty
            )

            return card

        required_columns = [
            "feature",
            "mean_shap",
            "mean_abs_shap",
            "positive_shap_pct",
            "negative_shap_pct",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in dataframe.columns
        ]

        if missing_columns:
            empty = QLabel(
                "Directional SHAP fields unavailable."
            )

            empty.setObjectName(
                "explainabilityEmpty"
            )

            layout.addWidget(
                empty
            )

            return card

        top = (
            dataframe[
                required_columns
            ]
            .dropna(
                subset=required_columns
            )
            .sort_values(
                "mean_abs_shap",
                ascending=False,
            )
            .head(12)
            .iloc[::-1]
            .copy()
        )

        if top.empty:
            empty = QLabel(
                "Directional SHAP data unavailable."
            )

            empty.setObjectName(
                "explainabilityEmpty"
            )

            layout.addWidget(
                empty
            )

            return card

        features = [
            self._format_feature(
                feature
            )
            for feature in top["feature"]
        ]

        mean_shap = [
            float(value)
            for value in top["mean_shap"]
        ]

        positive_pct = [
            float(value) * 100
            for value in top["positive_shap_pct"]
        ]

        negative_pct = [
            float(value) * 100
            for value in top["negative_shap_pct"]
        ]

        figure = Figure(
            figsize=(9.5, 5.6),
            dpi=100,
        )

        figure.patch.set_facecolor(
            "#0a1711"
        )

        axis = figure.add_subplot(
            111
        )

        axis.set_facecolor(
            "#0a1711"
        )

        bars = axis.barh(
            features,
            mean_shap,
            height=0.62,
            alpha=0.9,
        )

        axis.axvline(
            0,
            linewidth=1.2,
            alpha=0.65,
        )

        max_abs = max(
            abs(value)
            for value in mean_shap
        )

        if max_abs > 0:
            axis.set_xlim(
                -max_abs * 1.25,
                max_abs * 1.25,
            )

        axis.set_xlabel(
            "Mean SHAP value"
        )

        axis.tick_params(
            colors="#70877a",
            labelsize=8,
        )

        axis.xaxis.label.set_color(
            "#70877a"
        )

        axis.yaxis.label.set_color(
            "#70877a"
        )

        for spine in axis.spines.values():
            spine.set_color(
                "#173b2a"
            )

        axis.grid(
            axis="x",
            alpha=0.12,
        )

        axis.set_axisbelow(
            True
        )

        for bar, value, pos, neg in zip(
            bars,
            mean_shap,
            positive_pct,
            negative_pct,
        ):
            y = (
                bar.get_y()
                + bar.get_height() / 2
            )

            if value >= 0:
                axis.text(
                    value,
                    y,
                    f" +{value:.4f}",
                    va="center",
                    ha="left",
                    fontsize=7.5,
                    color="#9fb5a8",
                )

                axis.text(
                    0,
                    y,
                    f"  +{pos:.0f}% / -{neg:.0f}%",
                    va="center",
                    ha="left",
                    fontsize=6.5,
                    color="#5f796c",
                    clip_on=True,
                )
            else:
                axis.text(
                    value,
                    y,
                    f"{value:.4f} ",
                    va="center",
                    ha="right",
                    fontsize=7.5,
                    color="#9fb5a8",
                )

                axis.text(
                    0,
                    y,
                    f"  +{pos:.0f}% / -{neg:.0f}%",
                    va="center",
                    ha="left",
                    fontsize=6.5,
                    color="#5f796c",
                    clip_on=True,
                )

        figure.tight_layout(
            pad=1.2
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            450
        )

        layout.addWidget(
            canvas,
            1,
        )

        # -----------------------------------------------------
        # Directional interpretation
        # -----------------------------------------------------

        interpretation_title = QLabel(
            "DIRECTIONAL DRIVER INTERPRETATION"
        )

        interpretation_title.setObjectName(
            "explainabilitySignalProfile"
        )

        layout.addWidget(
            interpretation_title
        )

        interpretation_grid = QGridLayout()

        interpretation_grid.setHorizontalSpacing(
            10
        )

        interpretation_grid.setVerticalSpacing(
            10
        )

        positive_drivers = (
            dataframe[
                dataframe["mean_shap"] > 0
            ]
            .sort_values(
                "mean_shap",
                ascending=False,
            )
        )

        negative_drivers = (
            dataframe[
                dataframe["mean_shap"] < 0
            ]
            .sort_values(
                "mean_shap",
                ascending=True,
            )
        )

        dominance = (
            dataframe.assign(
                directional_strength=(
                    dataframe["mean_abs_shap"]
                    * (
                        dataframe["positive_shap_pct"]
                        - dataframe["negative_shap_pct"]
                    ).abs()
                )
            )
            .sort_values(
                "directional_strength",
                ascending=False,
            )
        )

        interpretation_cards = []

        if not positive_drivers.empty:
            row = positive_drivers.iloc[0]

            interpretation_cards.append(
                (
                    "CHURN PRESSURE",
                    self._format_feature(
                        row["feature"]
                    ),
                    f"Mean SHAP +{float(row['mean_shap']):.4f} • "
                    f"{float(row['positive_shap_pct']) * 100:.1f}% "
                    "of observations push toward churn.",
                )
            )
        else:
            interpretation_cards.append(
                (
                    "CHURN PRESSURE",
                    "No positive driver",
                    "No feature has a positive mean SHAP contribution.",
                )
            )

        if not negative_drivers.empty:
            row = negative_drivers.iloc[0]

            interpretation_cards.append(
                (
                    "RETENTION PRESSURE",
                    self._format_feature(
                        row["feature"]
                    ),
                    f"Mean SHAP {float(row['mean_shap']):.4f} • "
                    f"{float(row['negative_shap_pct']) * 100:.1f}% "
                    "of observations push away from churn.",
                )
            )
        else:
            interpretation_cards.append(
                (
                    "RETENTION PRESSURE",
                    "No negative driver",
                    "No feature has a negative mean SHAP contribution.",
                )
            )

        if not dominance.empty:
            row = dominance.iloc[0]

            positive_share = (
                float(row["positive_shap_pct"]) * 100
            )

            negative_share = (
                float(row["negative_shap_pct"]) * 100
            )

            direction = (
                "churn"
                if positive_share > negative_share
                else "retention"
            )

            interpretation_cards.append(
                (
                    "MOST CONSISTENT SIGNAL",
                    self._format_feature(
                        row["feature"]
                    ),
                    f"{positive_share:.1f}% positive vs "
                    f"{negative_share:.1f}% negative SHAP direction; "
                    f"predominantly associated with {direction} pressure.",
                )
            )

        for column, (
            label_text,
            driver_text,
            detail_text,
        ) in enumerate(
            interpretation_cards
        ):
            frame = QFrame()

            frame.setObjectName(
                "explainabilityScenarioCard"
            )

            frame_layout = QVBoxLayout(
                frame
            )

            frame_layout.setContentsMargins(
                12,
                10,
                12,
                10,
            )

            frame_layout.setSpacing(
                4
            )

            label = QLabel(
                label_text
            )

            label.setObjectName(
                "explainabilityCardSection"
            )

            frame_layout.addWidget(
                label
            )

            driver = QLabel(
                driver_text
            )

            driver.setObjectName(
                "explainabilityScenarioFeature"
            )

            driver.setWordWrap(
                True
            )

            frame_layout.addWidget(
                driver
            )

            detail = QLabel(
                detail_text
            )

            detail.setObjectName(
                "explainabilityScenarioMeaning"
            )

            detail.setWordWrap(
                True
            )

            frame_layout.addWidget(
                detail
            )

            interpretation_grid.addWidget(
                frame,
                0,
                column,
            )

        layout.addLayout(
            interpretation_grid
        )

        return card

    def _build_scenario_card(
        self,
        dataframe,
    ):
        card = QFrame()

        card.setObjectName(
            "explainabilityCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            15,
            18,
            15,
        )

        layout.setSpacing(
            12
        )

        title = QLabel(
            "SCENARIO DRIVER INTELLIGENCE"
        )

        title.setObjectName(
            "explainabilityCardTitle"
        )

        layout.addWidget(
            title
        )

        description = QLabel(
            "Cross-scenario comparison of the strongest behavioral signals driving churn."
        )

        description.setObjectName(
            "explainabilityCardDescription"
        )

        description.setWordWrap(
            True
        )

        layout.addWidget(
            description
        )

        if dataframe.empty:
            empty = QLabel(
                "Scenario SHAP artifact unavailable."
            )

            empty.setObjectName(
                "explainabilityEmpty"
            )

            layout.addWidget(
                empty
            )

            return card

        scenario_columns = [
            (
                "scenario_1_mean_abs_shap",
                "INACTIVITY",
                False,
            ),
            (
                "scenario_2_mean_abs_shap",
                "RELATIONSHIP WEAKENING",
                True,
            ),
            (
                "scenario_3_mean_abs_shap",
                "PROFITABILITY LOSS",
                False,
            ),
        ]

        available_scenarios = [
            scenario
            for scenario in scenario_columns
            if scenario[0] in dataframe.columns
        ]

        if not available_scenarios:
            empty = QLabel(
                "Scenario SHAP columns unavailable."
            )

            empty.setObjectName(
                "explainabilityEmpty"
            )

            layout.addWidget(
                empty
            )

            return card

        feature_scores = {}

        for shap_column, _, _ in available_scenarios:
            scenario_data = (
                dataframe[
                    [
                        "feature",
                        shap_column,
                    ]
                ]
                .dropna(
                    subset=[shap_column]
                )
                .sort_values(
                    shap_column,
                    ascending=False,
                )
                .head(5)
            )

            for _, row in scenario_data.iterrows():
                feature = str(
                    row["feature"]
                )

                value = float(
                    row[shap_column]
                )

                if feature not in feature_scores:
                    feature_scores[feature] = {}

                feature_scores[feature][
                    shap_column
                ] = value

        ranked_features = sorted(
            feature_scores,
            key=lambda feature: max(
                feature_scores[feature].values()
            ),
            reverse=True,
        )[:8]

        table = QTableWidget()

        table.setObjectName(
            "customerTable"
        )

        table.setColumnCount(
            1 + len(available_scenarios)
        )

        table.setRowCount(
            len(ranked_features)
        )

        headers = [
            "DRIVER"
        ]

        headers.extend(
            scenario_name
            for _, scenario_name, _
            in available_scenarios
        )

        table.setHorizontalHeaderLabels(
            headers
        )

        table.setSortingEnabled(
            True
        )

        table.setAlternatingRowColors(
            True
        )

        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        header = table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )

        for column_index in range(
            1,
            table.columnCount(),
        ):
            header.setSectionResizeMode(
                column_index,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        for row_index, feature in enumerate(
            ranked_features
        ):
            feature_item = QTableWidgetItem(
                self._format_feature(
                    feature
                )
            )

            feature_item.setToolTip(
                feature
            )

            table.setItem(
                row_index,
                0,
                feature_item,
            )

            for column_index, (
                shap_column,
                _,
                _,
            ) in enumerate(
                available_scenarios,
                start=1,
            ):
                value = feature_scores[
                    feature
                ].get(
                    shap_column
                )

                if value is None:
                    value_item = QTableWidgetItem(
                        "—"
                    )
                else:
                    value_item = QTableWidgetItem(
                        f"{value:.4f}"
                    )

                    value_item.setData(
                        Qt.ItemDataRole.UserRole,
                        value,
                    )

                value_item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                table.setItem(
                    row_index,
                    column_index,
                    value_item,
                )

        table.setMinimumHeight(
            280
        )

        layout.addWidget(
            table,
            1,
        )

        profile_title = QLabel(
            "SCENARIO PROFILES"
        )

        profile_title.setObjectName(
            "explainabilitySignalProfile"
        )

        layout.addWidget(
            profile_title
        )

        profile_grid = QGridLayout()

        profile_grid.setHorizontalSpacing(
            10
        )

        profile_grid.setVerticalSpacing(
            10
        )

        profiles = [
            (
                "INACTIVITY",
                "Transaction activity",
                False,
            ),
            (
                "RELATIONSHIP WEAKENING",
                "Balance and relationship strength",
                True,
            ),
            (
                "PROFITABILITY LOSS",
                "Customer profitability",
                False,
            ),
        ]

        for column, (
            scenario_name,
            signal_profile,
            is_production,
        ) in enumerate(
            profiles
        ):
            profile_frame = QFrame()

            profile_frame.setObjectName(
                "explainabilityScenarioCard"
            )

            profile_layout = QVBoxLayout(
                profile_frame
            )

            profile_layout.setContentsMargins(
                12,
                10,
                12,
                10,
            )

            profile_header = QHBoxLayout()

            scenario_label = QLabel(
                scenario_name
            )

            scenario_label.setObjectName(
                "explainabilityScenarioTitle"
            )

            profile_header.addWidget(
                scenario_label
            )

            profile_header.addStretch()

            if is_production:
                production_badge = QLabel(
                    "PRODUCTION"
                )

                production_badge.setObjectName(
                    "explainabilityProductionBadge"
                )

                profile_header.addWidget(
                    production_badge
                )

            profile_layout.addLayout(
                profile_header
            )

            signal_label = QLabel(
                f"Primary signal: {signal_profile}"
            )

            signal_label.setObjectName(
                "explainabilityScenarioMeaning"
            )

            signal_label.setWordWrap(
                True
            )

            profile_layout.addWidget(
                signal_label
            )

            profile_grid.addWidget(
                profile_frame,
                0,
                column,
            )

        layout.addLayout(
            profile_grid
        )

        return card

    def _build_dependence_card(self):
        card = QFrame()

        card.setObjectName(
            "explainabilityCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            15,
            18,
            15,
        )

        layout.setSpacing(
            10
        )

        title = QLabel(
            "BEHAVIORAL DRIVERS"
        )

        title.setObjectName(
            "explainabilityCardTitle"
        )

        layout.addWidget(
            title
        )

        description = QLabel(
            "How key customer behaviors influence churn risk in the production model."
        )

        description.setObjectName(
            "explainabilityCardDescription"
        )

        description.setWordWrap(
            True
        )

        layout.addWidget(
            description
        )

        legend_row = QHBoxLayout()

        legend_row.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        legend_row.setSpacing(
            10
        )

        shap_label = QLabel(
            "SHAP contribution"
        )

        shap_label.setObjectName(
            "explainabilityLegendLabel"
        )

        legend_row.addWidget(
            shap_label
        )

        legend_row.addStretch()

        direction_label = QLabel(
            "Lower churn risk  ←  →  Higher churn risk"
        )

        direction_label.setObjectName(
            "explainabilityLegendLabel"
        )

        legend_row.addWidget(
            direction_label
        )

        layout.addLayout(
            legend_row
        )

        self._dependence_status = QLabel(
            "Computing SHAP dependence from the production model..."
        )

        self._dependence_status.setObjectName(
            "explainabilityEmpty"
        )

        self._dependence_status.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self._dependence_status
        )

        self._dependence_grid = QGridLayout()

        self._dependence_grid.setHorizontalSpacing(
            12
        )

        self._dependence_grid.setVerticalSpacing(
            12
        )

        self._dependence_grid.setColumnStretch(
            0,
            1,
        )

        self._dependence_grid.setColumnStretch(
            1,
            1,
        )

        layout.addLayout(
            self._dependence_grid
        )

        self._start_shap_computation()

        return card

    def _start_shap_computation(self):
        global_importance = (
            self._load_global_importance()
        )

        top_features = (
            global_importance["feature"]
            .head(6)
            .tolist()
            if not global_importance.empty
            else []
        )

        model_path = (
            self.project_root
            / "models"
            / "churn"
            / "artifacts"
            / "churn"
            / "model.pkl"
        )

        features_path = (
            self.project_root
            / "outputs"
            / "features"
            / "test"
            / "features.parquet"
        )

        self._shap_worker = ShapComputationWorker(
            str(model_path),
            str(features_path),
            top_features,
        )

        self._shap_worker.computed.connect(
            self._on_shap_computed
        )

        self._shap_worker.failed.connect(
            self._on_shap_failed
        )

        self._shap_worker.start()

    def _on_shap_computed(
        self,
        X,
        shap_values,
        top_features,
    ):
        self._dependence_status.hide()

        if not top_features:
            self._dependence_status.setText(
                "No SHAP dependence features available."
            )

            self._dependence_status.show()

            return

        self._shap_matrix = shap_values
        self._feature_data = X

        for index, feature in enumerate(
            top_features
        ):
            if feature not in X.columns:
                continue

            feature_index = X.columns.get_loc(
                feature
            )

            plot_card = (
                self._build_dependence_plot_card(
                    feature,
                    X[feature],
                    shap_values[
                        :,
                        feature_index,
                    ],
                )
            )

            self._dependence_grid.addWidget(
                plot_card,
                index // 2,
                index % 2,
            )

    def _on_shap_failed(
        self,
        message,
    ):
        self._dependence_status.setText(
            f"SHAP dependence unavailable: {message}"
        )

    def _build_dependence_plot_card(
        self,
        feature,
        x_values,
        y_values,
    ):
        plot_frame = QFrame()

        plot_frame.setObjectName(
            "explainabilityPlotCard"
        )

        plot_layout = QVBoxLayout(
            plot_frame
        )

        plot_layout.setContentsMargins(
            8,
            8,
            8,
            8,
        )

        plot_layout.setSpacing(
            4
        )

        feature_title = QLabel(
            self._format_feature(
                feature
            )
        )

        feature_title.setObjectName(
            "explainabilityCardTitle"
        )

        plot_layout.addWidget(
            feature_title
        )

        x = np.asarray(
            x_values,
            dtype=float,
        )

        y = np.asarray(
            y_values,
            dtype=float,
        )

        figure = Figure(
            figsize=(6, 3.6),
            dpi=100,
        )

        figure.patch.set_facecolor(
            "#0a1711"
        )

        axis = figure.add_subplot(
            111
        )

        axis.set_facecolor(
            "#0a1711"
        )

        axis.scatter(
            x,
            y,
            s=9,
            alpha=0.75,
            color="#26b96b",
            edgecolors="none",
        )

        axis.axhline(
            0,
            linewidth=1,
            alpha=0.5,
            color="#173b2a",
        )

        axis.set_xlabel(
            self._format_feature(
                feature
            )
        )

        axis.set_ylabel(
            "SHAP value"
        )

        axis.tick_params(
            colors="#70877a",
            labelsize=8,
        )

        axis.xaxis.label.set_color(
            "#70877a"
        )

        axis.yaxis.label.set_color(
            "#70877a"
        )

        for spine in axis.spines.values():
            spine.set_color(
                "#173b2a"
            )

        axis.grid(
            alpha=0.12
        )

        axis.set_axisbelow(
            True
        )

        figure.tight_layout(
            pad=1.0
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            240
        )

        plot_layout.addWidget(
            canvas,
            1,
        )
        return plot_frame

    # =========================================================
    # Data helpers
    # =========================================================

    def _load_global_importance(self):
        dataframe = (
            self.explainability.get(
                "global_feature_importance"
            )
        )

        if dataframe is None:
            path = (
                self.artifacts_dir
                / "global_feature_importance.csv"
            )

            if not path.exists():
                return pd.DataFrame()

            dataframe = pd.read_csv(
                path
            )

        if dataframe.empty:
            return dataframe

        return dataframe.sort_values(
            "mean_abs_shap",
            ascending=False,
        ).reset_index(
            drop=True
        )

    def _load_directional_analysis(self):
        dataframe = (
            self.explainability.get(
                "directional_analysis"
            )
        )

        if dataframe is None:
            path = (
                self.artifacts_dir
                / "shap_directional_analysis.csv"
            )

            if not path.exists():
                return pd.DataFrame()

            dataframe = pd.read_csv(
                path
            )

        if dataframe.empty:
            return dataframe

        return dataframe.sort_values(
            "mean_abs_shap",
            ascending=False,
        ).reset_index(
            drop=True
        )

    def _load_scenario_summary(self):
        dataframe = (
            self.explainability.get(
                "scenario_shap_summary"
            )
        )

        if dataframe is None:
            path = (
                self.artifacts_dir
                / "scenario"
                / "scenario_shap_summary.csv"
            )

            if not path.exists():
                return pd.DataFrame()

            dataframe = pd.read_csv(
                path
            )

        return dataframe

    # =========================================================
    # Formatting helpers
    # =========================================================

    @staticmethod
    def _format_feature(
        feature,
    ):
        return (
            str(feature)
            .replace(
                "_",
                " ",
            )
            .title()
        )

