"""Append-only 7B companion to the original matched journal."""
import os,sys,json,time,fcntl,hashlib,gc
from pathlib import Path
from matched_run import plan,sha,digest,dump,Local,normalize
from shortcuts import read
if not __debug__:raise RuntimeError('Assertions required')
small_log=Path('results/matched.jsonl')
large_log=Path('results/large.jsonl')
def logs(path):
    return [json.loads(line) for line in path.read_text().splitlines()]

def validate(params,jobs,old):
    assert len(jobs)==len(old)==704
    for (uid,arm,key,text),row in zip(jobs,old):
        assert (uid,arm,key)==(row['uid'],row['arm'],row['request'])
        assert digest([params,text])==key

def aligned(left,right):
    assert len(left)==len(right)==704 and all(a==b for a,b in zip(left,right))

def prepare():
    params,jobs=plan()
    old=logs(small_log)
    validate(params,jobs,old)
    large=dict(params,model=read('../Lab/studies/commit.json')['large'])
    new=[(uid,arm,digest([large,t]),t) for uid,arm,_,t in jobs]
    assert len(large['model'])==2
    return params,large,new,old

def sealed():
    for line in Path('compare.sha256').read_text().splitlines():
        h,f=line.split()
        assert sha(Path(f))==h,f
    data=prepare()
    assert digest([j[:3] for j in data[2]])==Path('large_requests.txt').read_text().strip()
    return data

def letters(m):
    ids=[m.encode(c) for c in 'ABCDEFGH']
    assert all(len(t)==1 for t in ids) and len({t[0] for t in ids})==8
    return [t[0] for t in ids]

def run(small,folder):
    import llama_cpp
    params,large,jobs,old=sealed()
    assert llama_cpp.__version__=='0.3.16' and sha(small)==params['model']
    for name,h in large['model'].items():assert sha(folder/name)==h
    with large_log.open('a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);f.seek(0)
        existing=list(map(json.loads,f))
        assert len(existing)<=704
        for r,j in zip(existing,jobs):assert (r['uid'],r['arm'],r['request'])==j[:3]
        if len(existing)==704:return
        m=Local(small)
        tokens=[m.encode(j[3]) for j in jobs]
        keys=letters(m)
        assert all(len(v)==r['tokens']<=750 for v,r in zip(tokens,old))
        del m;gc.collect()
        model=Local(folder/sorted(large['model'])[0])
        aligned(tokens,[model.encode(j[3]) for j in jobs])
        assert keys==letters(model)
        proof=[[hashlib.sha256(j[3].encode()).hexdigest(),digest(v)] for j,v in zip(jobs,tokens)]
        record=dict(matched=len(proof),ordered_sha256=digest(proof),letters=keys)
        dest=Path('results/token_check.json')
        if dest.exists():assert read(dest)==record
        else:dest.write_text(dump(record)+'\n')
        if 'PAIR_PROOF' in os.environ:Path(os.environ['PAIR_PROOF']).write_text(dump(proof)+'\n')
        print('Matched before inference',record,flush=True)
        for i in range(len(existing),len(jobs)):
            uid,arm,key,text=jobs[i]
            start=time.perf_counter()
            ids=model.encode(text)
            assert ids==tokens[i]
            model.model.reset()
            model.model.eval(ids)
            raw=model.model._ctx.get_logits()
            logits=[float(raw[k]) for k in keys]
            seconds=time.perf_counter()-start
            assert min(logits)<max(logits)
            normalize(logits)
            f.write(dump(dict(uid=uid,arm=arm,request=key,logits=logits,tokens=len(ids),seconds=seconds))+'\n')
            f.flush();os.fsync(f.fileno())
            if (i+1)%100==0 or i==703:print(i+1,flush=True)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
