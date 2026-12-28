"""Generate four SVGs using only archived eleventh-round results."""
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
    c=Chart(name.upper() if name!="duration" else 'LIMEN',title,caption)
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





def duration():
    data = read('duration/physical.csv')
    rows = [data[0][key].split() for key in ('first','left','right')]
    assert all([r[key].split() for key in ('first','left','right')]==rows for r in data)
    grid('duration','Três respostas, três continuações indispensáveis',
         'A mesma matriz de indecisões foi obtida em sete durações, de 3,000046 a 5,875 s.',
         ['F','L','R'],['Primeira célula','Central esquerda','Central direita'],
         rows,lambda i,j:rows[i][j]=='1',
         'Apenas uma continuação em cada linha deixa no máximo um limiar indecidível.')


def limen():
    data = read('LIMEN/results.csv')
    rows = []
    for n in range(1,7):
        row=[]
        for mode in ('original','variable','constant'):
            group=[r for r in data if r['n']==str(n) and r['mode']==mode and r['regime']=='hidden']
            assert len({(r['cost'],r['k']) for r in group})==1
            row.append(group[0]['k'])
        rows.append(row)
    grid('LIMEN','Passos de grelha e tolerância à calibração',
         'O erro comum varia de −¼ a +¼ de passo. A origem efetiva permanece oculta.',
         ['Original','Nós variáveis','Nós constantes'],
         [f'n = {n} · {n+2} limiares' for n in range(1,7)],rows,lambda i,j:j==1,
         'A construção original perde a garantia. As duas adaptações preservam todas as janelas.')


def velma():
    data = json.loads((ROOT/'VELMA/summary.json').read_text())['cells']
    rows = []
    for pos in ('3','4'):
        for role in ('relevant','irrelevant'):
            slot = pos if role=='relevant' else str(7-int(pos))
            baseline = data['control']['by_slot'][slot]['both']
            after = data[role]['by_slot'][slot]['both']
            rows.append([baseline,after,format(after-baseline,'+d')])
    grid('VELMA','A perda de acertos depende das posições trocadas',
         'Pares com ambos os tempos corretos em oito famílias. Cada troca desloca duas posições.',
         ['Cronologia','Após troca','Diferença'],
         ['3 e 5 · alvo trocado','3 e 5 · outro alvo','4 e 6 · alvo trocado','4 e 6 · outro alvo'],
         rows,lambda i,j:j==1 and i%2==0,
         'Em cada bloco, a lista é idêntica nas duas perguntas. Muda a amplitude consultada.')


def sieve():
    names=['original','ascending','descending','early','late','shuffle']
    rows=[[] for _ in names]
    for run in ('first','repeat'):
        data=read('SIEVE/'+run+'/summary.csv')
        for i,name in enumerate(names):
            r,=[r for r in data if r['name']==name and r['clock']=='wall' and r['q']=='90' and r['pair']=='AS']
            rows[i].append(format(float(r['total']),'+.3f').replace('.',','))
    grid('SIEVE','Tempo total após 90 pedidos',
         'Medianas das diferenças emparelhadas de tempo decorrido em ms, incluindo a construção.',
         ['Execução 1','Execução 2'],
         ['Original','Crescente','Decrescente','Antecipada','Tardia','Aleatória'],
         rows,lambda i,j:rows[i][j].startswith('-'),
         'Alternância menos índice imediato. Apenas um valor favorece a alternância.')


if __name__ == '__main__':
    duration()
    limen()
    velma()
    sieve()
