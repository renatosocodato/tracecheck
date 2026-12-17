"""Single-process bounded local experiment. No tools, no retries, no access to test labels."""
import os,sys,json,time,random,fcntl,resource,signal
from pathlib import Path
from collections import defaultdict
from studies.freeze import digest,dump,sha,save,SEED
from studies.policy import aggregate,calibrate
from tracecheck.router import Local,prompt,order_at

def read(p):return json.loads(Path(p).read_text())
def stop(*args):raise TimeoutError('time limit')
def main():
    os.umask(0o077)
    signal.signal(signal.SIGALRM,stop)
    commit=read('studies/commit.json')
    for f,h in commit['source'].items():assert sha(f)==h
    paths={'small':Path('../../P5/model.gguf'),'large':Path(os.environ['TMPDIR'])/'tracecheck-qwen7-p6'/next(iter(commit['large']))}
    assert sha(paths['small'])==commit['small']
    for name,value in commit['large'].items():assert sha(paths['large'].parent/name)==value
    root=Path('studies')
    with open(root/'run.jsonl','a+') as journal:
        fcntl.flock(journal,fcntl.LOCK_EX|fcntl.LOCK_NB)
        journal.seek(0)
        events=[json.loads(line) for line in journal]
        def record(**r):
            r['utc']=time.time()
            journal.write(dump(r)+'\n')
            journal.flush()
            os.fsync(journal.fileno())
        if not events:record(kind='start',commit=sha(root/'commit.json'))
        else:
            assert events[0]['commit']==sha(root/'commit.json')
            if events[-1]['kind']=='closed':return
        attempted={r['key'] for r in events if r['kind']=='start_call'}
        done={r['key']:r for r in events if r['kind']=='answer'}
        for split in ['cal','test']:
            inputs=read(root/(split+'.json'))
            assert digest(inputs)==commit['inputs'][split]
            for size in ['small','large']:
                tasks=[(c,k) for c in inputs for k in range(5)]
                random.Random(SEED+len(inputs)).shuffle(tasks)
                model=None
                for c,k in tasks:
                    key=f"{split}.{size}.{c['id']}.{k}"
                    if key in done:continue
                    remain=int(commit['deadline']-time.time())
                    if remain<=1 or len(attempted)>=commit['cap']:return
                    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>=9*1024**3:raise MemoryError
                    if key in attempted:res=dict(error='unconfirmed',order=k)
                    else:
                        if model is None:model=Local(paths[size])
                        record(kind='start_call',key=key,prompt=digest(prompt(c['text'],order_at(k))))
                        attempted.add(key)
                        signal.alarm(min(remain,60))
                        try:res=model.score(c['text'],k)
                        except (TimeoutError,ValueError,RuntimeError) as e:
                            res=dict(error=str(e),order=k)
                            model=None
                        finally:signal.alarm(0)
                    record(kind='answer',key=key,**res)
                    done[key]=res
                    if len(attempted)%100==0:print(split,size,len(attempted),round(time.time()),flush=True)
                del model
                import gc
                gc.collect()
            if split=='cal':
                labels=read(root/'cal_key.json')
                assert digest(labels)==commit['answers']['cal']
                policies={}
                for size in paths:
                    entries=[(aggregate([done[f"cal.{size}.{c['id']}.{k}"] for k in range(5)]),labels[c['id']]['mode']) for c in inputs]
                    policies[size]=calibrate(entries)
                if (root/'thresholds.json').exists():assert policies==read(root/'thresholds.json')
                else:
                    save(root/'thresholds.json',policies)
                    record(kind='calibrated',sha=sha(root/'thresholds.json'))
        assert len(attempted)==len(done)==commit['cap']
        record(kind='closed',total=len(done),peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        print('closed',len(done))
if __name__=='__main__':main()
