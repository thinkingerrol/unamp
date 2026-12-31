from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def load_playlist_paths(path: Path) -> list[Path]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(data, list):
        return []

    paths: list[Path] = []
    for entry in data:
        if not isinstance(entry, str):
            continue
        candidate = Path(entry).expanduser()
        if candidate.is_file() and candidate.suffix.lower() == ".mp3":
            paths.append(candidate.resolve())
    return paths


def save_playlist_paths(path: Path, paths: list[Path]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [str(candidate.resolve()) for candidate in paths]

    temporary: Path | None = None
    try:
        with NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            json.dump(payload, file, indent=2)
            temporary = Path(file.name)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
