import json
from pathlib import Path

from unamp.playlist_store import load_playlist_paths, save_playlist_paths


def test_saves_and_loads_playlist_paths(tmp_path: Path) -> None:
    first = tmp_path / "first.mp3"
    second = tmp_path / "second.mp3"
    first.touch()
    second.touch()
    store = tmp_path / "playlist.json"

    save_playlist_paths(store, [first, second])

    assert load_playlist_paths(store) == [first.resolve(), second.resolve()]


def test_load_ignores_missing_and_invalid_entries(tmp_path: Path) -> None:
    existing = tmp_path / "existing.mp3"
    existing.touch()
    store = tmp_path / "playlist.json"
    store.write_text(
        json.dumps(["/missing.mp3", None, str(existing)]),
        encoding="utf-8",
    )

    assert load_playlist_paths(store) == [existing.resolve()]
