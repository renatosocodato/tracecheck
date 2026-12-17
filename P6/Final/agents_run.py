import os,json,fcntl
from pathlib import Path
from frontier.agents import Answer,Claim,call,ROLES
from tracecheck.router import Local
from studies.freeze import sha,dump

def verify_files():
    for line in Path('agents.sha256').read_text().splitlines():
        h,f=line.split()
        assert sha(Path(f))==h
def main():
    verify_files()
    path=Path('../../P5/model.gguf')
    assert sha(path)==json.loads(Path('../Lab/studies/commit.json').read_text())['small']
    with open('results/agents.jsonl','a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        f.seek(0)
        data={(r['uid'],r['role']):r for r in map(json.loads,f)}
        model=Local(path)
        for obj in json.loads(Path('inputs.json').read_text()):
            c=Claim(**obj)
            for role in ROLES:
                k=(c.uid,role)
                if k in data:continue
                first=None if role=='first' else Answer(**data[c.uid,'first']['answer'])
                r=dict(uid=c.uid,role=role,**call(model,c,role,first))
                f.write(dump(r)+'\n');f.flush();os.fsync(f.fileno())
                data[k]=r
                if len(data)%100==0:print(len(data),flush=True)
if __name__=='__main__':main()
