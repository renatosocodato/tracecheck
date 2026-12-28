"""Generate four SVGs using only archived seventh-round results."""
import json
import csv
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


def grid(name,title,caption,cols,labels,values,selected,note):
    c=Chart(name.upper() if name!="irregular" else 'LIMEN',title,caption)
    width=600/len(cols)
    for j,key in enumerate(cols):
        x=258+width*j
        c.text(x+width/2,108,key,16,INK,True,'middle')
        for i,label in enumerate(labels):
            y=120+38*i if len(labels)==5 else 131+44*i
            if j==0:
                c.text(32,y+26,label,17)
            color=TEAL if selected(i,j) else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="{width-4}" height="36" fill="{color}"/>')
            c.text(x+width/2,y+26,values[i][j],19,'white' if color==TEAL else INK,True,'middle')
    c.text(32,332,note,17,TEAL,True)
    save(c,name)




def irregular():
    data=json.loads((ROOT/'irregular/certificate.json').read_text())['costs']['ABCDE']
    cols=list(data['0'])
    vals=[[data[str(i)][k] for k in cols] for i in range(1,6)]
    grid('irregular','Cinco respostas exigem cinco continuações diferentes',
         'Pior número de indecisões. Para o índice inicial zero, qualquer continuação deixa uma.',
         cols,[f'Índice de ABCDE = {i}' for i in range(1,6)],vals,lambda i,j:vals[i][j]==1,
         'Cada escolha a verde é indispensável para garantir quatro das cinco decisões.')


def limen():
    rows=read('LIMEN/results.csv')
    vals=[]
    for region in ('EM','ER','MR','EMR'):
        vals.append([5-int(r[key]) for r in rows if r['region']==region
                     for key in ('global_cut','index_cut')])
    grid('LIMEN','Quando basta um bit de calibração?',
         'Decisões garantidas em cinco. “Final” indica que a origem exata é revelada após a segunda consulta.',
         ['Global','Por índice','Global + final','Por índice + final'],
         ['E ou M','E ou R','M ou R','E, M ou R'],vals,lambda i,j:vals[i][j]==3,
         'Nas três regiões reunidas, só o corte por índice com revelação final recupera a terceira decisão.')


def sieve():
    c=Chart('SIEVE','Quando compensa construir o índice imediato?',
            'Ciclo de 30 tolerâncias sem atualizações. Mediana de oito diferenças emparelhadas por pedido.')
    c.text(32,103,'Tempo acumulado do híbrido menos o do imediato (ms)',16)
    for k in (-6,-4,-2,0,2,4):
        y=177-k*14
        c.parts.append(f'<path d="M75 {y}h770" stroke="{INK if k==0 else LIGHT}"/>')
        c.text(62,y+4,k,14,align='end')
    for n in (1,9,21,30,45,60,75,90):
        c.text(75+(n-1)*8.65,286,n,15,align='middle')
    for i,filename in enumerate(('curves','repeat_curves')):
        rows=[r for r in read('SIEVE/'+filename+'.csv') if r['updates']=='0'
              and r['clock']=='wall' and r['pattern']=='cycle30']
        assert len(rows)==90
        values=[float(r['total']) for r in rows]
        crossing=2+max(j for j,v in enumerate(values) if v<=0)
        color=(TEAL,ORANGE)[i]
        coords=' '.join(f'{75+j*8.65:.2f},{177-v*14:.2f}' for j,v in enumerate(values))
        c.parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"/>')
        c.text(64+405*i,328,f'Medição {i+1} · imediato à frente desde o pedido {crossing}',16,color,True)
    save(c,'SIEVE')


def velma():
    d=json.loads((ROOT/'VELMA/summary.json').read_text())['tasks']
    vals=[[d[k][layout]['by_count'][count]['correct'] for layout in ('lists','pairs')
           for count in ('2','3')] for k in ('entry_amplitude','entry_index','direct','last_amplitude')]
    grid('VELMA','O formato da série muda a recuperação do instante?',
         'Acertos em 16 casos por célula. Os números 2 e 3 indicam quantas leituras ficaram na faixa.',
         ['Listas · 2','Listas · 3','Pares · 2','Pares · 3'],
         ['Entrada por amplitude','Entrada por índice','Entrada sem pista','Última por amplitude'],
         [[f'{v}/16' for v in r] for r in vals],lambda i,j:vals[i][j]==max(vals[i]),
         'A verde, a maior contagem por pergunta, incluindo empates. Qwen2.5 7B em oito famílias.')


if __name__=='__main__':
    irregular()
    limen()
    sieve()
    velma()
