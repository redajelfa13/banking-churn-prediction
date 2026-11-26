from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class PipelinePage(QWidget):
    """MLOps pipeline lifecycle and execution policy page."""

    def __init__(self, dashboard_data):
        super().__init__()

        self.dashboard_data = dashboard_data

        self._build_page()

    # =========================================================
    # Page
    # =========================================================

    def _build_page(self):
        root_layout = QVBoxLayout(
            self
        )

        root_layout.setContentsMargins(
            34,
            28,
            34,
            28,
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
            "Pipeline"
        )

        title.setObjectName(
            "pageTitle"
        )

        title_layout.addWidget(
            title
        )

        description = QLabel(
            "MLOps execution flow, promotion gates and current lifecycle state"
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
        # Current lifecycle inputs
        # -----------------------------------------------------

        monitoring = (
            self.dashboard_data.get(
                "monitoring"
            )
            or {}
        )

        drift = (
            self.dashboard_data.get(
                "drift"
            )
            or {}
        )

        promotion_history = (
            self.dashboard_data.get(
                "promotion_history"
            )
            or []
        )

        drift_detected = bool(
            drift.get(
                "drift_detected",
                False,
            )
        )

        latest_promotion = (
            promotion_history[-1]
            if promotion_history
            else None
        )

        promotion_decision = (
            latest_promotion.get(
                "decision"
            )
            if latest_promotion
            else None
        )

        # -----------------------------------------------------
        # Pipeline stages
        # -----------------------------------------------------

        stages = QVBoxLayout()

        stages.setSpacing(
            12
        )

        self._add_stage(
            stages,
            "01",
            "MONITORING",
            "Latest production inference and monitoring run",
            "COMPLETED"
            if monitoring
            else "UNAVAILABLE",
        )

        self._add_stage(
            stages,
            "02",
            "DRIFT DETECTION",
            "Feature and prediction drift evaluation",
            "DRIFT DETECTED"
            if drift_detected
            else "COMPLETED",
        )

        if latest_promotion is None:
            promotion_gate_status = "NO RUN"
            promotion_gate_description = (
                "No promotion evaluation has been recorded yet"
            )
        elif promotion_decision == "PROMOTE":
            promotion_gate_status = "PASSED"
            promotion_gate_description = (
                "Candidate satisfied the promotion evaluation criteria"
            )
        elif promotion_decision == "REJECT":
            promotion_gate_status = "REJECTED"
            promotion_gate_description = (
                "Candidate failed the promotion evaluation criteria"
            )
        else:
            promotion_gate_status = "UNKNOWN"
            promotion_gate_description = (
                "Latest promotion artifact contains an unknown decision"
            )

        self._add_stage(
            stages,
            "03",
            "PROMOTION GATE",
            promotion_gate_description,
            promotion_gate_status,
        )

        if promotion_decision == "PROMOTE":
            promotion_status = "PROMOTED"
            promotion_description = (
                "Candidate was promoted to production"
            )
        elif promotion_decision == "REJECT":
            promotion_status = "REJECTED"
            promotion_description = (
                "Production model was not modified"
            )
        elif latest_promotion is None:
            promotion_status = "NO RUN"
            promotion_description = (
                "No model promotion execution has been recorded"
            )
        else:
            promotion_status = "UNKNOWN"
            promotion_description = (
                "Latest promotion execution has an unknown state"
            )

        self._add_stage(
            stages,
            "04",
            "MODEL PROMOTION",
            promotion_description,
            promotion_status,
        )

        root_layout.addLayout(
            stages
        )

        # -----------------------------------------------------
        # Current execution state
        # -----------------------------------------------------

        state_card = self._build_card(
            "CURRENT PIPELINE STATE"
        )

        state_layout = state_card.layout()

        self._add_row(
            state_layout,
            "Drift status",
            (
                "DRIFT DETECTED"
                if drift_detected
                else "NO DRIFT"
            ),
        )

        self._add_row(
            state_layout,
            "Promotion policy",
            "EVALUATE CANDIDATE",
        )

        self._add_row(
            state_layout,
            "Latest promotion decision",
            promotion_decision
            or "NO RUN",
        )

        root_layout.addWidget(
            state_card
        )

        # -----------------------------------------------------
        # Model context
        # -----------------------------------------------------

        model_card = self._build_card(
            "MODEL CONTEXT"
        )

        model_layout = model_card.layout()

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

        self._add_row(
            model_layout,
            "Production",
            self._model_label(
                production
            ),
        )

        self._add_row(
            model_layout,
            "Candidate",
            self._model_label(
                candidate
            ),
        )

        root_layout.addWidget(
            model_card
        )

        root_layout.addStretch()

    # =========================================================
    # Stage
    # =========================================================

    @staticmethod
    def _add_stage(
        layout,
        number,
        title_text,
        description_text,
        status_text,
    ):
        card = QFrame()

        card.setObjectName(
            "performanceSummaryCard"
        )

        card_layout = QHBoxLayout(
            card
        )

        card_layout.setContentsMargins(
            18,
            14,
            18,
            14,
        )

        card_layout.setSpacing(
            16
        )

        number_label = QLabel(
            number
        )

        number_label.setObjectName(
            "performanceMetricValue"
        )

        number_label.setMinimumWidth(
            34
        )

        number_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        card_layout.addWidget(
            number_label
        )

        text_layout = QVBoxLayout()

        text_layout.setSpacing(
            3
        )

        title = QLabel(
            title_text
        )

        title.setObjectName(
            "performanceCardTitle"
        )

        text_layout.addWidget(
            title
        )

        description = QLabel(
            description_text
        )

        description.setObjectName(
            "cardDescription"
        )

        description.setWordWrap(
            True
        )

        text_layout.addWidget(
            description
        )

        card_layout.addLayout(
            text_layout
        )

        card_layout.addStretch()

        status = QLabel(
            status_text
        )

        status.setObjectName(
            "performanceCardValue"
        )

        status.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        card_layout.addWidget(
            status
        )

        layout.addWidget(
            card
        )

    # =========================================================
    # Generic helpers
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
    def _model_label(model):
        if not model:
            return "None"

        name = model.get(
            "model",
            "Unknown",
        )

        version = model.get(
            "version",
            "Unknown",
        )

        return f"{name} • {version}"
