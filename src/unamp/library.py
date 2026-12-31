from __future__ import annotations

from pathlib import Path


def discover_mp3_files(paths: list[Path]) -> list[Path]:
    discovered: set[Path] = set()
    for path in paths:
        resolved = path.expanduser().resolve()
        if resolved.is_file():
            candidates = [resolved]
        elif resolved.is_dir():
            candidates = resolved.rglob("*")
        else:
            continue

        for candidate in candidates:
            if candidate.is_file() and candidate.suffix.lower() == ".mp3":
                discovered.add(candidate.resolve())

    return sorted(discovered)
