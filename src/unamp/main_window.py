from __future__ import annotations

from pathlib import Path

from qtpy.QtCore import Qt, QStandardPaths
from qtpy.QtGui import QKeySequence
from qtpy.QtGui import QAction, QCloseEvent, QDragEnterEvent, QDropEvent
from qtpy.QtGui import QMouseEvent
from qtpy.QtMultimedia import QMediaPlayer
from qtpy.QtWidgets import (
    QFileDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QSlider,
    QSystemTrayIcon,
    QMenu,
    QWidget,
)

from unamp.boombox_skin import BoomboxSkin
from unamp.library import discover_mp3_files
from unamp.icons import application_icon
from unamp.metadata import read_metadata
from unamp.playback import PlaybackController
from unamp.playlist import Playlist
from unamp.playlist_store import load_playlist_paths, save_playlist_paths


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Unamp")
        self.setWindowIcon(application_icon())
        self.setObjectName("Unamp")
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
        self.seek_slider.mousePressEvent = self._seek_slider_mouse_press
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(self.player.volume())

        self.open_button = QPushButton("Open MP3")
        self.open_folder_button = QPushButton("Open Folder")
        self.remove_button = QPushButton("Remove")
        self.move_up_button = QPushButton("Move Up")
        self.move_down_button = QPushButton("Move Down")
        self.play_pause_button = QPushButton("Play")
        self.previous_button = QPushButton("Previous")
        self.next_button = QPushButton("Next")

        self._build_layout()
        self._connect_signals()
        self._create_playback_shortcut()
        self._create_quit_shortcut()
        self._create_seek_shortcuts()
        self._restore_playlist()
        self.playlist_view.setFocus(Qt.FocusReason.OtherFocusReason)
        self._create_tray_icon()

    def _create_tray_icon(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        self.tray_icon = QSystemTrayIcon(application_icon(), self)
        menu = QMenu(self)
        show_action = menu.addAction("Show Unamp")
        show_action.triggered.connect(self.show_and_raise)
        menu.addSeparator()
        quit_action = menu.addAction("Quit")
        quit_action.triggered.connect(self.close)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.setToolTip("Unamp")
        self.tray_icon.activated.connect(self._tray_activated)
        self.tray_icon.show()
        self.tray_icon_available = True

    def show_and_raise(self) -> None:
        if self.isMinimized():
            self.setWindowState(
                self.windowState() & ~Qt.WindowState.WindowMinimized
            )
        self.show()
        self.raise_()
        self.activateWindow()
        self.setFocus(Qt.FocusReason.ActiveWindowFocusReason)
        self.repaint()

    def _tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_and_raise()

    def _build_layout(self) -> None:
        container = BoomboxSkin()
        for widget in (
            self.open_button,
            self.open_folder_button,
            self.remove_button,
            self.move_up_button,
            self.move_down_button,
            self.previous_button,
            self.play_pause_button,
            self.next_button,
            self.playlist_view,
            self.metadata_label,
            self.seek_slider,
            self.time_label,
            self.volume_slider,
        ):
            widget.setParent(container)

        container.set_control_layout(
            {
                self.open_button: (242, 208, 72, 34),
                self.open_folder_button: (322, 208, 72, 34),
                self.remove_button: (402, 208, 72, 34),
                self.move_up_button: (482, 208, 72, 34),
                self.move_down_button: (482, 250, 72, 34),
                self.previous_button: (242, 250, 72, 34),
                self.play_pause_button: (322, 250, 72, 34),
                self.next_button: (402, 250, 72, 34),
                self.volume_slider: (242, 286, 312, 20),
                self.playlist_view: (242, 314, 312, 72),
                self.metadata_label: (242, 392, 312, 24),
                self.seek_slider: (242, 424, 312, 20),
                self.time_label: (242, 446, 312, 22),
            }
        )

        container.setStyleSheet(
            "QPushButton { background: #c7d0d8; color: #111820; border: 2px solid #6f7d8a;"
            "border-radius: 6px; font-weight: bold; font-size: 11px; }"
            "QPushButton:pressed { background: #f97316; }"
            "QListWidget, QLabel { background: #071b24; color: #8ff7df;"
            "border: 1px solid #2dd4bf; }"
            "QSlider::groove:horizontal { height: 6px; background: #26313b; }"
            "QSlider::handle:horizontal { width: 18px; background: #f97316; margin: -6px 0; }"
        )
        container.setMinimumSize(800, 520)
        self.setCentralWidget(container)
        self._skin = container

    def _connect_signals(self) -> None:
        self.open_button.clicked.connect(self.open_files)
        self.open_folder_button.clicked.connect(self.open_folder)
        self.remove_button.clicked.connect(self.remove_selected)
        self.move_up_button.clicked.connect(self.move_selected_up)
        self.move_down_button.clicked.connect(self.move_selected_down)
        self.play_pause_button.clicked.connect(self.toggle_playback)
        self.previous_button.clicked.connect(self.play_previous)
        self.next_button.clicked.connect(self.play_next)
        self.playlist_view.itemDoubleClicked.connect(self._play_item)
        self.seek_slider.sliderMoved.connect(self.player.seek)
        self.volume_slider.valueChanged.connect(self.player.set_volume)

        self.player.position_changed.connect(self._update_position)
        self.player.duration_changed.connect(self._update_duration)
        self.player.playback_state_changed.connect(self._update_playback_state)
        self.player.media_status_changed.connect(self._on_media_status)
        self.player.error_changed.connect(self._show_error)

        self.player.playback_state_changed.connect(
            lambda state: self._skin.set_meter_active(
                state == QMediaPlayer.PlaybackState.PlayingState
            )
        )

    def _seek_slider_mouse_press(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            groove = self.seek_slider.rect()
            ratio = max(0.0, min(1.0, event.position().x() / groove.width()))
            position = round(
                self.seek_slider.minimum()
                + ratio
                * (
                    self.seek_slider.maximum()
                    - self.seek_slider.minimum()
                )
            )
            self.seek_slider.setValue(position)
            self.player.seek(position)
            event.accept()
            return
        super(QSlider, self.seek_slider).mousePressEvent(event)

    def _create_playback_shortcut(self) -> None:
        action = QAction("Play/Pause", self)
        action.setShortcut(QKeySequence(Qt.Key.Key_Space))
        action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        action.triggered.connect(self.toggle_playback)
        self.addAction(action)

    def _create_quit_shortcut(self) -> None:
        action = QAction("Quit", self)
        action.setShortcut(QKeySequence("Ctrl+W"))
        action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        action.triggered.connect(self.close)
        self.addAction(action)

    def _create_seek_shortcuts(self) -> None:
        left = QAction("Seek backward", self)
        left.setShortcut(QKeySequence(Qt.Key.Key_Left))
        left.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        left.triggered.connect(lambda: self._seek_by(-5000))
        self.addAction(left)

        right = QAction("Seek forward", self)
        right.setShortcut(QKeySequence(Qt.Key.Key_Right))
        right.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        right.triggered.connect(lambda: self._seek_by(5000))
        self.addAction(right)

    def _seek_by(self, offset_ms: int) -> None:
        position = max(0, min(self.player.duration(), self.player.position() + offset_ms))
        self.player.seek(position)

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
            self.player.pause()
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
            selected_index = self.playlist_view.currentRow()
            if (
                selected_index >= 0
                and selected_index != self.playlist.current_index
            ):
                self.playlist.select(selected_index)
                self.load_current_track()
                self.player.play()
            else:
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
            next_track = self.playlist.next()
            if next_track is None:
                self.player.pause()
            else:
                self._select_and_play(next_track)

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
        self.player.pause()
        if getattr(self, "tray_icon_available", False):
            self.tray_icon.hide()
        event.accept()

    @staticmethod
    def _format_time(milliseconds: int) -> str:
        seconds = max(0, milliseconds // 1000)
        return f"{seconds // 60}:{seconds % 60:02d}"
