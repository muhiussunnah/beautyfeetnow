"""Static 1600x900 horizontal bar chart (Figure 1) drawn from a page's own label dataset.
usage: python -I site_build/bar_chart.py <spec.json> <out.webp>
spec: {"slug","kicker","title","subtitle","source","axis","max","step",
       "series":[{"name","color"}],            # 1 series -> no legend; 2 -> legend + direct labels
       "rows":[{"label","sub","values":[n|null,...],"texts":["7 days",...]}],
       "note": optional one-line note under the plot,
       "tag": small text under the brand name (default "Our dataset"),
       "right_pad": room for long value labels (default 150)}
Colors validated with the dataviz validator: #00866A + #D2691E (light surface) pass all checks."""
import html, json, os, shutil, subprocess, sys, tempfile
from PIL import Image

CHROME = next(p for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if os.path.exists(p))
e = lambda s: html.escape(str(s))
spec = json.load(open(sys.argv[1], encoding='utf-8'))
out = sys.argv[2]

W, H = 1600, 900
LABEL_W = 400          # row label column
PLOT_X0 = 60 + LABEL_W + 20
PLOT_X1 = W - spec.get('right_pad', 150)   # leave room for tip labels
PLOT_Y0 = 250
series = spec['series']
rows = spec['rows']
ns = len(series)
note = spec.get('note')
plot_y1 = H - (200 if note else 130)
band = (plot_y1 - PLOT_Y0) / len(rows)
bar = min(44, (band - 18) / ns - (4 if ns > 1 else 0))
vmax = spec['max']
sx = lambda v: PLOT_X0 + (PLOT_X1 - PLOT_X0) * v / vmax

svg = []
# gridlines + ticks (hairline, recessive)
v = 0
while v <= vmax + 1e-9:
    x = sx(v)
    svg.append(f'<line x1="{x:.1f}" y1="{PLOT_Y0 - 6}" x2="{x:.1f}" y2="{plot_y1}" stroke="#E4E7E5" stroke-width="1.5"/>')
    svg.append(f'<text x="{x:.1f}" y="{plot_y1 + 30}" class="tk">{v:g}</text>')
    v += spec['step']
svg.append(f'<text x="{(PLOT_X0 + PLOT_X1) / 2:.1f}" y="{plot_y1 + 58}" class="ax">{e(spec["axis"])}</text>')
r = 9  # rounded data end
for i, row in enumerate(rows):
    y0 = PLOT_Y0 + i * band
    group_h = ns * bar + (ns - 1) * 4
    gy = y0 + (band - group_h) / 2
    svg.append(f'<text x="{PLOT_X0 - 22}" y="{y0 + band / 2 - (6 if row.get("sub") else -8):.1f}" class="lb">{e(row["label"])}</text>')
    if row.get('sub'):
        svg.append(f'<text x="{PLOT_X0 - 22}" y="{y0 + band / 2 + 22:.1f}" class="sb">{e(row["sub"])}</text>')
    for k, s in enumerate(series):
        val = row['values'][k]
        by = gy + k * (bar + 4)
        txt = row['texts'][k]
        if val is None or val == 0:
            svg.append(f'<text x="{PLOT_X0 + 10}" y="{by + bar / 2 + 7:.1f}" class="na">{e(txt)}</text>')
            continue
        x1 = sx(val)
        w = x1 - PLOT_X0
        rr = min(r, w / 2, bar / 2)
        d = (f'M{PLOT_X0},{by:.1f} H{x1 - rr:.1f} Q{x1:.1f},{by:.1f} {x1:.1f},{by + rr:.1f} '
             f'V{by + bar - rr:.1f} Q{x1:.1f},{by + bar:.1f} {x1 - rr:.1f},{by + bar:.1f} H{PLOT_X0} Z')
        svg.append(f'<path d="{d}" fill="{s["color"]}"/>')
        svg.append(f'<text x="{x1 + 12:.1f}" y="{by + bar / 2 + 8:.1f}" class="vl">{e(txt)}</text>')
svg.append(f'<line x1="{PLOT_X0}" y1="{PLOT_Y0 - 6}" x2="{PLOT_X0}" y2="{plot_y1}" stroke="#8C948F" stroke-width="2"/>')

