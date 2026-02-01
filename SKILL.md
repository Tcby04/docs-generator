---
name: docs-generator
description: Generate Markdown documentation from Python code comments and docstrings automatically. Extracts function signatures, class documentation, and module-level documentation to create well-structured README files or API documentation. Perfect for keeping documentation synced with code.
---

# Documentation Generator

## Overview

Tired of documentation being out of sync with your code? This tool automatically generates Markdown documentation from your Python docstrings and comments. Update your code, run the generator, and your docs are automatically current.

## Quick Start

**Generate docs for a single file:**

```bash
python3 scripts/generate_docs.py my_module.py --output README.md
```

**Generate docs for entire project:**

```bash
python3 scripts/generate_docs.py src/ --recursive --output docs/
```

**What you get:** Clean Markdown with function signatures, docstrings, class methods, and constants — organized and readable.

## Examples

### Input Python File

```python
def calculate_discount(price: float, percentage: float) -> float:
    """Calculate the discount amount for a given price.
    
    Args:
        price: Original price before discount
        percentage: Discount percentage (0-100)
        
    Returns:
        Discount amount in currency units
        
    Example:
        >>> calculate_discount(100.0, 10.0)
        10.0
    """
    return price * (percentage / 100)
```

### Generated Markdown

```markdown
# my_module.py

## Functions

### `calculate_discount(price, percentage)`

Calculate the discount amount for a given price.

**Args:**
- `price`: Original price before discount
- `percentage`: Discount percentage (0-100)

**Returns:**
Discount amount in currency units

**Example:**
```python
>>> calculate_discount(100.0, 10.0)
10.0
```

---

## Capabilities

### 1. Automatic Documentation Extraction

**Extracts from your code:**
- Module-level docstrings
- Function signatures with type hints
- Class documentation and methods
- Constants and their values
- Line numbers for reference

**Preserves formatting:**
- Code blocks in docstrings
- Lists and bullet points
- Argument documentation
- Return value descriptions

### 2. Batch Processing

Process entire directories in one command:

```bash
# Single file → single doc
python3 scripts/generate_docs.py api/client.py --output docs/api-client.md

# Directory → directory of docs
python3 scripts/generate_docs.py src/ --recursive --output docs/
```

Generates one Markdown file per Python module, maintaining your project structure.

### 3. Keep Documentation Fresh

Add to your CI/CD pipeline:

```yaml
# .github/workflows/docs.yml
- name: Generate Documentation
  run: python3 scripts/generate_docs.py src/ --output docs/
```

Every commit updates your docs automatically. No more "I'll document it later" that never happens.

## Why Auto-Generate Docs?

**Problem:** Documentation is always out of date. Developers write code but don't update docs. New team members struggle to understand APIs.

**Solution:** Docs that generate themselves from the source of truth — your code.

**Benefits:**
- **Always current:** Documentation updates when code changes
- **Zero maintenance:** No manual doc writing required
- **Consistent format:** Same structure across entire codebase
- **Easy onboarding:** New devs understand the API instantly
- **API reference ready:** Perfect for internal or external API docs

## Pricing

**One-time setup:** $75
- Configure documentation generation for your project
- Customize output format and structure
- Set up CI/CD integration
- Document 3-5 core modules as examples

**Documentation service:** $30 per module
- Generate comprehensive docs for individual modules
- Review and improve docstring quality
- Create usage examples
- Format as README, Wiki, or API reference

**Project-wide documentation:** $200-500
- Generate docs for entire codebase
- Create navigation and table of contents
- Set up automated generation in CI/CD
- Train team on maintaining docs
- Deliver as static site (GitHub Pages, etc.)

## Use Cases

### For Library Authors

You're publishing a Python package. Need clean API documentation for PyPI, GitHub, or your docs site. Manually writing it is tedious and error-prone.

**Solution:** Auto-generate from docstrings. Every release gets updated docs automatically. Link to GitHub Pages — professional documentation without the effort.

### For Internal APIs

Your team built internal services. New hires struggle to understand how to use them. There's no documentation because "we're too busy building."

**Result:** Run the generator weekly. Docs stay current. Onboarding time drops from weeks to days.

### For Legacy Codebases

Inherited a 50,000-line codebase with zero documentation. No one knows what anything does. Afraid to change anything because side effects are unknown.

**Solution:** Generate docs from docstrings. Even minimal comments become navigable documentation. Suddenly the codebase is understandable.

## Integration Example

**Before:**
```bash
# Manually written README (outdated within a week)
# api.py has calculate_shipping() but README mentions old calculate_fee()
```

**After:**
```bash
# Auto-generated README (always current)
python3 scripts/generate_docs.py api/ --output docs/
# docs/api.md shows calculate_shipping() with correct signature
```

**Make it automatic:**

```bash
# Add to pre-commit hook
#!/bin/sh
python3 scripts/generate_docs.py src/ --output docs/
git add docs/
```

## Technical Details

**Extracts:**
- Module, class, function docstrings
- Type hints and annotations
- Function signatures
- Constants and module-level variables
- Line numbers for easy reference

**Generates:**
- Markdown (.md) files
- Table of contents
- Hierarchical structure (file → classes → methods)
- Code blocks for examples
- Navigation links between modules

**Supports:**
- Python 3.6+
- All docstring formats (Google, reStructuredText, NumPy style)
- Regular and async functions
- Nested classes (extracts methods)
- Type hints and complex annotations

## Output Formats

Currently supports Markdown, which is:
- ✅ GitHub compatible
- ✅ GitLab compatible  
- ✅ Can be converted to HTML
- ✅ Works with static site generators (MkDocs, Hugo, etc.)
- ✅ Can be combined with hand-written docs

Future plans: reStructuredText, HTML, Confluence markup.

## Support

- Bug reports and feature requests via GitHub issues
- Configuration help via email
- Priority support for enterprise customers

## License

MIT - Free to use commercially. Generate docs for proprietary codebases. Attribution appreciated but not required.