"""Generate four SVGs using only archived tenth-round results."""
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
    c=Chart(name.upper() if name!="joint" else 'LIMEN',title,caption)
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





def joint():
    data = read('joint/central.csv')
    rows = []
    for u in ('3','4','5'):
        for small in (True,False):
            group = [r for r in data if r['unit']==u and
                     (int(r['Z'])<=max(int(r['boundary']),int(r['W'])-int(r['boundary'])))==small]
            rows.append([len(group),sum(int(r['pairs']) for r in group),sum(int(r['both']) for r in group)])
    grid('joint','Quando são necessárias duas continuações distintas?',
         'D é a maior distância da fronteira central aos extremos de X. Z é a extensão exterior.',
         ['Configurações','Pares ativos','Dois lados'],
         [f'Passo {u} · {cond}' for u in (3,4,5) for cond in ('Z ≤ D','Z > D')],
         rows,lambda i,j:j==2,'Dois lados conta pares com uma opção exclusiva à esquerda e outra à direita.')


def limen():
    data = read('LIMEN/cases.csv')
    rows = []
    for n in range(1,7):
        row = []
        for v in ('aligned','all','nodes'):
            group = [r for r in data if r['n']==str(n) and r['variant']==v and r['survives']=='1']
            row.append(min(int(r['k']) for r in group))
        rows.append(row)
    grid('LIMEN','Primeira grelha que preserva todas as janelas',
         'Menor k observado entre as grelhas testadas. A resolução dos tempos é 1/(dk) s.',
         ['Alinhada','Tudo arredondado','Só instantes'],
         [f'n = {n} · {n+2} limiares' for n in range(1,7)],rows,lambda i,j:j==0,
         'Só instantes conserva a origem e os limiares contínuos. H = n − 1 + 1/d.')


def velma():
    data = json.loads((ROOT/'VELMA/summary.json').read_text())['cells']
    grid('VELMA','Trocar os alvos ou os registos exteriores?',
         'Cada linha contém 16 pares de pedidos nas mesmas oito famílias de desenvolvimento.',
         ['Primeiro','Último','Ambos','Invertidos'],
         ['Ordem cronológica','Só exteriores','Só alvos','Ambas as trocas'],
         [[data[k][s] for s in ('early_hit','late_hit','both')]+[data[k]['patterns'].get('reversed',0)]
          for k in ('C','E','T','TE')],lambda i,j:j==2,
         'Invertidos indica que cada pergunta recebeu o tempo correto da outra.')


def sieve():
    rows = []
    for run in ('first','repeat'):
        data = read('SIEVE/'+run+'/isolated.csv')
        for lower in ('1','10','100'):
            group = {r['pair']:r for r in data if r['clock']=='wall' and r['lower']==lower}
            rows.append([group['MI']['n']]+[format(float(group[k]['delta_us']),'.2f').replace('.',',')
                                                for k in ('MI','TI')])
    grid('SIEVE','Tempo de manutenção face à inserção individual',
         'Medianas em µs por lote. Valores negativos indicam menor tempo do que a inserção individual.',
         ['Lotes','Fusão explícita','Reordenação'],
         [f'{r} · {label} entradas' for r in ('A','B') for label in ('1–9','10–99','≥100')],
         rows,lambda i,j:j==2 and i%3==2,
         'A e B repetem as mesmas sequências. O tempo total inclui também construção e consultas.')


if __name__ == '__main__':
    joint()
    limen()
    velma()
    sieve()
