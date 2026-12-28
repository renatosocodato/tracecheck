"""Generate four SVGs using only archived twelfth-round results."""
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
            y=118+32*i if len(labels)>=5 else 131+44*i
            if j==0:
                c.text(32,y+22,label,17)
            color=TEAL if selected(i,j) else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="{width-4}" height="{29 if len(labels)>=5 else 36}" fill="{color}"/>')
            c.text(x+width/2,y+22,values[i][j],19,'white' if color==TEAL else INK,True,'middle')
    c.text(32,332,note,17,TEAL,True)
    save(c,name)





def duration():
    data = read('duration/physical.csv')
    keys = ('first','left','right','last')
    rows = [data[0][key].split() for key in keys]
    assert all([r[key].split() for key in keys]==rows for r in data)
    grid('duration','Quatro fases para quatro respostas de X',
         'Máximo de limiares indecidíveis em cada ramo. A mesma matriz apareceu nas oito escalas.',
         ['Fase 1','Fase 8','Fase 6','Fase 12'],
         ['Primeira célula','Central esquerda','Central direita','Última célula'],
         rows,lambda i,j:rows[i][j]=='1',
         'Cada linha admite uma única segunda janela que preserva o custo ótimo.')


def limen():
    data = read('LIMEN/policies.csv')
    rows = []
    for n in range(2,7):
        group = [r for r in data if r['n']==str(n) and r['mode']=='control']
        assert len({(r['free_known'],r['free_hidden'],r['size_known']) for r in group})==1
        rows.append([group[0][k] for k in ('m','size_known','free_known','free_hidden')])
    grid('LIMEN','Quando revelar a origem permite mudar de janela',
         'O custo é o máximo de limiares indecidíveis. O catálogo é escolhido antes da calibração.',
         ['Limiares','Janelas¹','Revelada','Oculta'],
         [f'n = {n}' for n in range(2,7)],rows,lambda i,j:j==2,
         '¹ Mínimo com origem revelada. Este controlo usa n + 1 limiares em vez de n + 2.')


def velma():
    data = json.loads((ROOT/'VELMA/summary.json').read_text())['cells']
    rows=[]
    for k in ('A3','A4','B3','B4'):
        r=data[k]
        rows.append([f"{r['rc']} → {r['ri']}", f"{r['ic']} → {r['ii']}",
                     f"{(r['ri']-r['rc']-r['ii']+r['ic'])*12.5:+.1f}".replace('.',',')])
    grid('VELMA','Trocar a amplitude de lugar altera o efeito?',
         'A diferença compara a mudança no alvo trocado com a mudança no outro, em pontos percentuais.',
         ['Alvo trocado','Outro alvo','Diferença'],
         ['A · posições 3 e 5','A · posições 4 e 6','B · posições 3 e 5','B · posições 4 e 6'],
         rows,lambda i,j:j==2,
         'Acertos conjuntos em oito famílias, antes e depois de inverter os dois registos.')


def sieve():
    names=['original','ascending','descending','early','late','shuffle']
    rows=[[] for _ in names]
    for run in ('first','repeat'):
        data=read('SIEVE/'+run+'/summary.csv')
        for pair in ('BA','BS'):
            for i,name in enumerate(names):
                r,=[r for r in data if r['name']==name and r['clock']=='wall' and r['q']=='90' and r['pair']==pair]
                rows[i].append(format(float(r['total']),'+.3f').replace('.',','))
    grid('SIEVE','Tempo total com sondagem após 90 pedidos',
         'Diferenças medianas emparelhadas em ms, incluindo construção e decisão. Negativo favorece B.',
         ['B − A · 1','B − S · 1','B − A · 2','B − S · 2'],
         ['Original','Crescente','Decrescente','Antecipada','Tardia','Aleatória'],
         rows,lambda i,j:rows[i][j].startswith('-'),
         'B usa uma amostra do lote, A usa os tamanhos e S constrói o índice imediato.')


if __name__ == '__main__':
    duration()
    limen()
    velma()
    sieve()
