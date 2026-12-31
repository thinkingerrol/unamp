from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Track:
    path: Path

    @property
    def name(self) -> str:
        return self.path.stem


class Playlist:
    def __init__(self) -> None:
        self._tracks: list[Track] = []
        self._current_index: int | None = None

    @property
    def tracks(self) -> tuple[Track, ...]:
        return tuple(self._tracks)

    @property
    def current_index(self) -> int | None:
        return self._current_index

    @property
    def current_track(self) -> Track | None:
        if self._current_index is None:
            return None
        return self._tracks[self._current_index]

    def add(self, paths: list[Path]) -> list[Track]:
        existing = {track.path for track in self._tracks}
        added: list[Track] = []
        for path in paths:
            normalized = path.expanduser().resolve()
            if normalized in existing:
                continue
            track = Track(normalized)
            self._tracks.append(track)
            existing.add(normalized)
            added.append(track)
        return added

    def remove(self, index: int) -> Track | None:
        if not 0 <= index < len(self._tracks):
            return None

        removed = self._tracks.pop(index)
        if self._current_index is None:
            return removed
        if index < self._current_index:
            self._current_index -= 1
        elif index == self._current_index:
            self._current_index = min(index, len(self._tracks) - 1)
            if self._current_index < 0:
                self._current_index = None
        return removed

    def move(self, source: int, destination: int) -> bool:
        if not 0 <= source < len(self._tracks):
            return False
        if not 0 <= destination < len(self._tracks):
            return False
        if source == destination:
            return True

        track = self._tracks.pop(source)
        self._tracks.insert(destination, track)
        if self._current_index == source:
            self._current_index = destination
        elif source < self._current_index <= destination:
            self._current_index -= 1
        elif destination <= self._current_index < source:
            self._current_index += 1
        return True

    def select(self, index: int) -> Track | None:
        if not 0 <= index < len(self._tracks):
            return None
        self._current_index = index
        return self._tracks[index]

    def clear_selection(self) -> None:
        self._current_index = None

    def next(self) -> Track | None:
        if not self._tracks:
            return None
        if self._current_index is None:
            return self.select(0)
        if self._current_index + 1 >= len(self._tracks):
            return None
        return self.select(self._current_index + 1)

    def previous(self) -> Track | None:
        if not self._tracks:
            return None
        if self._current_index is None:
            return self.select(len(self._tracks) - 1)
        if self._current_index - 1 < 0:
            return None
        return self.select(self._current_index - 1)
