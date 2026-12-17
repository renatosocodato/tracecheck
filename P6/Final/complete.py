import os,sys,json,random,time,fcntl,gc
from pathlib import Path
from studies.freeze import digest,sha,dump,save
from tracecheck.router import Local,order_at,MODES
from retrieval.worker import choose,prompt
from retrieval.embed import load
from studies.policy import winner
root=Path('../Lab')
read=lambda f:load(root/f)
texts={x['id']:x['text'] for x in read('studies/test.json')}
cal={x['id']:x['text'] for x in read('studies/cal.json')}
routes=read('retrieval/routes.json')['cases']
def original():
    out={}
    for folder,event,key in [('studies','answer','key'),('retrieval','result','id')]:
        for line in (root/folder/'run.jsonl').read_text().splitlines():
            r=json.loads(line)
            if r['kind']==event and 'prob' in r:out[r[key]]=r
    return out
def tasks():
    old=original();rng=random.Random(16122026)
    keys=[f'test.{s}.{c}.{i}' for s in ('large','small') for c in texts for i in range(5)]
    keys += [f'{s}.{c}.{p}' for s in ('large','small') for c in read('retrieval/commit.json')['items'] for p in ('control','nearest')]
    controls=[k for group in ('test.large','test.small','large.') for k in rng.sample([k for k in keys if k.startswith(group) and k in old],6)]
    return controls,[k for k in keys if k not in old]
def run():
    controls,missing=tasks()
    files={str(f):sha(f) for f in [Path('complete.py'),root/'studies/run.jsonl',root/'retrieval/run.jsonl',root/'retrieval/routes.json',root/'tracecheck/router.py',root/'retrieval/worker.py']}
    seal=dict(controls=controls,missing=missing,files=files,criterion='all control semantic winners identical',failure='no valid probability vector in original journal',limit=1080)
    assert len(missing)==1053
    if not Path('seal.json').exists():save('seal.json',seal)
    assert load('seal.json')==seal
    primary=read('studies/commit.json')
    for f,h in primary['source'].items():assert sha(root/f)==h
    paths={'small':Path('../../P5/model.gguf'),'large':Path(os.environ['TMPDIR'])/'tracecheck-qwen7-p6'/next(iter(primary['large']))}
    assert sha(paths['small'])==primary['small']
    for name,h in primary['large'].items():assert sha(paths['large'].parent/name)==h
    with open('results/new.jsonl','a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);f.seek(0)
        done={json.loads(x)['key'] for x in f}
        for size in ['large','small']:
            todo=[k for k in controls+missing if size in k.split('.') and k not in done]
            if not todo:continue
            model=Local(paths[size])
            for k in todo:
                if k.startswith('test.'):
                    _,s,c,i=k.split('.');result=model.score(texts[c],int(i))
                else:
                    s,c,p=k.split('.');r=routes[c];result=choose(model,prompt(texts[c],r,cal,p),r['rotation'])
                f.write(dump(dict(key=k,utc=time.time(),**result))+'\n');f.flush();os.fsync(f.fileno());done.add(k)
                if len(done)%100==0:print(len(done),time.time(),flush=True)
            del model;gc.collect()
        print(len(done),'complete')
if __name__=='__main__':run()
