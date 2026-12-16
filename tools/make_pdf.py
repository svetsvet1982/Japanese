#!/usr/bin/env python3
"""시즌별 PDF 생성: python3 tools/make_pdf.py 01 [02 ...]  → pdf/Season01.pdf"""
import re, sys, html, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEASON_TITLES = {1:'消えた担当者',2:'接待の網',3:'海の資源',4:'計画者たち',5:'派閥の部屋',6:'逆の罠',
 7:'南の庭',8:'黒い台帳',9:'ガラスの家',10:'赤い線',11:'青龍会'}
SEASON_KO = {1:'사라진 담당자',2:'접대의 그물망',3:'바다의 자원',4:'기획자들',5:'파벌의 방',6:'역(逆)의 덫',
 7:'남쪽 정원',8:'검은 장부',9:'유리집',10:'붉은 선',11:'세이류카이'}
CSS = """
@page { size: A4; margin: 18mm 15mm 18mm 15mm; }
body { font-family: 'IPAPGothic','IPAGothic','WenQuanYi Zen Hei',sans-serif; font-size: 10pt; color:#111; line-height:1.55; }
.ko, .ko * { font-family: 'WenQuanYi Zen Hei','IPAGothic',sans-serif; }
h1.cover { font-size: 30pt; margin: 70mm 0 6mm; text-align:center; }
.cover-sub { text-align:center; font-size:15pt; color:#444; }
.cover-note { text-align:center; margin-top:40mm; color:#666; font-size:9pt; }
h2.ep { font-size: 15pt; border-bottom: 2px solid #333; padding-bottom:2mm; margin: 0 0 3mm; page-break-before: always; }
.meta { font-size:8.5pt; color:#444; margin-bottom:4mm; }
.scene { background:#eef1f6; padding:1.5mm 3mm; margin:4mm 0 2mm; font-weight:bold; font-size:9.5pt; page-break-after: avoid; }
.turn { display:flex; gap:2.5mm; margin:0 0 1.6mm; page-break-inside: avoid; }
.no { width:8mm; color:#999; font-size:7.5pt; text-align:right; padding-top:1mm; flex:none; }
.sp { width:17mm; font-weight:bold; flex:none; font-size:9.5pt; }
.tx { flex:1; }
.jp { font-size:10pt; }
.kr { font-size:8.8pt; color:#555; }
h3 { font-size:11pt; margin:6mm 0 2mm; }
table { border-collapse:collapse; width:100%; margin:2mm 0; font-size:8.5pt; page-break-inside:auto; }
td, th { border:1px solid #bbb; padding:1mm 2mm; text-align:left; vertical-align:top; }
th { background:#eee; }
ul { margin:1mm 0 3mm 5mm; padding:0; font-size:9pt; }
h2.idx { page-break-before: always; font-size:15pt; border-bottom:2px solid #333; }
.toc li { list-style:none; font-size:10pt; margin:1mm 0; }
"""
def esc(s): return html.escape(s, quote=False)
def table(rows):
    out=['<table>']; first=True
    for r in rows:
        cells=[c.strip() for c in r.strip().strip('|').split('|')]
        if all(re.fullmatch(r':?-{2,}:?',c) for c in cells): continue
        tag='th' if first else 'td'; first=False
        out.append('<tr>'+''.join(f'<{tag}>{esc(c)}</{tag}>' for c in cells)+'</tr>')
    out.append('</table>'); return '\n'.join(out)
def convert(md, in_episode=True):
    lines=md.split('\n'); out=[]; i=0
    while i<len(lines):
        l=lines[i]
        if l.startswith('# '):
            out.append(f'<h2 class="ep">{esc(l[2:])}</h2>')
        elif l.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'): rows.append(lines[i]); i+=1
            if len(rows)>=1 and not re.match(r'\|\s*턴 수',rows[0]) or len(rows)>1:
                out.append(table(rows))
            else:
                cells=[c.strip() for c in rows[0].strip('|').split('|')]
                out.append('<div class="meta ko">'+' ／ '.join(f'{esc(cells[j])}: {esc(cells[j+1])}' for j in range(0,len(cells)-1,2))+'</div>')
            continue
        elif l.startswith('【場面'):
            out.append(f'<div class="scene">{esc(l)}</div>')
        elif re.match(r'^\d{3} ',l):
            m=re.match(r'^(\d{3}) ([^：]+)：(.*?)｜(.*)$',l)
            if m: out.append(f'<div class="turn"><div class="no">{m[1]}</div><div class="sp">{esc(m[2])}</div><div class="tx"><div class="jp">{esc(m[3])}</div><div class="kr ko">{esc(m[4])}</div></div></div>')
            else: out.append(f'<div>{esc(l)}</div>')
        elif l.startswith('## ') or l.startswith('### '):
            out.append(f'<h3 class="ko">{esc(l.lstrip("# "))}</h3>')
        elif l.startswith('- '):
            items=[]
            while i<len(lines) and lines[i].startswith('- '): items.append(lines[i][2:]); i+=1
            out.append('<ul class="ko">'+''.join(f'<li>{esc(x)}</li>' for x in items)+'</ul>'); continue
        elif l.startswith('> ') :
            out.append(f'<div class="meta ko">{esc(l[2:])}</div>')
        elif l.strip() and l.strip()!='---':
            out.append(f'<div class="ko">{esc(l)}</div>')
        i+=1
    return '\n'.join(out)
def build(season):
    n=int(season); d=f'{ROOT}/script/S{season}'
    parts=[f'<h1 class="cover">シーズン{n}『{SEASON_TITLES[n]}』</h1>',
           f'<div class="cover-sub ko">시즌 {n} 『{SEASON_KO[n]}』 · 일본어 대본(원어 + 한국어 번역)</div>',
           '<div class="cover-note ko">정치·첩보 스릴러 낭독 학습 시리즈 · 전부 허구입니다. 등장하는 인물·단체·사건은 실재하지 않습니다.</div>']
    toc=[]
    eps=sorted(glob.glob(f'{d}/ep*.md'))
    for p in eps:
        t=open(p,encoding='utf-8').read()
        toc.append(t.split('\n')[0].lstrip('# '))
    parts.append('<h2 class="idx ko">목차</h2><ul class="toc ko">'+''.join(f'<li>{esc(x)}</li>' for x in toc)+'</ul>')
    for p in eps: parts.append(convert(open(p,encoding='utf-8').read()))
    idx=f'{d}/INDEX.md'
    if os.path.exists(idx):
        parts.append('<h2 class="idx ko">핵심 표현 A–Z 색인</h2>'); parts.append(convert('\n'.join(l for l in open(idx,encoding='utf-8').read().split('\n') if not l.startswith('# '))))
    return f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>Season {n}</title><style>{CSS}</style></head><body>'+'\n'.join(parts)+'</body></html>'
def main(seasons):
    os.makedirs('/tmp/claude-0/s/986363430126/scratchpad/html',exist_ok=True)
    for s in seasons:
        open(f'/tmp/claude-0/s/986363430126/scratchpad/html/S{s}.html','w',encoding='utf-8').write(build(s))
        print('html',s)
if __name__=='__main__':
    main(sys.argv[1:] or [f'{i:02d}' for i in range(1,12)])
