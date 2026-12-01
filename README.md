# Sepia Flowchart Studio

Sepia Flowchart Studio is a Windows desktop application for creating, editing,
previewing, and exporting flowcharts. It uses the `sepia-api` package for the
flowchart model and rendering.

## Features

- Add, edit, and remove flowchart blocks and connections.
- Set a chart title and customize the gradient colors for each block type.
- View a live preview while editing, or open a larger preview.
- Save and open editable projects as JSON files.
- Export flowcharts as SVG or PNG images.
- Prompt before discarding unsaved changes.

## Requirements

- Windows
- Python 3.9 or later
- Tkinter (included with the standard Windows Python installer)

## Install and run

Install the application from the project directory:

```powershell
python -m pip install .
```

Launch it using the installed command:

```powershell
Sepia
```

You can also run the application as a Python module:

```powershell
python -m sepia_app
```

## Use

Use the toolbar to create a chart, open or save a JSON project, edit its title
and colors, or export it as SVG or PNG. Add blocks from the **Blocks** panel,
then connect them from the **Connections** panel. The live preview updates as
you make changes.

## Development

To install the project in editable mode with its packaging tools:

```powershell
python -m pip install -e ".[dev]"
```

Run the app from the working tree with `Sepia` or `python -m sepia_app`.

Build and check a distribution with:

```powershell
python -m build
python -m twine check dist/*
```

## Project layout

```text
src/sepia_app/
    __init__.py
    __main__.py
    desktop.py
pyproject.toml
```