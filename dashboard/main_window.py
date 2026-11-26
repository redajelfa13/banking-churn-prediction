from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QVBoxLayout,
    QWidget,
)

from dashboard.data.loader import DashboardDataLoader
from dashboard.model_performance import ModelPerformancePage
from dashboard.explainability import ExplainabilityPage
from dashboard.mlops import MLOpsPage
from dashboard.pipeline import PipelinePage


class NumericTableWidgetItem(QTableWidgetItem):
    def __lt__(self, other):
        if isinstance(other, QTableWidgetItem):
            left_value = self.data(
                Qt.ItemDataRole.UserRole
            )

            right_value = other.data(
                Qt.ItemDataRole.UserRole
            )

            if (
                isinstance(left_value, (int, float))
                and isinstance(right_value, (int, float))
            ):
                return left_value < right_value

        return super().__lt__(other)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "PFA Churn Intelligence"
        )

        self.setMinimumSize(
            1200,
            760,
        )

        self.resize(
            1440,
            900,
        )

        self.data_loader = DashboardDataLoader()
        self.dashboard_data = self.data_loader.load_all()

        self._build_interface()
        self._apply_theme()

    # =========================================================
    # Interface
    # =========================================================

    def _build_interface(self):
        central_widget = QWidget()
        central_widget.setObjectName(
            "centralWidget"
        )

        self.setCentralWidget(
            central_widget
        )

        root_layout = QHBoxLayout(
            central_widget
        )

        root_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        root_layout.setSpacing(
            0
        )

        sidebar = self._build_sidebar()

        self.page_stack = QStackedWidget()

        overview_page = self._build_content()

        self.page_stack.addWidget(
            overview_page
        )

        customers_page = self._build_customers_page()

        self.page_stack.addWidget(
            customers_page
        )

        model_performance_page = ModelPerformancePage(
            self.dashboard_data["model_performance"]
        )

        self.page_stack.addWidget(
            model_performance_page
        )

        explainability_page = ExplainabilityPage(
            self.dashboard_data
        )

        self.page_stack.addWidget(
            explainability_page
        )

        mlops_page = MLOpsPage(
            self.dashboard_data
        )

        self.page_stack.addWidget(
            mlops_page
        )

        model_registry_page = self._build_model_registry_page()

        self.page_stack.addWidget(
            model_registry_page
        )

        pipeline_page = PipelinePage(
            self.dashboard_data
        )

        self.page_stack.addWidget(
            pipeline_page
        )

        root_layout.addWidget(
            sidebar
        )

        root_layout.addWidget(
            self.page_stack
        )

        for index, button in enumerate(
            self.navigation_buttons
        ):
            button.clicked.connect(
                lambda checked=False, page_index=index:
                self._navigate_to_page(
                    page_index
                )
            )
            # =========================================================
    # Model Registry page
    # =========================================================

    def _build_model_registry_page(self):
        page = QFrame()

        page.setObjectName(
            "content"
        )

        layout = QVBoxLayout(
            page
        )

        layout.setContentsMargins(
            34,
            30,
            34,
            30,
        )

        layout.setSpacing(
            18
        )

        title = QLabel(
            "Model Registry"
        )

        title.setObjectName(
            "pageTitle"
        )

        layout.addWidget(
            title
        )

        description = QLabel(
            "Registered model versions, lifecycle state, evaluation performance and artifact integrity."
        )

        description.setObjectName(
            "pageDescription"
        )

        description.setWordWrap(
            True
        )

        layout.addWidget(
            description
        )

        models = (
            self.dashboard_data.get(
                "model_history",
                []
            )
            or []
        )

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

        archived_models = [
            model
            for model in models
            if model.get("status") == "archived"
        ]

        archived = (
            max(
                archived_models,
                key=lambda model: (
                    model.get(
                        "registered_at",
                        "",
                    ),
                    model.get(
                        "version",
                        "",
                    ),
                ),
            )
            if archived_models
            else {}
        )

        registered_count = len(
            models
        )

        archived_count = len(
            archived_models
        )

        summary_layout = QHBoxLayout()

        summary_layout.setSpacing(
            14
        )

        summary_layout.addWidget(
            self._build_kpi_card(
                "REGISTERED VERSIONS",
                str(
                    registered_count
                ),
                "Tracked in registry",
            )
        )

        summary_layout.addWidget(
            self._build_kpi_card(
                "PRODUCTION",
                production.get(
                    "version",
                    "None",
                ),
                production.get(
                    "model",
                    "No production model",
                ),
            )
        )

        summary_layout.addWidget(
            self._build_kpi_card(
                "CANDIDATE",
                candidate.get(
                    "version",
                    "None",
                ),
                candidate.get(
                    "model",
                    "No candidate model",
                ),
            )
        )

        summary_layout.addWidget(
            self._build_kpi_card(
                "ARCHIVED",
                str(
                    archived_count
                ),
                (
                    archived.get(
                        "version",
                        "No archived model",
                    )
                    if archived
                    else "No archived model"
                ),
            )
        )

        layout.addLayout(
            summary_layout
        )

        lifecycle_title = QLabel(
            "LIFECYCLE"
        )

        lifecycle_title.setObjectName(
            "registrySectionTitle"
        )

        layout.addWidget(
            lifecycle_title
        )

        lifecycle_layout = QHBoxLayout()

        lifecycle_layout.setSpacing(
            14
        )

        lifecycle_models = [
            (
                "PRODUCTION",
                "ACTIVE",
                production,
                "production",
            ),
            (
                "CANDIDATE",
                "PENDING",
                candidate,
                "candidate",
            ),
            (
                "ARCHIVED",
                "PREVIOUS",
                archived,
                "archived",
            ),
        ]

        for section_title, status_text, model, lifecycle_status in lifecycle_models:
            card = QFrame()

            card.setObjectName(
                "registryLifecycleCard"
            )

            card.setProperty(
                "lifecycle",
                lifecycle_status,
            )

            card_layout = QVBoxLayout(
                card
            )

            card_layout.setContentsMargins(
                20,
                18,
                20,
                18,
            )

            card_layout.setSpacing(
                10
            )

            header_layout = QHBoxLayout()

            section = QLabel(
                section_title
            )

            section.setObjectName(
                "registryCardTitle"
            )

            status_label = QLabel(
                status_text
            )

            status_label.setObjectName(
                "registryStatus"
            )

            status_label.setProperty(
                "lifecycle",
                lifecycle_status,
            )

            header_layout.addWidget(
                section
            )

            header_layout.addStretch()

            header_layout.addWidget(
                status_label
            )

            card_layout.addLayout(
                header_layout
            )

            version = model.get(
                "version",
                "None",
            )

            model_name = model.get(
                "model",
                "No model",
            )

            model_value = QLabel(
                f"{version}  •  {model_name}"
            )

            model_value.setObjectName(
                "registryModelValue"
            )

            card_layout.addWidget(
                model_value
            )

            scenario = QLabel(
                self._format_scenario(
                    model.get(
                        "scenario",
                        "Unknown",
                    )
                )
            )

            scenario.setObjectName(
                "registryScenario"
            )

            card_layout.addWidget(
                scenario
            )

            metrics = (
                model.get(
                    "metrics",
                    {}
                )
                or {}
            )

            metrics_layout = QHBoxLayout()

            metrics_layout.setSpacing(
                8
            )

            for metric_name, metric_key in [
                (
                    "PR-AUC",
                    "pr_auc",
                ),
                (
                    "F1",
                    "f1",
                ),
                (
                    "MCC",
                    "mcc",
                ),
            ]:
                metric_card = QFrame()

                metric_card.setObjectName(
                    "registryMetric"
                )

                metric_layout = QVBoxLayout(
                    metric_card
                )

                metric_layout.setContentsMargins(
                    10,
                    8,
                    10,
                    8,
                )

                metric_layout.setSpacing(
                    3
                )

                metric_label = QLabel(
                    metric_name
                )

                metric_label.setObjectName(
                    "registryMetricLabel"
                )

                metric_value = QLabel(
                    self._format_registry_metric(
                        metrics.get(
                            metric_key
                        )
                    )
                )

                metric_value.setObjectName(
                    "registryMetricValue"
                )

                metric_layout.addWidget(
                    metric_label
                )

                metric_layout.addWidget(
                    metric_value
                )

                metrics_layout.addWidget(
                    metric_card
                )

            card_layout.addLayout(
                metrics_layout
            )

            registered_at = model.get(
                "registered_at",
                "Unknown",
            )

            registered_label = QLabel(
                f"REGISTERED  {registered_at}"
            )

            registered_label.setObjectName(
                "registryMetadata"
            )

            registered_label.setWordWrap(
                True
            )

            card_layout.addWidget(
                registered_label
            )

            sha256 = str(
                model.get(
                    "sha256",
                    "Unknown",
                )
            )

            if len(sha256) > 24:
                sha256_display = (
                    f"{sha256[:24]}..."
                )
            else:
                sha256_display = sha256

            integrity = QLabel(
                f"SHA256  {sha256_display}"
            )

            integrity.setObjectName(
                "registryIntegrity"
            )

            integrity.setWordWrap(
                True
            )

            card_layout.addWidget(
                integrity
            )

            lifecycle_layout.addWidget(
                card
            )

        layout.addLayout(
            lifecycle_layout
        )

        history_title = QLabel(
            "VERSION HISTORY"
        )

        history_title.setObjectName(
            "registrySectionTitle"
        )

        layout.addWidget(
            history_title
        )

        table = QTableWidget()

        table.setObjectName(
            "registryTable"
        )

        table.setColumnCount(
            9
        )

        table.setHorizontalHeaderLabels(
            [
                "Version",
                "Status",
                "Model",
                "Scenario",
                "PR-AUC",
                "F1",
                "MCC",
                "Registered",
                "SHA256",
            ]
        )

        table.setRowCount(
            len(models)
        )

        table.setAlternatingRowColors(
            True
        )

        table.setShowGrid(
            False
        )

        table.setFocusPolicy(
            Qt.FocusPolicy.NoFocus
        )

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        table.setSortingEnabled(
            True
        )

        table.verticalHeader().setVisible(
            False
        )

        table.verticalHeader().setDefaultSectionSize(
            48
        )

        header = table.horizontalHeader()

        for column in range(9):
            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch,
        )

        header.setSectionResizeMode(
            7,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            8,
            QHeaderView.ResizeMode.Stretch,
        )

        header.setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
        )

        for row, model in enumerate(models):
            metrics = (
                model.get(
                    "metrics",
                    {}
                )
                or {}
            )

            version = str(
                model.get(
                    "version",
                    "Unknown",
                )
            )

            status = str(
                model.get(
                    "status",
                    "Unknown",
                )
            ).upper()

            model_name = str(
                model.get(
                    "model",
                    "Unknown",
                )
            )

            scenario = self._format_scenario(
                model.get(
                    "scenario",
                    "Unknown",
                )
            )

            registered_at = str(
                model.get(
                    "registered_at",
                    "Unknown",
                )
            )

            sha256 = str(
                model.get(
                    "sha256",
                    "Unknown",
                )
            )

            if len(sha256) > 16:
                sha256_display = (
                    f"{sha256[:16]}..."
                )
            else:
                sha256_display = sha256

            metric_values = [
                metrics.get(
                    "pr_auc"
                ),
                metrics.get(
                    "f1"
                ),
                metrics.get(
                    "mcc"
                ),
            ]

            display_values = [
                version,
                status,
                model_name,
                scenario,
                self._format_registry_metric(
                    metric_values[0]
                ),
                self._format_registry_metric(
                    metric_values[1]
                ),
                self._format_registry_metric(
                    metric_values[2]
                ),
                registered_at,
                sha256_display,
            ]

            for column, value in enumerate(display_values):
                numeric_value = None

                if column in (
                    4,
                    5,
                    6,
                ):
                    numeric_value = metric_values[
                        column - 4
                    ]

                if numeric_value is not None:
                    item = NumericTableWidgetItem(
                        str(value)
                    )

                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        float(numeric_value),
                    )
                else:
                    item = QTableWidgetItem(
                        str(value)
                    )

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | (
                        Qt.AlignmentFlag.AlignCenter
                        if column in (
                            0,
                            1,
                            4,
                            5,
                            6,
                        )
                        else Qt.AlignmentFlag.AlignLeft
                    )
                )

                if column == 0:
                    item.setData(
                        Qt.ItemDataRole.UserRole + 1,
                        version,
                    )

                if column == 1:
                    item.setToolTip(
                        f"Lifecycle status: {status}"
                    )

                    if status == "PRODUCTION":
                        item.setForeground(
                            QColor("#8de0b3")
                        )
                    elif status == "CANDIDATE":
                        item.setForeground(
                            QColor("#d6b66a")
                        )
                    elif status == "ARCHIVED":
                        item.setForeground(
                            QColor("#71897b")
                        )

                if column in (
                    4,
                    5,
                    6,
                ):
                    item.setToolTip(
                        f"{self._format_registry_metric(metric_values[column - 4])} "
                        f"{table.horizontalHeaderItem(column).text()}"
                    )

                if column == 7:
                    item.setToolTip(
                        f"Registered at {registered_at}"
                    )

                if column == 8:
                    item.setToolTip(
                        sha256
                    )

                table.setItem(
                    row,
                    column,
                    item,
                )

            status_item = table.item(
                row,
                1
            )

            if status_item is not None:
                status_item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                    | Qt.AlignmentFlag.AlignVCenter
                )

            lifecycle = status.lower()

            for column in range(
                table.columnCount()
            ):
                item = table.item(
                    row,
                    column
                )

                if item is None:
                    continue

                if lifecycle == "production":
                    item.setData(
                        Qt.ItemDataRole.UserRole + 2,
                        "production",
                    )
                elif lifecycle == "candidate":
                    item.setData(
                        Qt.ItemDataRole.UserRole + 2,
                        "candidate",
                    )
                elif lifecycle == "archived":
                    item.setData(
                        Qt.ItemDataRole.UserRole + 2,
                        "archived",
                    )

        table.sortItems(
            0,
            Qt.SortOrder.DescendingOrder,
        )

        layout.addWidget(
            table
        )

        return page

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
    def _format_registry_metric(value):
        if value is None:
            return "N/A"

        try:
            return f"{float(value):.3f}"
        except (
            TypeError,
            ValueError,
        ):
            return "N/A"
        

    # =========================================================
    # Page navigation
    # =========================================================

    def _navigate_to_page(
        self,
        page_index,
    ):
        self.page_stack.setCurrentIndex(
            page_index
        )

        for index, button in enumerate(
            self.navigation_buttons
        ):
            button.setProperty(
                "active",
                index == page_index,
            )

            button.style().unpolish(
                button
            )

            button.style().polish(
                button
            )

    # =========================================================
    # Customers page
    # =========================================================

    def _build_customers_page(self):
        page = QFrame()

        page.setObjectName(
            "content"
        )

        layout = QVBoxLayout(
            page
        )

        layout.setContentsMargins(
            34,
            30,
            34,
            30,
        )

        layout.setSpacing(
            18
        )

        title = QLabel(
            "Customers"
        )

        title.setObjectName(
            "pageTitle"
        )

        layout.addWidget(
            title
        )

        description = QLabel(
            "Customer-level churn risk from the latest production inference run."
        )

        description.setObjectName(
            "pageDescription"
        )

        layout.addWidget(
            description
        )

        search_input = QLineEdit()

        search_input.setPlaceholderText(
            "Search by client ID..."
        )

        search_input.setObjectName(
            "customerSearch"
        )

        layout.addWidget(
            search_input
        )

        filter_layout = QHBoxLayout()

        filter_buttons = []

        for filter_name in [
            "ALL",
            "CHURN",
            "NO CHURN",
            "HIGH RISK",
            "MEDIUM",
            "LOW",
        ]:
            button = QPushButton(
                filter_name
            )

            button.setCheckable(
                True
            )

            button.setObjectName(
                "customerFilter"
            )

            filter_layout.addWidget(
                button
            )

            filter_buttons.append(
                button
            )

        filter_buttons[0].setChecked(
            True
        )

        layout.addLayout(
            filter_layout
        )

        predictions = self.data_loader.load_predictions()

        total_clients = len(
            predictions
        )

        predicted_churn = int(
            predictions["churn_prediction"].sum()
        )

        high_risk = int(
            (
                predictions["churn_probability"] >= 0.70
            ).sum()
        )

        predicted_churn_rate = (
            predicted_churn / total_clients
            if total_clients
            else 0.0
        )

        mean_probability = float(
            predictions["churn_probability"].mean()
        )

        median_probability = float(
            predictions["churn_probability"].median()
        )

        high_risk_rate = (
            high_risk / total_clients
            if total_clients
            else 0.0
        )

        kpi_grid = QGridLayout()

        kpi_grid.setHorizontalSpacing(
            14
        )

        kpi_grid.setVerticalSpacing(
            14
        )

        kpi_grid.addWidget(
            self._build_kpi_card(
                "CLIENTS SCORED",
                f"{total_clients:,}",
                "Current inference population",
            ),
            0,
            0,
        )

        kpi_grid.addWidget(
            self._build_kpi_card(
                "PREDICTED CHURN",
                f"{predicted_churn:,}",
                f"{predicted_churn_rate * 100:.1f}% of scored clients",
            ),
            0,
            1,
        )

        kpi_grid.addWidget(
            self._build_kpi_card(
                "HIGH RISK ≥ 70%",
                f"{high_risk:,}",
                f"{high_risk_rate * 100:.1f}% of scored clients",
            ),
            0,
            2,
        )

        kpi_grid.addWidget(
            self._build_kpi_card(
                "MEAN CHURN PROBABILITY",
                f"{mean_probability * 100:.1f}%",
                f"Median {median_probability * 100:.1f}%",
            ),
            0,
            3,
        )

        layout.addLayout(
            kpi_grid
        )

        table = QTableWidget()

        table.setObjectName(
            "customerTable"
        )

        table.setColumnCount(
            4
        )

        table.setHorizontalHeaderLabels(
            [
                "CLIENT",
                "CHURN PROBABILITY",
                "PREDICTION",
                "RISK",
            ]
        )

        table.setRowCount(
            len(predictions)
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

        sorted_predictions = (
            predictions.sort_values(
                "churn_probability",
                ascending=False,
            ).reset_index(
                drop=True
            )
        )

        for row_index, row in sorted_predictions.iterrows():
            client_item = QTableWidgetItem(
                str(row["id_client"])
            )

            probability = float(
                row["churn_probability"]
            )

            probability_item = NumericTableWidgetItem(
                f"{probability * 100:.2f}%"
            )

            probability_item.setData(
                Qt.ItemDataRole.UserRole,
                probability,
            )

            prediction = int(
                row["churn_prediction"]
            )

            prediction_item = QTableWidgetItem(
                "CHURN"
                if prediction
                else "NO CHURN"
            )

            risk = (
                "HIGH"
                if probability >= 0.70
                else "MEDIUM"
                if probability >= 0.40
                else "LOW"
            )

            risk_item = QTableWidgetItem(
                risk
            )

            table.setItem(
                row_index,
                0,
                client_item,
            )

            table.setItem(
                row_index,
                1,
                probability_item,
            )

            table.setItem(
                row_index,
                2,
                prediction_item,
            )

            table.setItem(
                row_index,
                3,
                risk_item,
            )

        layout.addWidget(
            table,
            1,
        )

        def apply_customer_filters():
            query = search_input.text().strip().lower()

            active_filter = "ALL"

            for button in filter_buttons:
                if button.isChecked():
                    active_filter = button.text()
                    break

            for row_index in range(table.rowCount()):
                client_item = table.item(
                    row_index,
                    0,
                )

                probability_item = table.item(
                    row_index,
                    1,
                )

                prediction_item = table.item(
                    row_index,
                    2,
                )

                risk_item = table.item(
                    row_index,
                    3,
                )

                if (
                    client_item is None
                    or probability_item is None
                    or prediction_item is None
                    or risk_item is None
                ):
                    continue

                client_id = client_item.text().lower()

                probability = float(
                    probability_item.data(
                        Qt.ItemDataRole.UserRole
                    )
                )

                prediction = prediction_item.text()

                risk = risk_item.text()

                matches_search = (
                    query in client_id
                )

                matches_filter = (
                    active_filter == "ALL"
                    or (
                        active_filter == "CHURN"
                        and prediction == "CHURN"
                    )
                    or (
                        active_filter == "NO CHURN"
                        and prediction == "NO CHURN"
                    )
                    or (
                        active_filter == "HIGH RISK"
                        and probability >= 0.70
                    )
                    or (
                        active_filter == "MEDIUM"
                        and 0.40 <= probability < 0.70
                    )
                    or (
                        active_filter == "LOW"
                        and probability < 0.40
                    )
                )

                table.setRowHidden(
                    row_index,
                    not (
                        matches_search
                        and matches_filter
                    ),
                )

        def select_customer_filter(button):
            for filter_button in filter_buttons:
                filter_button.setChecked(
                    filter_button is button
                )

            apply_customer_filters()

        for button in filter_buttons:
            button.clicked.connect(
                lambda checked=False, selected_button=button:
                select_customer_filter(
                    selected_button
                )
            )

        search_input.textChanged.connect(
            lambda text:
            apply_customer_filters()
        )

        apply_customer_filters()

        return page

    # =========================================================
    # Sidebar
    # =========================================================

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName(
            "sidebar"
        )

        sidebar.setFixedWidth(
            250
        )

        layout = QVBoxLayout(
            sidebar
        )

        layout.setContentsMargins(
            20,
            20,
            20,
            24,
        )

        layout.setSpacing(
            8
        )

        # -----------------------------------------------------
        # Bank identity
        # -----------------------------------------------------

        logo_container = QFrame()
        logo_container.setObjectName(
            "logoContainer"
        )

        logo_container.setFixedHeight(
            104
        )

        logo_layout = QVBoxLayout(
            logo_container
        )

        logo_layout.setContentsMargins(
            12,
            8,
            12,
            8,
        )

        logo_layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        logo_path = (
            Path(__file__).resolve().parent
            / "assets"
            / "logo.png"
        )

        logo = QLabel()

        logo.setObjectName(
            "bankLogo"
        )

        logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        logo.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        pixmap = QPixmap(
            str(logo_path)
        )

        if not pixmap.isNull():
            logo.setPixmap(
                pixmap.scaled(
                    180,
                    88,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            logo.setText(
                "CHURN AI"
            )

        logo_layout.addWidget(
            logo
        )

        layout.addWidget(
            logo_container
        )

        # -----------------------------------------------------
        # Application identity
        # -----------------------------------------------------

        brand = QLabel(
            "PFA CHURN\nINTELLIGENCE"
        )

        brand.setObjectName(
            "brand"
        )

        brand.setWordWrap(
            True
        )

        brand.setAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
        )

        layout.addWidget(
            brand
        )

        subtitle = QLabel(
            "AI & MLOPS PLATFORM"
        )

        subtitle.setObjectName(
            "brandSubtitle"
        )

        layout.addWidget(
            subtitle
        )

        layout.addSpacing(
            30
        )

        # -----------------------------------------------------
        # Navigation
        # -----------------------------------------------------

        section_label = QLabel(
            "WORKSPACE"
        )

        section_label.setObjectName(
            "sectionLabel"
        )

        layout.addWidget(
            section_label
        )

        navigation_items = [
            "Overview",
            "Customers",
            "Model Performance",
            "Explainability",
            "MLOps",
            "Model Registry",
            "Pipeline",
        ]

        self.navigation_buttons = []

        for index, text in enumerate(
            navigation_items
        ):
            item = QPushButton(
                text
            )

            item.setObjectName(
                "navigationItem"
            )

            item.setProperty(
                "active",
                index == 0,
            )

            item.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            item.setMinimumHeight(
                44
            )

            layout.addWidget(
                item
            )

            self.navigation_buttons.append(
                item
            )


        layout.addStretch()

        # -----------------------------------------------------
        # System status
        # -----------------------------------------------------

        system_label = QLabel(
            "SYSTEM"
        )

        system_label.setObjectName(
            "sectionLabel"
        )

        layout.addWidget(
            system_label
        )

        production = self.dashboard_data.get(
            "production"
        )

        production_status = (
            production.get("status", "unknown")
            if production
            else "unknown"
        )

        status = QLabel(
            f"●  Platform {production_status}"
        )

        status.setObjectName(
            "systemStatus"
        )

        status.setMinimumHeight(
            40
        )

        layout.addWidget(
            status
        )

        version = QLabel(
            "PFA4.3  •  Production"
        )

        version.setObjectName(
            "versionLabel"
        )

        layout.addWidget(
            version
        )

        return sidebar

    # =========================================================
    # Main content
    # =========================================================

    def _build_content(self):
        content = QFrame()
        content.setObjectName(
            "content"
        )

        layout = QVBoxLayout(
            content
        )

        layout.setContentsMargins(
            34,
            28,
            34,
            28,
        )

        layout.setSpacing(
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

        title_container = QVBoxLayout()

        title_container.setSpacing(
            5
        )

        title = QLabel(
            "Executive Overview"
        )

        title.setObjectName(
            "pageTitle"
        )

        title_container.addWidget(
            title
        )

        description = QLabel(
            "Churn intelligence and production model operations"
        )

        description.setObjectName(
            "pageDescription"
        )

        title_container.addWidget(
            description
        )

        header_layout.addLayout(
            title_container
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

        layout.addWidget(
            header
        )

        # -----------------------------------------------------
        # Header separator
        # -----------------------------------------------------

        separator = QFrame()

        separator.setObjectName(
            "headerSeparator"
        )

        separator.setFrameShape(
            QFrame.Shape.HLine
        )

        separator.setFixedHeight(
            1
        )

        layout.addWidget(
            separator
        )

        # -----------------------------------------------------
        # Production model status
        # -----------------------------------------------------

        production = self.dashboard_data.get(
            "production"
        )

        production = production or {}

        production_params = production.get(
            "params",
            {},
        )

        status_items = [
            (
                "MODEL",
                production.get(
                    "model",
                    "Unknown",
                ),
            ),
            (
                "SCENARIO",
                production.get(
                    "scenario",
                    "Unknown",
                ).replace(
                    "_",
                    " ",
                ).title(),
            ),
            (
                "VERSION",
                production.get(
                    "version",
                    "Unknown",
                ),
            ),
            (
                "STATUS",
                production.get(
                    "status",
                    "Unknown",
                ).title(),
            ),
        ]

        status_bar = QFrame()
        status_bar.setObjectName(
            "statusBar"
        )

        status_layout = QHBoxLayout(
            status_bar
        )

        status_layout.setContentsMargins(
            18,
            12,
            18,
            12,
        )

        status_layout.setSpacing(
            32
        )

        for label_text, value_text in status_items:
            item_layout = QVBoxLayout()

            item_layout.setSpacing(
                2
            )

            label = QLabel(
                label_text
            )

            label.setObjectName(
                "statusLabel"
            )

            value = QLabel(
                str(value_text)
            )

            value.setObjectName(
                "statusValue"
            )

            item_layout.addWidget(
                label
            )

            item_layout.addWidget(
                value
            )

            status_layout.addLayout(
                item_layout
            )

        status_layout.addStretch()

        params_text = ", ".join(
            f"{key}={value}"
            for key, value in production_params.items()
        )

        params_label = QLabel(
            params_text
            if params_text
            else "Production parameters unavailable"
        )

        params_label.setObjectName(
            "statusParameters"
        )

        params_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        status_layout.addWidget(
            params_label
        )

        layout.addWidget(
            status_bar
        )

        # -----------------------------------------------------
        # KPI cards
        # -----------------------------------------------------

        predictions = self.dashboard_data.get(
            "predictions",
            {},
        )

        drift = self.dashboard_data.get(
            "drift",
            {},
        )

        feature_drift = drift.get(
            "feature_drift",
            {},
        )

        drift_detected = drift.get(
            "drift_detected",
            False,
        )

        max_psi = feature_drift.get(
            "max_psi",
            0.0,
        )

        mean_psi = feature_drift.get(
            "mean_psi",
            0.0,
        )

        kpi_grid = QGridLayout()

        kpi_grid.setHorizontalSpacing(
            14
        )

        kpi_grid.setVerticalSpacing(
            14
        )

        kpi_grid.addWidget(
            self._build_kpi_card(
                "CLIENTS SCORED",
                f"{predictions.get('total_clients', 0):,}",
                "Current inference population",
            ),
            0,
            0,
        )

        kpi_grid.addWidget(
            self._build_kpi_card(
                "PREDICTED CHURN",
                f"{predictions.get('predicted_churn', 0):,}",
                (
                    f"{predictions.get('predicted_churn_rate', 0.0) * 100:.1f}% "
                    "of scored clients"
                ),
            ),
            0,
            1,
        )

        kpi_grid.addWidget(
            self._build_kpi_card(
                "MEAN CHURN PROBABILITY",
                f"{predictions.get('mean_churn_probability', 0.0) * 100:.1f}%",
                (
                    f"Median "
                    f"{predictions.get('median_churn_probability', 0.0) * 100:.1f}%"
                ),
            ),
            0,
            2,
        )

        drift_value = (
            "DETECTED"
            if drift_detected
            else "STABLE"
        )

        drift_detail = (
            f"Max PSI {max_psi:.3f} • Mean PSI {mean_psi:.3f}"
        )

        drift_card = self._build_kpi_card(
            "MODEL DRIFT",
            drift_value,
            drift_detail,
        )

        if drift_detected:
            drift_card.setProperty(
                "alert",
                True,
            )

        kpi_grid.addWidget(
            drift_card,
            0,
            3,
        )

        layout.addLayout(
            kpi_grid
        )

        # -----------------------------------------------------
        # Operational summary
        # -----------------------------------------------------

        summary_grid = QGridLayout()

        summary_grid.setHorizontalSpacing(
            16
        )

        summary_grid.setVerticalSpacing(
            16
        )

        summary_grid.addWidget(
            self._build_model_card(),
            0,
            0,
        )

        summary_grid.addWidget(
            self._build_prediction_card(),
            0,
            1,
        )

        summary_grid.addWidget(
            self._build_drift_card(),
            1,
            0,
        )

        summary_grid.addWidget(
            self._build_monitoring_card(),
            1,
            1,
        )

        layout.addLayout(
            summary_grid,
            1,
        )

        # -----------------------------------------------------
        # Footer
        # -----------------------------------------------------

        monitoring = self.dashboard_data.get(
            "monitoring"
        )

        timestamp = (
            monitoring.get("timestamp")
            if monitoring
            else None
        )

        if timestamp:
            timestamp_text = (
                timestamp.replace(
                    "T",
                    " ",
                ).replace(
                    "+00:00",
                    " UTC",
                )
            )
        else:
            timestamp_text = (
                "Monitoring timestamp unavailable"
            )

        footer = QLabel(
            f"Latest monitoring run: {timestamp_text}"
        )

        footer.setObjectName(
            "footer"
        )

        footer.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        layout.addWidget(
            footer
        )

        return content

    # =========================================================
    # KPI card
    # =========================================================

    def _build_kpi_card(
        self,
        label_text,
        value_text,
        detail_text,
    ):
        card = QFrame()
        card.setObjectName(
            "kpiCard"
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
            5
        )

        label = QLabel(
            label_text
        )

        label.setObjectName(
            "kpiLabel"
        )

        layout.addWidget(
            label
        )

        value = QLabel(
            value_text
        )

        value.setObjectName(
            "kpiValue"
        )

        layout.addWidget(
            value
        )

        detail = QLabel(
            detail_text
        )

        detail.setObjectName(
            "kpiDetail"
        )

        layout.addWidget(
            detail
        )

        return card

    # =========================================================
    # Model card
    # =========================================================

    def _build_model_card(self):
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

        card = QFrame()
        card.setObjectName(
            "summaryCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20,
            18,
            20,
            18,
        )

        title = QLabel(
            "MODEL OPERATIONS"
        )

        title.setObjectName(
            "cardTitle"
        )

        layout.addWidget(
            title
        )

        production_label = QLabel(
            "Production"
        )

        production_label.setObjectName(
            "cardSection"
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
            "cardValue"
        )

        layout.addWidget(
            production_value
        )

        candidate_label = QLabel(
            "Candidate"
        )

        candidate_label.setObjectName(
            "cardSection"
        )

        layout.addSpacing(
            12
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
            "cardValue"
        )

        layout.addWidget(
            candidate_value
        )

        return card

    # =========================================================
    # Prediction card
    # =========================================================

    def _build_prediction_card(self):
        predictions = self.dashboard_data.get(
            "predictions",
            {},
        )

        card = QFrame()
        card.setObjectName(
            "summaryCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20,
            18,
            20,
            18,
        )

        title = QLabel(
            "PREDICTION SNAPSHOT"
        )

        title.setObjectName(
            "cardTitle"
        )

        layout.addWidget(
            title
        )

        rows = [
            (
                "Predicted churn",
                f"{predictions.get('predicted_churn', 0):,}",
            ),
            (
                "Predicted non-churn",
                f"{predictions.get('predicted_non_churn', 0):,}",
            ),
            (
                "Churn rate",
                f"{predictions.get('predicted_churn_rate', 0.0) * 100:.2f}%",
            ),
            (
                "Probability range",
                (
                    f"{predictions.get('min_churn_probability', 0.0) * 100:.1f}%"
                    " – "
                    f"{predictions.get('max_churn_probability', 0.0) * 100:.1f}%"
                ),
            ),
        ]

        for label_text, value_text in rows:
            row = QHBoxLayout()

            label = QLabel(
                label_text
            )

            label.setObjectName(
                "cardSection"
            )

            value = QLabel(
                value_text
            )

            value.setObjectName(
                "cardValue"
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

        return card

    # =========================================================
    # Drift card
    # =========================================================

    def _build_drift_card(self):
        drift = self.dashboard_data.get(
            "drift",
            {},
        )

        feature_drift = drift.get(
            "feature_drift",
            {},
        )

        detected = drift.get(
            "drift_detected",
            False,
        )

        card = QFrame()
        card.setObjectName(
            "summaryCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20,
            18,
            20,
            18,
        )

        title = QLabel(
            "DRIFT MONITORING"
        )

        title.setObjectName(
            "cardTitle"
        )

        layout.addWidget(
            title
        )

        status = QLabel(
            "DRIFT DETECTED"
            if detected
            else "NO DRIFT DETECTED"
        )

        status.setObjectName(
            "driftStatus"
        )

        layout.addWidget(
            status
        )

        max_psi = feature_drift.get(
            "max_psi",
            0.0,
        )

        mean_psi = feature_drift.get(
            "mean_psi",
            0.0,
        )

        checked = feature_drift.get(
            "drifted_features",
            0,
        )

        rows = [
            (
                "Features checked",
                str(
                    drift.get(
                        "feature_drift",
                        {},
                    ).get(
                        "features_checked",
                        49,
                    )
                ),
            ),
            (
                "Drifted features",
                str(checked),
            ),
            (
                "Maximum PSI",
                f"{max_psi:.4f}",
            ),
            (
                "Mean PSI",
                f"{mean_psi:.4f}",
            ),
        ]

        for label_text, value_text in rows:
            row = QHBoxLayout()

            label = QLabel(
                label_text
            )

            label.setObjectName(
                "cardSection"
            )

            value = QLabel(
                value_text
            )

            value.setObjectName(
                "cardValue"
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

        return card

    # =========================================================
    # Monitoring card
    # =========================================================

    def _build_monitoring_card(self):
        monitoring = self.dashboard_data.get(
            "monitoring"
        ) or {}

        history = self.dashboard_data.get(
            "monitoring_history",
            [],
        )

        inference = monitoring.get(
            "inference",
            {},
        )

        model_metrics = monitoring.get(
            "model_test_metrics",
            {},
        )

        card = QFrame()
        card.setObjectName(
            "summaryCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20,
            18,
            20,
            18,
        )

        title = QLabel(
            "LATEST MONITORING"
        )

        title.setObjectName(
            "cardTitle"
        )

        layout.addWidget(
            title
        )

        rows = [
            (
                "Monitoring runs",
                f"{len(history):,}",
            ),
            (
                "Clients scored",
                f"{inference.get('total_clients', 0):,}",
            ),
            (
                "ROC-AUC",
                f"{model_metrics.get('roc_auc', 0.0):.3f}",
            ),
            (
                "PR-AUC",
                f"{model_metrics.get('pr_auc', 0.0):.3f}",
            ),
            (
                "F1",
                f"{model_metrics.get('f1', 0.0):.3f}",
            ),
        ]

        for label_text, value_text in rows:
            row = QHBoxLayout()

            label = QLabel(
                label_text
            )

            label.setObjectName(
                "cardSection"
            )

            value = QLabel(
                value_text
            )

            value.setObjectName(
                "cardValue"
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

        return card

    # =========================================================
    # Theme
    # =========================================================

    def _apply_theme(self):
        self.setStyleSheet(
            """
            QWidget {
                font-family: "Inter", "Noto Sans", sans-serif;
            }

            #centralWidget {
                background: #07110d;
            }

            #sidebar {
                background: #0a1711;
                border-right: 1px solid #173b2a;
            }

            #logoContainer {
                background: #ffffff;
                border-radius: 8px;
            }

            #bankLogo {
                background: transparent;
            }

            #brand {
                color: #087a45;
                font-size: 25px;
                font-weight: 800;
                letter-spacing: 1.5px;
                padding-top: 4px;
            }

            #brandSubtitle {
                color: #67927a;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1.5px;
            }

            #sectionLabel {
                color: #527565;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1.5px;
                padding: 8px 10px;
            }

            #navigationItem {
                color: #91a69a;
                background: transparent;
                border-radius: 7px;
                padding: 0 12px;
                font-size: 13px;
                font-weight: 500;
            }

            #navigationItem[active="true"] {
                color: #ffffff;
                background: #123b29;
                border-left: 3px solid #087a45;
                font-weight: 600;
            }

            #navigationItem:hover {
                color: #ffffff;
                background: #102a1e;
            }

            #systemStatus {
                color: #8de0b3;
                background: #0d2419;
                border: 1px solid #1d6340;
                border-radius: 7px;
                padding: 0 12px;
                font-size: 11px;
            }

            #versionLabel {
                color: #527565;
                font-size: 10px;
                padding: 4px 10px;
            }

            #content {
                background: #07110d;
            }

            #pageTitle {
                color: #f1f7f3;
                font-size: 27px;
                font-weight: 700;
            }

            #pageDescription {
                color: #789084;
                font-size: 12px;
            }

            #environmentBadge {
                color: #8de0b3;
                background: #0d2419;
                border: 1px solid #1d6340;
                border-radius: 6px;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1.2px;
            }

            #headerSeparator {
                background: #173b2a;
                border: none;
            }

            #statusBar {
                background: #0b1a13;
                border: 1px solid #173b2a;
                border-radius: 8px;
            }

            #statusLabel {
                color: #5f796c;
                font-size: 8px;
                font-weight: 700;
                letter-spacing: 1.1px;
            }

            #statusValue {
                color: #dce9e1;
                font-size: 12px;
                font-weight: 600;
            }

            #statusParameters {
                color: #526e60;
                font-size: 9px;
            }

            #kpiCard {
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 9px;
            }

            #kpiCard[alert="true"] {
                border: 1px solid #8f5c2b;
            }

            #kpiLabel {
                color: #5f796c;
                font-size: 8px;
                font-weight: 700;
                letter-spacing: 1.1px;
            }

            #kpiValue {
                color: #e5f0e9;
                font-size: 24px;
                font-weight: 700;
            }

            #kpiDetail {
                color: #70877a;
                font-size: 10px;
            }

            #modelPerformancePage {
                background: #07110d;
            }

            #performanceTitle {
                color: #f1f7f3;
                font-size: 27px;
                font-weight: 700;
            }

            #performanceSubtitle {
                color: #789084;
                font-size: 12px;
            }

            #performanceBadge {
                color: #8de0b3;
                background: #0d2419;
                border: 1px solid #1d6340;
                border-radius: 6px;
                padding: 7px 12px;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1px;
            }

            #performanceMetricCard {
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 9px;
            }

            #performanceMetricLabel {
                color: #5f796c;
                font-size: 8px;
                font-weight: 700;
                letter-spacing: 1.1px;
            }

            #performanceMetricValue {
                color: #e5f0e9;
                font-size: 24px;
                font-weight: 700;
            }

            #performanceMetricDetail {
                color: #70877a;
                font-size: 10px;
            }

            #performanceSummaryCard {
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 9px;
            }

            #performanceCardTitle {
                color: #8ba698;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1.3px;
                padding-bottom: 8px;
            }

            #performanceSectionLabel {
                color: #667e71;
                font-size: 10px;
            }

            #performanceCardValue {
                color: #dce9e1;
                font-size: 12px;
                font-weight: 600;
            }

            #performanceCardValue[status="healthy"] {
                color: #74c995;
            }

            #performanceCardValue[status="warning"] {
                color: #d6a15c;
            }

            #mlopsTable {
                background: #0a1711;
                alternate-background-color: #0d1c15;
                color: #dce9e1;
                border: 1px solid #173b2a;
                border-radius: 8px;
                gridline-color: #173b2a;
                font-size: 10px;
            }

            #mlopsTable QHeaderView::section {
                background: #0d2419;
                color: #8ba698;
                border: none;
                border-bottom: 1px solid #173b2a;
                padding: 9px;
                font-size: 9px;
                font-weight: 700;
            }

            #mlopsTable QTableCornerButton::section {
                background: #0d2419;
                border: none;
            }

            #performanceCardDetail {
                color: #687f72;
                font-size: 10px;
                padding-top: 3px;
            }

            #performanceChartCard {
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 9px;
            }

            #performanceChartTitle {
                color: #8ba698;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1.3px;
                padding-bottom: 8px;
            }

        #explainabilityPage {
            background: #07110d;
        }

        #explainabilityPage QWidget {
            background: transparent;
        }

        #mlopsPage {
            background: #07110d;
        }

        #mlopsPage > QWidget {
            background: transparent;
        }

        #mlopsContent {
            background: #07110d;
        }

            #explainabilityPlotCard {
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 9px;
            }

            #performanceEmpty {
                color: #687f72;
                font-size: 10px;
            }

            #performanceFooter {
                color: #4e685b;
                font-size: 9px;
            }

            #summaryCard {
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 9px;
            }

            #cardTitle {
                color: #8ba698;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1.3px;
                padding-bottom: 8px;
            }

            #cardSection {
                color: #667e71;
                font-size: 10px;
            }

            #cardValue {
                color: #dce9e1;
                font-size: 12px;
                font-weight: 600;
            }

            #cardDetail {
                color: #687f72;
                font-size: 10px;
                padding-top: 3px;
            }

            #driftStatus {
                color: #74c995;
                font-size: 12px;
                font-weight: 700;
                padding-bottom: 8px;
            }

            #footer {
                color: #4e685b;
                font-size: 9px;
            }

            #customerFilter {
                color: #789084;
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 6px;
                padding: 7px 14px;
                font-size: 10px;
                font-weight: 600;
            }

            #customerFilter:hover {
                color: #dce9e1;
                background: #102a1e;
                border: 1px solid #24563d;
            }

            #customerFilter:checked {
                color: #ffffff;
                background: #123b29;
                border: 1px solid #087a45;
                font-weight: 700;
            }

            #customerFilter:checked:hover {
                background: #164831;
                border: 1px solid #0a9556;
            }

            #customerSummary {
                color: #789084;
                background: #0a1711;
                border: 1px solid #173b2a;
                border-radius: 8px;
                padding: 12px 14px;
                font-size: 10px;
                font-weight: 600;
            }

            #registrySectionTitle {
            color: #8ba698;
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 1.4px;
            padding-top: 4px;
            padding-bottom: 2px;
        }

        #registryLifecycleCard {
            background: #0a1711;
            border: 1px solid #173b2a;
            border-radius: 10px;
        }

        #registryLifecycleCard[lifecycle="production"] {
            border: 1px solid #245d40;
        }

        #registryLifecycleCard[lifecycle="candidate"] {
            border: 1px solid #4d6334;
        }

        #registryLifecycleCard[lifecycle="archived"] {
            border: 1px solid #2a4035;
        }

        #registryCardTitle {
            color: #8ba698;
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 1.3px;
        }

        #registryStatus {
            background: #0d2419;
            border: 1px solid #1d6340;
            border-radius: 5px;
            color: #8de0b3;
            padding: 4px 8px;
            font-size: 8px;
            font-weight: 700;
            letter-spacing: 1px;
        }

        #registryStatus[lifecycle="candidate"] {
            background: #211e10;
            border: 1px solid #69562c;
            color: #d6b66a;
        }

        #registryStatus[lifecycle="archived"] {
            background: #101b16;
            border: 1px solid #30483b;
            color: #71897b;
        }

        #registryModelValue {
            color: #e5f0e9;
            font-size: 16px;
            font-weight: 700;
            padding-top: 2px;
        }

        #registryScenario {
            color: #70877a;
            font-size: 10px;
        }

        #registryMetric {
            background: #07110d;
            border: 1px solid #173b2a;
            border-radius: 7px;
        }

        #registryMetricLabel {
            color: #5f796c;
            font-size: 8px;
            font-weight: 700;
            letter-spacing: 0.8px;
        }

        #registryMetricValue {
            color: #dce9e1;
            font-size: 14px;
            font-weight: 700;
        }

        #registryMetadata {
            color: #667e71;
            font-size: 9px;
            padding-top: 5px;
        }

        #registryIntegrity {
            color: #4f695b;
            font-size: 9px;
            padding-top: 2px;
        }

        #registryTable {
        background: #07110d;
        alternate-background-color: #091710;
        color: #dce9e1;
        border: 1px solid #173b2a;
        border-radius: 10px;
        gridline-color: transparent;
        font-size: 10px;
        selection-background-color: #143d29;
        selection-color: #ffffff;
        outline: none;
        padding: 0px;
    }

    #registryTable::item {
        background: transparent;
        border: none;
        border-bottom: 1px solid #10251a;
        padding: 10px 12px;
    }

    #registryTable::item:alternate {
        background: #091710;
    }

    #registryTable::item:hover {
        background: #10251a;
        color: #eef7f1;
    }

    #registryTable::item:selected {
        background: #16442e;
        color: #ffffff;
        border-bottom: 1px solid #2a6b49;
    }

    #registryTable QHeaderView {
        background: #0b1812;
    }

    #registryTable QHeaderView::section {
        background: #0d2118;
        color: #789084;
        border: none;
        border-bottom: 1px solid #24563d;
        padding: 11px 12px;
        font-size: 8px;
        font-weight: 700;
        letter-spacing: 1px;
    }

    #registryTable QHeaderView::section:hover {
        background: #12301f;
        color: #a8c2b3;
    }

    #registryTable QTableCornerButton::section {
        background: #0d2118;
        border: none;
        border-bottom: 1px solid #24563d;
    }

    #customerTable {
                background: #0a1711;
                alternate-background-color: #0d1c15;
                color: #dce9e1;
                border: 1px solid #173b2a;
                border-radius: 8px;
                gridline-color: #173b2a;
                font-size: 11px;
            }

            #customerTable QHeaderView::section {
                background: #0d2419;
                color: #8ba698;
                border: none;
                border-bottom: 1px solid #173b2a;
                padding: 9px;
                font-size: 9px;
                font-weight: 700;
            }

            #customerTable QTableCornerButton::section {
                background: #0d2419;
                border: none;
            }
            """
        )
