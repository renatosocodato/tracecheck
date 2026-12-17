from pathlib import Path
import random,json,time,hashlib
from studies.weights import sha,FILES,REV
from tracecheck.router import MODES

SEED=15122026
SOURCE=['studies/'+f for f in ('freeze.py','weights.py','worker.py','lexicon.py','protocol.md','phrases.txt','policy.py')]+['tracecheck/router.py','tracecheck/__init__.py','../../P5/requirements.lock']
def dump(o):return json.dumps(o,sort_keys=True,allow_nan=False,ensure_ascii=False,separators=(',',':'))
def digest(o):return hashlib.sha256(dump(o).encode()).hexdigest()
def save(p,o):
    with open(p,'x') as out:out.write(dump(o)+'\n')
def make():
    rng=random.Random(SEED)
    cal=sorted(rng.sample(range(1,41),8))
    groups={'cal':[], 'test':[]};refs={k:{} for k in groups}
    seen=set()
    for block in Path('studies/phrases.txt').read_text().split('#')[1:]:
        title,*pairs=block.strip().splitlines()
        f=int(title.split()[0])
        split='cal' if f in cal else 'test'
        for mode,pair in zip(MODES,pairs,strict=True):
            for lang,text in zip(['en','pt'],pair.split('|'),strict=True):
                key=hashlib.sha256(text.encode()).hexdigest()[:16]
                assert key not in seen and len(text)>8
                seen.add(key)
                groups[split].append(dict(id=key,text=text))
                refs[split][key]=dict(family=f,language=lang,mode=mode)
    for k in groups:
        rng.shuffle(groups[k])
        assert len(groups[k])==(80 if k=='cal' else 320)
    return groups,refs,cal
if __name__=='__main__':
    groups,refs,cal=make()
    for k in groups:
        save('studies/'+k+'.json',groups[k])
        save('studies/'+k+'_key.json',refs[k])
    save('studies/commit.json',dict(created=time.time(),seed=SEED,deadline=1797382100,cap=4000,
        source={f:sha(f) for f in SOURCE},small='74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db',
        large=FILES,revision=REV,calibration=cal,inputs={k:digest(x) for k,x in groups.items()},
        answers={k:digest(x) for k,x in refs.items()}))
    print(cal,sha('studies/commit.json'))
