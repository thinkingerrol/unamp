from __future__ import annotations

from pathlib import Path

from qtpy.QtCore import Qt, QStandardPaths
from qtpy.QtGui import QKeySequence
from qtpy.QtGui import QAction, QCloseEvent, QDragEnterEvent, QDropEvent
from qtpy.QtMultimedia import QMediaPlayer
from qtpy.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from unamp.library import discover_mp3_files
from unamp.metadata import read_metadata
from unamp.playback import PlaybackController
from unamp.playlist import Playlist
from unamp.playlist_store import load_playlist_paths, save_playlist_paths


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Unamp")
        self.resize(800, 520)
        self.setAcceptDrops(True)

        self.playlist = Playlist()
        self.player = PlaybackController()
        self.playlist_store_path = (
            Path(
                QStandardPaths.writableLocation(
                    QStandardPaths.StandardLocation.AppDataLocation
                )
            )
            / "playlist.json"
        )

        self.playlist_view = QListWidget()
        self.playlist_view.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.metadata_label = QLabel("No track selected")
        self.time_label = QLabel("0:00 / 0:00")
        self.seek_slider = QSlider(Qt.Orientation.Horizontal)
        self.seek_slider.setRange(0, 0)
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(self.player.volume())

        self.open_button = QPushButton("Open MP3")
        self.open_folder_button = QPushButton("Open Folder")
        self.remove_button = QPushButton("Remove")
        self.move_up_button = QPushButton("Move Up")
        self.move_down_button = QPushButton("Move Down")
        self.play_pause_button = QPushButton("Play")
        self.stop_button = QPushButton("Stop")
        self.previous_button = QPushButton("Previous")
        self.next_button = QPushButton("Next")
        self.mute_button = QPushButton("Mute")

        self._build_layout()
        self._connect_signals()
        self._create_menu()
        self._create_playback_shortcut()
        self._restore_playlist()

    def _build_layout(self) -> None:
        controls = QHBoxLayout()
        for button in (
            self.open_button,
            self.open_folder_button,
            self.remove_button,
            self.move_up_button,
            self.move_down_button,
            self.previous_button,
            self.play_pause_button,
            self.stop_button,
            self.next_button,
        ):
            controls.addWidget(button)

        volume_row = QHBoxLayout()
        volume_row.addWidget(QLabel("Volume"))
        volume_row.addWidget(self.volume_slider)
        volume_row.addWidget(self.mute_button)

        layout = QVBoxLayout()
        layout.addWidget(self.playlist_view)
        layout.addWidget(self.metadata_label)
        layout.addWidget(self.seek_slider)
        layout.addWidget(self.time_label)
        layout.addLayout(controls)
        layout.addLayout(volume_row)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def _connect_signals(self) -> None:
        self.open_button.clicked.connect(self.open_files)
        self.open_folder_button.clicked.connect(self.open_folder)
        self.remove_button.clicked.connect(self.remove_selected)
        self.move_up_button.clicked.connect(self.move_selected_up)
        self.move_down_button.clicked.connect(self.move_selected_down)
        self.play_pause_button.clicked.connect(self.toggle_playback)
        self.stop_button.clicked.connect(self.player.stop)
        self.previous_button.clicked.connect(self.play_previous)
        self.next_button.clicked.connect(self.play_next)
        self.mute_button.clicked.connect(self.toggle_mute)
        self.playlist_view.itemDoubleClicked.connect(self._play_item)
        self.seek_slider.sliderMoved.connect(self.player.seek)
        self.volume_slider.valueChanged.connect(self.player.set_volume)

        self.player.position_changed.connect(self._update_position)
        self.player.duration_changed.connect(self._update_duration)
        self.player.playback_state_changed.connect(self._update_playback_state)
        self.player.media_status_changed.connect(self._on_media_status)
        self.player.error_changed.connect(self._show_error)

    def _create_menu(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        open_action = QAction("&Open MP3 files...", self)
        open_action.triggered.connect(self.open_files)
        file_menu.addAction(open_action)

        open_folder_action = QAction("Open &folder...", self)
        open_folder_action.triggered.connect(self.open_folder)
        file_menu.addAction(open_folder_action)

        quit_action = QAction("&Quit", self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

    def _create_playback_shortcut(self) -> None:
        action = QAction("Play/Pause", self)
        action.setShortcut(QKeySequence(Qt.Key.Key_Space))
        action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        action.triggered.connect(self.toggle_playback)
        self.addAction(action)

    def open_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Open MP3 files", "", "MP3 files (*.mp3)"
        )
        self.add_paths([Path(path) for path in paths])

    def open_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Open folder")
        if folder:
            self.add_paths([Path(folder)])

    def add_paths(self, paths: list[Path]) -> None:
        mp3_paths = discover_mp3_files(paths)
        added = self.playlist.add(mp3_paths)
        for track in added:
            self.playlist_view.addItem(track.name)
        if added and self.playlist.current_track is None:
            self.playlist.select(0)
            self.playlist_view.setCurrentRow(0)
            self.load_current_track()
        self._save_playlist()

    def _restore_playlist(self) -> None:
        restored = self.playlist.add(load_playlist_paths(self.playlist_store_path))
        if not restored:
            return
        for track in restored:
            self.playlist_view.addItem(track.name)
        self.playlist.select(0)
        self.playlist_view.setCurrentRow(0)
        self.load_current_track()

    def _save_playlist(self) -> None:
        save_playlist_paths(
            self.playlist_store_path,
            [track.path for track in self.playlist.tracks],
        )

    def _refresh_playlist_view(self) -> None:
        self.playlist_view.clear()
        for track in self.playlist.tracks:
            self.playlist_view.addItem(track.name)

    def remove_selected(self) -> None:
        index = self.playlist_view.currentRow()
        if index < 0:
            return
        removed = self.playlist.remove(index)
        if removed is None:
            return
        self.playlist_view.takeItem(index)
        self._save_playlist()
        if self.playlist.current_index is None:
            self.metadata_label.setText("No track selected")
            self.seek_slider.setRange(0, 0)
            self.time_label.setText("0:00 / 0:00")
            self.player.stop()
        else:
            self.playlist_view.setCurrentRow(self.playlist.current_index)
            self.load_current_track()

    def move_selected_up(self) -> None:
        self._move_selected(-1)

    def move_selected_down(self) -> None:
        self._move_selected(1)

    def _move_selected(self, offset: int) -> None:
        source = self.playlist_view.currentRow()
        destination = source + offset
        if not self.playlist.move(source, destination):
            return
        self._refresh_playlist_view()
        self.playlist_view.setCurrentRow(
            self.playlist.current_index if self.playlist.current_index is not None else -1
        )
        self._save_playlist()

    def play(self) -> None:
        if self.playlist.current_track is None:
            if self.playlist.tracks:
                self.playlist.select(0)
                self.playlist_view.setCurrentRow(0)
            else:
                return
        self.load_current_track()
        self.player.play()

    def toggle_playback(self) -> None:
        if self.player.is_playing():
            self.player.pause()
        elif self.player.is_paused():
            self.player.resume()
        else:
            self.play()

    def play_previous(self) -> None:
        track = self.playlist.previous()
        if track is not None:
            self._select_and_play(track)

    def play_next(self) -> None:
        track = self.playlist.next()
        if track is not None:
            self._select_and_play(track)

    def toggle_mute(self) -> None:
        muted = not self.player.is_muted()
        self.player.set_muted(muted)
        self.mute_button.setText("Unmute" if muted else "Mute")

    def load_current_track(self) -> None:
        track = self.playlist.current_track
        if track is None:
            return
        metadata = read_metadata(track.path)
        self.metadata_label.setText(
            f"{metadata.title} - {metadata.artist} ({metadata.album})"
        )
        self.seek_slider.setRange(0, metadata.duration_ms)
        self.time_label.setText(f"0:00 / {self._format_time(metadata.duration_ms)}")
        self.player.load(str(track.path))

    def _select_and_play(self, track: object) -> None:
        index = self.playlist.tracks.index(track)  # type: ignore[arg-type]
        self.playlist_view.setCurrentRow(index)
        self.load_current_track()
        self.player.play()

    def _play_item(self, item: QListWidgetItem) -> None:
        index = self.playlist_view.row(item)
        self.playlist.select(index)
        self.load_current_track()
        self.player.play()

    def _update_position(self, position: int) -> None:
        if not self.seek_slider.isSliderDown():
            self.seek_slider.setValue(position)
        duration = self.player.duration()
        self.time_label.setText(
            f"{self._format_time(position)} / {self._format_time(duration)}"
        )

    def _update_duration(self, duration: int) -> None:
        self.seek_slider.setRange(0, duration)

    def _on_media_status(self, status: object) -> None:
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.play_next()

    def _update_playback_state(self, state: object) -> None:
        is_playing = state == QMediaPlayer.PlaybackState.PlayingState
        self.play_pause_button.setText("Pause" if is_playing else "Play")

    def _show_error(self, message: str) -> None:
        self.metadata_label.setText(f"Playback error: {message}")

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:
        paths = [Path(url.toLocalFile()) for url in event.mimeData().urls()]
        self.add_paths(paths)
        event.acceptProposedAction()

    def closeEvent(self, event: QCloseEvent) -> None:
        self._save_playlist()
        self.player.stop()
        event.accept()

    @staticmethod
    def _format_time(milliseconds: int) -> str:
        seconds = max(0, milliseconds // 1000)
        return f"{seconds // 60}:{seconds % 60:02d}"
