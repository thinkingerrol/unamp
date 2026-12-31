from pathlib import Path

from unamp.library import discover_mp3_files


def test_discovers_mp3_files_recursively(tmp_path: Path) -> None:
    nested = tmp_path / "nested"
    nested.mkdir()
    first = tmp_path / "first.mp3"
    second = nested / "second.MP3"
    ignored = nested / "notes.txt"
    first.touch()
    second.touch()
    ignored.touch()

    discovered = discover_mp3_files([tmp_path])

    assert discovered == sorted([first.resolve(), second.resolve()])


def test_discovers_files_and_ignores_missing_paths(tmp_path: Path) -> None:
    track = tmp_path / "track.mp3"
    track.touch()

    discovered = discover_mp3_files([track, tmp_path / "missing"])

    assert discovered == [track.resolve()]
