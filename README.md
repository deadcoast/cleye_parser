# Cleye

Interactive CLI tool for extracting Python code from chat logs.

## Features

- **Rich CLI Interface**: Beautiful, interactive command-line interface using Rich
- **Code Extraction**: Extract Python code blocks from various file formats
- **Configurable**: Save and load configuration for import/export paths
- **Multiple Patterns**: Uses multiple regex patterns for robust code extraction
- **File Management**: Automatically organize extracted code into separate files

## Installation

```bash
pip install -e .
```

## Usage

```bash
cleye
```

Or run directly:

```bash
python -m src.main
```

## Project Structure

```
src/
├── main.py                 # Main entry point
├── cli/                    # CLI interface
│   ├── interface.py       # Rich-based CLI manager
│   └── menus.py           # Menu definitions
├── parsers/               # Code extraction
│   └── code_extractor.py  # Consolidated parser logic
├── managers/              # Configuration
│   └── save_session_config.py  # Config management
└── utils/                 # Utilities
    └── logger.py          # Logging utilities
```

## Configuration

The tool automatically saves your configuration to `cleye_config.json` for future sessions.
