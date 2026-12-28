"""Generate four SVGs using only archived ninth-round results."""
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
    c=Chart(name.upper() if name!="horizon" else 'LIMEN',title,caption)
    width=600/len(cols)
    for j,key in enumerate(cols):
        x=258+width*j
        c.text(x+width/2,108,key,16,INK,True,'middle')
        for i,label in enumerate(labels):
            y=118+32*i if len(labels)==6 else 131+44*i
            if j==0:
                c.text(32,y+22,label,17)
            color=TEAL if selected(i,j) else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="{width-4}" height="{29 if len(labels)==6 else 36}" fill="{color}"/>')
            c.text(x+width/2,y+22,values[i][j],19,'white' if color==TEAL else INK,True,'middle')
    c.text(32,332,note,17,TEAL,True)
    save(c,name)





def horizon():
    data = read('horizon/cases.csv')
    rows = [next(r for r in data if r['H']==key) for key in ('1','101/100','2','5','501/100','6')]
    grid('horizon','Duas consultas, quantas janelas disponíveis?',
         'Cada linha mostra uma construção que atinge o limite para essa duração.',
         ['Células de X','Janelas','Custo ótimo','Após remoção'],
         ['1 s','1,01 s','2 s','5 s','5,01 s','6 s'],
         [[r['X_cells'],r['necessary'],min(map(int,r['roots'].split())),
           min(map(int,r['removed'].split()))] for r in rows],lambda i,j:j==1,
         'Células de 1 s. O custo é o máximo de limiares indecidíveis no pior ramo.')


def velma():
    data = json.loads((ROOT/'VELMA/summary.json').read_text())['cells']
    grid('VELMA','Quando a ordem do texto diverge da cronologia',
         'Cada célula conta famílias com os dois tempos corretos em oito casos selecionados.',
         ['Original','Permutado','Alterado','Ambos'],['first / last','earliest / latest'],
         [[data[k+'_'+w]['both'] for k in ('00','01','10','11')] for w in ('ordinal','temporal')],
         lambda i,j:i==1,'Alterado indica mudança dos tempos exteriores. Ambos inclui a permutação.')


def limen():
    rows = read('LIMEN/frontier.csv')
    grid('LIMEN','Quando compensa perguntar mais cedo?',
         'Abaixo do preço relativo de empate, a árvore de 29 ramos tem menor custo médio.',
         ['P(BC = 2)','qD','qCD','Empate a/b'],
         ['Uniforme','Evento favorecido','Evento reduzido'],
         [[r[k] for k in ('p','qD','qCD','crossover')] for r in rows],lambda i,j:j==3,
         'As frequências são sintéticas. Os preços a e b referem-se à pergunta inicial e à final.')


def sieve():
    values=[]
    for run in ('first','repeat'):
        rows=read('SIEVE/'+run+'/contrasts.csv')
        for r in rows:
            if r['phase']=='query' and r['clock']=='wall' and r['contrast'] in (
                    'transition150','transition450','evaluation900'):
                values.append([format(float(r[k]),'.3f').replace('.',',')
                               for k in ('min_us','median_us','max_us')])
    grid('SIEVE','Custo adicional de consulta por unidade de trabalho',
         'Tempo decorrido em µs. Oito blocos por execução, com o imediato como referência.',
         ['Mínimo','Mediana','Máximo'],
         [f'{r} · {label}' for r in ('A','B') for label in ('Transição (150)','Transição (450)','Série (900)')],
         values,lambda i,j:j==1,'Por transição em 150 ou 450 séries. Por série com 900 transições no total.')


if __name__ == '__main__':
    horizon()
    limen()
    velma()
    sieve()
