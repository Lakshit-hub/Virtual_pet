"""Start the fox pet:  python main.py"""
import signal
import sys

from PySide6.QtWidgets import QApplication

from foxpet.app.tray import create_tray
from foxpet.app.window import FoxWindow


def main() -> int:
    # Let Ctrl+C in the terminal close the app.
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication(sys.argv)
    app.setApplicationName("FoxPet")
    fox = FoxWindow()
    app.setQuitOnLastWindowClosed(False)  # hiding the fox must not exit
    fox.show()
    tray = create_tray(fox)  # noqa: F841 (must stay referenced)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
