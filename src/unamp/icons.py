from __future__ import annotations

from importlib.resources import as_file, files

from qtpy.QtGui import QIcon


def application_icon() -> QIcon:
    icon_resource = files("unamp").joinpath("assets", "unamp.svg")
    with as_file(icon_resource) as icon_path:
        return QIcon(str(icon_path))
