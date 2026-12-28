"""Generate four SVGs using only archived sixth-round results."""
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
    c=Chart(name.upper() if name!="bound" else 'LIMEN',title,caption)
    width=600/len(cols)
    for j,key in enumerate(cols):
        x=258+width*j
        c.text(x+width/2,115,key,17,INK,True,'middle')
        for i,label in enumerate(labels):
            y=131+44*i if len(labels)>2 else 158+63*i
            if j==0:
                c.text(32,y+26,label,17)
            color=TEAL if selected(i,j) else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="{width-4}" height="40" fill="{color}"/>')
            c.text(x+width/2,y+26,values[i][j],19,'white' if color==TEAL else INK,True,'middle')
    c.text(32,332,note,17,TEAL,True)
    save(c,name)



def bound():
    rows=read('bound/tight.csv')
    ms=sorted(set(int(r['m']) for r in rows))
    vals=[[m for m in ms],[1+max(int(r['used']) for r in rows if int(r['m'])==m) for m in ms]]
    assert vals[0]==vals[1]
    grid('bound','Quantas janelas podem ser indispensáveis?',
         'Limiares nos centros de partes iguais da extensão admissível. Origem do sensor conhecida.',
         ms,['Limite superior','Exemplo construído'],vals,lambda i,j:i==1,
         'Cada coluna indica o número de limiares. Só duas janelas são medidas em cada percurso.')


def limen():
    rows=read('LIMEN/regions.csv')
    vals=[[5-int(r[k]) for k in ('known_A','between_A','late_A','hidden_A','between_no_index')]
          for r in rows if r['region'] in ('EM','ER','MR','EMR')]
    grid('LIMEN','A calibração chega a tempo entre as duas consultas',
         'Decisões garantidas em cinco. A última coluna omite o primeiro índice ao escolher a segunda janela.',
         ['Antes','Entre','No fim','Nunca','Entre*'],['E ou M','E ou R','M ou R','E, M ou R'],
         vals,lambda i,j:vals[i][j]==3,
         'A região M exige combinar a origem do sensor com o índice da primeira resposta.')


def sieve():
    vals=[]
    for a,b in [('HYc','HY'),('ISc','IS'),('HYc','ISc'),('HY','IS')]:
        both=[]
        for file in ('summary','repeat_summary'):
            rows=[r for r in read('SIEVE/'+file+'.csv') if r['clock']=='wall' and (r['A'],r['B'])==(a,b)]
            assert len(rows)==36
            both.append({(r['updates'],r['q'],r['pattern']) for r in rows if float(r['delta_ms'])<0})
        vals.append([str(len(s))+' / 36' for s in (*both,both[0]&both[1])])
    grid('SIEVE','Em quantas cargas o primeiro método foi mais rápido?',
         'Medianas das diferenças de tempo em oito pares por carga. HY é híbrido, IS imediato e c indica memória.',
         ['Medição 1','Medição 2','Nas duas'],['HYc contra HY','ISc contra IS','HYc contra ISc','HY contra IS'],
         vals,lambda i,j:j==2,'A última coluna conta as cargas em que a direção da vantagem se repetiu.')


def velma():
    d=json.loads((ROOT/'VELMA/summary.json').read_text())['tasks']
    vals=[[d[k]['correct'] for k in pair] for pair in
          [('entry_index','entry_amplitude'),('last_index','last_amplitude')]]
    grid('VELMA','Recuperar o instante a partir de uma pista',
         'Qwen2.5 7B  ·  64 séries de oito famílias por pergunta. Cada pedido é independente.',
         ['Índice fornecido','Amplitude fornecida'],['Entrada','Última na faixa'],
         [[f'{v} / 64' for v in pair] for pair in vals],lambda i,j:vals[i][j]==max(vals[i]),
         f"Sem pista, o tempo de entrada foi correto em {d['direct']['correct']}/64 séries e o índice em {d['index']['correct']}/64.")


if __name__=='__main__':
    bound()
    limen()
    sieve()
    velma()
