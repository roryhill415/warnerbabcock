"""
fetch_images2.py  —  Run from inside warnerbabcock_restored/

Re-downloads all images that are fake (HTML error pages saved as images).
A real image is >20KB. Anything smaller is a Wayback error page.
Tries multiple Wayback timestamps to find the real file.
"""

import os, re, ssl, urllib.request, time

# Multiple timestamps to try, newest first
TIMESTAMPS = [
    "20250914150917",
    "20250724001529",
    "20250617050045",
    "20250517155854",
    "20240815153620",
    "20240419190831",
]

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def fetch_url(url):
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=ctx, timeout=30) as r:
            data = r.read()
        return data
    except:
        return None

def is_real_image(data):
    if data is None or len(data) < 20000:
        return False
    # Check magic bytes for common image formats
    if data[:3] == b'\xff\xd8\xff':  # JPEG
        return True
    if data[:8] == b'\x89PNG\r\n\x1a\n':  # PNG
        return True
    if data[:6] in (b'GIF87a', b'GIF89a'):  # GIF
        return True
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':  # WEBP
        return True
    if b'<html' in data[:200].lower() or b'<!doc' in data[:200].lower():
        return False
    return len(data) > 20000

# Find all images that need re-downloading (missing or fake)
image_paths = set()
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    for fname in files:
        if not fname.endswith('.html'):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        for m in re.finditer(r'wp-content/uploads/[\w./-]+\.(?:jpg|jpeg|png|gif|svg|webp)', content, re.IGNORECASE):
            image_paths.add(m.group(0))

to_fetch = []
for path in sorted(image_paths):
    if not os.path.exists(path):
        to_fetch.append((path, 'missing'))
    else:
        size = os.path.getsize(path)
        if size < 20000:
            to_fetch.append((path, f'fake ({size} bytes)'))

print(f"Found {len(to_fetch)} images to re-fetch.\n")

ok = 0
fail = []
for i, (path, reason) in enumerate(to_fetch, 1):
    filename = os.path.basename(path)
    print(f"  [{i}/{len(to_fetch)}] {reason}: {path}")
    
    found = False
    for ts in TIMESTAMPS:
        url = f"https://web.archive.org/web/{ts}/https://www.warnerbabcock.com/{path}"
        data = fetch_url(url)
        if is_real_image(data):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as f:
                f.write(data)
            print(f"    OK ({len(data):,} bytes) via {ts}")
            ok += 1
            found = True
            break
        time.sleep(0.2)
    
    if not found:
        print(f"    FAILED - no valid image found across all timestamps")
        fail.append(path)
    
    time.sleep(0.3)

print(f"\nDone! {ok} fixed, {len(fail)} failed.")
if fail:
    print("\nStill failed:")
    for f in fail:
        print(f"  {f}")
print("\nRestart server: python3 -m http.server 8000")
