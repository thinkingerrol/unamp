from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from mutagen.mp3 import MP3


@dataclass(frozen=True)
class TrackMetadata:
    title: str
    artist: str
    album: str
    duration_ms: int


def read_metadata(path: Path) -> TrackMetadata:
    fallback_title = path.stem
    try:
        audio = MP3(path)
        tags = audio.tags
        title = _tag(tags, "TIT2") or fallback_title
        artist = _tag(tags, "TPE1") or "Unknown artist"
        album = _tag(tags, "TALB") or "Unknown album"
        duration_ms = max(0, round(audio.info.length * 1000))
    except Exception:
        title = fallback_title
        artist = "Unknown artist"
        album = "Unknown album"
        duration_ms = 0

    return TrackMetadata(title, artist, album, duration_ms)


def _tag(tags: object, key: str) -> str:
    if tags is None:
        return ""
    value = tags.get(key)  # type: ignore[attr-defined]
    if value is None:
        return ""
    return str(value)
