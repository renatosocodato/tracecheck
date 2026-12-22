"""Generate three SVGs using only archived third-round results."""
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


def velma():
    c=Chart('VELMA','Destacar os dois instantes não resolveu a tarefa',
            'Qwen2.5 7B  ·  32 séries de oito famílias por condição  ·  Mesmo comprimento em cada série.')
    arms=json.loads((ROOT/'VELMA/summary.json').read_text())['arms']
    c.text(240,116,'Erro absoluto médio (s)',bold=True)
    c.text(752,116,'Acertos',bold=True)
    for i,(key,label) in enumerate(zip(('neutral','target','early','late','inner'),
            ('Neutro','Entrada e saída','Antes','Depois','Interior'))):
        r=arms[key]
        y=150+41*i
        c.text(32,y,label)
        w=r['mae_s']*25
        color=TEAL if key=='target' else INK
        c.parts.append(f'<rect x="240" y="{y-16}" width="{w}" height="19" fill="{color}"/>')
        c.text(252+w,y,f"{r['mae_s']:.3f}".replace('.',','),17,color,True)
        c.text(756,y,f"{r['correct']} / {r['n']}")
    save(c,'VELMA')


def limen():
    c=Chart('LIMEN','A fronteira da vantagem muda entre os dois exemplos',
            'Verde indica uma decisão adicional. Cada coluna desloca apenas o quarto limiar.')
    with (ROOT/'LIMEN/replay.csv').open() as f:
        rows=list(csv.DictReader(f))
    c.text(32,119,'Deslocamento',bold=True)
    for j,label in enumerate(('−0,1 s','0 s','+0,1 s')):
        x=254+j*200
        c.text(x+94,119,label,bold=True,align='middle')
        for i,k in enumerate(('3','4')):
            y=137+65*i
            r,=[r for r in rows if r['gaps']==k and r['changes_in_tenths']==f'0 0 0 {j-1} 0']
            win=int(r['gain'])
            if not j:
                c.text(32,y+35,k+' intervalos',19)
            color=TEAL if win else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="188" height="56" fill="{color}"/>')
            c.text(x+94,y+35,'+1 decisão' if win else 'Empate',19,'white' if win else INK,True,'middle')
    c.text(32,300,'Com três intervalos, qualquer pequeno aumento isolado elimina a vantagem.',18)
    c.text(32,328,'Com quatro, a perda ocorre ao baixar o quarto limiar de 5,05 para 5,00 s.',18)
    save(c,'LIMEN')


def sieve():
    c=Chart('SIEVE','Ordenar reduziu o tempo com cálculo diferido',
            'Tempo de parede aos 30 pedidos  ·  6 condições × 5 repetições técnicas  ·  Mesmas 1 200 séries.')
    c.text(32,114,'Comparação',bold=True)
    c.text(362,114,'Pares mais rápidos em cada medição',bold=True)
    for j,name in enumerate(('contrasts','repeat_contrasts')):
        with (ROOT/'SIEVE'/f'{name}.csv').open() as f:
            rows=[r for r in csv.DictReader(f) if r['q']=='30' and r['clock']=='wall']
        assert len(rows)==30
        for i,(key,label) in enumerate(zip(('sort_D','sort_I','defer_S'),
                ('Ordenar com cálculo diferido','Ordenar com cálculo imediato','Calcular logo com ordenação'))):
            n=sum(int(r[key])>0 for r in rows)
            y=135+i*64+j*24
            if not j:
                c.text(32,y+26,label)
            color=(TEAL,INK)[j]
            c.parts.append(f'<rect x="362" y="{y}" width="{12*n}" height="18" fill="{color}"/>')
            c.text(735,y+15,f'{n}/30',16,color,True)
    c.text(362,335,'Primeira medição',16,TEAL,True)
    c.text(580,335,'Segunda medição',16,INK,True)
    save(c,'SIEVE')


if __name__=='__main__':
    velma()
    limen()
    sieve()
