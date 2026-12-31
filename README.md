# Unamp

Unamp is a lightweight desktop MP3 player built with QtPy and PySide6.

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
