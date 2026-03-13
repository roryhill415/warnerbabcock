"""
Warner Babcock Site Restorer
----------------------------
Run this script from inside your warnerbabcock_restored folder:

    cd path/to/warnerbabcock_restored
    python3 fetch_pages.py

It will:
1. Re-fetch all pages fresh from Wayback Machine
2. Strip Wayback toolbar injections and wombat JS wrappers
3. Fix ALL links (assets + internal navigation) to work locally
"""

import urllib.request
import ssl
import re
import os
import time

ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

PAGES = {
    "about-us/index.html":                                      "https://web.archive.org/web/20250724001632/https://www.warnerbabcock.com/about-us/",
    "about-us/founders/index.html":                             "https://web.archive.org/web/20250724001521/https://www.warnerbabcock.com/about-us/founders/",
    "about-us/leadership-team/index.html":                      "https://web.archive.org/web/20250724001658/https://www.warnerbabcock.com/about-us/leadership-team/",
    "about-us/scientific-team/index.html":                      "https://web.archive.org/web/20250724001338/https://www.warnerbabcock.com/about-us/scientific-team/",
    "about-us/faq/index.html":                                  "https://web.archive.org/web/20250724001359/https://www.warnerbabcock.com/about-us/faq/",
    "about-us/events/index.html":                               "https://web.archive.org/web/20250724001634/https://www.warnerbabcock.com/about-us/events/",
    "about-us/patents/index.html":                              "https://web.archive.org/web/20250724001446/https://www.warnerbabcock.com/about-us/patents/",
    "about-us/press-media/index.html":                          "https://web.archive.org/web/20250724001425/https://www.warnerbabcock.com/about-us/press-media/",
    "green-chemistry/index.html":                               "https://web.archive.org/web/20240419190831/https://www.warnerbabcock.com/green-chemistry/",
    "green-chemistry/about-green-chemistry/index.html":         "https://web.archive.org/web/20250724001502/https://www.warnerbabcock.com/green-chemistry/about-green-chemistry/",
    "green-chemistry/a-historical-perspective/index.html":      "https://web.archive.org/web/20250617032402/https://www.warnerbabcock.com/green-chemistry/a-historical-perspective/",
    "green-chemistry/the-12-principles/index.html":             "https://web.archive.org/web/20250724072605/https://www.warnerbabcock.com/green-chemistry/the-12-principles/",
    "partner-with-wbi/index.html":                              "https://web.archive.org/web/20250914150917/https://www.warnerbabcock.com/partner-with-wbi/",
    "partner-with-wbi/collaborative-research-model/index.html": "https://web.archive.org/web/20250617050045/https://www.warnerbabcock.com/partner-with-wbi/collaborative-research-model/",
    "partner-with-wbi/lab-instrumentation/index.html":          "https://web.archive.org/web/20250914154507/https://www.warnerbabcock.com/partner-with-wbi/lab-instrumentation/",
    "partner-with-wbi/industry-sectors/index.html":             "https://web.archive.org/web/20250517155854/https://www.warnerbabcock.com/partner-with-wbi/industry-sectors/",
    "partner-with-wbi/core-technologies/index.html":            "https://web.archive.org/web/20250713115645/https://www.warnerbabcock.com/partner-with-wbi/core-technologies/",
    "partner-with-wbi/chemistry-services/index.html":           "https://web.archive.org/web/20250517164538/https://www.warnerbabcock.com/partner-with-wbi/chemistry-services/",
    "partner-with-wbi/inventions/index.html":                   "https://web.archive.org/web/20240815153620/https://www.warnerbabcock.com/partner-with-wbi/inventions/",
    "contact-info/index.html":                                  "https://web.archive.org/web/20250724001431/https://www.warnerbabcock.com/contact-info/",
    "contact-info/news/index.html":                             "https://web.archive.org/web/20250724001444/https://www.warnerbabcock.com/contact-info/news/",
    "privacy/index.html":                                       "https://web.archive.org/web/20250724001402/https://www.warnerbabcock.com/privacy/",
    "terms-conditions/index.html":                              "https://web.archive.org/web/20250724001539/https://www.warnerbabcock.com/terms-conditions/",
}

# All internal site pages - ordered longest first so sub-paths match before parents
INTERNAL_PAGES = [
    "about-us/founders",
    "about-us/leadership-team",
    "about-us/scientific-team",
    "about-us/faq",
    "about-us/events",
    "about-us/patents",
    "about-us/press-media",
    "about-us",
    "green-chemistry/about-green-chemistry",
    "green-chemistry/a-historical-perspective",
    "green-chemistry/the-12-principles",
    "green-chemistry",
    "partner-with-wbi/collaborative-research-model",
    "partner-with-wbi/lab-instrumentation",
    "partner-with-wbi/industry-sectors",
    "partner-with-wbi/core-technologies",
    "partner-with-wbi/chemistry-services",
    "partner-with-wbi/inventions",
    "partner-with-wbi",
    "contact-info/news",
    "contact-info",
    "privacy",
    "terms-conditions",
]


