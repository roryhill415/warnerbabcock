import urllib.request, ssl, re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

print("Fetching news page...")
url = 'https://web.archive.org/web/20250724001444/https://www.warnerbabcock.com/contact-info/news/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, context=ctx, timeout=30) as r:
    content = r.read().decode('utf-8', errors='replace')

print(f"Fetched {len(content)} bytes")

# Only strip scripts that are purely Wayback infrastructure
# Be surgical - only remove scripts with archive.org in the src attribute
content = re.sub(r'<script[^>]*src=["\'][^"\']*(?:archive\.org|web-static\.archive)[^"\']*["\'][^>]*></script>', '', content, flags=re.IGNORECASE)
content = re.sub(r'<script[^>]*src=["\'][^"\']*(?:archive\.org|web-static\.archive)[^"\']*["\'][^>]*/>', '', content, flags=re.IGNORECASE)

# Strip wayback toolbar block only
content = re.sub(r'<!-- BEGIN WAYBACK TOOLBAR INSERT -->.*?<!-- END WAYBACK TOOLBAR INSERT -->', '', content, flags=re.DOTALL)

# Strip inline scripts that reference archive_analytics or RufflePlayer (Wayback-only scripts)
content = re.sub(r'<script[^>]*>\s*(?:window\.addEventListener[^<]*archive_analytics|window\.RufflePlayer)[^<]*</script>', '', content, flags=re.DOTALL|re.IGNORECASE)

# Remove meta refresh
content = re.sub(r'<meta[^>]*http-equiv=["\']refresh["\'][^>]*/?>', '', content, flags=re.IGNORECASE)

# Fix wayback URLs to real paths
content = re.sub(r'(?:https?://web\.archive\.org)?/web/\d+[a-z_]*/https?(?:_|://)(?:www\.)?warnerbabcock\.com/', '/', content)

# Fix asset paths (depth 2)
content = re.sub(r'(src|href)="/(wp-content/[^"]*)"', r'\1="../../\2"', content)
content = re.sub(r'(src|href)="/(wp-includes/[^"]*)"', r'\1="../../\2"', content)
content = re.sub(r"url\('/(wp-content/[^']+)'\)", r"url('../../\1')", content)

# Fix nav links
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
    local = '../../' + page + '/index.html'
    content = content.replace(f'href="/{page}/"', f'href="{local}"')
    content = content.replace(f'href="/{page}"', f'href="{local}"')
content = content.replace('href="/"', 'href="../../index.html"')

# Inject CSS if missing
if 'id="style-css"' not in content:
    css = '''<link rel="stylesheet" id="wp-block-library-css" href="../../wp-includes/css/dist/block-library/style.min.css" type="text/css" media="all"/>
<link rel="stylesheet" id="contact-form-7-css" href="../../wp-content/plugins/contact-form-7/includes/css/styles.css" type="text/css" media="all"/>
<link rel="stylesheet" id="style-css" href="../../wp-content/themes/wbi/style.css" type="text/css" media="all"/>
<link rel="stylesheet" id="fancybox-css" href="../../wp-content/themes/wbi/source/jquery.fancybox.css" type="text/css" media="all"/>
'''
    content = re.sub(r'</head>', css + '</head>', content, count=1, flags=re.IGNORECASE)

with open('contact-info/news/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done!")
