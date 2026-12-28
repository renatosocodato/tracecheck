"""Generate four SVGs using only archived fifth-round results."""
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
    c=Chart(name.upper() if name!='options' else 'LIMEN',title,caption)
    width=600/len(cols)
    for j,key in enumerate(cols):
        x=258+width*j
        c.text(x+width/2,115,key,17,INK,True,'middle')
        for i,label in enumerate(labels):
            y=131+44*i
            if j==0:
                c.text(32,y+26,label,17)
            color=TEAL if selected(i,j) else LIGHT
            c.parts.append(f'<rect x="{x}" y="{y}" width="{width-4}" height="40" fill="{color}"/>')
            c.text(x+width/2,y+26,values[i][j],19,'white' if color==TEAL else INK,True,'middle')
    c.text(32,332,note,17,TEAL,True)
    save(c,name)


def options():
    d=json.loads((ROOT/'options/example.json').read_text())['costs']['A']
    cols=['B','BC','BCD','BCDE']
    vals=[[d[str(i)][k] for k in cols] for i in range(4)]
    grid('options','Cada leitura de A exige uma continuação diferente',
         'Custo máximo em indecisões. Nas leituras periféricas −1 e 4, qualquer opção tem custo um.',
         cols,[f'Índice de A igual a {i}' for i in range(4)],vals,lambda i,j:vals[i][j]==1,
         'Para garantir quatro decisões em cinco, a política precisa de A e das quatro opções a verde.')


def limen():
    keys=[('intervals',0,79),('intervals',36,41),('two_strata',20,64),('intervals',20,64)]
    vals=[]
    for src,a,b in keys:
        r,=[r for r in read('LIMEN/'+src+'.csv') if (r['gaps'],int(r['first']),int(r['last']))==('4',a,b)]
        vals.append([5-int(r[k+'_A']) for k in ('known','late','hidden')])
    grid('LIMEN','Quando é preciso conhecer a origem do sensor?',
         'Decisões garantidas em cinco no exemplo de quatro intervalos. Origens em segundos.',
         ['Antes de medir','Após medir','Nunca'],['Todo o período','[0,45 a 0,525)','0,25 ou 0,80','[0,25 a 0,80]'],
         vals,lambda i,j:vals[i][j]==3,
         'Se só duas origens forem possíveis, saber qual delas antes da consulta pode mudar a escolha.')


def sieve():
    vals=[]
    for updates,cycle in [(0,1),(0,30),(5,1),(5,30)]:
        pair=[]
        for file in ('summary','repeat_summary'):
            r,=[r for r in read('SIEVE/'+file+'.csv') if r['clock']=='wall' and
                (int(r['updates']),int(r['q']),int(r['cycle']))==(updates,30,cycle)]
            pair.append(float(r['delta_ms']))
        vals.append(pair)
    grid('SIEVE','O custo relativo muda com a sequência de pedidos',
         '30 pedidos em 1 200 séries. Medianas emparelhadas de oito repetições por medição.',
         ['Medição 1 (ms)','Medição 2 (ms)'],
         ['0 atualizações · fixa','0 atualizações · distintas','5 atualizações · fixa','5 atualizações · distintas'],
         [[f'{v:+.2f}'.replace('.',',') for v in pair] for pair in vals],lambda i,j:vals[i][j]<0,
         'Tempo do híbrido menos o do imediato. A verde, diferenças medianas favoráveis ao híbrido.')


def velma():
    d=json.loads((ROOT/'VELMA/summary.json').read_text())['groups']
    vals=[]
    for k in ('entry_index','entry_time','exit_index','exit_time'):
        v=d[k]['discriminating']
        vals.append([v['fourth'],v['last_in'],v['n']-v['fourth']-v['last_in']])
    grid('VELMA','Quando a última leitura na faixa sai da quarta posição',
         '64 séries por pergunta. As outras 32 tinham a última leitura na faixa na quarta posição.',
         ['Quarta posição','Última na faixa','Outras respostas'],
         ['Entrada · índice','Entrada · tempo','Saída · índice','Saída · tempo'],
         vals,lambda i,j:vals[i][j]==max(vals[i]),
         'A verde, a categoria mais frequente de cada linha. A cor indica frequência, sem avaliar o acerto.')


if __name__=='__main__':
    options()
    limen()
    sieve()
    velma()
