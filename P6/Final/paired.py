"""Generate the matched requests. The model receives only rendered prompt text."""
from collections import Counter
import random
from fractions import Fraction as Q
from shortcuts import read,controls,totals,historical
from frontier.agents import Claim,OPTIONS,MODES,request,label
from studies.freeze import digest

def dataset():
    cases={c['uid']:c for c in read('inputs.json')}
    key=read('../Lab/studies/test_key.json')
    design=read('blocks.json')
    assert len(set(b['family'] for b in design))==32
    groups=[];positions=Counter();letters=Counter();repeat=Counter()
    for i,b in enumerate(design):
        f=b['family'];flip=b['flip'];menu=b['menu']
        assert sorted(menu)==list(range(8))
        positions.update((flip,j,a) for j,a in enumerate(menu))
        for lang in ('en','pt'):
            block=[]
            for uid,info in key.items():
                if (info['family'],info['language'])!=(f,lang):continue
                c=cases[uid];mode=info['mode'];d=totals(c['trace'])
                assert len(set(d.values()))==3 and d[b['supported']]==Q(b['value'])
                assert (b['supported'] in b['pair'])==flip and len(set(b['pair']))==2
                truth='defer' if mode not in d else ('supported' if d[mode]==Q(b['value']) else 'contradicted')
                gold=mode+' '+truth
                letters[flip,lang,menu.index([label(v) for v in OPTIONS].index(gold))]+=1
                again=mode==MODES[(2*i+int(lang=='pt'))%5]
                if again:repeat[mode]+=1
                block.append(dict(**(c|{'value':b['value']}),**info,flip=flip,pair=b['pair'],menu=menu,gold=gold,again=again))
            groups.append(block)
    assert len(positions)==128 and set(positions.values())=={2}
    assert len(letters)==32 and set(letters.values())=={10}
    assert sorted(repeat.values())==[12,13,13,13,13]
    checks=dict(old=historical(),matched=controls(groups))
    return groups,checks

def prompt(r,arm):
    c=Claim(r['uid'],r['text'],r['trace'],r['value'])
    base,original=request(c,'first',None)
    order=r['menu']
    if arm=='B':order=order[4:]+order[:4]
    menu=[OPTIONS[j] for j in order]
    def lines(items):return '\n'.join(chr(65+i)+'. '+label(v) for i,v in enumerate(items))
    assert base.count(lines(original))==1
    return base.replace(lines(original),lines(menu)),menu

def requests():
    groups,_=dataset()
    params=dict(model=read('../Lab/studies/commit.json')['small'],threads=1,ctx=768,batch=384,
                gpu_layers=0,seed=15122026,engine='llama-cpp-python 0.3.16',method='argmax A-H, first tie, full reset')
    jobs=[]
    for group in groups:
        for r in group:
            for arm in (['A','B','repeat'] if r['again'] else ['A','B']):
                text,_=prompt(r,arm)
                jobs.append((r['uid'],arm,digest([params,text]),text))
    random.Random(17012027).shuffle(jobs)
    assert len(jobs)==704 and len({j[2] for j in jobs})==640
    return params,jobs
if __name__=='__main__':
    print(dataset()[1],len(requests()[1]))
