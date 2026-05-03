import sys
from PyQt6.QtWidgets import QApplication
from GUI import MainWindow


def main() -> None:
    """Start the Rocket Trajectory PyQt6 application."""
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()