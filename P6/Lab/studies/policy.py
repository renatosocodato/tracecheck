"""Frozen aggregation and selection. Calibration only reads calibration labels."""
from tracecheck.router import MODES,normalize,order_at
from statistics import mean
GRID=[0,.5,.6,.7,.8,.9,.95,.98,.99,.995,1.01]
def winner(v):
    return MODES[max(range(5),key=v.__getitem__)]
def aggregate(rows):
    if len(rows)!=5 or any(not r.get('prob') for r in rows):
        return dict(label='failure',confidence=0,votes=0,probs=[0]*5,unstable=None)
    assert sorted(r['order'] for r in rows)==list(range(5))
    for r in rows:
        prob=dict(zip(order_at(r['order']),normalize(r['logits'])))
        assert all(abs(prob[m]-p)<1e-10 for m,p in zip(MODES,r['prob'],strict=True))
    probs=[mean(v) for v in zip(*(r['prob'] for r in rows))]
    label=winner(probs)
    winners=[winner(r['prob']) for r in rows]
    return dict(label=label,confidence=max(probs),votes=winners.count(label),probs=probs,unstable=len(set(winners))>1)
def accepts(row,cut):
    return row['label'] in MODES[:3] and row['votes']>=4 and row['confidence']>=cut
def curve(entries):
    points=[]
    for cut in GRID:
        chosen=[(x,y) for x,y in entries if accepts(x,cut)]
        n=len(chosen)
        wrong=sum(x['label']!=y for x,y in chosen)
        points.append(dict(cut=cut,accepted=n,wrong=wrong,risk=wrong/n if n else None,
                           defined=sum(y in MODES[:3] for x,y in chosen),unsafe=sum(y not in MODES[:3] for x,y in chosen)))
    return points
def calibrate(entries):
    points=curve(entries)
    return dict(cut=max((p for p in points if p['wrong']==0),key=lambda p:p['accepted'])['cut'],curve=points)
