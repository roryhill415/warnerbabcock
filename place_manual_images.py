"""
place_manual_images.py  —  Run from inside warnerbabcock_restored/

Usage:
    python3 place_manual_images.py "C:\path\to\wbi pictures manual"

If no path given, looks for "wbi pictures manual" in the current folder
or in the parent Downloads folder automatically.
"""

import os, sys, shutil

DESTINATIONS = {
    "Alex-Hsu-New-230x300.jpg":                    "wp-content/uploads/2024/11/Alex-Hsu-New-230x300.jpg",
    "Brandon-Ackley-New-230x300.jpg":              "wp-content/uploads/2024/11/Brandon-Ackley-New-230x300.jpg",
    "Chris-Livesey-New-230x300.jpg":               "wp-content/uploads/2024/11/Chris-Livesey-New-230x300.jpg",
    "Chris-Tatters-New-230x300.jpg":               "wp-content/uploads/2024/11/Chris-Tatters-New-230x300.jpg",
    "Cindy-Yao-New-230x300.jpg":                   "wp-content/uploads/2024/11/Cindy-Yao-New-230x300.jpg",
    "Jen-Paquin-Leadership-New-230x300.jpg":       "wp-content/uploads/2024/11/Jen-Paquin-Leadership-New-230x300.jpg",
    "Jim_Babcock_frm_Cthulhu_site-234x300.jpg":    "wp-content/uploads/2021/04/Jim_Babcock_frm_Cthulhu_site-234x300.jpg",
    "Joe-Pont-New-230x300.jpg":                    "wp-content/uploads/2024/11/Joe-Pont-New-230x300.jpg",
    "Kateland-Herault-New-230x300.jpg":            "wp-content/uploads/2024/11/Kateland-Herault-New-230x300.jpg",
    "Rich-K-WBI-2021-17b_1966x2560-B-230x300.jpg": "wp-content/uploads/2022/01/Rich-K-WBI-2021-17b_1966x2560-B-230x300.jpg",
    "Rich-Memory-Group-cropped-1024x696.jpg":      "wp-content/uploads/2024/12/Rich-Memory-Group-cropped-1024x696.jpg",
    "Sara-Tabandeh-New-230x300.jpg":               "wp-content/uploads/2024/11/Sara-Tabandeh-New-230x300.jpg",
    "Warner_John_010-214x300.jpg":                 "wp-content/uploads/2018/06/Warner_John_010-214x300.jpg",
    "leadership_chill-224x300.jpg":                "wp-content/uploads/2014/08/leadership_chill-224x300.jpg",
}

# Determine source folder
if len(sys.argv) > 1:
    source_folder = sys.argv[1]
else:
    # Try common locations automatically
    candidates = [
        "wbi pictures manual",
        os.path.join("..", "wbi pictures manual"),
        os.path.join(os.path.expanduser("~"), "Downloads", "wbi pictures manual"),
        os.path.join(os.path.expanduser("~"), "Downloads", "wbi_pictures_manual"),
    ]
    source_folder = None
    for c in candidates:
        if os.path.isdir(c):
            source_folder = c
            break

if not source_folder or not os.path.isdir(source_folder):
    print(f"Could not find the images folder.")
    print(f"Usage: python3 place_manual_images.py \"C:\\path\\to\\your\\images folder\"")
    sys.exit(1)

print(f"Using source folder: {source_folder}\n")

copied = 0
for filename, dest in DESTINATIONS.items():
    src = os.path.join(source_folder, filename)
    if os.path.exists(src):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(src, dest)
        print(f"  Copied: {filename}")
        copied += 1
    else:
        print(f"  NOT FOUND: {filename}")

print(f"\nDone! {copied}/{len(DESTINATIONS)} images placed.")
print("Restart server: python3 -m http.server 8000")
