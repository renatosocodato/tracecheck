"""Generate the portable exhibit from replayed evidence, no remote assets."""
from frontier.__main__ import solve,bundle
from frontier.witness import construct
from frontier.design import integrating
from tracecheck.exact import Trace
from fractions import Fraction as Q
import json,sys
from pathlib import Path
load=lambda f:json.loads(Path(f).read_text())
def build(preview=False):
    request=load('examples/duration.json')
    t=Trace.read(request['record']['trace'])
    r=solve(request)
    data=dict(result=r,trace=request['record']['trace'],
              paths=[construct(t,Q(2),Q(i,4)) for i in range(12,65)],
              sensors=[integrating(request['record'],2,str(Q(i,4))) for i in range(9)])
    from frontier import identify
    data['tracks']=[dict(name=z['name'],trace=z['record']['trace'],claim=z['record']['claim']['value'],
                         report=identify(z['record'])) for z in load('../Lab/examples/tracks.json')]
    assert sum(t['claim']=='0' and t['report']['decision']=='all-supported' for t in data['tracks'])==14
    blind=[]
    for kind,*args,expected in json.loads(Path('reviews/5blind.md').read_text().splitlines()[0]):
        if kind=='L':
            v,obs,at=args
            spec=dict(task='missing',speed=v,observations=obs,at=at)
        else:
            x,k,obs,at=args
            spec=dict(task='decay',initial=x,rates=k,observations=obs,at=at)
        blind.append(dict(spec=spec,result=solve(spec),expected=expected))
    data['blind']=blind
    if not preview:
        from compare import compare
        import hashlib
        data['comparison'],groups=compare()
        assert data['comparison']==load('results/comparison.json')
        data['matched']=load('results/matched.json')
        data['ridgePairs']=load('results/ridge_pairs.json')
        data['largeHash']=hashlib.sha256(Path('results/large.jsonl').read_bytes()).hexdigest()
        data['position']=load('results/position.json')
        data['logHash']=hashlib.sha256(Path('results/matched.jsonl').read_bytes()).hexdigest()
        data['blocks']=[]
        for g in groups:
            a=g[0]
            block={k:a[k] for k in ('family','language','flip','trace','value')}
            block['rows']=[{k:r[k] for k in ('text','gold','A','B','Aletter','Bletter','LA','LB','LAletter','LBletter','ridge')} for m in a['pair'] for r in g if r['mode']==m]
            data['blocks'].append(block)
        data['recovery']=load('results/recovery.json')
        data['e5']=load('../Lab/reports/metrics.json')['arms']['dense']['correct']
        data['controls']=load('results/controls.json')
        data['ablation']=load('results/ablation.json')
        inputs={r['uid']:r for r in load('inputs.json')}
        data['cases']=[dict(**r,raw=inputs[r['uid']]) for r in load('results/decisions.json')]
    html=Path('viewer.tpl').read_text().replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    Path('preview.html' if preview else 'TraceCheck-Final.html').write_text(html)
if __name__=='__main__':build('--preview' in sys.argv)
