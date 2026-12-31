from __future__ import annotations

import sys

from qtpy.QtWidgets import QApplication

from unamp.main_window import MainWindow


def run() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()
