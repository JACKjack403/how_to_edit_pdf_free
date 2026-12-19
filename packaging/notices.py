"""Collect original license texts for the locked runtime dependencies."""
from pathlib import Path
from importlib.metadata import distributions
from PIL import Image
import json
import win32com.client, pymupdf, cv2, docx, numpy, openpyxl, fontTools

Image.open('public/icon-512.png').save('work/app.ico',sizes=[(16,16),(32,32),(48,48),(256,256)])
lock = json.loads(Path('package-lock.json').read_text('utf-8'))['packages']
notices=[]
for name, entry in sorted(lock.items()):
    if not name or entry.get('dev') or not Path(name).is_dir():
        continue
    package = Path(name)
    header = f"{name.split('node_modules/')[-1]} {entry['version']} | {entry.get('license','see package')} | {entry.get('resolved','')}"
    notices.extend(['', '='*72, header, ''])
    for item in sorted(package.iterdir()):
        if item.is_file() and item.name.lower().startswith(('license','licence','notice','copying')):
            notices.append(item.read_text('utf-8',errors='replace'))
notices.extend(['','Python packages (additional license files are retained under work/python/Lib/site-packages)',''])
for d in sorted(distributions(),key=lambda d:d.name.lower()):
    notices.append(f'{d.name} {d.version} | https://pypi.org/project/{d.name}/{d.version}/')
    for item in d.files or []:
        if '.dist-info/' in str(item) and item.name.lower().startswith(('license','licence','notice','copying')):
            notices.append(item.read_text(encoding='utf-8'))
Path('work/ThirdParty.txt').write_text('\n'.join(notices),encoding='utf-8')
