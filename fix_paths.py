"""
Fix Paths Script
----------------
Run this from inside your warnerbabcock_restored folder:

    python3 fix_paths.py

This fixes asset paths (CSS, JS, images) in all subpages so
they load correctly when served locally.
"""

import os
import re

def fix_html(content, depth):
    prefix = '../' * depth  # e.g. depth=2 -> '../../'

    # Remove any leftover Wayback toolbar
    content = re.sub(r'<!-- BEGIN WAYBACK TOOLBAR INSERT -->.*?<!-- END WAYBACK TOOLBAR INSERT -->', '', content, flags=re.DOTALL)
    content = re.sub(r'<head>.*?<!-- End Wayback Rewrite JS Include -->\s*', '<head>\n', content, flags=re.DOTALL)
    content = re.sub(r'<script[^>]*(?:archive\.org|web-static)[^>]*>.*?</script>', '', content, flags=re.DOTALL)
    content = re.sub(r'<link[^>]*(?:archive\.org|web-static)[^>]*/>', '', content)

    # Rewrite all Wayback URLs -> /
    content = re.sub(r'(?:https?://web\.archive\.org)?/web/\d+[a-z_]*/https?(?:_|://)(?:www\.)?warnerbabcock\.com/', '/', content)
    content = re.sub(r'https?://(?:www\.)?warnerbabcock\.com/', '/', content)

    # Fix Google Fonts
    content = re.sub(r'https?://web\.archive\.org/web/\d+[a-z_]*/https?://(fonts\.googleapis\.com[^\s"\']*)', r'https://\1', content)

    # Strip ?ver= query strings
    content = re.sub(r'(\.css|\.js)\?ver=[^\s"\'&]+', r'\1', content)

    # Fix internal nav links
    PAGES = [
        "about-us/founders", "about-us/leadership-team", "about-us/scientific-team",
        "about-us/faq", "about-us/events", "about-us/patents", "about-us/press-media",
        "about-us", "green-chemistry/about-green-chemistry",
        "green-chemistry/a-historical-perspective", "green-chemistry/the-12-principles",
        "green-chemistry", "partner-with-wbi/collaborative-research-model",
        "partner-with-wbi/lab-instrumentation", "partner-with-wbi/industry-sectors",
        "partner-with-wbi/core-technologies", "partner-with-wbi/chemistry-services",
        "partner-with-wbi/inventions", "partner-with-wbi",
        "contact-info/news", "contact-info", "privacy", "terms-conditions",
    ]
    for page in PAGES:
        local = f'{prefix}{page}/index.html'
        content = content.replace(f'href="/{page}/"', f'href="{local}"')
        content = content.replace(f'href="/{page}"',  f'href="{local}"')

    home = (prefix + 'index.html') if depth > 0 else 'index.html'
    content = content.replace('href="/"', f'href="{home}"')

    # Convert absolute /wp-content and /wp-includes to relative paths
    def make_rel(m):
        return f'{m.group(1)}="{prefix}{m.group(2).lstrip("/")}"'

    content = re.sub(r'(href|src)="/(wp-content/[^"]*)"', make_rel, content)
    content = re.sub(r'(href|src)="/(wp-includes/[^"]*)"', make_rel, content)

    return content


def is_stub(content):
    return 'HTTP-EQUIV="Refresh"' in content.upper()


if __name__ == '__main__':
    print("=== Fixing paths in all HTML files ===\n")
    count = 0
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for fname in files:
            if not fname.endswith('.html'):
                continue
            fpath = os.path.join(root, fname)
            relpath = os.path.relpath(fpath, '.').replace('\\', '/')
            depth = relpath.count('/')

            with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()

            if is_stub(content):
                print(f"  STUB (skipping): {relpath}")
                continue

            fixed = fix_html(content, depth)
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(fixed)
            print(f"  Fixed (depth={depth}): {relpath}")
            count += 1

    print(f"\nDone! Fixed {count} files.")
    print("Restart your server: python3 -m http.server 8000")
