# DeepCSIM - Code Similarity Analyzer

DeepCSIM is a Python library and tool for analyzing code similarity between Python files using Abstract Syntax Tree (AST) analysis. It can detect structural and semantic similarities.

[![PyPI Downloads](https://static.pepy.tech/personalized-badge/deepcsim?period=total&units=INTERNATIONAL_SYSTEM&left_color=BLACK&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/deepcsim)
![License](https://img.shields.io/pypi/l/deepcsim)
![Python Versions](https://img.shields.io/badge/python-3.11|3.12|3.13-brightgreen?logo=python&logoColor=white)

![Demo of DeepCSim](assets/demo_deepcsim.gif)

## Installation

```bash
pip install deepcsim
```

## Usage

You can use DeepCSIM in three ways: as a command-line tool, as a local web server, or as a Python library.

### 1. CLI Tool

Scan a directory for code duplicates directly from your terminal.

```bash
# Scan current directory
deepcsim-cli

# Scan a specific directory
deepcsim-cli /path/to/project

# Set similarity threshold (default: 80.0)
deepcsim-cli /path/to/project --threshold 90

# Output results in JSON format
deepcsim-cli /path/to/project --json
```

### 2. Web Server

Start the built-in web interface to view results interactively.

```bash
deepcsim-server
```

Then open http://localhost:8000/ in your browser.

### 3. Python Library

Use DeepCSIM programmatically in your Python scripts.

```python
from deepcsim import compare_source
from deepcsim.core.analyzer import CodeAnalyzer # Optional, for advanced usage

# --- Example 1: Compare two code snippets (Easy Way) ---

source1 = """
def hello():
    print("Hello world")
"""

source2 = """
def greet():
    print("Hello world")
"""

# Compare directly
report = compare_source(source1, source2)
# The report contains full details, similar to scan_directory output
print(f"Similarity: {report['results'][0]['similarity']}%")

# --- Example 2: Scan a directory ---

results = scan_directory("/path/to/project", threshold=80.0)
print(f"Found {results['count']} similar pairs.")
```

## API

If running the server, you have access to the following endpoints:

- `GET /` — Web interface for browsing project files and scanning directories
- `POST /api/file-info/` — Get metadata and similar files for a specific file
- `POST /scan-project` — Recursively scan a directory for duplicate/similar files (JSON response)



## ☕ Support the Project

If DeepCSIM helps you in your projects, consider supporting its continued development.

Your support helps me maintain the library, improve documentation, fix bugs, and add new features.

<a href="https://www.buymeacoffee.com/wahibmzali" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-blue.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>
