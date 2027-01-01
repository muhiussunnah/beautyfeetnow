# -*- coding: utf-8 -*-
"""Draw one 240 x 240 topic thumbnail per cluster from the toolkit's own foot drawings.
usage: python -I site_build/thumbs.py   -> assets/images/thumbs/<cluster>.webp"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toolkit  # noqa: E402

CHROME = next(p for p in [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                          r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if os.path.exists(p))
OUT = os.path.join(os.path.dirname(HERE), 'assets', 'images', 'thumbs')
CSS = ('.bf-pm-skin>*{fill:#F3E3CF;stroke:#8C7F70;stroke-width:3}.bf-t-bone{fill:#FFFDF8;stroke:#8C7F70;stroke-width:2}'
       '.bf-t-ghost>*{fill:#F3E3CF;stroke:#D8CDBE;stroke-width:3}.bf-t-ank{fill:#E6D6C4;stroke:#8C7F70}'
       '.bf-t-nail{fill:#F7C9BC;stroke:#B98877;stroke-width:3}.bf-t-lun,.bf-t-free{fill:#FFF8F4;stroke:#B98877;stroke-width:2}'
       '.h{fill:#D2691E;fill-opacity:.75}.g{fill:#00866A;fill-opacity:.8}.l{fill:none;stroke:#1C4E43;stroke-width:7;stroke-linecap:round;stroke-linejoin:round}')


def view(v, extra='', box=None):
    vb, art, _ = toolkit._view(v)
    return box or vb, art + extra


SOCK = '<path d="M150 20 L250 20 L250 190 C250 215 262 232 290 250 L372 300 C405 322 395 372 350 372 L250 372 C180 372 150 330 150 270 Z" fill="#2B6A5B" stroke="#1C4E43" stroke-width="6"/>' \
       '<path d="M150 20 H250 V62 H150 Z" fill="#F3CF94" stroke="#1C4E43" stroke-width="6"/>' \
       '<path class="l" stroke="#DCEBE6" style="stroke:#DCEBE6" d="M168 120 H232 M168 160 H232 M168 200 H236 M178 240 H252"/>'
RULER = '<g transform="translate(20 452)"><rect width="200" height="42" rx="5" fill="#F3CF94" stroke="#1C4E43" stroke-width="5"/>' \
        + ''.join(f'<path class="l" style="stroke-width:5" d="M{20 + i * 20} 3 V{26 if i % 2 == 0 else 16}"/>' for i in range(9)) + '</g>'
T = {
    'foot-anatomy': view('bones'),
    'foot-injuries': view('outer', '<path d="M86 96 L206 120 L196 152 L80 128 Z M78 150 L214 168 L206 198 L66 180 Z" fill="#FFFDF8" stroke="#1C4E43" stroke-width="4"/>', '-10 -70 420 420'),
    'gout': view('top', '<circle class="h" cx="78" cy="122" r="34"/>'),
    'toenails': view('nail'),
    'compression': ('60 0 400 400', SOCK),
    'circulation': view('inner', '<path class="l" d="M140 30 V88 M120 68 L140 90 L160 68 M215 150 L262 176 M238 180 L264 177 L254 153"/>', '-10 -70 420 420'),
    'shoe-fit': (('0 20 240 490'), toolkit._view('top')[1] + RULER),
    'skin-conditions': view('sole', '<ellipse class="h" cx="120" cy="140" rx="46" ry="20"/><ellipse class="h" cx="124" cy="385" rx="30" ry="24"/>'),
    'foot-pain-areas': view('sole', '<circle class="h" cx="125" cy="385" r="22"/><circle class="g" cx="150" cy="255" r="20"/><circle class="h" cx="105" cy="140" r="20"/>'),
    'arch-pain': view('inner', '<path class="l" style="stroke:#D2691E;stroke-width:9" d="M112 238 C160 196 250 196 306 236"/>', '-10 -70 420 420'),
    'toe-problems': view('top', '<circle class="h" cx="70" cy="128" r="26"/>', '30 20 180 200'),
    'foot-massagers': view('sole', ''.join(f'<circle class="g" cx="{x}" cy="{y}" r="13"/>' for x, y in ((120, 180), (150, 250), (92, 250), (124, 320), (126, 390), (150, 140), (95, 145)))),
    'heel-creams': view('sole', '<ellipse class="g" cx="124" cy="385" rx="40" ry="34"/>', '20 230 210 210'),
}
os.makedirs(OUT, exist_ok=True)
tmp = tempfile.mkdtemp(prefix='bfn_thumb_')
cells = ''.join(f'<div><svg viewBox="{vb}" width="200" height="200" preserveAspectRatio="xMidYMid meet">{art}</svg></div>' for vb, art in T.values())
page = f'<!doctype html><meta charset="utf-8"><style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:960px;display:flex;flex-wrap:wrap}}div{{width:240px;height:240px;padding:20px;background:#F4F3EE}}{CSS}</style>{cells}'
open(os.path.join(tmp, 't.html'), 'w', encoding='utf-8').write(page)
shot = os.path.join(tmp, 't.png')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', f'--user-data-dir={os.path.join(tmp, "p")}',
                '--window-size=960,1000', f'--screenshot={shot}', 'file:///' + os.path.join(tmp, 't.html').replace('\\', '/')],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
im = Image.open(shot).convert('RGB')
for i, k in enumerate(T):
    x, y = (i % 4) * 240, (i // 4) * 240
    im.crop((x, y, x + 240, y + 240)).save(os.path.join(OUT, k + '.webp'), 'WEBP', quality=85, method=6)
if len(sys.argv) > 1:
    im.save(sys.argv[1])
im.close()
shutil.rmtree(tmp, ignore_errors=True)
print('saved', len(T), 'thumbs to', OUT)
