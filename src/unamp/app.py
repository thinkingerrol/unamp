from __future__ import annotations

import sys

from qtpy.QtWidgets import QApplication

from unamp.main_window import MainWindow


def create_app(argv: list[str] | None = None) -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv if argv is None else argv)
    return app


def run(argv: list[str] | None = None) -> None:
    app = create_app(argv)
    window = MainWindow()
    window.show()
    app.exec()


def run_player(window: MainWindow | None = None, argv: list[str] | None = None) -> None:
    app = create_app(argv)
    player = window or MainWindow()
    player.show()
    app.exec()
