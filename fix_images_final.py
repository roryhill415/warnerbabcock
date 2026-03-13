"""
fix_images_final.py  —  Run from inside warnerbabcock_restored/

1. Removes srcset/sizes attributes (forces browser to use src)
2. Deletes fake image files under 20KB (Wayback error pages)
3. Adds a longer delay and browser-like headers to retry downloading real images
"""

import os, re, ssl, urllib.request, time, random

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://web.archive.org/",
}

TIMESTAMPS = [
    "20250914150917",
    "20250724001529", 
    "20250617050045",
    "20250517155854",
    "20240815153620",
    "20240419190831",
]

def is_real_image(data):
    if data is None or len(data) < 20000:
        return False
    if data[:3] == b'\xff\xd8\xff': return True   # JPEG
    if data[:8] == b'\x89PNG\r\n\x1a\n': return True  # PNG
    if data[:6] in (b'GIF87a', b'GIF89a'): return True  # GIF
    return False

def try_fetch(path):
    for ts in TIMESTAMPS:
        url = f"https://web.archive.org/web/{ts}if_/https://www.warnerbabcock.com/{path}"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, context=ctx, timeout=45) as r:
                data = r.read()
            if is_real_image(data):
                return data
        except Exception as e:
            pass
        time.sleep(random.uniform(1.5, 3.0))
    return None

# Step 1: Fix HTML - remove srcset/sizes
print("Step 1: Removing srcset/sizes from HTML files...")
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    for fname in files:
        if not fname.endswith('.html'):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        if 'HTTP-EQUIV="Refresh"' in content.upper():
            continue
        original = content
        content = re.sub(r'\s+srcset="[^"]*"', '', content)
        content = re.sub(r'\s+sizes="[^"]*"', '', content)
        if content != original:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)

print("  Done.\n")

# Step 2: Find fake images
print("Step 2: Finding fake images...")
image_paths = set()
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    for fname in files:
        if not fname.endswith('.html'):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        for m in re.finditer(r'wp-content/uploads/[\w./-]+\.(?:jpg|jpeg|png|gif|webp)', content, re.IGNORECASE):
            image_paths.add(m.group(0))

to_fix = []
for path in sorted(image_paths):
    if not os.path.exists(path):
        to_fix.append(path)
    elif os.path.getsize(path) < 20000:
        to_fix.append(path)

print(f"  {len(to_fix)} images need downloading.\n")

# Step 3: Download with longer delays
print("Step 3: Downloading real images (this will take a while - be patient)...")
ok, fail = 0, []
for i, path in enumerate(to_fix, 1):
    print(f"  [{i}/{len(to_fix)}] {path} ... ", end='', flush=True)
    data = try_fetch(path)
    if data:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)
        print(f"OK ({len(data):,} bytes)")
        ok += 1
    else:
        # Delete the fake file so browser shows nothing instead of broken icon
        if os.path.exists(path):
            os.remove(path)
        print("FAILED (deleted fake file)")
        fail.append(path)
    time.sleep(random.uniform(2.0, 4.0))  # longer delay to avoid rate limiting

print(f"\nDone! {ok} downloaded, {len(fail)} could not be retrieved.")
print("Restart server: python3 -m http.server 8000")
