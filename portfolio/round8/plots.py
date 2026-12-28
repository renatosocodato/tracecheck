"""Generate four SVGs using only archived eighth-round results."""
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
    c=Chart(name.upper() if name!="limit" else 'LIMEN',title,caption)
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





def limit():
    data=[r for r in read('limit/private.csv') if r['m']=='6']
    vals=[['✓' if k=='1' else '·' for k in r['feasible'].split()] for r in data]
    grid('limit','Seis limiares podem exigir sete opções',
         'Índices após subtrair os mínimos. As opções a verde garantem pelo menos cinco decisões.',
         [f'Y{j}' for j in range(1,7)],['Índice de X = '+r['index'] for r in data],
         vals,lambda i,j:vals[i][j]=='✓',
         'A política começa por X. Cada uma destas seis leituras exige uma continuação diferente.')


def limen():
    rows=read('LIMEN/results.csv')
    vals=[[5-int(r['undecided']) for r in rows if r['region']==key] for key in ('EM','ER','MR','EMR')]
    grid('LIMEN','Quando o segundo corte tem de mudar',
         'Decisões garantidas em cinco. A primeira comparação pode depender do primeiro índice.',
         ['Fixo','Por índice','Por histórico','Por ramo'],['E ou M','E ou R','M ou R','E, M ou R'],
         vals,lambda i,j:vals[i][j]==3,
         'Com as três regiões reunidas, basta adaptar o segundo corte ao primeiro índice.')


def sieve():
    def subset(f):
        return {r['order']:r for r in read('SIEVE/'+f+'.csv') if r['updates']=='0'
                and r['mode']=='cycles' and r['q']=='6' and r.get('clock','wall')=='wall'}
    work=subset('work')
    runs=[subset(f) for f in ('curves','repeat_curves')]
    vals=[[work[k]['unique_ids'],work[k]['integrated']]+
          [f"{float(r[k]['query']):.2f}".replace('.',',') for r in runs] for k in work]
    grid('SIEVE','Seis pedidos distintos podem exigir trabalho diferente',
         'Tempo de consulta do híbrido menos o do imediato. Séries completas, sem atualizações.',
         ['Séries resolvidas','Transições','1.ª medição (ms)','2.ª medição (ms)'],
         ['Original','Crescente','Decrescente','Aleatória','Antecipada','Tardia'],
         vals,lambda i,j:i>=4,
         'As duas sequências a verde antecipam ou atrasam a primeira avaliação exata de cada série.')


def velma():
    d=json.loads((ROOT/'VELMA/summary.json').read_text())['cells']
    keys=['time_first_near','time_first_far','signal_first_near','signal_first_far']
    vals=[[d[k][v] for v in ('matched','repeat','first','last')] for k in keys]
    grid('VELMA','Uma amplitude, dois instantes possíveis',
         'Acertos em 16 casos. As duas primeiras colunas exigem acertar ambos os pedidos.',
         ['Valor único','Repetido','Primeira','Última'],
         ['Tempo antes · perto','Tempo antes · longe','Sinal antes · perto','Sinal antes · longe'],
         vals,lambda i,j:j==1,
         'A verde, pares de respostas corretas quando a amplitude aparece duas vezes.')


if __name__=='__main__':
    limit()
    limen()
    sieve()
    velma()
