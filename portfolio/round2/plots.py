"""Generate three SVGs using only archived second-round results."""
import json
import csv
from statistics import median
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'plans'))
from figures import Chart, TEAL, INK, ORANGE, LIGHT


def save(chart,folder):
    (ROOT/folder/'result.svg').write_text('\n'.join(chart.parts+['</svg>','']),encoding='utf-8')


def limen():
    ex=json.loads((ROOT/'LIMEN/certificates.json').read_text())['sensitivity']
    c=Chart('LIMEN','A melhor segunda janela muda com a primeira leitura',
            'Exemplo com três intervalos e cinco limiares  ·  Menos indecisões é melhor.')
    c.text(32,119,'Índice da leitura AB',bold=True)
    for j,key in enumerate(sorted(ex['costs']['AB'],key=int)):
        x=260+j*96
        c.text(x+45,119,key,align='middle',bold=True)
        for k,w in enumerate(('C','BC')):
            y=140+k*55
            v=ex['costs']['AB'][key][w]
            color=TEAL if ex['policy'][key]==w else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="90" height="49" fill="{color}"/>')
            c.text(x+45,y+32,v,22,'white' if color==TEAL else INK,True,'middle')
            if not j:
                c.text(32,y+31,'Depois medir '+w,18)
    c.text(32,284,'As células mostram o máximo de limiares indecidíveis. A verde, uma política ótima.',17)
    c.text(32,324,'Decisões garantidas   ·   Adaptativa 4/5   ·   Melhor dupla fixa 3/5',20,TEAL,True)
    save(c,'LIMEN')


def velma():
    c=Chart('VELMA','O mesmo modelo com e sem os instantes identificados',
            'Resposta numérica livre  ·  Qwen2.5 7B  ·  32 séries de oito famílias  ·  Comparação exploratória.')
    data={r['uid']:r for r in json.loads((ROOT/'VELMA/cases.json').read_text())
          if r['order']=='0' and r['mode']=='trace'}
    ends={r['uid']:int(r['raw']) for r in map(json.loads,(ROOT/'VELMA/endpoints.jsonl').read_text().splitlines())}
    assert data.keys()==ends.keys()
    for val in (-30,-15,0,15,30):
        y=208-val*3.1
        c.parts.append(f'<path d="M92 {y}h748" stroke="{INK}" stroke-opacity=".22"/>')
        c.text(78,y+5,val,14,align='end')
    c.text(32,97,'Erro (s)',14)
    for j,key in enumerate(sorted(data)):
        x=104+23.4*j
        a,b=data[key]['error_s'],ends[key]-data[key]['truth']
        u,v=208-3.1*a,208-3.1*b
        c.parts.append(f'<path d="M{x} {u}V{v}" stroke="{INK}" stroke-opacity=".28"/>')
        c.parts.append(f'<circle cx="{x}" cy="{u}" r="4.3" fill="{ORANGE}"/>')
        c.parts.append(f'<rect x="{x-3.5}" y="{v-3.5}" width="7" height="7" fill="{TEAL}"/>')
        if j%4==0:
            c.text(x+35,325,key[:3],14,align='middle')
    c.text(215,97,'●   Série completa   0/32',16,ORANGE,True)
    c.text(510,97,'■   Entrada e saída   32/32',16,TEAL,True)
    save(c,'VELMA')


def sieve():
    with (ROOT/'SIEVE/timing.csv').open() as f:
        d={(r['scenario'],r['method'],int(r['event']),r['rep']):int(r['cum_wall_ns'])
           for r in csv.DictReader(f) if r['event'].isdigit()}
    c=Chart('SIEVE','Quando compensa calcular e ordenar todas as durações?',
            'Primeira execução  ·  Mediana de cinco repetições  ·  Acima de 1, ordenar D foi mais rápido.')
    c.text(32,102,'Limites / D ordenado',16)
    c.text(352,102,'●   Série completa',16,ORANGE,True)
    c.text(602,102,'■   Com atualização',16,TEAL,True)
    def x(i): return 100+23.5*(i-1)
    def y(r): return 296-71*r
    for v in (0,0.5,1,1.5,2,2.5):
        c.parts.append(f'<path d="M100 {y(v)}h682" stroke="{INK}" stroke-opacity="{0.7 if v==1 else 0.16}"/>')
        c.text(86,y(v)+5,str(v).replace(".",","),14,align="end")
    for s,color in [('static',ORANGE),('stream',TEAL)]:
        pts=[]
        for i in range(1,31):
            ratio=median(d[s,'bounds',i,str(r)]/d[s,'sorted',i,str(r)] for r in range(5))
            pts.append(f'{x(i)},{y(ratio)}')
            if i in (1,5,10,15,20,25,30):
                if s=='static':
                    c.text(x(i),315,i,14,align='middle')
                    c.parts.append(f'<circle cx="{x(i)}" cy="{y(ratio)}" r="4" fill="{color}"/>')
                else:
                    c.parts.append(f'<rect x="{x(i)-4}" y="{y(ratio)-4}" width="8" height="8" fill="{color}"/>')
            if i==30:
                c.text(792,y(ratio)+6,f'{ratio:.2f}'.replace(".",","),16,color,True)
        c.parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    c.text(442,337,'Consultas após disponibilização da série completa',15,align="middle")
    save(c,'SIEVE')


if __name__=='__main__':
    limen()
    velma()
    sieve()
