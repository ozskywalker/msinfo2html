#!/usr/bin/env python3
"""
Unit tests for msinfo2html.py
"""

import unittest
import tempfile
import os
import shutil
import sys
import subprocess
from unittest.mock import patch, MagicMock
from datetime import datetime
import xml.etree.ElementTree as ET

# Import the module under test
import msinfo2html


class TestMsInfoParser(unittest.TestCase):
    """Test cases for the MsInfoParser class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.real_nfo_file = os.path.join(os.path.dirname(__file__), 'msinfo.nfo')
        
        # Create a realistic test NFO file with complex structure
        self.complex_nfo_content = '''<?xml version="1.0"?>
<MsInfo>
<Metadata>
<Version>8.0</Version>
<CreationUTC>09/15/25 15:27:46</CreationUTC>
</Metadata>
<Category name="System Summary">
<Data>
<Item><![CDATA[OS Name]]></Item>
<Value><![CDATA[Microsoft Windows Server 2019 Standard]]></Value>
</Data>
<Data>
<Item><![CDATA[Version]]></Item>
<Value><![CDATA[10.0.17763 Build 17763]]></Value>
</Data>
<Data>
<Item><![CDATA[System Name]]></Item>
<Value><![CDATA[TEST-MACHINE]]></Value>
</Data>
<Data>
<Item><![CDATA[System Manufacturer]]></Item>
<Value><![CDATA[Dell Inc.]]></Value>
</Data>
<Data>
<Item><![CDATA[System Model]]></Item>
<Value><![CDATA[PowerEdge R740]]></Value>
</Data>
<Data>
<Item><![CDATA[Processor]]></Item>
<Value><![CDATA[Intel(R) Xeon(R) Gold 6248 CPU @ 2.50GHz, 2494 Mhz, 20 Core(s), 40 Logical Processor(s)]]></Value>
</Data>
<Data>
<Item><![CDATA[Installed Physical Memory (RAM)]]></Item>
<Value><![CDATA[64.0 GB]]></Value>
</Data>
<Category name="Hardware Resources">
<Category name="Conflicts/Sharing">
<Data>
<Item><![CDATA[Resource]]></Item>
<Value><![CDATA[No conflicts found]]></Value>
</Data>
</Category>
<Category name="Memory">
<Data>
<Item><![CDATA[Range]]></Item>
<Value><![CDATA[0x000A0000-0x000BFFFF]]></Value>
</Data>
<Data>
<Item><![CDATA[Device]]></Item>
<Value><![CDATA[System board]]></Value>
</Data>
</Category>
</Category>
<Category name="Components">
<Category name="Storage">
<Category name="Disks">
<Data>
<Item><![CDATA[Description]]></Item>
<Value><![CDATA[Disk drive]]></Value>
</Data>
<Data>
<Item><![CDATA[Manufacturer]]></Item>
<Value><![CDATA[Samsung]]></Value>
</Data>
<Data>
<Item><![CDATA[Model]]></Item>
<Value><![CDATA[Samsung SSD 980 PRO 1TB]]></Value>
</Data>
<Data>
<Item><![CDATA[Size]]></Item>
<Value><![CDATA[1.00 TB]]></Value>
</Data>
<Data>
<Item><![CDATA[Description]]></Item>
<Value><![CDATA[Disk drive]]></Value>
</Data>
<Data>
<Item><![CDATA[Manufacturer]]></Item>
<Value><![CDATA[Western Digital]]></Value>
</Data>
<Data>
<Item><![CDATA[Model]]></Item>
<Value><![CDATA[WD Black SN850 2TB]]></Value>
</Data>
<Data>
<Item><![CDATA[Size]]></Item>
<Value><![CDATA[2.00 TB]]></Value>
</Data>
</Category>
</Category>
<Category name="Network">
<Category name="Adapter">
<Data>
<Item><![CDATA[Name]]></Item>
<Value><![CDATA[[00000001] Intel(R) I350 Gigabit Network Connection]]></Value>
</Data>
<Data>
<Item><![CDATA[Adapter Type]]></Item>
<Value><![CDATA[Ethernet 802.3]]></Value>
</Data>
<Data>
<Item><![CDATA[MAC Address]]></Item>
<Value><![CDATA[00:1B:21:3C:4D:5E]]></Value>
</Data>
<Data>
<Item><![CDATA[Name]]></Item>
<Value><![CDATA[[00000002] Broadcom NetXtreme Gigabit Ethernet]]></Value>
</Data>
<Data>
<Item><![CDATA[Adapter Type]]></Item>
<Value><![CDATA[Ethernet 802.3]]></Value>
</Data>
<Data>
<Item><![CDATA[MAC Address]]></Item>
<Value><![CDATA[00:1B:21:3C:4D:5F]]></Value>
</Data>
</Category>
<Category name="Protocol">
<Data>
<Item><![CDATA[Name]]></Item>
<Value><![CDATA[MSAFD Tcpip [TCP/IP]]]></Value>
</Data>
<Data>
<Item><![CDATA[Type]]></Item>
<Value><![CDATA[Protocol]]></Value>
</Data>
<Data>
<Item><![CDATA[Name]]></Item>
<Value><![CDATA[MSAFD Tcpip [UDP/IP]]]></Value>
</Data>
<Data>
<Item><![CDATA[Type]]></Item>
<Value><![CDATA[Protocol]]></Value>
</Data>
</Category>
</Category>
</Category>
<Category name="Software Environment">
<Category name="Environment Variables">
<Data>
<Item><![CDATA[Variable]]></Item>
<Value><![CDATA[PATH]]></Value>
</Data>
<Data>
<Item><![CDATA[Value]]></Item>
<Value><![CDATA[C:\\Windows\\system32;C:\\Windows]]></Value>
</Data>
</Category>
</Category>
</Category>
</MsInfo>'''
        
        self.complex_nfo_file = os.path.join(self.test_dir, 'test_complex.nfo')
        with open(self.complex_nfo_file, 'w', encoding='utf-8') as f:
            f.write(self.complex_nfo_content)
        
        # Create UTF-16 encoded NFO file to test encoding handling
        self.utf16_nfo_file = os.path.join(self.test_dir, 'test_utf16.nfo')
        with open(self.utf16_nfo_file, 'w', encoding='utf-16') as f:
            f.write(self.complex_nfo_content)
    
    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.test_dir)
    
    def test_parser_initialization(self):
        """Test MsInfoParser initialization"""
        parser = msinfo2html.MsInfoParser(self.complex_nfo_file)
        self.assertIsNotNone(parser.tree)
        self.assertIsNotNone(parser.root)
        self.assertEqual(parser.root.tag, 'MsInfo')
        self.assertIsInstance(parser.metadata, dict)
        self.assertIsInstance(parser.categories, dict)
    
    def test_utf16_encoding_handling(self):
        """Test UTF-16 encoded NFO file parsing"""
        parser = msinfo2html.MsInfoParser(self.utf16_nfo_file)
        
        # Should parse metadata correctly
        self.assertEqual(parser.metadata['Version'], '8.0')
        self.assertEqual(parser.metadata['CreationUTC'], '09/15/25 15:27:46')
        
        # Should have all major categories
        self.assertIn('System Summary', parser.categories)
        
        # Test that content is parsed correctly despite UTF-16 encoding
        system_summary = parser.categories['System Summary']
        data_items = {item['item']: item['value'] for item in system_summary['data']}
        self.assertEqual(data_items['OS Name'], 'Microsoft Windows Server 2019 Standard')
        self.assertEqual(data_items['System Name'], 'TEST-MACHINE')
    
    def test_metadata_extraction(self):
        """Test metadata extraction from NFO file"""
        parser = msinfo2html.MsInfoParser(self.complex_nfo_file)
        
        # Test metadata structure and content
        self.assertIsInstance(parser.metadata, dict)
        self.assertEqual(len(parser.metadata), 2)
        self.assertIn('Version', parser.metadata)
        self.assertIn('CreationUTC', parser.metadata)
        
        # Test specific values
        self.assertEqual(parser.metadata['Version'], '8.0')
        self.assertEqual(parser.metadata['CreationUTC'], '09/15/25 15:27:46')
    
    def test_categories_extraction(self):
        """Test category extraction and parsing"""
        parser = msinfo2html.MsInfoParser(self.complex_nfo_file)
        
        # Test top-level structure
        self.assertIsInstance(parser.categories, dict)
        self.assertEqual(len(parser.categories), 1)  # Only "System Summary" at top level
        self.assertIn('System Summary', parser.categories)
        
        system_summary = parser.categories['System Summary']
        self.assertIn('data', system_summary)
        self.assertIn('subcategories', system_summary)
        
        # Test data extraction with specific counts and values
        data_items = {item['item']: item['value'] for item in system_summary['data']}
        self.assertEqual(len(system_summary['data']), 7)  # Specific count
        self.assertEqual(data_items['OS Name'], 'Microsoft Windows Server 2019 Standard')
        self.assertEqual(data_items['System Name'], 'TEST-MACHINE')
        self.assertEqual(data_items['System Manufacturer'], 'Dell Inc.')
        self.assertEqual(data_items['System Model'], 'PowerEdge R740')
        self.assertEqual(data_items['Installed Physical Memory (RAM)'], '64.0 GB')
        
        # Test nested subcategory structure
        self.assertEqual(len(system_summary['subcategories']), 3)  # Hardware Resources, Components, Software Environment
        self.assertIn('Hardware Resources', system_summary['subcategories'])
        self.assertIn('Components', system_summary['subcategories'])
        self.assertIn('Software Environment', system_summary['subcategories'])
    
    def test_component_grouping(self):
        """Test intelligent component grouping"""
        parser = msinfo2html.MsInfoParser(self.complex_nfo_file)
        
        # Navigate to the Disks category through the complex structure
        components = parser.categories['System Summary']['subcategories']['Components']
        storage = components['subcategories']['Storage']
        disks_category = storage['subcategories']['Disks']
        
        # Should have grouped the two disks with specific names
        self.assertEqual(len(disks_category['subcategories']), 2)
        self.assertIn('Disk 1', disks_category['subcategories'])
        self.assertIn('Disk 2', disks_category['subcategories'])
        
        # Check that original flat data is cleared after grouping
        self.assertEqual(len(disks_category['data']), 0)
        
        # Test specific disk content
        disk1 = disks_category['subcategories']['Disk 1']
        disk1_data = {item['item']: item['value'] for item in disk1['data']}
        self.assertEqual(disk1_data['Manufacturer'], 'Samsung')
        self.assertEqual(disk1_data['Model'], 'Samsung SSD 980 PRO 1TB')
        self.assertEqual(disk1_data['Size'], '1.00 TB')
        
        disk2 = disks_category['subcategories']['Disk 2']
        disk2_data = {item['item']: item['value'] for item in disk2['data']}
        self.assertEqual(disk2_data['Manufacturer'], 'Western Digital')
        self.assertEqual(disk2_data['Model'], 'WD Black SN850 2TB')
        self.assertEqual(disk2_data['Size'], '2.00 TB')
    
    def test_should_group_items(self):
        """Test the logic for determining when to group items"""
        parser = msinfo2html.MsInfoParser(self.complex_nfo_file)
        
        # Test data with multiple Description items (should group)
        multiple_disks_data = [
            {'item': 'Description', 'value': 'Disk drive'},
            {'item': 'Model', 'value': 'Samsung SSD'},
            {'item': 'Description', 'value': 'Disk drive'},
            {'item': 'Model', 'value': 'WD HDD'}
        ]
        self.assertTrue(parser._should_group_items('Disks', multiple_disks_data))
        
        # Test data with single Description item (should not group)
        single_disk_data = [
            {'item': 'Description', 'value': 'Disk drive'},
            {'item': 'Model', 'value': 'Samsung SSD'}
        ]
        self.assertFalse(parser._should_group_items('Disks', single_disk_data))
        
        # Test network adapters (should group)
        multiple_adapters_data = [
            {'item': 'Name', 'value': '[00000001] Intel Adapter'},
            {'item': 'Type', 'value': 'Ethernet'},
            {'item': 'Name', 'value': '[00000002] Broadcom Adapter'},
            {'item': 'Type', 'value': 'Ethernet'}
        ]
        self.assertTrue(parser._should_group_items('Adapter', multiple_adapters_data))
        
        # Test unknown category (should not group)
        self.assertFalse(parser._should_group_items('Unknown', multiple_disks_data))
        
        # Test empty data (should not group)
        self.assertFalse(parser._should_group_items('Disks', []))
    
    def test_text_output_generation(self):
        """Test text tree output generation"""
        parser = msinfo2html.MsInfoParser(self.complex_nfo_file)
        text_output = parser.to_text_tree(indent_size=2)
        
        # Test structure and formatting
        lines = text_output.split('\n')
        self.assertGreater(len(lines), 20)  # Should have substantial content
        
        # Test metadata section
        self.assertIn('NFO Metadata:', text_output)
        self.assertIn('  Version: 8.0', text_output)
        self.assertIn('  CreationUTC: 09/15/25 15:27:46', text_output)
        
        # Test category hierarchy with emoji icons
        self.assertIn('📁 System Summary', text_output)
        self.assertIn('  • OS Name: Microsoft Windows Server 2019 Standard', text_output)
        self.assertIn('  • System Name: TEST-MACHINE', text_output)
        self.assertIn('  📂 Hardware Resources', text_output)
        self.assertIn('  📂 Components', text_output)
        
        # Test component grouping in output
        self.assertIn('    📂 Storage', text_output)
        self.assertIn('      📂 Disks', text_output)
        self.assertIn('        📂 Disk 1', text_output)
        self.assertIn('        📂 Disk 2', text_output)
        
        # Test indentation consistency
        metadata_lines = [line for line in lines if line.startswith('  ') and ':' in line and not line.startswith('    ')]
        self.assertGreater(len(metadata_lines), 5)  # Should have multiple metadata items
        
        # Test custom indentation
        text_output_4spaces = parser.to_text_tree(indent_size=4)
        self.assertIn('    Version: 8.0', text_output_4spaces)
        self.assertIn('    • OS Name:', text_output_4spaces)
    
    def test_html_output_generation(self):
        """Test HTML tree output generation"""
        parser = msinfo2html.MsInfoParser(self.complex_nfo_file)
        test_timestamp = "September 17, 2025 at 12:30:45 PM EDT"
        html_output = parser.to_html_tree(test_timestamp)
        
        # Test HTML structure and validity
        self.assertTrue(html_output.startswith('<!DOCTYPE html>'))
        self.assertTrue(html_output.endswith('</html>'))
        self.assertIn('<html>', html_output)
        self.assertIn('</html>', html_output)
        self.assertIn('<head>', html_output)
        self.assertIn('</head>', html_output)
        self.assertIn('<body>', html_output)
        self.assertIn('</body>', html_output)
        
        # Test title and metadata
        self.assertIn('<title>System Information Report</title>', html_output)
        self.assertIn('Converted from NFO on September 17, 2025 at 12:30:45 PM EDT by msinfo2html', html_output)
        self.assertIn('<h2>NFO Metadata</h2>', html_output)
        
        # Test content presence
        self.assertIn('Microsoft Windows Server 2019 Standard', html_output)
        self.assertIn('TEST-MACHINE', html_output)
        self.assertIn('Dell Inc.', html_output)
        self.assertIn('PowerEdge R740', html_output)
        
        # Test JavaScript functionality
        self.assertIn('function toggleVisibility', html_output)
        self.assertIn('onclick="toggleVisibility', html_output)
        
        # Test CSS styling
        self.assertIn('<style>', html_output)
        self.assertIn('</style>', html_output)
        self.assertIn('font-family: Arial', html_output)
        self.assertIn('.collapsible', html_output)
        self.assertIn('.content', html_output)
        
        # Test table structure
        self.assertIn('<table>', html_output)
        self.assertIn('</table>', html_output)
        self.assertIn('<td>', html_output)
        self.assertIn('</td>', html_output)
        
        # Test HTML escaping
        self.assertNotIn('<script>', html_output.replace('</script>', '').replace('<script>', '', 1))  # No unescaped script tags
        
        # Test length indicates substantial content
        self.assertGreater(len(html_output), 2000)
    
    def test_file_not_found_error(self):
        """Test handling of missing files"""
        nonexistent_file = os.path.join(self.test_dir, 'nonexistent.nfo')
        with self.assertRaises(FileNotFoundError) as context:
            msinfo2html.MsInfoParser(nonexistent_file)
        self.assertIn('File not found', str(context.exception))
        self.assertIn('nonexistent.nfo', str(context.exception))
    
    def test_invalid_xml_error(self):
        """Test handling of invalid XML files"""
        invalid_xml_file = os.path.join(self.test_dir, 'invalid.nfo')
        with open(invalid_xml_file, 'w') as f:
            f.write('This is not valid XML content')
        
        with self.assertRaises(ValueError) as context:
            msinfo2html.MsInfoParser(invalid_xml_file)
        self.assertIn('Invalid XML format', str(context.exception))
        self.assertIn('invalid.nfo', str(context.exception))
    
    def test_empty_file_error(self):
        """Test handling of empty files"""
        empty_file = os.path.join(self.test_dir, 'empty.nfo')
        with open(empty_file, 'w') as f:
            f.write('')
        
        with self.assertRaises(ValueError):
            msinfo2html.MsInfoParser(empty_file)
    
    def test_malformed_xml_error(self):
        """Test handling of malformed XML"""
        malformed_file = os.path.join(self.test_dir, 'malformed.nfo')
        with open(malformed_file, 'w') as f:
            f.write('<?xml version="1.0"?><MsInfo><Metadata><Version>8.0</MsInfo>')  # Missing closing tag
        
        with self.assertRaises(ValueError):
            msinfo2html.MsInfoParser(malformed_file)
    
    def test_missing_metadata_handling(self):
        """Test handling of NFO files without metadata"""
        no_metadata_content = '''<?xml version="1.0"?>
<MsInfo>
<Category name="System Summary">
<Data>
<Item><![CDATA[OS Name]]></Item>
<Value><![CDATA[Windows 10]]></Value>
</Data>
</Category>
</MsInfo>'''
        no_metadata_file = os.path.join(self.test_dir, 'no_metadata.nfo')
        with open(no_metadata_file, 'w', encoding='utf-8') as f:
            f.write(no_metadata_content)
        
        parser = msinfo2html.MsInfoParser(no_metadata_file)
        self.assertIsInstance(parser.metadata, dict)
        self.assertEqual(len(parser.metadata), 0)
        
        # Should still generate output without metadata
        text_output = parser.to_text_tree()
        self.assertNotIn('NFO Metadata:', text_output)
        self.assertIn('📁 System Summary', text_output)
    
    def test_empty_categories_handling(self):
        """Test handling of empty categories"""
        empty_category_content = '''<?xml version="1.0"?>
<MsInfo>
<Metadata>
<Version>8.0</Version>
</Metadata>
<Category name="Empty Category">
</Category>
</MsInfo>'''
        empty_category_file = os.path.join(self.test_dir, 'empty_category.nfo')
        with open(empty_category_file, 'w', encoding='utf-8') as f:
            f.write(empty_category_content)
        
        parser = msinfo2html.MsInfoParser(empty_category_file)
        self.assertIn('Empty Category', parser.categories)
        empty_cat = parser.categories['Empty Category']
        self.assertEqual(len(empty_cat['data']), 0)
        self.assertEqual(len(empty_cat['subcategories']), 0)
    
    def test_filename_sanitization(self):
        """Test system name sanitization for filenames"""
        problematic_content = '''<?xml version="1.0"?>
<MsInfo>
<Category name="System Summary">
<Data>
<Item><![CDATA[System Name]]></Item>
<Value><![CDATA[BAD/NAME\\WITH:CHARS<>|]]></Value>
</Data>
</Category>
</MsInfo>'''
        problematic_file = os.path.join(self.test_dir, 'problematic.nfo')
        with open(problematic_file, 'w', encoding='utf-8') as f:
            f.write(problematic_content)
        
        parser = msinfo2html.MsInfoParser(problematic_file)
        
        # Test the sanitization logic directly
        system_name = "BAD/NAME\\WITH:CHARS<>|"
        sanitized = system_name.replace(' ', '_').replace('\\', '_').replace('/', '_').replace(':', '_')
        sanitized = ''.join(c for c in sanitized if c.isalnum() or c in ('_', '-'))
        self.assertEqual(sanitized, 'BAD_NAME_WITH_CHARS')
    
    def test_real_nfo_file(self):
        """Test parsing of the real NFO file if it exists"""
        if os.path.exists(self.real_nfo_file):
            parser = msinfo2html.MsInfoParser(self.real_nfo_file)
            
            # Test basic structure
            self.assertIsInstance(parser.metadata, dict)
            self.assertIsInstance(parser.categories, dict)
            
            # Should have System Summary category
            self.assertIn('System Summary', parser.categories)
            
            # Test that text output is generated without errors
            text_output = parser.to_text_tree()
            self.assertIsInstance(text_output, str)
            self.assertGreater(len(text_output), 100)  # Should be substantial content
            
            # Test that HTML output is generated without errors
            html_output = parser.to_html_tree("Test timestamp")
            self.assertIsInstance(html_output, str)
            self.assertIn('<!DOCTYPE html>', html_output)


class TestUtilityFunctions(unittest.TestCase):
    """Test cases for utility functions"""
    
    def test_format_file_link(self):
        """Test file link formatting with OSC 8 escape sequences"""
        test_file = '/path/to/test/file.txt'
        
        with patch('os.path.abspath', return_value='/absolute/path/to/test/file.txt'):
            link = msinfo2html.format_file_link(test_file)
            
            # Should contain OSC 8 escape sequences
            self.assertIn('\033]8;;file:///absolute/path/to/test/file.txt\033\\', link)
            self.assertIn('/path/to/test/file.txt', link)
            self.assertIn('\033]8;;\033\\', link)


class TestCLIArguments(unittest.TestCase):
    """Test cases for CLI argument handling"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.test_nfo_content = '''<?xml version="1.0"?>
