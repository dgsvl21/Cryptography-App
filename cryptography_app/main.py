#Entry point for the app

import sys
from PySide6.QtWidgets import QApplication
from cryptography_app.gui.main_window import MainWindow

#Initialize and run the desktop app
def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Cryptografy App")
    window = MainWindow()
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())