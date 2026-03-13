import re, os

for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    for f in files:
        if not f.endswith('.js'):
            continue
        path = os.path.join(root, f)
        with open(path, encoding='utf-8', errors='replace') as fh:
            content = fh.read()
        if 'wombat' not in content:
            continue
        match = re.search(r'(/\*[\s!]|jQuery|window\.jQuery|\(function|"use strict")', content)
        if match:
            content = content[match.start():]
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(content)
            print(f'Stripped: {path}')
        else:
            print(f'Could not strip: {path}')

print('Done!')
