import itertools,json
from collections import Counter
from pathlib import Path
from frontier import *
def test_partition():
    counts=Counter()
    for v in itertools.product(['supported','contradicted','unresolved'],repeat=3):
        counts[classify(v)]+=1
        assert {classify(t) for t in itertools.permutations(v)}=={classify(v)}
    assert counts=={'all-supported':1,'all-contradicted':1,'unresolved':13,'assumption-dependent':12}
def test_public():
    data=json.loads(Path('../Lab/examples/tracks.json').read_text())
    rows=[identify(x['record']) for x in data]
    assert all(r['original']=='clarify' for r in rows)
    assert Counter(r['decision'] for r in rows)=={'all-supported':16,'assumption-dependent':4}
from frontier.witness import *
def test_interior():
    for x,y in itertools.product(range(-2,5),repeat=2):
        for band in [[0,0],[0,2]]:
            t=Trace.read(dict(time=[0,5],signal=[x,y],unit='s',band=band))
            (l,_),(u,_)=bounds(t,Q(2))
            for z in (l,u,(l+u)/2):construct(t,Q(2),z)
def test_two():
    c=json.load(open('../Lab/examples/claim.json'))
    result=challenge(c,2)
    assert result['limits']==['3','16'] and result['witnesses']['support']['duration']=='6'
    assert len(result['witnesses'])==2
from frontier.design import *
def test_maximum():
    import random
    rng=random.Random(16122026)
    for x,y,z in [(0,2,0),(-2,4,0),(1,1,1)]+[tuple(rng.randint(-2,4) for _ in range(3)) for i in range(10)]:
        t=Trace.read(dict(time=[0,3,6],signal=[x,y,z],unit='s',band=[0,2]))
        for s in [Q(1),Q(9,2)]:
            v=slot(t,Q(2),s);lo,hi=map(Q,v['feasible']);step=(hi-lo)/40
            samples=[]
            i=1 if s<3 else 2
            for j in range(41):
                q=Trace(t.time[:i]+(s,)+t.time[i:],t.signal[:i]+(lo+j*step,)+t.signal[i:],t.low,t.high,t.unit)
                (a,_),(b,_)=bounds(q,Q(2))
                samples.append(b-a)
            assert max(samples)<=Q(v['width'])<=max(samples)+2*step
def test_adversarial_transcript():
    # A finite collection of point observations from the common dwell path.
    for x,y in itertools.product(range(-2,5),repeat=2):
        t=Trace.read(dict(time=[0,10],signal=[x,y],unit='s',band=[0,2]))
        (l,_),(u,_)=bounds(t,Q(1))
        if l==u:continue
        edge=min([Q(0),Q(2)],key=lambda e:abs(x-e)+abs(y-e))
        a,b=abs(x-edge),10-abs(y-edge)
        times=sorted({Q(i,3) for i in range(31)}|{a,b})
        values=[x+(edge-x)*s/a if s<a else y+(edge-y)*(10-s)/(10-b) if s>b else edge for s in times]
        refined=Trace(tuple(times),tuple(values),Q(0),Q(2),'s')
        assert [r[0] for r in bounds(refined,Q(1))]==[l,u]
        assert slot(t,Q(1),Q(5))['gain']=='0'
