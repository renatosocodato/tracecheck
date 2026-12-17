import time,random,json,hashlib
from pathlib import Path
from studies.freeze import digest,dump,sha,save
from retrieval.embed import load
from retrieval.fetch import FILES,REV
files=['retrieval/'+f for f in ('worker.py','fetch.py','embed.py','plan.md','freeze.py','requirements.txt')]
files+=['tracecheck/router.py','studies/commit.json','studies/freeze.py','studies/weights.py','studies/thresholds.json']
def build():
    meta=load('studies/commit.json')
    assert meta['source']['studies/phrases.txt']==sha('studies/phrases.txt')
    rng=random.Random(20261216)
    order=[i for i in range(1,41) if i not in meta['calibration']]
    rng.shuffle(order)
    families=order[:24]
    # Group membership only. There is no need to access test labels.
    members={}
    for block in Path('studies/phrases.txt').read_text().split('#')[1:]:
        title,*pairs=block.strip().splitlines()
        f=int(title.split()[0])
        for pair in pairs:
            for text in pair.split('|'):
                members[hashlib.sha256(text.encode()).hexdigest()[:16]]=f
    cases=load('studies/test.json')
    assert digest(cases)==meta['inputs']['test']
    items=[c['id'] for c in cases if members[c['id']] in families]
    assert len(items)==240
    return dict(families=families,items=items,files={f:sha(f) for f in files},
                deadline=1797383060,weights=FILES,revision=REV)
if __name__=='__main__':
    save('retrieval/commit.json',dict(created=time.time(),**build()))
    print(sha('retrieval/commit.json'))