legend = ''
if ns > 1:
    legend = '<div class="lg">' + ''.join(
        f'<span><i style="background:{s["color"]}"></i>{e(s["name"])}</span>' for s in series) + '</div>'
note_html = f'<div class="nt">{e(note)}</div>' if note else ''

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1600px;height:900px;font-family:Bahnschrift,'Segoe UI',Arial,sans-serif;background:#FFFFFF;color:#1B1A17;overflow:hidden;position:relative}
.hd{background:#1C4E43;color:#fff;height:196px;padding:34px 60px 0;position:relative}
.hd:after{content:'';position:absolute;right:0;top:0;width:420px;height:196px;background:#2B6A5B;clip-path:polygon(38% 0,100% 0,100% 100%,0 100%)}
.pill{display:inline-block;background:#F3CF94;color:#3B2A0E;font-weight:700;font-size:17px;letter-spacing:.02em;padding:7px 15px;border-radius:999px;text-transform:uppercase}
.hd h1{font-size:42px;font-weight:700;margin:14px 0 8px;max-width:1180px;line-height:1.08}
.hd p{font-size:21px;color:#DCEBE6;max-width:1150px}
.brand{position:absolute;right:60px;top:36px;text-align:right;z-index:2}
.brand b{display:block;font-size:24px}.brand span{font-size:16px;color:#DCEBE6}
svg{position:absolute;left:0;top:0}
.lb{font-size:22px;font-weight:700;fill:#1B1A17;text-anchor:end}
.sb{font-size:17px;fill:#5C574F;text-anchor:end}
.vl{font-size:21px;font-weight:700;fill:#1B1A17}
.na{font-size:18px;fill:#5C574F;font-style:italic}
.tk{font-size:17px;fill:#5C574F;text-anchor:middle;font-variant-numeric:tabular-nums}
.ax{font-size:18px;fill:#5C574F;text-anchor:middle}
.lg{position:absolute;right:150px;top:208px;display:flex;gap:26px;font-size:19px;color:#1B1A17}
.lg span{display:flex;align-items:center;gap:9px}.lg i{display:inline-block;width:26px;height:14px;border-radius:3px}
.nt{position:absolute;left:60px;right:60px;bottom:94px;font-size:17px;color:#5C574F}
.ft{position:absolute;left:60px;right:60px;bottom:22px;border-top:1px solid #D5DBD7;padding-top:14px;display:flex;justify-content:space-between;align-items:flex-end}
.ft .u{color:#1C4E43;font-weight:700;font-size:20px}.ft .s{color:#5C574F;font-size:16px;margin-top:6px;max-width:1150px}
.ft .r{color:#5C574F;font-size:17px;white-space:nowrap}
"""
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="hd"><span class="pill">{e(spec['kicker'])}</span><h1>{e(spec['title'])}</h1><p>{e(spec['subtitle'])}</p>
<div class="brand"><b>Beauty Feet Now</b><span>{e(spec.get('tag', 'Our dataset'))}</span></div></div>
{legend}
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{''.join(svg)}</svg>
{note_html}
<div class="ft"><div><div class="u">beautyfeetnow.com/{e(spec['slug'])}/</div><div class="s">{e(spec['source'])}</div></div>
<div class="r">Free to share with credit and a link</div></div></body></html>"""

tmp = tempfile.mkdtemp(prefix='bfn_chart_')   # one folder per run, so several runs can work at once
html_path = os.path.join(tmp, 'c.html')
png = os.path.join(tmp, 'c.png')
open(html_path, 'w', encoding='utf-8').write(page)
subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={os.path.join(tmp, "p")}', '--hide-scrollbars', '--no-first-run',
                '--allow-file-access-from-files', '--force-device-scale-factor=1', '--window-size=1600,900',
                f'--screenshot={png}', 'file:///' + html_path.replace('\\', '/')], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
im = Image.open(png).convert('RGB').crop((0, 0, W, H))
im.save(out, 'WEBP', quality=88, method=6)
im.close()
shutil.rmtree(tmp, ignore_errors=True)
print('saved', out, (W, H))
