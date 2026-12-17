"""Generate the README graphic from the exact witnesses and paired decisions."""
import sys,json
from pathlib import Path
from fractions import Fraction as Q
here=Path(__file__).parent
sys.path[:0]=[str(here/'P6/Final'),str(here/'P6/Lab')]
from frontier.__main__ import solve
load=lambda f:json.loads((here/'P6/Final'/f).read_text())
req=load('examples/duration.json')
w=solve(req)['continuous']['witnesses']
tr=req['record']['trace']
a=load('results/comparison.json')['arms']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title desc"><title id="title">TraceCheck · Seven readings, two possible durations</title><desc id="desc">Two admissible paths yield six and sixteen seconds. Rule hits in menu A are 59 for Qwen 0.5B and 140 for 7B. E5 with Ridge yields 217 and lexical rules 225 without a menu.</desc><rect width="1200" height="630" rx="18" fill="#f3f5ef"/>']
ink='#12383e';green='#00725e';ochre='#a34721'
def text(x,y,s,size=21,color=ink,bold=400):
    svg.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-weight="{bold}" font-size="{size}" fill="{color}">{s}</text>')
def rect(x,y,width,height,color):
    svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{color}"/>')
text(48,55,'TRACECHECK     /     SCIENTIFIC AI ENGINEERING',19,green,700)
text(938,55,'Renato Socodato',22)
text(47,124,'What can seven readings tell us?',50,ink,700)
text(49,169,'Time inside a closed band depends on what happens between observations.',26)
rect(49,204,537,320,'#fff');rect(612,204,538,320,'#fff')
for i,name in enumerate(['support','refute']):
    x0=49+563*i
    color=[green,ochre][i]
    p=w[name]
    text(x0+24,251,p['duration']+' seconds in the band',30,color,700)
    x=lambda t: x0+49+(float(Q(t))-1)*24
    y=lambda v: 443-float(Q(v))*20
    rect(x(1),y(6),456,60,'#d7ece3')
    for k in [3,6]:text(x0+20,y(k)+6,k,17)
    coords=' '.join(f'{x(t):.3f},{y(v):.3f}' for t,v in p['path'])
    svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="4" stroke-linejoin="round"/>')
    for t,v in zip(tr['time'],tr['signal']):
        svg.append(f'<circle cx="{x(t)}" cy="{y(v)}" r="6.5" stroke="white" stroke-width="1.5" fill="{ink}"/>')
        text(x(t)-10,467,str(t),17)
    text(x0+208,502,'Time (seconds)',18)
text(48,569,'Same samples  •  Band [3, 6]  •  Maximum speed 2 units/s  •  Both paths spend 5 seconds strictly inside.',21)
text(48,604,f"Rule selection   /   Qwen 0.5B (A) {a['A']['mode']}/320   ·   7B (A) {a['LA']['mode']}/320   ·   E5 + Ridge {a['ridge']['mode']}/320   ·   Lexical {a['lex']['mode']}/320",21,green,700)
svg.append('</svg>')
(here/'TraceCheck.svg').write_text('\n'.join(svg)+'\n')
