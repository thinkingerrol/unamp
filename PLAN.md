# Desktop MP3 Player Plan

## Problem and approach

Create a cross-platform desktop MP3 player from the empty repository using QtPy with PySide6. The MVP will provide a native Qt window backed by Qt's media APIs, a persistent in-session playlist, and focused tests for the non-UI playback/playlist behavior.

## Proposed implementation

1. **Bootstrap the Python project**
   - Add project metadata and dependencies for `qtpy`, `PySide6`, and `mutagen`.
   - Add a `src/unamp` package, application entry point, and test configuration.
   - Document setup and run commands.

2. **Separate UI from player state**
   - Implement a playlist model that owns ordered MP3 paths, selection, next/previous navigation, add/remove/reorder operations, and duplicate handling.
   - Implement a playback controller that wraps QtPy's `QMediaPlayer`/audio-output APIs and exposes play, pause, stop, seek, position/duration, volume, mute, and media-ended transitions.
   - Keep Qt-specific adapter code isolated enough to test controller logic without launching a full window.

3. **Build the desktop interface**
   - Create a main window with playlist view, open-file dialog, native drag-and-drop for MP3 files, playback controls, seek slider, elapsed/total time, volume/mute control, and selected-track metadata.
   - Support metadata display from MP3 tags (title, artist, album) with filename fallback.
   - Wire keyboard/menu actions and normal desktop-window behavior.

4. **Persist the working experience**
   - Keep playlist state for the current application session.
   - Optionally restore only window-independent user preferences (volume, mute) if a small settings implementation can be completed without expanding MVP scope.

5. **Verify behavior**
   - Add focused unit tests for playlist operations and controller state transitions.
   - Add UI smoke checks where practical using Qt's test harness.
   - Run tests and static checks, then perform a manual playback smoke test with a local MP3.

## Key decisions and assumptions

- PySide6 is the underlying Qt binding; QtPy remains the import abstraction.
- Qt's multimedia APIs provide playback, and Mutagen provides MP3 metadata.
- The MVP is local-file playback only: no streaming, library database, equalizer, or DSP features.
- The playlist is in-memory for the MVP unless persistence becomes a clearly required follow-up.
- Native drag-and-drop accepts MP3 files and ignores unsupported drops with clear feedback.