def fix_internal_links(content, depth):
    prefix = '../' * depth
    for page in INTERNAL_PAGES:
        local = f'{prefix}{page}/index.html'
        content = content.replace(f'href="/{page}/"', f'href="{local}"')
        content = content.replace(f'href="/{page}"',  f'href="{local}"')
    # Homepage
    home = (prefix + 'index.html') if depth > 0 else 'index.html'
    content = content.replace('href="/"', f'href="{home}"')
    return content


def clean_html(content, depth):
    # Remove Wayback toolbar
    content = re.sub(r'<!-- BEGIN WAYBACK TOOLBAR INSERT -->.*?<!-- END WAYBACK TOOLBAR INSERT -->', '', content, flags=re.DOTALL)
    # Remove injected head block
    content = re.sub(r'<head>.*?<!-- End Wayback Rewrite JS Include -->\s*', '<head>\n', content, flags=re.DOTALL)
    # Remove leftover archive.org scripts/links
    content = re.sub(r'<script[^>]*(?:archive\.org|web-static)[^>]*>.*?</script>', '', content, flags=re.DOTALL)
    content = re.sub(r'<link[^>]*(?:archive\.org|web-static)[^>]*/>', '', content)
    # Rewrite all Wayback timestamped URLs -> /
    content = re.sub(r'(?:https?://web\.archive\.org)?/web/\d+[a-z_]*/https?(?:_|://)(?:www\.)?warnerbabcock\.com/', '/', content)
    content = re.sub(r'https?://(?:www\.)?warnerbabcock\.com/', '/', content)
    # Fix Google Fonts
    content = re.sub(r'https?://web\.archive\.org/web/\d+[a-z_]*/https?://(fonts\.googleapis\.com[^\s"\']*)', r'https://\1', content)
    # Strip ?ver= query strings
    content = re.sub(r'(\.css|\.js)\?ver=[^\s"\'&]+', r'\1', content)
    # Fix internal nav links
    content = fix_internal_links(content, depth)
    # Make asset paths relative
    prefix = '../' * depth
    def make_rel(m):
        return f'{m.group(1)}="{prefix}{m.group(2).lstrip("/")}"'
    content = re.sub(r'(href|src)="/(wp-content/[^"]*)"', make_rel, content)
    content = re.sub(r'(href|src)="/(wp-includes/[^"]*)"', make_rel, content)
    return content


def strip_wombat(js):
    if '_____WB$wombat$assign$function_____' not in js:
        return js
    lines = js.split('\n')
    start = next((i+1 for i, l in enumerate(lines[:20]) if l.strip() == '{'), 0)
    end = next((i for i in range(len(lines)-1, -1, -1) if lines[i].strip() == '}'), len(lines))
    return '\n'.join(lines[start:end])


def is_stub(content):
    return 'HTTP-EQUIV="Refresh"' in content.upper()


def fetch_and_save(relpath, url):
    depth = relpath.count('/')
    outfile = os.path.join(os.getcwd(), relpath)
    print(f"  Fetching: {relpath} ...", end=' ', flush=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=20, context=ssl_context) as resp:
            raw = resp.read().decode('utf-8', errors='replace')
    except Exception as e:
        print(f"ERROR: {e}")
        return
    if len(raw) < 1000:
        print(f"too small ({len(raw)} bytes), skipping")
        return
    cleaned = clean_html(raw, depth)
    os.makedirs(os.path.dirname(outfile), exist_ok=True)
    with open(outfile, 'w', encoding='utf-8') as f:
        f.write(cleaned)
    print(f"OK ({len(cleaned)} bytes)")


if __name__ == '__main__':
    print("=== Warner Babcock Site Restorer ===\n")

    print("Step 1: Re-fetching all pages from Wayback Machine...")
    for relpath, url in PAGES.items():
        fetch_and_save(relpath, url)
        time.sleep(0.8)

    print("\nStep 2: Re-cleaning all local HTML pages (fixing nav links)...")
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
                continue
            cleaned = clean_html(content, depth)
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(cleaned)
            print(f"  Cleaned: {relpath}")

    print("\nStep 3: Stripping wombat wrapper from JS files...")
    for jsfile in [
        "wp-content/themes/wbi/javascripts/site.js",
        "wp-content/themes/wbi/source/jquery.fancybox.js",
        "wp-includes/js/jquery/jquery.min.js",
        "wp-includes/js/jquery/jquery-migrate.min.js",
        "wp-content/plugins/contact-form-7/includes/js/scripts.js",
        "wp-content/plugins/contact-form-7/includes/js/jquery.form.min.js",
    ]:
        if not os.path.exists(jsfile):
            continue
        with open(jsfile, 'r', encoding='utf-8', errors='replace') as f:
            js = f.read()
        stripped = strip_wombat(js)
        with open(jsfile, 'w', encoding='utf-8') as f:
            f.write(stripped)
        status = "stripped" if stripped != js else "already clean"
        print(f"  {status}: {jsfile}")

    print("\nAll done!")
    print("Run:   python3 -m http.server 8000")
    print("Open:  http://localhost:8000")