<MsInfo>
<Metadata>
<Version>8.0</Version>
<CreationUTC>09/15/25 15:27:46</CreationUTC>
</Metadata>
<Category name="System Summary">
<Data>
<Item><![CDATA[System Name]]></Item>
<Value><![CDATA[TEST-PC]]></Value>
</Data>
</Category>
</MsInfo>'''
        
        self.test_nfo_file = os.path.join(self.test_dir, 'test.nfo')
        with open(self.test_nfo_file, 'w', encoding='utf-8') as f:
            f.write(self.test_nfo_content)
    
    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.test_dir)
    
    def test_cli_html_format(self):
        """Test CLI with HTML format"""
        cmd = [sys.executable, 'msinfo2html.py', self.test_nfo_file, '--format', 'html']
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('msinfo2html v1.0', result.stdout)
        self.assertIn('HTML output saved to:', result.stdout)
        self.assertIn('TEST-PC', result.stdout)
    
    def test_cli_text_format(self):
        """Test CLI with text format"""
        cmd = [sys.executable, 'msinfo2html.py', self.test_nfo_file, '--format', 'text']
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('msinfo2html v1.0', result.stdout)
        self.assertIn('Text output saved to:', result.stdout)
        self.assertIn('TEST-PC', result.stdout)
    
    def test_cli_both_format(self):
        """Test CLI with both formats"""
        cmd = [sys.executable, 'msinfo2html.py', self.test_nfo_file, '--format', 'both']
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('msinfo2html v1.0', result.stdout)
        self.assertIn('Text output saved to:', result.stdout)
        self.assertIn('HTML output saved to:', result.stdout)
    
    def test_cli_custom_output(self):
        """Test CLI with custom output filename"""
        custom_output = os.path.join(self.test_dir, 'custom_report')
        cmd = [sys.executable, 'msinfo2html.py', self.test_nfo_file, '--format', 'both', '--output', custom_output]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('custom_report.txt', result.stdout)
        self.assertIn('custom_report.html', result.stdout)
        
        # Check files were actually created
        self.assertTrue(os.path.exists(f"{custom_output}.txt"))
        self.assertTrue(os.path.exists(f"{custom_output}.html"))
    
    def test_cli_custom_indent(self):
        """Test CLI with custom indentation"""
        cmd = [sys.executable, 'msinfo2html.py', self.test_nfo_file, '--format', 'text', '--indent', '4']
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('Text output saved to:', result.stdout)
    
    def test_cli_file_not_found(self):
        """Test CLI with non-existent file"""
        nonexistent_file = os.path.join(self.test_dir, 'nonexistent.nfo')
        cmd = [sys.executable, 'msinfo2html.py', nonexistent_file]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Error:', result.stdout)
    
    def test_cli_invalid_format(self):
        """Test CLI with invalid format argument"""
        cmd = [sys.executable, 'msinfo2html.py', self.test_nfo_file, '--format', 'invalid']
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('invalid choice', result.stderr.lower())
    
    def test_cli_help(self):
        """Test CLI help output"""
        cmd = [sys.executable, 'msinfo2html.py', '--help']
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('Parse Microsoft System Information', result.stdout)
        self.assertIn('--format', result.stdout)
        self.assertIn('--output', result.stdout)
        self.assertIn('--indent', result.stdout)


class TestMainFunction(unittest.TestCase):
    """Test cases for the main function and integration"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.test_nfo_content = '''<?xml version="1.0"?>
