from __future__ import annotations

import sys
import os
import shlex
import shutil
import subprocess
from pathlib import Path

from qtpy.QtWidgets import QApplication

from unamp.main_window import MainWindow
from unamp.icons import application_icon

APPLICATION_ID = "org.thinkingerrol.unamp"


def ensure_desktop_integration() -> None:
    if sys.platform != "linux":
        return

    data_home = Path(
        os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")
    )
    applications_dir = data_home / "applications"
    icon_dir = data_home / "icons" / "hicolor" / "scalable" / "apps"
    applications_dir.mkdir(parents=True, exist_ok=True)
    icon_dir.mkdir(parents=True, exist_ok=True)

    source_icon = Path(__file__).with_name("assets") / "unamp.svg"
    target_icon = icon_dir / "unamp.svg"
    if source_icon.is_file():
        shutil.copyfile(source_icon, target_icon)

    desktop_path = applications_dir / f"{APPLICATION_ID}.desktop"
    executable = shlex.quote(sys.executable)
    desktop_path.write_text(
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=Unamp\n"
        "Comment=Quiet desktop MP3 player\n"
        f"Exec={executable} -m unamp\n"
        "Icon=unamp\n"
        "Terminal=false\n"
        "Categories=AudioVideo;Audio;Player;\n"
        "StartupWMClass=Unamp\n",
        encoding="utf-8",
    )

    try:
        subprocess.run(
            ["update-desktop-database", str(applications_dir)],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except FileNotFoundError:
        pass


def set_linux_window_identity(window: MainWindow) -> None:
    try:
        window.winId()
        from qtpy.QtCore import QByteArray
        from qtpy.QtGui import QGuiApplication

        QGuiApplication.setDesktopFileName(APPLICATION_ID)
        window.setProperty("_gtk_application_id", APPLICATION_ID)
        window.setProperty("application_id", QByteArray(APPLICATION_ID.encode()))
    except (AttributeError, RuntimeError):
        pass


def create_app(argv: list[str] | None = None) -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv if argv is None else argv)
    app.setApplicationName("Unamp")
    app.setApplicationDisplayName("Unamp")
    app.setOrganizationName("thinkingerrol")
    app.setOrganizationDomain("github.com/thinkingerrol")
    app.setDesktopFileName(APPLICATION_ID)
    app.setWindowIcon(application_icon())
    ensure_desktop_integration()
    return app


def run(argv: list[str] | None = None) -> None:
    app = create_app(argv)
    window = MainWindow()
    set_linux_window_identity(window)
    window.show()
    app.exec()


def run_player(window: MainWindow | None = None, argv: list[str] | None = None) -> None:
    app = create_app(argv)
    player = window or MainWindow()
    set_linux_window_identity(player)
    player.show()
    app.exec()
