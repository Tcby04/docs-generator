#!/usr/bin/env python3
"""
AutoDoc: Generate documentation from code comments

Parse Python files to extract docstrings, function signatures, and comments,
then generate Markdown documentation automatically.

Usage:
    python3 generate_docs.py module.py --output README.md --format markdown
    python3 generate_docs.py src/ --recursive --output docs/
"""

import ast
import os
import re
import sys
from pathlib import Path

class DocumentationGenerator:
    def __init__(self, source_path):
        self.source_path = Path(source_path)
        self.modules = []
    
    def parse_file(self, file_path):
        """Parse a Python file and extract documentation"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            module_info = {
                'file': str(file_path),
                'docstring': ast.get_docstring(tree),
                'classes': [],
                'functions': [],
                'constants': []
            }
            
            # Extract top-level functions
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and not isinstance(node, ast.AsyncFunctionDef):
                    if self._is_top_level(node, tree):
                        func_info = self._extract_function_info(node)
                        module_info['functions'].append(func_info)
                elif isinstance(node, ast.ClassDef):
                    class_info = self._extract_class_info(node)
                    module_info['classes'].append(class_info)
                elif isinstance(node, ast.Assign) and hasattr(node, 'targets'):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            const_info = {
                                'name': target.id,
                                'line': node.lineno
                            }
                            module_info['constants'].append(const_info)
            
            return module_info
        except Exception as e:
            print(f"❌ Error parsing {file_path}: {e}")
            return None
    
    def _is_top_level(self, node, tree):
        """Check if function is top-level (not nested in class)"""
        for parent in ast.walk(tree):
            if isinstance(parent, ast.ClassDef):
                for child in ast.walk(parent):
                    if child is node:
                        return False
        return True
    
    def _extract_function_info(self, node):
        """Extract function documentation and signature"""
        info = {
            'name': node.name,
            'docstring': ast.get_docstring(node),
            'args': [],
            'lineno': node.lineno,
            'returns': None
        }
        
        # Extract arguments
        if hasattr(node, 'args') and hasattr(node.args, 'args'):
            for arg in node.args.args:
                arg_info = {'name': arg.arg}
                if hasattr(arg, 'annotation') and arg.annotation:
                    arg_info['type'] = ast.unparse(arg.annotation)
                info['args'].append(arg_info)
        
        # Extract return type
        if hasattr(node, 'returns') and node.returns:
            info['returns'] = ast.unparse(node.returns)
        
        return info
    
    def _extract_class_info(self, node):
        """Extract class documentation and methods"""
        info = {
            'name': node.name,
            'docstring': ast.get_docstring(node),
            'methods': [],
            'lineno': node.lineno
        }
        
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                method_info = self._extract_function_info(item)
                info['methods'].append(method_info)
        
        return info
    
    def generate_markdown(self, module_info, output_file=None):
        """Generate Markdown documentation for a module"""
        lines = []
        
        # Module header
        file_name = Path(module_info['file']).name
        lines.append(f"# {file_name}\n")
        
        # Module docstring
        if module_info['docstring']:
            lines.append(f"{module_info['docstring']}\n")
        
        # Table of contents
        lines.append("## Table of Contents\n")
        if module_info['classes']:
            lines.append("- [Classes](#classes)")
        if module_info['functions']:
            lines.append("- [Functions](#functions)")
        if module_info['constants']:
            lines.append("- [Constants](#constants)")
        lines.append("")
        
        # Classes
        if module_info['classes']:
            lines.append("\n## Classes\n")
            for cls in module_info['classes']:
                lines.append(f"\n### `{cls['name']}`\n")
                if cls['docstring']:
                    lines.append(f"{cls['docstring']}\n")
                
                if cls['methods']:
                    lines.append("#### Methods\n")
                    for method in cls['methods']:
                        args = ', '.join(arg['name'] for arg in method['args'])
                        lines.append(f"\n**`{method['name']}({args})`**\n")
                        if method['docstring']:
                            lines.append(f"{method['docstring']}\n")
        
        # Functions
        if module_info['functions']:
            lines.append("\n## Functions\n")
            for func in module_info['functions']:
                args = ', '.join(arg['name'] for arg in func['args'])
                lines.append(f"\n### `{func['name']}({args})`\n")
                if func['docstring']:
                    lines.append(f"{func['docstring']}\n")
        
        # Constants
        if module_info['constants']:
            lines.append("\n## Constants\n")
            for const in module_info['constants']:
                lines.append(f"- **`{const['name']}`** (line {const['line']})")
            lines.append("")
        
        markdown = '\n'.join(lines)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(markdown)
            print(f"✅ Documentation saved to: {output_file}")
        
        return markdown
    
    def process_directory(self, output_dir, recursive=True):
        """Process all Python files in a directory"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        pattern = "**/*.py" if recursive else "*.py"
        python_files = list(self.source_path.glob(pattern))
        
        print(f"📚 Processing {len(python_files)} Python files...")
        
        for py_file in python_files:
            print(f"   Parsing: {py_file.name}")
            module_info = self.parse_file(py_file)
            if module_info:
                output_file = output_path / f"{py_file.stem}.md"
                self.generate_markdown(module_info, output_file)
        
        return len(python_files)

def main():
    parser = argparse.ArgumentParser(description='Generate documentation from Python code')
    parser.add_argument('source', help='Python file or directory to document')
    parser.add_argument('--output', '-o', help='Output file or directory')
    parser.add_argument('--recursive', action='store_true', help='Process directories recursively')
    parser.add_argument('--format', default='markdown', choices=['markdown'], help='Output format')
    
    args = parser.parse_args()
    
    source_path = Path(args.source)
    if not source_path.exists():
        print(f"❌ Source not found: {source_path}")
        return 1
    
    generator = DocumentationGenerator(source_path)
    
    try:
        if source_path.is_file():
            if not args.output:
                args.output = source_path.with_suffix('.md')
            module_info = generator.parse_file(source_path)
            if module_info:
                generator.generate_markdown(module_info, args.output)
                print(f"✅ Documentation generated: {args.output}")
        elif source_path.is_dir():
            if not args.output:
                args.output = source_path / "docs"
            count = generator.process_directory(args.output, recursive=args.recursive)
            print(f"✅ Generated documentation for {count} modules")
        
        return 0
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())