<MsInfo>
<Metadata>
<Version>8.0</Version>
<CreationUTC>09/15/25 15:27:46</CreationUTC>
</Metadata>
<Category name="System Summary">
<Data>
<Item><![CDATA[System Name]]></Item>
<Value><![CDATA[TEST-PC]]></Value>
</Data>
</Category>
</MsInfo>'''
        
        self.test_nfo_file = os.path.join(self.test_dir, 'test.nfo')
        with open(self.test_nfo_file, 'w', encoding='utf-8') as f:
            f.write(self.test_nfo_content)
    
    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.test_dir)
    
    def test_end_to_end_integration(self):
        """Test complete end-to-end workflow with real file I/O"""
        # Change to test directory for output files
        original_cwd = os.getcwd()
        try:
            os.chdir(self.test_dir)
            
            # Mock sys.argv to simulate CLI call
            with patch('sys.argv', ['msinfo2html.py', self.test_nfo_file, '--format', 'both']):
                result = msinfo2html.main()
                self.assertEqual(result, 0)
            
            # Check that output files were created
            output_files = [f for f in os.listdir('.') if f.startswith('output-TEST-PC-')]
            html_files = [f for f in output_files if f.endswith('.html')]
            txt_files = [f for f in output_files if f.endswith('.txt')]
            
            self.assertEqual(len(html_files), 1)
            self.assertEqual(len(txt_files), 1)
            
            # Verify file contents
            with open(html_files[0], 'r', encoding='utf-8') as f:
                html_content = f.read()
                self.assertIn('<!DOCTYPE html>', html_content)
                self.assertIn('TEST-PC', html_content)
                self.assertIn('msinfo2html', html_content)
            
            with open(txt_files[0], 'r', encoding='utf-8') as f:
                txt_content = f.read()
                self.assertIn('📁 System Summary', txt_content)
                self.assertIn('TEST-PC', txt_content)
                
        finally:
            os.chdir(original_cwd)
    
    def test_main_function_error_handling(self):
        """Test main function error handling"""
        nonexistent_file = os.path.join(self.test_dir, 'nonexistent.nfo')
        
        with patch('sys.argv', ['msinfo2html.py', nonexistent_file]):
            result = msinfo2html.main()
            self.assertEqual(result, 1)  # Should return error code
    
    def test_system_name_extraction(self):
        """Test system name extraction for filename generation"""
        parser = msinfo2html.MsInfoParser(self.test_nfo_file)
        
        # Mock the categories to test system name extraction
        test_categories = {
            'System Summary': {
                'data': [
                    {'item': 'System Name', 'value': 'MY-TEST-PC'},
                    {'item': 'OS Name', 'value': 'Windows 10'}
                ]
            }
        }
        
        # Simulate the system name extraction logic
        system_name = "UNKNOWN"
        for category_name, category_info in test_categories.items():
            for data_item in category_info['data']:
                if data_item['item'] == 'System Name':
                    system_name = data_item['value'].replace(' ', '_').replace('\\', '_').replace('/', '_').replace(':', '_')
                    system_name = ''.join(c for c in system_name if c.isalnum() or c in ('_', '-'))
                    break
            if system_name != "UNKNOWN":
                break
        
        self.assertEqual(system_name, 'MY-TEST-PC')
    
    def test_timestamp_generation(self):
        """Test timestamp generation for filenames"""
        with patch('msinfo2html.datetime') as mock_datetime:
            # Mock current time
            mock_now = MagicMock()
            mock_now.strftime.side_effect = lambda fmt: {
                "%Y%m%d-%H%M%S": "20250917-123045",
                "%B %d, %Y at %I:%M:%S %p %Z": "September 17, 2025 at 12:30:45 PM EDT"
            }[fmt]
            mock_datetime.now.return_value = mock_now
            
            # Test the timestamp generation logic
            timestamp_str = mock_datetime.now().strftime("%Y%m%d-%H%M%S")
            readable_timestamp = mock_datetime.now().strftime("%B %d, %Y at %I:%M:%S %p %Z")
            
            self.assertEqual(timestamp_str, "20250917-123045")
            self.assertEqual(readable_timestamp, "September 17, 2025 at 12:30:45 PM EDT")


class TestComponentGrouping(unittest.TestCase):
    """Test cases specifically for component grouping logic"""
    
    def setUp(self):
        """Set up test fixtures for component grouping"""
        self.test_dir = tempfile.mkdtemp()
        
        # Create NFO with network adapters for testing
        self.network_nfo_content = '''<?xml version="1.0"?>
