# msinfo2html v1.0

[![Python 3.6](https://img.shields.io/badge/python-3.6-blue.svg)](https://www.python.org/downloads/release/python-360/)
[![Created with Claude](https://img.shields.io/badge/Created%20with-Claude-5A67D8?style=flat&logo=anthropic&logoColor=white)](https://claude.ai)

A Python script for users who need to read Microsoft Windows NFO files on non-Windows machines (macOS, Linux). Script converts the NFO into an interactive HTML report and/or a structured text file.

## Features

- **Structured Output**: Clean hierarchical output with component grouping for improved readability (ie. individual disks, network adapters, protocols are separated out)
- **Interactive HTML**: Collapsible tree view with professional styling  
- **Auto-generated Filenames**: Includes system name and timestamp for easy organization
- **NFO Metadata**: Preserves original NFO creation timestamps

## Requirements

- Python 3.6+
- No external dependencies (uses standard library only)

## Installation

Simply download `msinfo2html.py` - no installation required!

## Usage

### Basic Usage

```bash
# Generate HTML output (default behavior)
python3 msinfo2html.py msinfo.nfo

# Generate only text
python3 msinfo2html.py msinfo.nfo --format text

# Generate both HTML & text
python3 msinfo2html.py msinfo.nfo --format both
```

### Command Line Options

- `file`: Path to the .nfo file (required)
- `--format {text,html,both}`: Output format (default: html)
- `--output`: Output file path (optional, auto-generated if not specified)
- `--indent`: Indentation size for text output (default: 2)

### Edge use cases

```
# Specify custom output filename
# Will create: my_report.txt and my_report.html
python3 msinfo2html.py msinfo.nfo --format both --output my_report

# Specify custom indentation (default is 2 spaces)
python3 msinfo2html.py msinfo.nfo --indent 4
```
