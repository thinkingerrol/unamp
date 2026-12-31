from unamp.main_window import MainWindow
from unamp.app import run


UnampPlayer = MainWindow


def main() -> None:
    run()


__all__ = ["MainWindow", "UnampPlayer", "main", "run"]
