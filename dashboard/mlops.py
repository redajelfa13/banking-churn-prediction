from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class MLOpsPage(QWidget):
    """Production MLOps monitoring and model lifecycle page."""

    def __init__(self, dashboard_data):
        super().__init__()

        self.setObjectName(
            "mlopsPage"
        )

        self.dashboard_data = dashboard_data

        self._build_page()

    # =========================================================
    # Page
    # =========================================================

    def _build_page(self):
        outer_layout = QVBoxLayout(
            self
        )

        outer_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        scroll = QScrollArea()

        scroll.setWidgetResizable(
            True
        )

        scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        content = QWidget()

        content.setObjectName(
            "mlopsContent"
        )

        root_layout = QVBoxLayout(
            content
        )

        root_layout.setContentsMargins(
            34,
            28,
            34,
            34,
        )

        root_layout.setSpacing(
            20
        )

        # -----------------------------------------------------
        # Header
        # -----------------------------------------------------

        header = QFrame()

        header.setObjectName(
            "header"
        )

        header_layout = QHBoxLayout(
            header
        )

        header_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        title_layout = QVBoxLayout()

        title_layout.setSpacing(
            5
        )

        title = QLabel(
            "MLOps Monitoring"
        )

        title.setObjectName(
            "pageTitle"
        )

        title_layout.addWidget(
            title
        )

        description = QLabel(
            "Production model health, drift detection, inference monitoring and candidate evaluation"
        )

        description.setObjectName(
            "pageDescription"
        )

        description.setWordWrap(
            True
        )

        title_layout.addWidget(
            description
        )

        header_layout.addLayout(
            title_layout
        )

        header_layout.addStretch()

        environment = QLabel(
            "PRODUCTION"
        )

        environment.setObjectName(
            "environmentBadge"
        )

        environment.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        environment.setMinimumWidth(
            120
        )

        environment.setMinimumHeight(
            34
        )

        header_layout.addWidget(
            environment
        )

        root_layout.addWidget(
            header
        )

        # -----------------------------------------------------
        # Operational health
        # -----------------------------------------------------

        root_layout.addWidget(
            self._build_health_summary()
        )

        # -----------------------------------------------------
        # Model lifecycle
        # -----------------------------------------------------

        model_grid = QGridLayout()

        model_grid.setHorizontalSpacing(
            16
        )

        model_grid.setVerticalSpacing(
            16
        )

        model_grid.addWidget(
            self._build_production_card(),
            0,
            0,
        )

        model_grid.addWidget(
            self._build_candidate_card(),
            0,
            1,
        )

        root_layout.addLayout(
            model_grid
        )

        # -----------------------------------------------------
        # Monitoring
        # -----------------------------------------------------

        monitoring_grid = QGridLayout()

        monitoring_grid.setHorizontalSpacing(
            16
        )

        monitoring_grid.setVerticalSpacing(
            16
        )

        monitoring_grid.addWidget(
            self._build_drift_card(),
            0,
            0,
        )

        monitoring_grid.addWidget(
            self._build_monitoring_card(),
            0,
            1,
        )

        root_layout.addLayout(
            monitoring_grid
        )

        # -----------------------------------------------------
        # Performance
        # -----------------------------------------------------

        root_layout.addWidget(
            self._build_performance_card()
        )

        # -----------------------------------------------------
        # Explainability
        # -----------------------------------------------------

        root_layout.addWidget(
            self._build_global_feature_importance_card()
        )

        root_layout.addWidget(
            self._build_scenario_shap_card()
        )

        root_layout.addWidget(
            self._build_directional_shap_card()
        )

        # -----------------------------------------------------
        # Monitoring history
        # -----------------------------------------------------

        root_layout.addWidget(
            self._build_monitoring_history_card()
        )

        # -----------------------------------------------------
        # Promotion history
        # -----------------------------------------------------

        root_layout.addWidget(
            self._build_promotion_history_card()
        )

        root_layout.addStretch()

        scroll.setWidget(
            content
        )

        outer_layout.addWidget(
            scroll
        )

    # =========================================================
    # Health summary
    # =========================================================

    def _build_health_summary(self):
        production = (
            self.dashboard_data.get(
                "production"
            )
            or {}
        )

        candidate = (
            self.dashboard_data.get(
                "candidate"
            )
            or {}
        )

        drift = (
            self.dashboard_data.get(
                "drift"
            )
            or {}
        )

        monitoring = (
            self.dashboard_data.get(
                "monitoring"
            )
            or {}
        )

        production_status = str(
            production.get(
                "status",
                "unknown",
            )
        ).upper()

        drift_detected = bool(
            drift.get(
                "drift_detected",
                False,
            )
        )

        monitoring_available = bool(
            monitoring
        )

        candidate_available = bool(
            candidate
        )

        card = QFrame()

        card.setObjectName(
            "performanceSummaryCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20,
            16,
            20,
            16,
        )

        layout.setSpacing(
            12
        )

        title = QLabel(
            "MODEL HEALTH"
        )

        title.setObjectName(
            "performanceCardTitle"
        )

        layout.addWidget(
            title
        )

        grid = QGridLayout()

        grid.setHorizontalSpacing(
            30
        )

        grid.setVerticalSpacing(
            10
        )

        self._add_health_item(
            grid,
            0,
            0,
            "Production",
            (
                production_status
                if production_status != "UNKNOWN"
                else "UNAVAILABLE"
            ),
            production_status == "PRODUCTION",
        )

        self._add_health_item(
            grid,
            0,
            1,
            "Data Drift",
            (
                "DRIFT DETECTED"
                if drift_detected
                else "NORMAL"
            ),
            not drift_detected,
        )

        self._add_health_item(
            grid,
            0,
            2,
            "Monitoring",
            (
                "ACTIVE"
                if monitoring_available
                else "UNAVAILABLE"
            ),
            monitoring_available,
        )

        self._add_health_item(
            grid,
            0,
            3,
            "Candidate",
            (
                "AVAILABLE"
                if candidate_available
                else "NONE"
            ),
            candidate_available,
        )

        layout.addLayout(
            grid
        )

        return card

    @staticmethod
    def _add_health_item(
        grid,
        row,
        column,
        label_text,
        value_text,
        healthy,
    ):
        container = QVBoxLayout()

        container.setSpacing(
            3
        )

        label = QLabel(
            str(label_text).upper()
        )

        label.setObjectName(
            "performanceSectionLabel"
        )

        value = QLabel(
            str(value_text)
        )

        value.setObjectName(
            "performanceCardValue"
        )

        if healthy:
            value.setProperty(
                "status",
                "healthy",
            )
        else:
            value.setProperty(
                "status",
                "warning",
            )

        container.addWidget(
            label
        )

        container.addWidget(
            value
        )

        wrapper = QWidget()

        wrapper.setLayout(
            container
        )

        grid.addWidget(
            wrapper,
            row,
            column,
        )

    # =========================================================
    # Production
    # =========================================================

    def _build_production_card(self):
        production = (
            self.dashboard_data.get(
                "production"
            )
            or {}
        )

        card = self._build_card(
            "PRODUCTION MODEL"
        )

        layout = card.layout()

        self._add_row(
            layout,
            "Model",
            production.get(
                "model",
                "Unknown",
            ),
        )

        self._add_row(
            layout,
            "Scenario",
            self._format_scenario(
                production.get(
                    "scenario",
                    "Unknown",
                )
            ),
        )

        self._add_row(
            layout,
            "Version",
            production.get(
                "version",
                "Unknown",
            ),
        )

        self._add_row(
            layout,
            "Status",
            str(
                production.get(
                    "status",
                    "Unknown",
                )
            ).upper(),
        )

        self._add_row(
            layout,
            "Registered",
            self._format_timestamp(
                production.get(
                    "registered_at"
                )
            ),
        )

        self._add_row(
            layout,
            "SHA256",
            self._short_hash(
                production.get(
                    "sha256"
                )
            ),
        )

        return card

    # =========================================================
    # Candidate
    # =========================================================

    def _build_candidate_card(self):
        candidate = (
            self.dashboard_data.get(
                "candidate"
            )
            or {}
        )

        metrics = (
            candidate.get(
                "metrics"
            )
            or {}
        )

        card = self._build_card(
            "CANDIDATE MODEL"
        )

        layout = card.layout()

        self._add_row(
            layout,
            "Model",
            candidate.get(
                "model",
                "None",
            ),
        )

        self._add_row(
            layout,
            "Scenario",
            self._format_scenario(
                candidate.get(
                    "scenario",
                    "Unknown",
                )
            ),
        )

        self._add_row(
            layout,
            "Version",
            candidate.get(
                "version",
                "None",
            ),
        )

        self._add_row(
            layout,
            "PR-AUC",
            self._format_metric(
                metrics.get(
                    "pr_auc"
                )
            ),
        )

        self._add_row(
            layout,
            "F1",
            self._format_metric(
                metrics.get(
                    "f1"
                )
            ),
        )

        self._add_row(
            layout,
            "MCC",
            self._format_metric(
                metrics.get(
                    "mcc"
                )
            ),
        )

        self._add_row(
            layout,
            "Registered",
            self._format_timestamp(
                candidate.get(
                    "registered_at"
                )
            ),
        )

        return card

    # =========================================================
    # Drift
    # =========================================================

    def _build_drift_card(self):
        drift = (
            self.dashboard_data.get(
                "drift"
            )
            or {}
        )

        feature_drift = (
            drift.get(
                "feature_drift"
            )
            or {}
        )

        prediction_drift = (
            drift.get(
                "prediction_drift"
            )
            or {}
        )

        card = self._build_card(
            "DRIFT MONITORING"
        )

        layout = card.layout()

        drift_detected = bool(
            drift.get(
                "drift_detected",
                False,
            )
        )

        self._add_status_row(
            layout,
            "Overall status",
            (
                "DRIFT DETECTED"
                if drift_detected
                else "NORMAL"
            ),
            not drift_detected,
        )

        self._add_row(
            layout,
            "Reference rows",
            self._format_integer(
                drift.get(
                    "reference_rows",
                    0,
                )
            ),
        )

        self._add_row(
            layout,
            "Current rows",
            self._format_integer(
                drift.get(
                    "current_rows",
                    0,
                )
            ),
        )

        self._add_row(
            layout,
            "Features checked",
            self._format_integer(
                drift.get(
                    "features_checked",
                    0,
                )
            ),
        )

        self._add_row(
            layout,
            "Drifted features",
            self._format_integer(
                feature_drift.get(
                    "drifted_features",
                    0,
                )
            ),
        )

        self._add_row(
            layout,
            "Max feature PSI",
            self._format_metric(
                feature_drift.get(
                    "max_psi"
                )
            ),
        )

        self._add_row(
            layout,
            "Mean feature PSI",
            self._format_metric(
                feature_drift.get(
                    "mean_psi"
                )
            ),
        )

        self._add_row(
            layout,
            "Prediction PSI",
            self._format_metric(
                prediction_drift.get(
                    "psi"
                )
            ),
        )

        self._add_row(
            layout,
            "Drift threshold",
            self._format_metric(
                drift.get(
                    "drift_threshold"
                )
            ),
        )

        return card

    # =========================================================
    # Latest monitoring
    # =========================================================

    def _build_monitoring_card(self):
        monitoring = (
            self.dashboard_data.get(
                "monitoring"
            )
            or {}
        )

        model = (
            monitoring.get(
                "model"
            )
            or {}
        )

        inference = (
            monitoring.get(
                "inference"
            )
            or {}
        )

        card = self._build_card(
            "LATEST MONITORING RUN"
        )

        layout = card.layout()

        self._add_row(
            layout,
            "Model",
            model.get(
                "model",
                "Unknown",
            ),
        )

        self._add_row(
            layout,
            "Scenario",
            self._format_scenario(
                model.get(
                    "scenario",
                    "Unknown",
                )
            ),
        )

        self._add_row(
            layout,
            "Threshold",
            self._format_metric(
                model.get(
                    "threshold"
                )
            ),
        )

        self._add_row(
            layout,
            "Clients scored",
            self._format_integer(
                inference.get(
                    "total_clients",
                    0,
                )
            ),
        )

        self._add_row(
            layout,
            "Predicted churn",
            self._format_integer(
                inference.get(
                    "predicted_churn",
                    0,
                )
            ),
        )

        self._add_row(
            layout,
            "Churn rate",
            self._format_percent(
                inference.get(
                    "predicted_churn_rate"
                )
            ),
        )

        self._add_row(
            layout,
            "Mean probability",
            self._format_percent(
                inference.get(
                    "mean_churn_probability"
                )
            ),
        )

        timestamp_label = QLabel(
            "Run: "
            + self._format_timestamp(
                monitoring.get(
                    "timestamp"
                )
            )
        )

        timestamp_label.setObjectName(
            "cardDescription"
        )

        timestamp_label.setWordWrap(
            True
        )

        layout.addWidget(
            timestamp_label
        )

        return card

    # =========================================================
    # Performance
    # =========================================================

    def _build_performance_card(self):
        monitoring = (
            self.dashboard_data.get(
                "monitoring"
            )
            or {}
        )

        metrics = (
            monitoring.get(
                "model_test_metrics"
            )
            or {}
        )

        card = self._build_card(
            "MODEL PERFORMANCE"
        )

        layout = card.layout()

        metric_grid = QGridLayout()

        metric_grid.setHorizontalSpacing(
            30
        )

        metric_grid.setVerticalSpacing(
            10
        )

        metrics_to_show = [
            ("PR-AUC", "pr_auc"),
            ("ROC-AUC", "roc_auc"),
            ("F1", "f1"),
            ("Precision", "precision"),
            ("Recall", "recall"),
            ("MCC", "mcc"),
            ("Accuracy", "accuracy"),
            ("Balanced Accuracy", "balanced_accuracy"),
        ]

        for index, (label, key) in enumerate(
            metrics_to_show
        ):
            row = index // 4
            column = index % 4

            self._add_metric_item(
                metric_grid,
                row,
                column,
                label,
                metrics.get(
                    key
                ),
            )

        layout.addLayout(
            metric_grid
        )

        confusion = [
            (
                "True Positive",
                metrics.get(
                    "true_positive"
                ),
            ),
            (
                "True Negative",
                metrics.get(
                    "true_negative"
                ),
            ),
            (
                "False Positive",
                metrics.get(
                    "false_positive"
                ),
            ),
            (
                "False Negative",
                metrics.get(
                    "false_negative"
                ),
            ),
        ]

        confusion_layout = QHBoxLayout()

        confusion_layout.setSpacing(
            18
        )

        for label, value in confusion:
            item = QVBoxLayout()

            item.setSpacing(
                3
            )

            label_widget = QLabel(
                label
            )

            label_widget.setObjectName(
                "performanceSectionLabel"
            )

            value_widget = QLabel(
                self._format_integer(
                    value
                )
            )

            value_widget.setObjectName(
                "performanceCardValue"
            )

            item.addWidget(
                label_widget
            )

            item.addWidget(
                value_widget
            )

            wrapper = QWidget()

            wrapper.setLayout(
                item
            )

            confusion_layout.addWidget(
                wrapper
            )

        layout.addLayout(
            confusion_layout
        )

        return card

    # =========================================================
    # Feature drift
    # =========================================================

    def _build_feature_drift_card(self):
        drift = (
            self.dashboard_data.get(
                "drift"
            )
            or {}
        )

        feature_drift = (
            self.dashboard_data.get(
                "feature_drift"
            )
        )

        card = self._build_card(
            "FEATURE DRIFT"
        )

        layout = card.layout()

        if feature_drift is not None:
            rows = feature_drift.to_dict(
                "records"
            )
        else:
            rows = (
                drift.get(
                    "feature_drift",
                    {},
                )
                .get(
                    "top_drifted_features",
                    [],
                )
            )

        if not rows:
            empty = QLabel(
                "No feature drift data available."
            )

            empty.setObjectName(
                "cardDescription"
            )

            layout.addWidget(
                empty
            )

            return card

        table = QTableWidget()

        table.setObjectName(
            "mlopsTable"
        )

        table.setColumnCount(
            3
        )

        table.setHorizontalHeaderLabels(
            [
                "Feature",
                "PSI",
                "Status",
            ]
        )

        table.setRowCount(
            min(
                len(rows),
                10,
            )
        )

        table.verticalHeader().setVisible(
            False
        )

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        table.setSelectionMode(
            QTableWidget.SelectionMode.NoSelection
        )

        header = table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        for row_index, row in enumerate(
            rows[:10]
        ):
            feature = row.get(
                "feature",
                "Unknown",
            )

            psi = row.get(
                "psi"
            )

            detected = bool(
                row.get(
                    "drift_detected",
                    False,
                )
            )

            table.setItem(
                row_index,
                0,
                QTableWidgetItem(
                    str(feature)
                ),
            )

            table.setItem(
                row_index,
                1,
                QTableWidgetItem(
                    self._format_metric(
                        psi
                    )
                ),
            )

            table.setItem(
                row_index,
                2,
                QTableWidgetItem(
                    (
                        "DRIFT"
                        if detected
                        else "NORMAL"
                    )
                ),
            )

        table.setMinimumHeight(
            280
        )

        layout.addWidget(
            table
        )

        return card

    # =========================================================
    # Monitoring history
    # =========================================================

    def _build_monitoring_history_card(self):
        history = (
            self.dashboard_data.get(
                "monitoring_history"
            )
            or []
        )

        card = self._build_card(
            "MODEL PERFORMANCE HISTORY"
        )

        layout = card.layout()

        if not history:
            layout.addWidget(
                self._empty_chart_label(
                    "No monitoring history available."
                )
            )

            return card

        figure, axis = self._create_axis()

        ordered_history = sorted(
            history,
            key=lambda record: str(
                record.get(
                    "timestamp",
                    "",
                )
            ),
        )

        points = []

        for record in ordered_history:
            metrics = (
                record.get(
                    "model_test_metrics"
                )
                or {}
            )

            timestamp = record.get(
                "timestamp"
            )

            if timestamp is None:
                continue

            values = (
                metrics.get("pr_auc"),
                metrics.get("roc_auc"),
                metrics.get("f1"),
                metrics.get("mcc"),
            )

            if not all(
                value is not None
                for value in values
            ):
                continue

            points.append(
                (
                    self._format_timestamp(
                        timestamp
                    ),
                    values,
                )
            )

        if not points:
            layout.addWidget(
                self._empty_chart_label(
                    "No model performance history available."
                )
            )

            return card

        x_values = list(
            range(
                len(points)
            )
        )

        metric_definitions = (
            ("PR-AUC", 0),
            ("ROC-AUC", 1),
            ("F1", 2),
            ("MCC", 3),
        )

        for label, metric_index in metric_definitions:
            y_values = [
                values[metric_index]
                for _, values in points
            ]

            axis.plot(
                x_values,
                y_values,
                marker="o",
                markersize=3,
                linewidth=1.6,
                label=label,
            )

        axis.set_ylim(
            0.0,
            1.0,
        )

        axis.set_ylabel(
            "Score"
        )

        if len(points) == 1:
            axis.set_xticks(
                [0]
            )

            axis.set_xticklabels(
                [points[0][0]]
            )
        else:
            tick_count = min(
                len(points),
                6,
            )

            tick_indexes = [
                round(index)
                for index in (
                    __import__("numpy").linspace(
                        0,
                        len(points) - 1,
                        tick_count,
                    )
                )
            ]

            axis.set_xticks(
                tick_indexes
            )

            axis.set_xticklabels(
                [
                    points[index][0]
                    for index in tick_indexes
                ],
                rotation=25,
                ha="right",
            )

        axis.legend(
            loc="upper left",
            frameon=False,
            fontsize=8,
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setStyleSheet(
            "background: #0a1711;"
        )

        canvas.setAutoFillBackground(
            True
        )

        layout.addWidget(
            canvas
        )

        latest_values = points[-1][1]

        summary = QLabel(
            "LATEST  •  "
            f"PR-AUC {latest_values[0]:.3f}  •  "
            f"ROC-AUC {latest_values[1]:.3f}  •  "
            f"F1 {latest_values[2]:.3f}  •  "
            f"MCC {latest_values[3]:.3f}"
        )

        summary.setObjectName(
            "cardDescription"
        )

        summary.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            summary
        )

        return card

    # =========================================================
    # Promotion history
    # =========================================================

    def _build_promotion_history_card(self):
        history = (
            self.dashboard_data.get(
                "promotion_history"
            )
            or []
        )

        card = self._build_card(
            "PROMOTION HISTORY"
        )

        layout = card.layout()

        if not history:
            layout.addWidget(
                self._empty_chart_label(
                    "No promotion history available."
                )
            )

            return card

        ordered_history = sorted(
            history,
            key=lambda record: str(
                record.get(
                    "timestamp",
                    "",
                )
            ),
            reverse=True,
        )

        table = QTableWidget()

        table.setObjectName(
            "mlopsTable"
        )

        table.setColumnCount(
            7
        )

        table.setHorizontalHeaderLabels(
            [
                "Time",
                "Decision",
                "Candidate",
                "Metric",
                "Candidate",
                "Production",
                "Reason",
            ]
        )

        table.setRowCount(
            len(ordered_history)
        )

        table.verticalHeader().setVisible(
            False
        )

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        table.setSelectionMode(
            QTableWidget.SelectionMode.NoSelection
        )

        table.setWordWrap(
            True
        )

        header = table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            5,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            6,
            QHeaderView.ResizeMode.Stretch,
        )

        for row_index, record in enumerate(
            ordered_history
        ):
            timestamp = self._format_timestamp(
                record.get(
                    "timestamp"
                )
            )

            decision = str(
                record.get(
                    "decision",
                    "UNKNOWN",
                )
            ).upper()

            candidate_version = record.get(
                "candidate_version"
            )

            candidate_model = record.get(
                "candidate_model",
                "Unknown",
            )

            candidate_label = (
                f"{candidate_version or 'N/A'} "
                f"• {candidate_model}"
            )

            metric = str(
                record.get(
                    "metric",
                    "N/A",
                )
            ).upper()

            candidate_value = (
                record.get(
                    "candidate_value"
                )
            )

            production_value = (
                record.get(
                    "production_value"
                )
            )

            reason = str(
                record.get(
                    "reason",
                    "No reason provided.",
                )
            )

            values = [
                timestamp,
                decision,
                candidate_label,
                metric,
                self._format_metric(
                    candidate_value
                ),
                self._format_metric(
                    production_value
                ),
                reason,
            ]

            for column_index, value in enumerate(
                values
            ):
                item = QTableWidgetItem(
                    str(value)
                )

                table.setItem(
                    row_index,
                    column_index,
                    item,
                )

        table.setMinimumHeight(
            160
        )

        layout.addWidget(
            table
        )

        return card

    # =========================================================
    # Feature risk monitoring
    # =========================================================

    def _build_global_feature_importance_card(self):
        feature_importance = (
            self.dashboard_data.get(
                "global_feature_importance"
            )
        )

        feature_drift = (
            self.dashboard_data.get(
                "feature_drift"
            )
        )

        drift = (
            self.dashboard_data.get(
                "drift"
            )
            or {}
        )

        card = self._build_card(
            "FEATURE RISK MONITORING"
        )

        layout = card.layout()

        if feature_importance is None or feature_drift is None:
            layout.addWidget(
                self._empty_chart_label(
                    "Feature risk monitoring data unavailable."
                )
            )

            return card

        if (
            feature_importance.empty
            or feature_drift.empty
        ):
            layout.addWidget(
                self._empty_chart_label(
                    "Feature risk monitoring data unavailable."
                )
            )

            return card

        importance_columns = {
            "feature",
            "mean_abs_shap",
        }

        drift_columns = {
            "feature",
            "psi",
        }

        if not importance_columns.issubset(
            feature_importance.columns
        ):
            layout.addWidget(
                self._empty_chart_label(
                    "Feature importance data is incomplete."
                )
            )

            return card

        if not drift_columns.issubset(
            feature_drift.columns
        ):
            layout.addWidget(
                self._empty_chart_label(
                    "Feature drift data is incomplete."
                )
            )

            return card

        rows = (
            feature_importance[
                [
                    "feature",
                    "mean_abs_shap",
                ]
            ]
            .merge(
                feature_drift[
                    [
                        "feature",
                        "psi",
                    ]
                ],
                on="feature",
                how="inner",
            )
            .dropna()
        )

        if rows.empty:
            layout.addWidget(
                self._empty_chart_label(
                    "No overlapping feature risk data available."
                )
            )

            return card

        threshold = float(
            drift.get(
                "drift_threshold",
                0.2,
            )
        )

        figure, axis = self._create_axis()

        axis.scatter(
            rows["mean_abs_shap"],
            rows["psi"],
            s=42,
            alpha=0.85,
        )

        axis.axhline(
            threshold,
            linewidth=1.0,
            linestyle="--",
            alpha=0.7,
        )

        axis.set_xlabel(
            "Mean |SHAP| importance"
        )

        axis.set_ylabel(
            "PSI drift"
        )

        axis.tick_params(
            axis="both",
            labelsize=8,
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setStyleSheet(
            "background: #0a1711;"
        )

        canvas.setAutoFillBackground(
            True
        )

        layout.addWidget(
            canvas
        )

        highest_importance = (
            rows.sort_values(
                "mean_abs_shap",
                ascending=False,
            )
            .iloc[0]
        )

        highest_psi = (
            rows.sort_values(
                "psi",
                ascending=False,
            )
            .iloc[0]
        )

        summary = QLabel(
            f"TOP DRIVER  •  "
            f"{highest_importance['feature']}  •  "
            f"MEAN |SHAP| "
            f"{float(highest_importance['mean_abs_shap']):.3f}  •  "
            f"HIGHEST PSI  "
            f"{highest_psi['feature']} "
            f"{float(highest_psi['psi']):.3f}  •  "
            f"THRESHOLD {threshold:.2f}"
        )

        summary.setObjectName(
            "cardDescription"
        )

        summary.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            summary
        )

        return card

    # =========================================================
    # Scenario SHAP summary
    # =========================================================

    def _build_scenario_shap_card(self):
        scenario_shap = (
            self.dashboard_data.get(
                "scenario_shap_summary"
            )
        )

        card = self._build_card(
            "SCENARIO SHAP ANALYSIS"
        )

        layout = card.layout()

        if scenario_shap is None:
            layout.addWidget(
                self._empty_chart_label(
                    "No scenario SHAP data available."
                )
            )

            return card

        if scenario_shap.empty:
            layout.addWidget(
                self._empty_chart_label(
                    "No scenario SHAP data available."
                )
            )

            return card

        required_columns = {
            "feature",
            "overall_mean_abs_shap",
            "dominant_scenario",
        }

        if not required_columns.issubset(
            scenario_shap.columns
        ):
            layout.addWidget(
                self._empty_chart_label(
                    "Scenario SHAP data is incomplete."
                )
            )

            return card

        rows = (
            scenario_shap[
                [
                    "feature",
                    "overall_mean_abs_shap",
                    "dominant_scenario",
                ]
            ]
            .dropna()
            .sort_values(
                "overall_mean_abs_shap",
                ascending=False,
            )
            .head(10)
        )

        if rows.empty:
            layout.addWidget(
                self._empty_chart_label(
                    "No scenario SHAP data available."
                )
            )

            return card

        rows = rows.iloc[::-1]

        figure, axis = self._create_axis()

        labels = [
            f"{feature}  [{self._format_scenario(scenario)}]"
            for feature, scenario in zip(
                rows["feature"].astype(str),
                rows["dominant_scenario"].astype(str),
            )
        ]

        axis.barh(
            labels,
            rows["overall_mean_abs_shap"],
        )

        axis.set_xlabel(
            "Overall Mean |SHAP|"
        )

        axis.tick_params(
            axis="y",
            labelsize=8,
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setStyleSheet(
            "background: #0a1711;"
        )

        canvas.setAutoFillBackground(
            True
        )

        layout.addWidget(
            canvas
        )

        top_row = rows.iloc[-1]

        summary = QLabel(
            f"TOP DRIVER  •  "
            f"{top_row['feature']}  •  "
            f"DOMINANT {self._format_scenario(top_row['dominant_scenario'])}  •  "
            f"MEAN |SHAP| "
            f"{float(top_row['overall_mean_abs_shap']):.3f}"
        )

        summary.setObjectName(
            "cardDescription"
        )

        summary.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            summary
        )

        return card

    # =========================================================
    # Directional SHAP analysis
    # =========================================================

    def _build_directional_shap_card(self):
        directional = (
            self.dashboard_data.get(
                "directional_analysis"
            )
        )

        card = self._build_card(
            "DIRECTIONAL SHAP ANALYSIS"
        )

        layout = card.layout()

        if directional is None:
            layout.addWidget(
                self._empty_chart_label(
                    "No directional SHAP data available."
                )
            )

            return card

        if directional.empty:
            layout.addWidget(
                self._empty_chart_label(
                    "No directional SHAP data available."
                )
            )

            return card

        required_columns = {
            "feature",
            "mean_abs_shap",
            "mean_shap",
            "positive_shap_pct",
            "negative_shap_pct",
        }

        if not required_columns.issubset(
            directional.columns
        ):
            layout.addWidget(
                self._empty_chart_label(
                    "Directional SHAP data is incomplete."
                )
            )

            return card

        rows = (
            directional[
                [
                    "feature",
                    "mean_abs_shap",
                    "mean_shap",
                    "positive_shap_pct",
                    "negative_shap_pct",
                ]
            ]
            .dropna()
            .sort_values(
                "mean_abs_shap",
                ascending=False,
            )
            .head(10)
        )

        if rows.empty:
            layout.addWidget(
                self._empty_chart_label(
                    "No directional SHAP data available."
                )
            )

            return card

        rows = rows.iloc[::-1]

        figure, axis = self._create_axis()

        axis.barh(
            rows["feature"].astype(str),
            rows["mean_shap"],
        )

        axis.axvline(
            0.0,
            linewidth=1.0,
            alpha=0.7,
        )

        axis.set_xlabel(
            "Mean SHAP contribution"
        )

        axis.tick_params(
            axis="y",
            labelsize=8,
        )

        self._finish_axis(
            figure,
            axis,
        )

        canvas = FigureCanvasQTAgg(
            figure
        )

        canvas.setStyleSheet(
            "background: #0a1711;"
        )

        canvas.setAutoFillBackground(
            True
        )

        layout.addWidget(
            canvas
        )

        top_row = rows.iloc[-1]

        direction = (
            "NEGATIVE"
            if float(top_row["mean_shap"]) < 0
            else "POSITIVE"
        )

        negative_pct = (
            float(top_row["negative_shap_pct"]) * 100
        )

        positive_pct = (
            float(top_row["positive_shap_pct"]) * 100
        )

        summary = QLabel(
            f"TOP DRIVER  •  "
            f"{top_row['feature']}  •  "
            f"{direction}  •  "
            f"MEAN SHAP {float(top_row['mean_shap']):.3f}  •  "
            f"NEG {negative_pct:.1f}% / "
            f"POS {positive_pct:.1f}%"
        )

        summary.setObjectName(
            "cardDescription"
        )

        summary.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            summary
        )

        return card

    # =========================================================
    # Chart helpers
    # =========================================================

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
    # Generic UI helpers
    # =========================================================

    @staticmethod
    def _build_card(title_text):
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
            title_text
        )

        title.setObjectName(
            "performanceCardTitle"
        )

        layout.addWidget(
            title
        )

        return card

    @staticmethod
    def _add_row(
        layout,
        label_text,
        value_text,
    ):
        row = QHBoxLayout()

        label = QLabel(
            str(label_text)
        )

        label.setObjectName(
            "performanceSectionLabel"
        )

        value = QLabel(
            str(value_text)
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
    def _add_status_row(
        layout,
        label_text,
        value_text,
        healthy,
    ):
        row = QHBoxLayout()

        label = QLabel(
            str(label_text)
        )

        label.setObjectName(
            "performanceSectionLabel"
        )

        value = QLabel(
            str(value_text)
        )

        value.setObjectName(
            "performanceCardValue"
        )

        value.setProperty(
            "status",
            (
                "healthy"
                if healthy
                else "warning"
            ),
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
    def _add_metric_item(
        grid,
        row,
        column,
        label_text,
        value,
    ):
        container = QVBoxLayout()

        container.setSpacing(
            3
        )

        label = QLabel(
            str(label_text)
        )

        label.setObjectName(
            "performanceSectionLabel"
        )

        value_widget = QLabel(
            MLOpsPage._format_metric(
                value
            )
        )

        value_widget.setObjectName(
            "performanceCardValue"
        )

        container.addWidget(
            label
        )

        container.addWidget(
            value_widget
        )

        wrapper = QWidget()

        wrapper.setLayout(
            container
        )

        grid.addWidget(
            wrapper,
            row,
            column,
        )

    @staticmethod
    def _format_scenario(value):
        return (
            str(value)
            .replace(
                "_",
                " ",
            )
            .title()
        )

    @staticmethod
    def _format_metric(value):
        if value is None:
            return "N/A"

        try:
            return f"{float(value):.3f}"
        except (
            TypeError,
            ValueError,
        ):
            return "N/A"

    @staticmethod
    def _format_percent(value):
        if value is None:
            return "N/A"

        try:
            return f"{float(value) * 100:.2f}%"
        except (
            TypeError,
            ValueError,
        ):
            return "N/A"

    @staticmethod
    def _format_integer(value):
        try:
            return f"{int(value):,}"
        except (
            TypeError,
            ValueError,
        ):
            return "0"

    @staticmethod
    def _format_timestamp(value):
        if not value:
            return "Unavailable"

        text = str(value)

        if "T" in text:
            text = text.replace(
                "T",
                " ",
                1,
            )

        if "+" in text:
            text = text.split(
                "+",
                1,
            )[0]

        return text

    @staticmethod
    def _short_hash(value):
        if not value:
            return "Unavailable"

        text = str(value)

        if len(text) <= 16:
            return text

        return (
            text[:8]
            + "..."
            + text[-8:]
        )
