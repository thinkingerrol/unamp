from pathlib import Path

from unamp.playlist import Playlist


def test_add_ignores_duplicates_and_tracks_paths(tmp_path: Path) -> None:
    first = tmp_path / "first.mp3"
    second = tmp_path / "second.mp3"
    playlist = Playlist()

    added = playlist.add([first, first, second])

    assert [track.path for track in added] == [first.resolve(), second.resolve()]
    assert len(playlist.tracks) == 2


def test_remove_updates_current_selection() -> None:
    playlist = Playlist()
    playlist.add([Path("one.mp3"), Path("two.mp3"), Path("three.mp3")])
    playlist.select(1)

    removed = playlist.remove(0)

    assert removed is not None
    assert playlist.current_index == 0
    assert playlist.current_track is not None
    assert playlist.current_track.path.name == "two.mp3"


def test_move_updates_current_selection() -> None:
    playlist = Playlist()
    playlist.add([Path("one.mp3"), Path("two.mp3"), Path("three.mp3")])
    playlist.select(0)

    assert playlist.move(0, 2)

    assert [track.path.name for track in playlist.tracks] == [
        "two.mp3",
        "three.mp3",
        "one.mp3",
    ]
    assert playlist.current_index == 2


def test_navigation_stops_at_playlist_edges_and_handles_empty_playlist() -> None:
    playlist = Playlist()
    assert playlist.next() is None

    playlist.add([Path("one.mp3"), Path("two.mp3")])
    assert playlist.next().path.name == "one.mp3"  # type: ignore[union-attr]
    assert playlist.next().path.name == "two.mp3"  # type: ignore[union-attr]
    assert playlist.next() is None
    assert playlist.previous().path.name == "one.mp3"  # type: ignore[union-attr]
    assert playlist.previous() is None
