import sys

from PySide6.QtWidgets import QApplication

from dashboard.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    app.setApplicationName(
        "PFA Churn Intelligence"
    )

    app.setApplicationDisplayName(
        "PFA Churn Intelligence"
    )

    app.setOrganizationName(
        "PFA4.3"
    )

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
