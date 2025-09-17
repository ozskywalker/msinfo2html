# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`msinfo2html` is a standalone Python 3 utility that converts Microsoft Windows MSInfo32 .nfo files into interactive HTML reports and structured text output. The tool is designed for system administrators who need to analyze Windows system information on non-Windows platforms (macOS, Linux).

## Core Architecture

### Configuration Constants (Lines 15-35)
All configurable values are centralized as constants at the top of the file:

- **Script Identity**: `SCRIPT_NAME`, `SCRIPT_VERSION` - Used throughout CLI and HTML output
- **Defaults**: `DEFAULT_FORMAT`, `DEFAULT_INDENT`, `DEFAULT_SYSTEM_NAME` - CLI argument defaults
- **Templates**: `FILENAME_TEMPLATE`, `CLI_HEADER_TEMPLATE`, `OUTPUT_SAVED_TEMPLATE` - Output formatting
- **HTML Templates**: `HTML_PAGE_TITLE`, `HTML_SUBTITLE_TEMPLATE`, etc. - HTML generation
- **Timestamp Formats**: `TIMESTAMP_FORMAT_FILE`, `TIMESTAMP_FORMAT_READABLE` - Date formatting

### MsInfoParser Class (Lines 38-330)
The main parser class that handles the complex XML structure of .nfo files:

- **Recursive Parsing**: Uses `_parse_category_recursive()` to handle deeply nested category structures (3-4+ levels)
- **Smart Component Grouping**: `_should_group_items()` and `_group_items_by_pattern()` automatically separate individual hardware components (disks, network adapters, protocols) that are stored as flat lists in the XML
- **Dual Output Generation**: `to_text_tree()` for hierarchical text with emoji icons, `to_html_tree()` for interactive HTML with collapsible sections

### Key Technical Features

1. **UTF-16 Encoding Handling**: .nfo files are UTF-16 encoded XML that ElementTree handles automatically
2. **Pattern-based Grouping**: Detects repeating hardware components by key fields (e.g., "Description" for disks, "Name" for adapters) and creates logical sub-groupings
3. **Terminal Integration**: `format_file_link()` uses OSC 8 escape sequences for clickable file links in modern terminals
4. **Template-based Output**: Uses `FILENAME_TEMPLATE.format()` for consistent file naming
5. **Centralized Version Management**: Version appears automatically in CLI and HTML via constants

## Testing and Development

### Running Tests
```bash
# Run all unit tests (31 tests total)
python3 test_msinfo2html.py

# Or use the test runner with better output
python3 run_tests.py
```

**Test Coverage**: Comprehensive test suite covering UTF-16 encoding, CLI arguments, component grouping, error handling, and end-to-end integration testing.

### Running the Tool
```bash
# Basic usage (generates HTML by default per DEFAULT_FORMAT constant)
python3 msinfo2html.py sample.nfo

# Generate both formats
python3 msinfo2html.py sample.nfo --format both

# Custom output names (uses FILENAME_TEMPLATE for auto-generated names)
python3 msinfo2html.py sample.nfo --output report --format both
```

### Testing NFO Structure
The parser handles complex nested XML like:
```xml
<MsInfo>
  <Metadata>
    <Version>8.0</Version>
    <CreationUTC>09/15/25 15:27:46</CreationUTC>
  </Metadata>
  <Category name="System Summary">
    <Data><Item>OS Name</Item><Value>Windows Server 2019</Value></Data>
    <Category name="Components">
      <Category name="Storage">
        <Category name="Disks">
          <!-- Flat list of disk data that gets auto-grouped -->
        </Category>
      </Category>
    </Category>
  </Category>
</MsInfo>
```

## Component Grouping Logic

The parser's most complex feature is automatic hardware component separation. Key grouping categories:

- **Storage/Disks**: Groups by "Description" field → Creates "Disk 1", "Disk 2", etc.
- **Network/Adapter**: Groups by "Name" field → Extracts clean adapter names from bracketed identifiers
- **Input/Keyboard**: Groups by "Description" → Creates "Keyboard 1", "Keyboard 2", etc.
- **Network/Protocol**: Groups by "Name" → Creates "Protocol: TCP/IP", etc.

This transforms flat XML data lists into logical hierarchical structures for better readability.

## HTML Output Features

The HTML generator creates professional reports with:
- Collapsible category trees using JavaScript
- CSS styling with depth-based indentation
- Conversion timestamps and tool attribution (uses `HTML_SUBTITLE_TEMPLATE`)
- Tables for structured data display
- Responsive design for various screen sizes
- Automatic version embedding via constants

## File Handling

- **Input**: UTF-16 encoded XML .nfo files from MSInfo32
- **Output**: UTF-8 text files and HTML files using `FILENAME_TEMPLATE`
- **Clickable Links**: Terminal output includes OSC 8 escape sequences for direct file opening
- **Error Handling**: Graceful handling of malformed XML, missing files, and encoding issues

## Code Maintenance

### Version Updates
To update the tool version, modify only the `SCRIPT_VERSION` constant. This automatically updates:
- CLI header output
- HTML subtitle attribution
- Help text and documentation

### Configuration Changes
All default behaviors are controlled by constants:
- `DEFAULT_FORMAT`: Changes default output format
- `DEFAULT_INDENT`: Changes default text indentation
- Template constants: Modify output formatting globally

### Adding New Features
- Component grouping rules: Update dictionaries in `_should_group_items()` and `_group_items_by_pattern()`
- HTML styling: Modify inline CSS in `to_html_tree()`
- Output formats: Add new template constants and update formatting logic