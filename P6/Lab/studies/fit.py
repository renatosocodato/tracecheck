"""Fit direct primal coefficients via the dual on 80 calibration texts only."""
import json,math
from collections import Counter
from pathlib import Path
import numpy as np
from tracecheck.router import MODES
from tracecheck.portable import features,vector
from studies.freeze import digest,sha,dump

def fit(texts,classes):
    n=len(texts)
    hits=Counter(k for t in texts for k in features(t))
    idf={k:round((1+math.log((n+1)/(v+1)))*({'w':2,'c':1,'b':1.4}[k[0]]),10) for k,v in sorted(hits.items())}
    X=np.array([[v.get(k,0) for k in idf] for v in (vector(t,idf) for t in texts)])
    Y=np.eye(5)[[MODES.index(y) for y in classes]]
    W=X.T @ np.linalg.solve(X@X.T + .3*np.eye(n),Y)
    return dict(classes=MODES,idf=idf,weights={k:list(map(float,row.round(10))) for k,row in zip(idf,W)},n=n)
if __name__=='__main__':
    root=Path('studies')
    commit=json.loads((root/'commit.json').read_text())
    inputs=json.loads((root/'cal.json').read_text())
    labels=json.loads((root/'cal_key.json').read_text())
    assert digest(inputs)==commit['inputs']['cal'] and digest(labels)==commit['answers']['cal']
    model=fit([c['text'] for c in inputs],[labels[c['id']]['mode'] for c in inputs])
    out=Path('tracecheck/portable.json')
    out.write_text(dump(model)+'\n')
    print(len(model['idf']),sha(out))
