from __future__ import annotations

from qtpy.QtCore import QObject, QUrl, Signal
from qtpy.QtMultimedia import QAudioOutput, QMediaPlayer


class PlaybackController(QObject):
    position_changed = Signal(object)
    duration_changed = Signal(object)
    playback_state_changed = Signal(object)
    media_status_changed = Signal(object)
    error_changed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.player = QMediaPlayer(self)
        self.audio_output = QAudioOutput(self)
        self.player.setAudioOutput(self.audio_output)

        self.player.positionChanged.connect(self._on_position_changed)
        self.player.durationChanged.connect(self._on_duration_changed)
        self.player.playbackStateChanged.connect(self._on_playback_state_changed)
        self.player.mediaStatusChanged.connect(self._on_media_status_changed)
        self.player.errorOccurred.connect(self._on_error)

    def load(self, path: str) -> None:
        self.player.setSource(QUrl.fromLocalFile(path))

    def play(self) -> None:
        self.player.play()

    def pause(self) -> None:
        self.player.pause()

    def stop(self) -> None:
        self.player.stop()

    def seek(self, milliseconds: int) -> None:
        self.player.setPosition(milliseconds)

    def set_volume(self, volume: int) -> None:
        self.audio_output.setVolume(max(0, min(100, volume)) / 100)

    def set_muted(self, muted: bool) -> None:
        self.audio_output.setMuted(muted)

    def volume(self) -> int:
        return round(self.audio_output.volume() * 100)

    def is_muted(self) -> bool:
        return self.audio_output.isMuted()

    def is_playing(self) -> bool:
        return self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    def is_paused(self) -> bool:
        return self.player.playbackState() == QMediaPlayer.PlaybackState.PausedState

    def resume(self) -> None:
        self.player.play()

    def position(self) -> int:
        return self.player.position()

    def duration(self) -> int:
        return self.player.duration()

    def _on_position_changed(self, position: int) -> None:
        self.position_changed.emit(position)

    def _on_duration_changed(self, duration: int) -> None:
        self.duration_changed.emit(duration)

    def _on_playback_state_changed(self, state: object) -> None:
        self.playback_state_changed.emit(state)

    def _on_media_status_changed(self, status: object) -> None:
        self.media_status_changed.emit(status)

    def _on_error(self, _error: object, description: str) -> None:
        self.error_changed.emit(description)
