"""Generate held-out contrast panels. No predictions enter the design."""
import sys, json, random, hashlib, itertools
from fractions import Fraction as Q
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'P6/Lab'
HERE=ROOT/'pairs'
sys.path[:0]=[str(LAB),str(ROOT/'P6/Final')]
from tracecheck.exact import Trace,measure
from tracecheck.reference import crosscheck
from frontier.agents import MODES,OPTIONS,label
from paired import prompt
from studies.freeze import digest,dump
M=MODES[:3]
def read(p):return json.loads(Path(p).read_text())
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def durations(tr):
    trace=Trace.read(tr);out=[]
    for rule in M:
        d,w=measure(trace,rule)
        assert crosscheck(trace,rule,d,w)
        out.append(d)
    return out

def split(n,k,rng):
    cuts=[0]+sorted(rng.sample(range(1,n),k-1))+[n]
    return [b-a for a,b in zip(cuts,cuts[1:])]

def make(i,single,lo,d,rng):
    # All times in seconds. Endpoints of the internal run control partial crossings.
    for _ in range(500):
        pre=rng.randint(1,3)
        post=0 if single=='linear' else rng.randint(1,3)
        interior=7-pre-post
        enter=2*d if single=='linear' else d if single=='span' else rng.randint(1,6)
        spare=80-lo-enter-(d if post else 0)
        if spare<pre+post-2 or pre+post<2 or (pre==1 and post==1):continue
        side=rng.choice([0,4]);outside=side+(-2 if side==0 else 2)
        pieces=split(spare,pre+post-2 if post else pre-1,rng)
        gaps=pieces[:pre-1]+[enter]+split(lo,interior,rng)
        values=[outside]*pre+[side if single=='hold' else 2]+[rng.randint(0,4) for _ in range(interior-1)]
        other=rng.choice([0,4])
        values+=[other if single=='hold' else 2]
        if post:
            gaps+=[d]+pieces[pre-1:]
            values+=[other+(-2 if other==0 else 2)]*post
        for k in list(range(pre-1))+list(range(8-post+1,8)):
            values[k]+=rng.choice([-1,0,1])
        times=[0]+list(itertools.accumulate(gaps))
        if {lo,lo+d}&set(times):continue
        off=8+i%7
        tr=dict(time=times,signal=[x+off for x in values],band=[off,off+4],unit='s')
        assert len(values)==len(times)==8 and times[-1]==80
        ds=durations(tr)
        assert sorted(set(ds))==[lo,lo+d] and ds.count(ds[M.index(single)])==1
        return tr
    raise ValueError('unsatisfied design')

def panels():
    texts=[r.split('\t') for r in (HERE/'instructions.tsv').read_text().splitlines()]
    history={r['text'].casefold().strip() for split in ['cal','test'] for r in read(LAB/f'studies/{split}.json')}
    fresh={t.casefold().strip() for row in texts for t in row}
    assert len(texts)==32 and all(len(r)==3 for r in texts) and len(fresh)==96 and not fresh&history
    rng=random.Random(19122026)
    base=list(range(8));rng.shuffle(base)
    offsets=list(range(8))*2;rng.shuffle(offsets)
    # Chains of overlapping values in each half of the 80 s window.
    spec=[]
    for ix in range(2):
        tags=['span','hold','linear','span','linear' if ix else 'hold','linear','hold','span']
        values=([11,14,18,20,25,28,30,34,37],[43,47,50,55,57,61,64,68,71])[ix]
        spec.extend((tag,values[j],values[j+1]-values[j]) for j,tag in enumerate(tags))
    rng.shuffle(spec)
    out=[]
    for i,(tag,lo,d) in enumerate(spec):
        tr=make(i,tag,lo,d,rng);ds=durations(tr)
        k=offsets[i]
        out.append(dict(id=f'F{i+1:02}',single=tag,trace=tr,menu=base[k:]+base[:k],durations=list(map(int,ds)),texts=texts[2*i:2*i+2]))
    old=read(ROOT/'P6/Final/inputs.json')
    assert len({digest(p['trace']) for p in out})==16
    assert not {digest(p['trace']) for p in out}&{digest(p['trace']) for p in old}
    return out

def items(ps):
    for p in ps:
        for l,lang in enumerate(['en','pt']):
            for r,mode in enumerate(M):
                for v in sorted(set(p['durations'])):
                    uid=f"{p['id']}-{lang}-{mode}-{v}"
                    truth='supported' if p['durations'][r]==v else 'contradicted'
                    yield dict(uid=uid,trace=p['trace'],value=str(v),menu=p['menu'],text=p['texts'][l][r],
                               family=p['id'],lang=lang,mode=mode,gold=mode+' '+truth,single=p['single'])

def jobs(ps):
    alljobs=[];letters=Counter()
    for i,row in enumerate(items(ps)):
        for arm in ['A','B']:
            text,options=prompt(row,arm)
            text=text.replace("Output one letter.","Both band limits are inclusive. Output one letter.")
            order=[label(x) for x in options]
            letters[arm,row['lang'],order.index(row['gold'])]+=1
            key=row['uid']+'/'+arm
            alljobs.append((key,text,order))
            if arm=='A' and i%12==(i//12)%12:alljobs.append((key+'2',text,order))
    assert len(letters)==32 and set(letters.values())=={12}
    assert len(alljobs)==400 and len({t for _,t,_ in alljobs})==384
    random.Random(261219).shuffle(alljobs)
    return alljobs

def structural(row,gap=False):
    # Infer which methods take the smaller value without summing any time gaps.
    tr=row['trace'];x=tr['signal'];a,b=tr['band'];time=tr['time']
    hit=[a<=v<=b for v in x]
    full=sum(i and j for i,j in zip(hit,hit[1:]))
    exit_=any(i and not j for i,j in zip(hit,hit[1:]))
    partial=any(not (hit[i] and hit[i+1]) and max(u,v)>a and min(u,v)<b for i,(u,v) in enumerate(zip(x,x[1:])))
    lower={'span':True,'hold':not exit_,'linear':not partial}[row['mode']]
    below=Q(row['value'])/(time[-1]-time[0])<Q(2*full+1,2*(len(x)-1))
    if gap:below=any(v-u==int(row["value"]) for u,v in itertools.combinations(time,2))
    return lower==below

if __name__=='__main__':
    ps=panels();print(len(jobs(ps)),[(p['single'],p['durations']) for p in ps])
    (HERE/'panels.json').write_text(dump(ps)+'\n')
