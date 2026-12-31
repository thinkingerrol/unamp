# Unamp

Unamp is a lightweight desktop MP3 player built with QtPy and PySide6.

The application uses a quiet-music icon (crescent moon and music note), visible
on desktop task switchers such as Debian's Alt-Tab.

For desktop integration, install `org.thinkingerrol.unamp.desktop` into
`~/.local/share/applications/` and install `assets/unamp.svg` as
`~/.local/share/icons/hicolor/scalable/apps/unamp.svg`. Then run:

```bash
update-desktop-database ~/.local/share/applications
```

## Setup

```bash
uv sync
```

## Run

```bash
uv run unamp
```

Run the package module directly:

```bash
uv run python -m unamp
```

Embed the reusable player widget/window in another Qt application:

```python
from qtpy.QtWidgets import QApplication
from unamp import UnampPlayer

app = QApplication([])
player = UnampPlayer()
player.show()
app.exec()
```

## Test

```bash
uv run pytest
```

## Release build

On Linux:

```bash
./build.sh
```

Use `./build.sh minor` or `./build.sh major` to select the version increment.
The script requires `uv`, `git`, and a clean Git working tree. It bumps
`pyproject.toml`, builds distributions with `uv build` (without creating a
temporary build venv that requires `python3-venv`), creates a tag, and pushes
it. GitHub Actions then builds the release assets and publishes the GitHub
release, so no local GitHub CLI or GitHub API token is required.
