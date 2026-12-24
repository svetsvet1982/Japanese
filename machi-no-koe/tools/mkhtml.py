"""PDF용 HTML 생성: python3 tools/mkhtml.py [부 번호 ...] → pdf/_partN.html"""
import subprocess, html, re, sys, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'pdf'); os.makedirs(OUT, exist_ok=True)
CSS = """
@page { size: A4; margin: 16mm 15mm 18mm 15mm; }
body { font-family: 'IPAGothic', 'Noto Sans CJK JP', 'WenQuanYi Zen Hei', sans-serif; font-size: 10.5pt; line-height: 1.65; color: #111; }
h1 { font-size: 17pt; border-bottom: 2px solid #333; padding-bottom: 4px; margin-top: 0; }
h2 { font-size: 13pt; margin-top: 18px; border-left: 5px solid #555; padding-left: 8px; }
h3 { font-size: 11.5pt; margin-top: 14px; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9.5pt; }
th, td { border: 1px solid #999; padding: 3px 6px; vertical-align: top; }
th { background: #eee; } tr { page-break-inside: avoid; }
blockquote { border-left: 3px solid #bbb; margin: 8px 0; padding: 2px 10px; color: #444; }
p { margin: 3px 0; } hr { border: none; border-top: 1px solid #ccc; margin: 12px 0; }
.ep { page-break-before: always; }
.ep > table:first-of-type td:first-child, .ep > table:first-of-type th:first-child { white-space: nowrap; width: 5.5em; }
.cover { text-align: center; padding-top: 70mm; }
.cover .t1 { font-size: 26pt; font-weight: bold; } .cover .t2 { font-size: 14pt; margin-top: 10px; } .cover .t3 { font-size: 18pt; margin-top: 30px; }
.toc { page-break-before: always; } .toc li { margin: 4px 0; font-size: 11pt; }
"""
def md2html(md):
    return subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html'], input=md, capture_output=True, text=True, check=True).stdout
def part_html(n):
    titles, bodies = [], []
    for f in sorted(glob.glob(f'{ROOT}/script/part{n}/ep*.md')):
        md = open(f, encoding='utf-8').read()
        md = re.sub(r'(?m)^(\d{3} .+)$', r'\1\n', md)
        md = re.sub(r'(?m)^(【.+】)$', r'\n**\1**\n', md)
        titles.append(md.splitlines()[0].lstrip('# ').strip())
        bodies.append(f'<section class="ep">{md2html(md)}</section>')
    pt = re.sub(r'\s*第\d+話.*$', '', titles[0])
    toc = '<div class="toc"><h2>目次</h2><ol>' + ''.join(f'<li>{html.escape(t)}</li>' for t in titles) + '</ol></div>'
    cover = f'<div class="cover"><div class="t1">まちの声</div><div class="t2">―砂町から永田町へ―</div><div class="t3">{html.escape(pt)}</div></div>'
    return f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{cover}{toc}{"".join(bodies)}</body></html>'
for n in [int(a) for a in sys.argv[1:]] or range(1, 10):
    open(os.path.join(OUT, f'_part{n}.html'), 'w', encoding='utf-8').write(part_html(n)); print('html', n)
