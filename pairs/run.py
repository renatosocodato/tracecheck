"""Optional local inference. One process, one model, append completed responses."""
from design import *
import os,time,fcntl,math,resource,gc
def lock():
    return {str(p.relative_to(ROOT)):sha(p) for p in [HERE/x for x in ('design.py','instructions.tsv','panels.json','protocol.md','run.py','score.py')]+[LAB/x for x in ('studies/commit.json','studies/lexicon.py','studies/cal.json','studies/cal_key.json','retrieval/vectors.npy','retrieval/embed.py','retrieval/fetch.py','retrieval/compat.py','tracecheck/router.py','tracecheck/exact.py','tracecheck/reference.py')]+[ROOT/'P6/Final'/x for x in ('frontier/agents.py','paired.py')]}
def check():
    assert lock()==read(HERE/'lock.json') and panels()==read(HERE/'panels.json')
def infer(small,large):
    from llama_cpp import Llama,__version__
    assert __version__=='0.3.16'
    check()
    joblist=jobs(panels())
    hashes=read(LAB/'studies/commit.json')
    assert sha(small)==hashes['small']
    for name,h in hashes['large'].items():assert sha(large/name)==h
    paths=[small,large/sorted(hashes['large'])[0]]
    ref=None
    for name,path in zip(['small','large'],paths):
        model=Llama(model_path=str(path),n_ctx=768,n_batch=384,n_threads=1,n_threads_batch=1,n_gpu_layers=-1,seed=15122026,verbose=False)
        def enc(s):return model.tokenize(s.encode(),add_bos=False,special=True)
        tokens=[enc(t) for _,t,_ in joblist]
        letters=[enc(c) for c in 'ABCDEFGH']
        assert all(len(x)==1 for x in letters) and len({x[0] for x in letters})==8
        assert max(map(len,tokens))<=750
        if ref is None:ref=(tokens,letters)
        else:assert ref==(tokens,letters)
        with (HERE/(name+'.jsonl')).open('a+') as f:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);f.seek(0)
            previous=list(map(json.loads,f))
            assert len(previous)<=len(joblist)
            for i,((key,text,_),ids) in enumerate(zip(joblist,tokens)):
                fingerprint=digest([name,text])
                if i<len(previous):
                    assert (previous[i]['key'],previous[i]['hash'])==(key,fingerprint)
                    assert previous[i]["ids"]==digest(ids)
                    continue
                start=time.perf_counter()
                model.reset();model.eval(ids)
                logits=model._ctx.get_logits()
                values=[float(logits[x[0]]) for x in letters]
                assert all(map(math.isfinite,values)) and min(values)<max(values)
                row=dict(key=key,hash=fingerprint,ids=digest(ids),tokens=len(ids),scores=values,seconds=round(time.perf_counter()-start,6))
                f.write(dump(row)+'\n');f.flush();os.fsync(f.fileno())
                if (i+1)%50==0:print(name,i+1,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
                if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>9*1024**3:raise MemoryError
        model.close();del model;gc.collect()
def encode(directory):
    check()
    from retrieval.compat import embed
    import numpy as np
    encoder=embed.Embed(directory)
    vectors=np.array([encoder(text) for p in panels() for row in p['texts'] for text in row])
    assert vectors.shape==(96,384) and np.isfinite(vectors).all()
    target=HERE/'vectors.npy'
    if target.exists():assert np.max(abs(np.load(target)-vectors))<=1e-6
    else:np.save(target,vectors,allow_pickle=False)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    if sys.argv[1]=='qwen':infer(Path(sys.argv[2]),Path(sys.argv[3]))
    elif sys.argv[1]=='embed':encode(Path(sys.argv[2]))
    else:raise SystemExit('Expected qwen or embed')
