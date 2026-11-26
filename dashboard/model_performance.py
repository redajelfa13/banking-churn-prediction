from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class ModelPerformancePage(QFrame):
    """Production model performance analysis page."""

    def __init__(self, performance):
        super().__init__()

        self.performance = performance or {}

        self.setObjectName(
            "modelPerformancePage"
        )

        self._build_interface()

    # =========================================================
    # Interface
    # =========================================================

    def _build_interface(self):
        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            24,
            22,
            24,
            22,
        )

        layout.setSpacing(16)

        # -----------------------------------------------------
        # Header
        # -----------------------------------------------------

        header_row = QHBoxLayout()

        title_block = QVBoxLayout()

        title = QLabel(
            "MODEL PERFORMANCE"
        )

        title.setObjectName(
            "performanceTitle"
        )

        title_block.addWidget(
            title
        )

        subtitle = QLabel(
            "Production model evaluation, threshold analysis and calibration"
        )

        subtitle.setObjectName(
            "performanceSubtitle"
        )

        title_block.addWidget(
            subtitle
        )

        header_row.addLayout(
            title_block
        )

        header_row.addStretch()

        production = (
            self.performance.get(
                "production_model"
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

        production_badge = QLabel(
            f"PRODUCTION  •  {production_model}  •  {production_version}"
        )

        production_badge.setObjectName(
            "performanceBadge"
        )

        production_badge.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        header_row.addWidget(
            production_badge
        )

        layout.addLayout(
            header_row
        )

        # -----------------------------------------------------
        # KPI cards
        # -----------------------------------------------------

        metrics_grid = QGridLayout()

        metrics_grid.setHorizontalSpacing(
            12
        )

        metrics_grid.setVerticalSpacing(
            12
        )

        metrics = (
            production.get(
                "metrics"
            )
            or {}
        )

        threshold = float(
            self.performance.get(
                "production_threshold",
                metrics.get(
                    "threshold",
                    0.5,
                ),
            )
        )

        metric_cards = [
            (
                "ROC-AUC",
                self._format_metric(
                    metrics.get(
                        "roc_auc",
                        0.0,
                    )
                ),
                "Ranking discrimination",
            ),
            (
                "PR-AUC",
                self._format_metric(
                    metrics.get(
                        "pr_auc",
                        0.0,
                    )
                ),
                "Positive-class performance",
            ),
            (
                "F1 SCORE",
                self._format_metric(
                    metrics.get(
                        "f1",
                        0.0,
                    )
                ),
                "Precision / recall balance",
            ),
            (
                "MCC",
                self._format_metric(
                    metrics.get(
                        "mcc",
                        0.0,
                    )
                ),
                "Balanced classification quality",
            ),
            (
                "THRESHOLD",
                f"{threshold:.2f}",
                "Production decision boundary",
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

        layout.addLayout(
            metrics_grid
        )

        # -----------------------------------------------------
        # Scrollable analysis area
        # -----------------------------------------------------

        scroll_area = QScrollArea()

        scroll_area.setWidgetResizable(
            True
        )

        scroll_area.setFrameShape(
            QFrame.Shape.NoFrame
        )

        scroll_content = QWidget()

        scroll_content.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )

        scroll_layout = QVBoxLayout(
            scroll_content
        )

        scroll_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        scroll_layout.setSpacing(
            14
        )

        scroll_area.setWidget(
            scroll_content
        )

        layout.addWidget(
            scroll_area,
            1,
        )

        # -----------------------------------------------------
        # Model context
        # -----------------------------------------------------

        context_grid = QGridLayout()

        context_grid.setHorizontalSpacing(
            14
        )

        context_grid.setVerticalSpacing(
            14
        )

        context_grid.addWidget(
            self._build_model_context_card(),
            0,
            0,
        )

        context_grid.addWidget(
            self._build_evaluation_summary_card(),
            0,
            1,
        )

        context_grid.addWidget(
            self._build_confusion_matrix_card(),
            0,
            2,
        )

        scroll_layout.addLayout(
            context_grid
        )

        # -----------------------------------------------------
        # Primary charts
        # -----------------------------------------------------

        chart_grid = QGridLayout()

        chart_grid.setHorizontalSpacing(
            14
        )

        chart_grid.setVerticalSpacing(
            14
        )

        chart_grid.addWidget(
            self._build_roc_card(),
            0,
            0,
        )

        chart_grid.addWidget(
            self._build_precision_recall_card(),
            0,
            1,
        )

        scroll_layout.addLayout(
            chart_grid
        )

        # -----------------------------------------------------
        # Operating analysis
        # -----------------------------------------------------

        analysis_grid = QGridLayout()

        analysis_grid.setHorizontalSpacing(
            14
        )

        analysis_grid.setVerticalSpacing(
            14
        )

        analysis_grid.addWidget(
            self._build_threshold_card(),
            0,
            0,
        )

        analysis_grid.addWidget(
            self._build_calibration_card(),
            0,
            1,
        )

        scroll_layout.addLayout(
            analysis_grid
        )

        # -----------------------------------------------------
        # Probability distribution
        # -----------------------------------------------------

        scroll_layout.addWidget(
            self._build_probability_distribution_card()
        )

        # -----------------------------------------------------
        # Footer
        # -----------------------------------------------------

        history = self.performance.get(
            "model_history",
            [],
        )

        footer = QLabel(
            f"Model registry history: {len(history):,} registered model versions"
        )

        footer.setObjectName(
            "performanceFooter"
        )

        footer.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        scroll_layout.addWidget(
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

        layout.addWidget(
            value
        )

        detail = QLabel(
            detail_text
        )

        detail.setObjectName(
            "performanceMetricDetail"
        )

        layout.addWidget(
            detail
        )

        return card

    # =========================================================
    # Model context
    # =========================================================

    def _build_model_context_card(self):
        production = (
            self.performance.get(
                "production_model"
            )
            or {}
        )

        candidate = (
            self.performance.get(
                "candidate_model"
            )
            or {}
        )

        card = QFrame()

        card.setObjectName(
            "performanceSummaryCard"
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
            7
        )

        title = QLabel(
            "MODEL REGISTRY"
        )

        title.setObjectName(
            "performanceCardTitle"
        )

        layout.addWidget(
            title
        )

        production_label = QLabel(
            "Production"
        )

        production_label.setObjectName(
            "performanceSectionLabel"
        )

        layout.addWidget(
            production_label
        )

        production_value = QLabel(
            (
                f"{production.get('model', 'Unknown')}  •  "
                f"{production.get('version', 'Unknown')}"
            )
        )

        production_value.setObjectName(
            "performanceCardValue"
        )

        layout.addWidget(
            production_value
        )

        candidate_label = QLabel(
            "Candidate"
        )

        candidate_label.setObjectName(
            "performanceSectionLabel"
        )

        layout.addSpacing(
            6
        )

        layout.addWidget(
            candidate_label
        )

        candidate_value = QLabel(
            (
                f"{candidate.get('model', 'None')}  •  "
                f"{candidate.get('version', 'None')}"
            )
        )

        candidate_value.setObjectName(
            "performanceCardValue"
        )

        layout.addWidget(
            candidate_value
        )

        history = self.performance.get(
            "model_history",
            [],
        )

        history_label = QLabel(
            f"{len(history):,} versions registered"
        )

        history_label.setObjectName(
            "performanceCardDetail"
        )

        layout.addSpacing(
            5
        )

        layout.addWidget(
            history_label
        )

        return card

    # =========================================================
    # Evaluation summary
    # =========================================================

    def _build_evaluation_summary_card(self):
        card = QFrame()

        card.setObjectName(
            "performanceSummaryCard"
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
            7
        )

        title = QLabel(
            "TEST SET"
        )

        title.setObjectName(
            "performanceCardTitle"
        )

        layout.addWidget(
            title
        )

        rows = [
            (
                "Samples",
                self.performance.get(
                    "sample_count",
                    0,
                ),
            ),
            (
                "Actual churn",
                self.performance.get(
                    "actual_positive",
                    0,
                ),
            ),
            (
                "Predicted churn",
                self.performance.get(
                    "predicted_positive",
                    0,
                ),
            ),
            (
                "Actual churn rate",
                (
                    self.performance.get(
                        "actual_positive_rate",
                        0.0,
                    )
                    * 100
                ),
            ),
            (
                "Predicted churn rate",
                (
                    self.performance.get(
                        "predicted_positive_rate",
                        0.0,
                    )
                    * 100
                ),
            ),
        ]

        for label_text, value in rows:
            self._add_value_row(
                layout,
                label_text,
                self._format_summary_value(
                    label_text,
                    value,
                ),
            )

        return card

    # =========================================================
    # Confusion matrix
    # =========================================================

    def _build_confusion_matrix_card(self):
        card = QFrame()

        card.setObjectName(
            "performanceSummaryCard"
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
            7
        )

        title = QLabel(
            "CONFUSION MATRIX"
        )

        title.setObjectName(
            "performanceCardTitle"
        )

        layout.addWidget(
            title
        )

        rows = [
            (
                "True positive",
                self.performance.get(
                    "true_positive",
                    0,
                ),
            ),
            (
                "False positive",
                self.performance.get(
                    "false_positive",
                    0,
                ),
            ),
            (
                "True negative",
                self.performance.get(
                    "true_negative",
                    0,
                ),
            ),
            (
                "False negative",
                self.performance.get(
                    "false_negative",
                    0,
                ),
            ),
        ]

        for label_text, value in rows:
            self._add_value_row(
                layout,
                label_text,
                f"{value:,}",
            )

        return card

    # =========================================================
    # ROC
    # =========================================================

    def _build_roc_card(self):
        card = self._build_chart_card(
            "ROC DISCRIMINATION"
        )

        layout = card.layout()

        points = self.performance.get(
            "roc_curve",
            [],
        )

        if not points:
            layout.addWidget(
                self._empty_chart_label(
                    "ROC curve data unavailable"
                )
            )
            return card

        figure, axis = self._create_axis()

        fpr = [
            point["fpr"]
            for point in points
        ]

        tpr = [
            point["tpr"]
            for point in points
        ]

        axis.plot(
            fpr,
            tpr,
            linewidth=2.2,
            label=(
                f"ROC-AUC "
                f"{self._roc_auc(points):.3f}"
            ),
        )

        axis.plot(
            [0, 1],
            [0, 1],
            linestyle="--",
            linewidth=1,
            alpha=0.35,
        )

        threshold = float(
            self.performance.get(
                "production_threshold",
                0.5,
            )
        )

        threshold_point = self._closest_curve_point(
            points,
            "threshold",
            threshold,
        )

        if threshold_point:
            axis.scatter(
                threshold_point["fpr"],
                threshold_point["tpr"],
                s=55,
                zorder=5,
                label=f"Production {threshold:.2f}",
            )

        axis.set_xlabel(
            "False positive rate"
        )

        axis.set_ylabel(
            "True positive rate"
        )

        axis.set_xlim(
            0,
            1,
        )

        axis.set_ylim(
            0,
            1,
        )

        axis.legend(
            frameon=False,
            fontsize=8,
            loc="lower right",
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            260
        )

        layout.addWidget(
            canvas,
            1,
        )

        return card

    # =========================================================
    # Precision / Recall
    # =========================================================

    def _build_precision_recall_card(self):
        card = self._build_chart_card(
            "PRECISION–RECALL OPERATING SPACE"
        )

        layout = card.layout()

        points = self.performance.get(
            "precision_recall_curve",
            [],
        )

        if not points:
            layout.addWidget(
                self._empty_chart_label(
                    "Precision-recall data unavailable"
                )
            )
            return card

        figure, axis = self._create_axis()

        precision = [
            point["precision"]
            for point in points
        ]

        recall = [
            point["recall"]
            for point in points
        ]

        axis.plot(
            recall,
            precision,
            linewidth=2.2,
            label="Precision–recall",
        )

        actual_positive = self.performance.get(
            "actual_positive",
            0,
        )

        sample_count = self.performance.get(
            "sample_count",
            0,
        )

        prevalence = (
            actual_positive / sample_count
            if sample_count
            else 0.0
        )

        axis.axhline(
            prevalence,
            linestyle="--",
            linewidth=1,
            alpha=0.35,
            label=f"Prevalence {prevalence:.3f}",
        )

        threshold = float(
            self.performance.get(
                "production_threshold",
                0.5,
            )
        )

        threshold_point = self._closest_curve_point(
            points,
            "threshold",
            threshold,
        )

        if threshold_point:
            axis.scatter(
                threshold_point["recall"],
                threshold_point["precision"],
                s=55,
                zorder=5,
                label=f"Production {threshold:.2f}",
            )

        axis.set_xlabel(
            "Recall"
        )

        axis.set_ylabel(
            "Precision"
        )

        axis.set_xlim(
            0,
            1,
        )

        axis.set_ylim(
            0,
            1,
        )

        axis.legend(
            frameon=False,
            fontsize=8,
            loc="lower left",
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            260
        )

        layout.addWidget(
            canvas,
            1,
        )

        return card

    # =========================================================
    # Threshold analysis
    # =========================================================

    def _build_threshold_card(self):
        card = self._build_chart_card(
            "THRESHOLD OPERATING ANALYSIS"
        )

        layout = card.layout()

        points = self.performance.get(
            "threshold_analysis",
            [],
        )

        if not points:
            layout.addWidget(
                self._empty_chart_label(
                    "Threshold analysis unavailable"
                )
            )
            return card

        figure, axis = self._create_axis()

        thresholds = [
            point["threshold"]
            for point in points
        ]

        precision = [
            point["precision"]
            for point in points
        ]

        recall = [
            point["recall"]
            for point in points
        ]

        f1 = [
            point["f1"]
            for point in points
        ]

        axis.plot(
            thresholds,
            precision,
            linewidth=1.8,
            label="Precision",
        )

        axis.plot(
            thresholds,
            recall,
            linewidth=1.8,
            label="Recall",
        )

        axis.plot(
            thresholds,
            f1,
            linewidth=2.2,
            label="F1",
        )

        production_threshold = float(
            self.performance.get(
                "production_threshold",
                0.5,
            )
        )

        axis.axvline(
            production_threshold,
            linestyle="--",
            linewidth=1,
            alpha=0.5,
            label=(
                f"Production "
                f"{production_threshold:.2f}"
            ),
        )

        axis.set_xlabel(
            "Decision threshold"
        )

        axis.set_ylabel(
            "Score"
        )

        axis.set_xlim(
            0.05,
            0.95,
        )

        axis.set_ylim(
            0,
            1,
        )

        axis.legend(
            frameon=False,
            fontsize=8,
            loc="best",
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            260
        )

        layout.addWidget(
            canvas,
            1,
        )

        return card

    # =========================================================
    # Calibration
    # =========================================================

    def _build_calibration_card(self):
        card = self._build_chart_card(
            "PROBABILITY CALIBRATION"
        )

        layout = card.layout()

        points = self.performance.get(
            "calibration",
            [],
        )

        if not points:
            layout.addWidget(
                self._empty_chart_label(
                    "Calibration data unavailable"
                )
            )
            return card

        figure, axis = self._create_axis()

        predicted = [
            point["predicted_probability"]
            for point in points
        ]

        observed = [
            point["observed_rate"]
            for point in points
        ]

        axis.plot(
            predicted,
            observed,
            marker="o",
            linewidth=2,
            label="Observed",
        )

        axis.plot(
            [0, 1],
            [0, 1],
            linestyle="--",
            linewidth=1,
            alpha=0.35,
            label="Perfect calibration",
        )

        axis.set_xlabel(
            "Mean predicted probability"
        )

        axis.set_ylabel(
            "Observed churn rate"
        )

        axis.set_xlim(
            0,
            1,
        )

        axis.set_ylim(
            0,
            1,
        )

        axis.legend(
            frameon=False,
            fontsize=8,
            loc="upper left",
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            260
        )

        layout.addWidget(
            canvas,
            1,
        )

        return card

    # =========================================================
    # Probability distribution
    # =========================================================

    def _build_probability_distribution_card(self):
        card = self._build_chart_card(
            "PREDICTION PROBABILITY DISTRIBUTION"
        )

        layout = card.layout()

        distribution = (
            self.performance.get(
                "probability_distribution"
            )
            or {}
        )

        non_churn = distribution.get(
            "non_churn",
            [],
        )

        churn = distribution.get(
            "churn",
            [],
        )

        if not non_churn and not churn:
            layout.addWidget(
                self._empty_chart_label(
                    "Probability distribution unavailable"
                )
            )
            return card

        figure, axis = self._create_axis()

        if non_churn:
            axis.hist(
                non_churn,
                bins=30,
                alpha=0.55,
                density=True,
                label="Actual non-churn",
            )

        if churn:
            axis.hist(
                churn,
                bins=30,
                alpha=0.55,
                density=True,
                label="Actual churn",
            )

        threshold = float(
            self.performance.get(
                "production_threshold",
                0.5,
            )
        )

        axis.axvline(
            threshold,
            linestyle="--",
            linewidth=1.2,
            alpha=0.6,
            label=f"Production {threshold:.2f}",
        )

        axis.set_xlabel(
            "Predicted churn probability"
        )

        axis.set_ylabel(
            "Density"
        )

        axis.set_xlim(
            0,
            1,
        )

        axis.legend(
            frameon=False,
            fontsize=8,
            loc="best",
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        canvas.setMinimumHeight(
            260
        )

        layout.addWidget(
            canvas,
            1,
        )

        return card

    # =========================================================
    # Generic chart helpers
    # =========================================================

    def _build_chart_card(self, title_text):
        card = QFrame()

        card.setObjectName(
            "performanceChartCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            16,
            14,
            16,
            14,
        )

        layout.setSpacing(
            8
        )

        card.setMinimumHeight(
            330
        )

        title = QLabel(
            title_text
        )

        title.setObjectName(
            "performanceChartTitle"
        )

        layout.addWidget(
            title
        )

        return card

    @staticmethod
    def _empty_chart_label(text):
        label = QLabel(
            text
        )

        label.setObjectName(
            "performanceEmpty"
        )

        label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        return label

    @staticmethod
    def _create_axis():
        figure = Figure(
            figsize=(6, 3.5),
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

        return figure, axis

    @staticmethod
    def _finish_axis(
        figure,
        axis,
    ):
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

        figure.tight_layout()

    # =========================================================
    # Data helpers
    # =========================================================

    @staticmethod
    def _format_metric(value):
        try:
            return f"{float(value):.3f}"
        except (
            TypeError,
            ValueError,
        ):
            return "0.000"

    @staticmethod
    def _format_summary_value(
        label_text,
        value,
    ):
        if "rate" in label_text.lower():
            return f"{float(value):.2f}%"

        return f"{int(value):,}"

    @staticmethod
    def _add_value_row(
        layout,
        label_text,
        value_text,
    ):
        row = QHBoxLayout()

        label = QLabel(
            label_text
        )

        label.setObjectName(
            "performanceSectionLabel"
        )

        value = QLabel(
            value_text
        )

        value.setObjectName(
            "performanceCardValue"
        )

        value.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        row.addWidget(
            label
        )

        row.addStretch()

        row.addWidget(
            value
        )

        layout.addLayout(
            row
        )

    @staticmethod
    def _roc_auc(points):
        if len(points) < 2:
            return 0.0

        ordered = sorted(
            points,
            key=lambda point: point["fpr"],
        )

        area = 0.0

        for previous, current in zip(
            ordered,
            ordered[1:],
        ):
            width = (
                current["fpr"]
                - previous["fpr"]
            )

            height = (
                current["tpr"]
                + previous["tpr"]
            ) / 2

            area += width * height

        return area

    @staticmethod
    def _closest_curve_point(
        points,
        threshold_key,
        target,
    ):
        candidates = [
            point
            for point in points
            if point.get(threshold_key) is not None
        ]

        if not candidates:
            return None

        return min(
            candidates,
            key=lambda point: abs(
                float(point[threshold_key])
                - float(target)
            ),
        )