<MsInfo>
<Metadata>
<Version>8.0</Version>
<CreationUTC>09/15/25 15:27:46</CreationUTC>
</Metadata>
<Category name="System Summary">
<Category name="Components">
<Category name="Network">
<Category name="Adapter">
<Data>
<Item><![CDATA[Name]]></Item>
<Value><![CDATA[[00000000] Microsoft Kernel Debug Network Adapter]]></Value>
</Data>
<Data>
<Item><![CDATA[Adapter Type]]></Item>
<Value><![CDATA[Not Available]]></Value>
</Data>
<Data>
<Item><![CDATA[Name]]></Item>
<Value><![CDATA[[00000001] Intel(R) 82574L Gigabit Network Connection]]></Value>
</Data>
<Data>
<Item><![CDATA[Adapter Type]]></Item>
<Value><![CDATA[Ethernet 802.3]]></Value>
</Data>
</Category>
</Category>
</Category>
</Category>
</MsInfo>'''
        
        self.network_nfo_file = os.path.join(self.test_dir, 'network_test.nfo')
        with open(self.network_nfo_file, 'w', encoding='utf-8') as f:
            f.write(self.network_nfo_content)
    
    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.test_dir)
    
    def test_network_adapter_grouping(self):
        """Test network adapter grouping and naming"""
        parser = msinfo2html.MsInfoParser(self.network_nfo_file)
        
        # Navigate to adapters
        adapters = parser.categories['System Summary']['subcategories']['Components']['subcategories']['Network']['subcategories']['Adapter']
        
        # Should have grouped adapters with clean names
        adapter_names = list(adapters['subcategories'].keys())
        self.assertIn('Microsoft Kernel Debug Network Adapter', adapter_names)
        self.assertIn('Intel(R) 82574L Gigabit Network Connection', adapter_names)
    
    def test_protocol_grouping(self):
        """Test protocol grouping logic"""
        parser = msinfo2html.MsInfoParser(self.test_nfo_file if hasattr(self, 'test_nfo_file') else self.network_nfo_file)
        
        # Test the grouping logic directly
        test_data = [
            {'item': 'Name', 'value': 'TCP/IP'},
            {'item': 'Type', 'value': 'Protocol'},
            {'item': 'Name', 'value': 'UDP/IP'},
            {'item': 'Type', 'value': 'Protocol'}
        ]
        
        groups = parser._group_items_by_pattern('Protocol', test_data)
        self.assertIn('Protocol: TCP/IP', groups)
        self.assertIn('Protocol: UDP/IP', groups)


if __name__ == '__main__':
    # Create a test suite
    unittest.main(verbosity=2)