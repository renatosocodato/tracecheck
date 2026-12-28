"""Independently verify the cross-round pairing from archived prompts."""
import argparse
import json
from pathlib import Path
import re

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--root",type=Path,default=here.parents[2])
folder = parser.parse_args().root/"portfolio/round11/VELMA"
def read(path):
    return {r["uid"]:r["prompt"] for r in map(json.loads,(path/"raw.jsonl").read_text().splitlines())}

old,new = read(folder),read(here)
cases = json.loads((here/"cases.json").read_text())
assert len(cases)==len({r["source"] for r in cases})==128
for c in cases:
    a,b=old[c["source"]],new[c["uid"]]
    strip=lambda s:re.sub(r"signal (value )?\d+", "signal X",s)
    assert strip(a)==strip(b)
    hits=[]
    for p in (a,b):
        x=list(map(int,re.findall(r"signal (\d+)",p)))
        z=int(re.search(r"signal value (\d+)",p)[1])
        hits.append((x,z,[i for i,v in enumerate(x) if v==z]))
    (x,u,i),(y,v,j)=hits
    assert u!=v and i==j and len(i)==2
    assert y==[{u:v,v:u}.get(n,n) for n in x]
    assert [k for k in range(8) if x[k]!=y[k]]==[2,3,4,5]
print("128 matched prompts verified")
