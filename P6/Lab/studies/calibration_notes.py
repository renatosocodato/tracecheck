"""Restrict observation to the calibration block before mounting the next question."""
import json,collections
from studies.policy import aggregate
from tracecheck.router import MODES,order_at
def calibration():
    labels=json.load(open('studies/cal_key.json'))
    rows=collections.defaultdict(list)
    with open('studies/run.jsonl') as f:
        for line in f:
            e=json.loads(line)
            if e['kind']=='calibrated':break
            if e['kind']!='answer':continue
            block,size,key,position=e['key'].split('.')
            assert block=='cal'
            rows[size,key].append(e)
    assert len(rows)==160
    return rows,labels
if __name__=='__main__':
    rows,labels=calibration()
    for model in ['small','large']:
        x=[(labels[k]['mode'],aggregate(v)) for (s,k),v in rows.items() if s==model]
        print(model, sum(m==v['label'] for m,v in x),sum(v['unstable'] for m,v in x))
        for mode in MODES:print(mode,collections.Counter(v['label'] for m,v in x if m==mode))
        print('winning letters',collections.Counter('ABCDE'[r['logits'].index(max(r['logits']))] for (s,k),v in rows.items() if s==model for r in v))
