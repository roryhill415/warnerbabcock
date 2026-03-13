"""
fill_missing_thumbs2.py  —  Run from inside warnerbabcock_restored/

For any missing image, finds ANY existing version of the same base filename
and copies it as a substitute.
"""

import os, re, shutil, glob

def get_base(path):
    """Strip size suffix: foo-234x300.jpg -> foo.jpg"""
    return re.sub(r'-\d+x\d+(\.\w+)$', r'\1', path)

def find_any_version(path):
    """Find any existing file with the same base name"""
    base = get_base(path)
    # Try exact base first
    if os.path.exists(base) and os.path.getsize(base) > 20000:
        return base
    # Try any size variant
    ext = os.path.splitext(base)[1]
    stem = base[:-len(ext)] if ext else base
    pattern = stem + '-*' + ext
    matches = [f for f in glob.glob(pattern) if os.path.exists(f) and os.path.getsize(f) > 20000]
    if matches:
        # Pick the smallest valid one (closest to thumbnail size)
        matches.sort(key=lambda f: os.path.getsize(f))
        return matches[0]
    return None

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
still_missing = []
for path in sorted(image_paths):
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        continue  # already good

    source = find_any_version(path)
    if source and source != path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        shutil.copy2(source, path)
        print(f"  Copied: {os.path.basename(source)} -> {os.path.basename(path)}")
        fixed += 1
    else:
        still_missing.append(path)

print(f"\nFixed {fixed} images.")
if still_missing:
    print(f"\nStill missing ({len(still_missing)}) - not in archive:")
    for p in still_missing:
        print(f"  {p}")
print("\nRestart server: python3 -m http.server 8000")
