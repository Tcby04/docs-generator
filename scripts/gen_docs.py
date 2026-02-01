#!/usr/bin/env python3
"""
Code Comment to Markdown Documentation Generator

Parse Python (or other) code files and extract docstrings/comments to generate 
Markdown documentation automatically. Supports multiple output formats and 
custom templates.

Usage:
    python3 gen_docs.py my_script.py --output README.md
    python3 gen_docs.py src/ --output docs/ --format api
    python3 gen_docs.py *.py --template custom.md.j2
"""

import argparse
import ast
import os
import re
import sys
from pathlib import Path
from datetime import datetime

def extract_docstring_info(file_path):
    """Extract docstring and function info from Python file"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    try:
        tree = ast.parse(content)
    except SyntaxError as e:
        print(f"⚠️  Syntax error in {file_path}: {e}")
        return None
    
    module_docstring = ast.get_docstring(tree) or "No module docstring"
    
    functions = []
    classes = []
    
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            func_info = {
                'name': node.name,
                'docstring': ast.get_docstring(node) or "No docstring",
                'args': [arg.arg for arg in node.args.args],
                'lineno': node.lineno
            }
            functions.append(func_info)
        elif isinstance(node, ast.ClassDef):
            class_docstring = ast.get_docstring(node) or "No docstring"
            methods = []
            
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    method_info = {
                        'name': item.name,
                        'docstring': ast.get_docstring(item) or "No docstring",
                        'args': [arg.arg for arg in item.args.args if arg.arg != 'self'],
                        'lineno': item.lineno
                    }
                    methods.append(method_info)
            
            class_info = {
                'name': node.name,
                'docstring': class_docstring,
                'methods': methods,
                'lineno': node.lineno
            }
            classes.append(class_info)
    
    return {
        'file_name': Path(file_path).name,
        'module_docstring': module_docstring,
        'functions': functions,
        'classes': classes
    }

def generate_readme_md(info, output_path):
    """Generate README-style markdown from code info"""
    lines = []
    
    # Header
    lines.append(f"# {info['file_name']}")
    lines.append("")
    lines.append(info['module_docstring'])
    lines.append("")
    lines.append(f"*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")
    
    # Functions
    if info['functions']:
        lines.append("## Functions")
        lines.append("")
        
        for func in info['functions']:
            args_str = ", ".join(func['args']) if func['args'] else ""
            lines.append(f"### `{func['name']}({args_str})`")
            lines.append("")
            lines.append(func['docstring'])
            lines.append("")
    
    # Classes
    if info['classes']:
        lines.append("## Classes")
        lines.append("")
        
        for cls in info['classes']:
            lines.append(f"### `{cls['name']}`")
            lines.append("")
            lines.append(cls['docstring'])
            lines.append("")
            
            if cls['methods']:
                lines.append("#### Methods")
                lines.append("")
                for method in cls['methods']:
                    args_str = ", ".join(method['args']) if method['args'] else ""
                    lines.append(f"**`{method['name']}({args_str})`**")
                    lines.append(f"{method['docstring']}")
                    lines.append("")
    
    # Write output
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    
    print(f"✅ Generated: {output_path}")
    return len(lines)

def generate_api_md(info_list, output_path):
    """Generate API documentation from multiple files"""
    lines = []
    
    # Header
    lines.append("# API Documentation")
    lines.append("")
    lines.append(f"*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")
    
    # Table of contents
    lines.append("## Table of Contents")
    lines.append("")
    
    for info in info_list:
        file_anchor = info['file_name'].replace('.', '-')
        lines.append(f"- [{info['file_name']}](#{file_anchor})")
    lines.append("")
    
    # File sections
    for info in info_list:
        lines.append(f"## `{info['file_name']}`")
        lines.append("")
        lines.append(info['module_docstring'])
        lines.append("")
        
        if info['functions']:
            lines.append("### Functions")
            lines.append("")
            for func in info['functions']:
                args_str = ", ".join(func['args']) if func['args'] else ""
                lines.append(f"#### `{func['name']}({args_str})`")
                lines.append("")
                lines.append(func['docstring'])
                lines.append("")
        
        if info['classes']:
            lines.append("### Classes")
            lines.append("")
            for cls in info['classes']:
                lines.append(f"#### `{cls['name']}`")
                lines.append("")
                lines.append(cls['docstring'])
                lines.append("")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    
    print(f"✅ Generated API docs: {output_path}")
    return len(lines)

def process_single_file(input_path, output_path, format='readme'):
    """Process a single Python file"""
    info = extract_docstring_info(input_path)
    if not info:
        print(f"❌ Failed to parse: {input_path}")
        return False
    
    if format == 'readme':
        generate_readme_md(info, output_path)
    elif format == 'api':
        generate_api_md([info], output_path)
    
    print(f"   Functions: {len(info['functions'])}")
    print(f"   Classes: {len(info['classes'])}")
    return True

def process_directory(input_dir, output_dir, pattern='*.py', format='api'):
    """Process all Python files in a directory"""
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    python_files = list(input_path.glob(pattern))
    
    if not python_files:
        print(f"❌ No Python files found in {input_dir}")
        return False
    
    print(f"📁 Found {len(python_files)} Python files")
    
    info_list = []
    for py_file in python_files:
        print(f"   📄 Parsing: {py_file.name}")
        info = extract_docstring_info(py_file)
        if info:
            info_list.append(info)
    
    if not info_list:
        print("❌ No valid Python files found")
        return False
    
    if format == 'api':
        output_file = output_path / 'api_docs.md'
        generate_api_md(info_list, output_file)
        print(f"📊 Total: {len(info_list)} files, {sum(len(i['functions']) for i in info_list)} functions")
    elif format == 'readme':
        for info in info_list:
            output_file = output_path / f"{Path(info['file_name']).stem}_docs.md"
            generate_readme_md(info, output_file)
    
    return True

def main():
    parser = argparse.ArgumentParser(description='Generate docs from Python docstrings')
    parser.add_argument('input', help='Python file or directory')
    parser.add_argument('--output', '-o', help='Output file or directory')
    parser.add_argument('--format', choices=['readme', 'api'], default='readme',
                       help='Output format')
    parser.add_argument('--pattern', default='*.py', help='File pattern for directories (default: *.py)')
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    
    if not input_path.exists():
        print(f"❌ Path not found: {input_path}")
        return 1
    
    # Determine output path
    if args.output:
        output_path = Path(args.output)
    else:
        if input_path.is_file():
            output_path = input_path.with_suffix('.md')
        else:
            output_path = input_path.parent / f"{input_path.name}_docs.md"
    
    try:
        if input_path.is_file():
            success = process_single_file(input_path, output_path, format=args.format)
        else:
            success = process_directory(input_path, output_path, pattern=args.pattern, format=args.format)
        
        return 0 if success else 1
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())