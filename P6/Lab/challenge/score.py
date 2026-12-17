from challenge.run import cases
from studies.score import read,write_csv,winner
from tracecheck.router import MODES,normalize
from tracecheck.advice import suggest
from studies.lexicon import lexicon
from retrieval.compat import embed
from pathlib import Path
from studies.freeze import digest,sha
import os,json,numpy as np
def score():
    data=list(cases())
    meta=read('challenge/seal.json')
    assert all(sha(p)==s for p,s in meta['files'].items()) and digest(data)==meta['cases']
    events=[json.loads(line) for line in Path('challenge/events.jsonl').read_text().splitlines()]
    result={(r['key'],r['size']):r for r in events}
    assert len(result)==len(events)<=192
    if not Path('challenge/dense.npy').exists():
        m=embed.Embed(Path(os.environ['TMPDIR'])/'tracecheck-e5')
        X=np.array([m(c['text']) for c in data])
        np.save('challenge/dense.npy',X,allow_pickle=False)
    X=np.load('challenge/dense.npy',allow_pickle=False)
    train=np.load('retrieval/vectors.npy',allow_pickle=False)[:80]
    labels=read('studies/cal_key.json')
    y=np.array([MODES.index(labels[v['id']]['mode']) for v in read('studies/cal.json')])
    p=embed.ridge(train,y,X)
    for c,v in zip(data,p,strict=True):
        c.update(portable=suggest(c['text'])['label'],lexical=lexicon(c['text']),dense=winner(v))
        for name in ('small','large'):
            z=result.get((c['key'],name),{})
            if z.get('logits'):assert normalize(z['logits'])==z['prob']
            c[name]=winner(z['prob']) if z.get('prob') else 'missing'
    write_csv('selectors.csv',data)
    report={}
    for name in ['portable','lexical','dense','small','large']:
        pairs=[(a,b) for a,b in zip(data[::2],data[1::2]) if 'missing' not in [a[name],b[name]]]
        report[name]=dict(available=len(pairs),both=sum(a[name]==a['expected'] and b[name]==b['expected'] for a,b in pairs),
            changed=sum(a[name]!=b[name] for a,b in pairs),first_errors=sum(a[name]!=a['expected'] for a,b in pairs),
            second_errors=sum(b[name]!=b['expected'] for a,b in pairs),missing=sum(r[name]=='missing' for r in data),
            direct=sum(a[name]==a['expected'] and b[name]==b['expected'] for a,b in pairs if a['block']<5),
            exclusion=sum(a[name]==a['expected'] and b[name]==b['expected'] for a,b in pairs if a['block']>=5))
    Path('reports/selectors.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
if __name__=='__main__':score()
