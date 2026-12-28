"""Generate four SVGs using only archived fourth-round results."""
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


def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def trios():
    case=next(r for r in json.loads((ROOT/'trios/certificates.json').read_text())['grid']
              if r['trial']==15563)
    c=Chart('LIMEN','Três respostas exigem três continuações diferentes',
            'Pior número de limiares indecidíveis em cinco. A verde, as escolhas indispensáveis.')
    c.text(32,117,'Leitura de ABC',bold=True)
    for j,(index,row) in enumerate(case['costs']['ABC'].items()):
        x=200+j*108
        c.text(x+50,117,index,bold=True,align='middle')
        for i,w in enumerate(('CD','BCD','E')):
            y=132+i*51
            if not j:
                c.text(32,y+30,'Depois '+w)
            win=row[w]==2 and list(row.values()).count(2)==1
            color=TEAL if win else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="100" height="45" fill="{color}"/>')
            c.text(x+50,y+30,row[w],21,'white' if win else INK,True,'middle')
    c.text(32,321,'Qualquer remoção reduz a garantia de três para duas decisões.',20,TEAL,True)
    save(c,'trios')


def limen():
    c=Chart('LIMEN','A origem da quantização delimita o ganho adaptativo',
            'Dois exemplos com limiares fixos. Círculo cheio inclui a fronteira e círculo aberto exclui-a.')
    rows=read('LIMEN/phase.csv')
    c.text(32,112,'Origem (s)',bold=True)
    for t in (0,0.25,0.5,0.75,1):
        x=215+t*620
        c.text(x,112,str(t).replace('.',','),align='middle')
        c.parts.append(f'<path d="M{x} 124v170" stroke="{LIGHT}" stroke-width="2"/>')
    for j,g in enumerate(('3','4')):
        y=160+95*j
        r=[v for v in rows if v['gaps']==g and v['gain']=='1']
        a=min(int(v['phase_tick']) for v in r)
        b=min(int(v['phase_tick']) for v in rows if v['gaps']==g and v['kind']=='point'
              and int(v['phase_tick'])>a and v['gain']=='0')
        assert any(int(v['phase_tick'])==a and v['kind']=='point' for v in r)
        x,z=[215+620*u/480 for u in (a,b)]
        c.text(32,y+6,g+' intervalos',18)
        c.parts.append(f'<path d="M215 {y}h620" stroke="{LIGHT}" stroke-width="8"/>')
        c.parts.append(f'<path d="M{x} {y}H{z}" stroke="{TEAL}" stroke-width="10"/>')
        for pos,color in ((x,TEAL),(z,'white')):
            c.parts.append(f'<circle cx="{pos}" cy="{y}" r="7" stroke="{TEAL}" stroke-width="3" fill="{color}"/>')
        c.text((x+z)/2,y+39,f'[{a/480:g}, {b/480:g}) s'.replace(', ',' – ').replace('.',','),18,TEAL,True,'middle')
    save(c,'LIMEN')


def sieve():
    c=Chart('SIEVE','O índice híbrido ganha sobretudo ao cálculo diferido',
            'Pares em que o híbrido foi mais rápido aos 30 pedidos. Duas medições nos mesmos sinais.')
    for j,source in enumerate(('timing','repeat')):
        data=read('SIEVE/'+source+'.csv')
        times={(r['scenario'],r['order'],r['rep'],r['method']):int(r['cum_wall_ns'])
               for r in data if r['event']=='30'}
        for i,(m,label) in enumerate(zip(('DS','DB','IS'),('Diferido ordenado','Diferido por grupos','Imediato ordenado'))):
            ids=[k[:3] for k in times if k[-1]==m]
            assert len(ids)==48
            count=sum(times[*k,'HY']<times[*k,m] for k in ids)
            y=108+i*73+j*26
            color=(TEAL,INK)[j]
            if j==0:
                c.text(32,y+28,label,18)
            c.parts.append(f'<rect x="260" y="{y}" width="{count*11}" height="20" fill="{color}"/>')
            c.text(274+count*11,y+16,f'{count}/48',17,color,True)
    c.text(260,331,'Primeira medição',16,TEAL,True)
    c.text(488,331,'Segunda medição',16,INK,True)
    save(c,'SIEVE')


def velma():
    c=Chart('VELMA','O modelo identificou melhor a saída do que a entrada',
            'Qwen2.5 7B  ·  32 séries por condição  ·  Cada pergunta foi feita em separado.')
    rows=json.loads((ROOT/'VELMA/summary.json').read_text())['conditions']
    for i,(arm,label) in enumerate(zip(('neutral','marked','explicit'),
                                       ('Neutro','Destaque genérico','Entrada e saída'))):
        y=128+i*53
        c.text(32,y+30,label,18)
        for j,(task,name) in enumerate(zip(('entry','exit','duration'),('Entrada','Saída','Duração'))):
            x=268+195*j
            if not i:
                c.text(x+90,115,name,bold=True,align='middle')
            n=rows[arm+'_'+task]['correct']
            c.parts.append(f'<rect x="{x}" y="{y}" width="180" height="45" fill="{LIGHT}"/>')
            c.parts.append(f'<rect x="{x}" y="{y+39}" width="{180*n/32}" height="6" fill="{TEAL}"/>')
            c.text(x+90,y+27,str(n)+' / 32',20,INK,True,'middle')
    value=rows['neutral_subtraction']['correct']
    c.text(32,320,f'Com a subtração escrita na pergunta, acertou {value}/32 na presença da lista completa.',18,TEAL,True)
    save(c,'VELMA')


if __name__=='__main__':
    velma()
    limen()
    trios()
    sieve()
