from unamp.main_window import MainWindow
from unamp.app import run
from unamp.version import __version__


UnampPlayer = MainWindow


def main() -> None:
    run()


__all__ = ["MainWindow", "UnampPlayer", "__version__", "main", "run"]
