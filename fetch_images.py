"""
fetch_images.py  —  Run from inside warnerbabcock_restored/

Downloads all missing wp-content/uploads images from the Wayback Machine.
Uses a single Wayback timestamp that's known to have the full uploads folder.
"""

import os, re, ssl, urllib.request, time

# Wayback base — this timestamp has the full uploads
WAYBACK = "https://web.archive.org/web/20250724001529"
BASE_URL = f"{WAYBACK}/https://www.warnerbabcock.com/"

# SSL context (skip verify for Windows cert issues)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def fetch(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=30) as r:
            data = r.read()
        with open(dest, 'wb') as f:
            f.write(data)
        return len(data)
    except Exception as e:
        return None

# Collect all unique image paths referenced in HTML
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

# Filter to only missing ones
missing = [p for p in sorted(image_paths) if not os.path.exists(p)]
print(f"Found {len(image_paths)} unique image references, {len(missing)} missing.\n")

ok = 0
fail = []
for i, path in enumerate(missing, 1):
    url = BASE_URL + path
    size = fetch(url, path)
    if size:
        print(f"  [{i}/{len(missing)}] OK ({size:,} bytes): {path}")
        ok += 1
    else:
        # Try alternate timestamp
        alt_url = f"https://web.archive.org/web/20250914150917/https://www.warnerbabcock.com/{path}"
        size = fetch(alt_url, path)
        if size:
            print(f"  [{i}/{len(missing)}] OK via alt ({size:,} bytes): {path}")
            ok += 1
        else:
            print(f"  [{i}/{len(missing)}] FAILED: {path}")
            fail.append(path)
    time.sleep(0.3)  # be polite to Wayback

print(f"\nDone! {ok} downloaded, {len(fail)} failed.")
if fail:
    print("\nFailed images:")
    for f in fail:
        print(f"  {f}")
print("\nRestart server: python3 -m http.server 8000")
