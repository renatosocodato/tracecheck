"""Optional fresh inference in a scratch copy. Never replace existing rows."""
import os,fcntl,json,sys,time
from pathlib import Path
from paired import requests
from studies.freeze import sha,dump,digest
from tracecheck.router import Local,normalize

def plan():
    for line in Path('matched.sha256').read_text().splitlines():
        h,f=line.split()
        assert sha(Path(f))==h,f
    params,jobs=requests()
    assert digest([j[:3] for j in jobs])==Path('request_digest.txt').read_text().strip()
    return params,jobs

def run(path):
    import llama_cpp
    params,jobs=plan()
    assert sha(path)==params['model'] and llama_cpp.__version__=='0.3.16'
    with open('results/matched.jsonl','a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);f.seek(0)
        rows=list(map(json.loads,f))
        assert len(rows)<=len(jobs)
        for r,j in zip(rows,jobs):assert [r['uid'],r['arm'],r['request']]==list(j[:3])
        if len(rows)==len(jobs):return
        model=Local(path)
        keys=[model.encode(x) for x in 'ABCDEFGH']
        assert all(len(k)==1 for k in keys)
        for i,(uid,arm,key,text) in enumerate(jobs[len(rows):],len(rows)+1):
            start=time.perf_counter()
            ids=model.encode(text)
            assert len(ids)<=750
            model.model.reset()
            model.model.eval(ids)
            raw=model.model._ctx.get_logits()
            logits=[float(raw[k[0]]) for k in keys]
            assert min(logits)<max(logits)
            normalize(logits)
            f.write(dump(dict(uid=uid,arm=arm,request=key,logits=logits,tokens=len(ids),seconds=time.perf_counter()-start))+'\n')
            f.flush();os.fsync(f.fileno())
            if i%100==0 or i==len(jobs):print(i,flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
