import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from database import init_db
from ui.main_window import MainWindow

def main():
    init_db()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Load global theme
    theme_path = os.path.join(os.path.dirname(__file__), "theme.qss")
    with open(theme_path, "r") as f:
        app.setStyleSheet(f.read())

    window = MainWindow()
    window.resize(1000, 600)

    # Center on screen
    screen = app.primaryScreen().geometry()
    x = (screen.width() - window.width()) // 2
    y = (screen.height() - window.height()) // 2
    window.move(x, y)

    window.show()
    window.raise_()
    window.activateWindow()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
