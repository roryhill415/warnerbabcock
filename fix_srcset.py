"""
fix_srcset.py  —  Run from inside warnerbabcock_restored/

Fixes srcset attributes that still have absolute /wp-content/... paths.
Rewrites them to relative paths based on each page's folder depth.
"""

import os, re

for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    for fname in files:
        if not fname.endswith('.html'):
            continue
        fpath = os.path.join(root, fname)
        relpath = os.path.relpath(fpath, '.').replace('\\', '/')
        depth = relpath.count('/')
        prefix = '../' * depth  # e.g. depth=2 -> '../../'

        with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()

        # Skip stubs
        if 'HTTP-EQUIV="Refresh"' in content.upper():
            continue

        original = content

        # Fix srcset values: replace each /wp-content/... entry with relative path
        def fix_srcset(m):
            srcset_val = m.group(1)
            # Each entry is like "/wp-content/uploads/foo.jpg 300w"
            def fix_entry(e):
                e = e.strip()
                if e.startswith('/wp-content/') or e.startswith('/wp-includes/'):
                    return prefix + e.lstrip('/')
                return e
            entries = [fix_entry(e) for e in srcset_val.split(',')]
            return 'srcset="' + ', '.join(entries) + '"'

        content = re.sub(r'srcset="([^"]*)"', fix_srcset, content)

        # Also fix any remaining absolute /wp-content in src= or href=
        def make_rel(m):
            return f'{m.group(1)}="{prefix}{m.group(2).lstrip("/")}"'
        content = re.sub(r'(src|href)="/(wp-content/[^"]*)"', make_rel, content)
        content = re.sub(r'(src|href)="/(wp-includes/[^"]*)"', make_rel, content)

        if content != original:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  Fixed (depth={depth}): {relpath}")

print("\nDone! Restart server: python3 -m http.server 8000")
