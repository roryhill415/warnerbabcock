import re, os

js_files = [
    'wp-content/themes/wbi/javascripts/site.js',
    'wp-content/themes/wbi/source/jquery.fancybox.js',
    'wp-includes/js/jquery/jquery.min.js',
    'wp-includes/js/jquery/jquery-migrate.min.js',
]

for path in js_files:
    if not os.path.exists(path):
        print(f'MISSING: {path}')
        continue
    with open(path, encoding='utf-8', errors='replace') as f:
        content = f.read()
    if '_wb_wombat' in content or 'wombat' in content:
        match = re.search(r'(/\*[\s!]|jQuery|window\.jQuery|\(function)', content)
        if match:
            content = content[match.start():]
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f'Stripped: {path}')
        else:
            print(f'Could not find real JS start: {path}')
    else:
        print(f'Already clean: {path}')

print('Done!')
