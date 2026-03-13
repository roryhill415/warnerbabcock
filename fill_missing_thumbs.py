"""
fill_missing_thumbs.py  —  Run from inside warnerbabcock_restored/

For any missing thumbnail (e.g. foo-234x300.jpg), copies the full-size
version (foo.jpg) in its place so images still display.
"""

import os, re, shutil

# Find all image paths referenced in HTML
image_paths = set()
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    for fname in files:
        if not fname.endswith('.html'):
            continue
        with open(os.path.join(root, fname), 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        for m in re.finditer(r'wp-content/uploads/[\w./-]+\.(?:jpg|jpeg|png|gif|webp)', content, re.IGNORECASE):
            image_paths.add(m.group(0))

fixed = 0
for path in sorted(image_paths):
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        continue  # already good

    # Try to find the full-size original
    # e.g. foo-234x300.jpg -> foo.jpg
    base = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', path)
    
    if base == path:
        continue  # not a thumbnail, nothing to substitute
    
    if os.path.exists(base) and os.path.getsize(base) > 20000:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        shutil.copy2(base, path)
        print(f"  Copied: {base} -> {path}")
        fixed += 1
    else:
        print(f"  No source found for: {path}")

print(f"\nDone! {fixed} thumbnails filled from full-size originals.")
print("Restart server: python3 -m http.server 8000")
