"""Rebuild deterministic results in a temporary copy. No model or network."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def rows(f):
    with (ROOT/f).open() as stream:
        return list(csv.DictReader(stream))


def check():
    if not __debug__:
        raise RuntimeError("Run without -O")
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)/"portfolio/runs"
        shutil.copytree(ROOT,tmp)
        for name, count in (("VELMA",2),("SIEVE",2),("LIMEN",4)):
            outputs = sorted(p for p in (tmp/name).iterdir()
                             if p.suffix in (".csv",".json") and p.name not in ("original.json","timing.csv"))
            assert len(outputs)==count
            for p in outputs:
                p.unlink()
            subprocess.run([sys.executable,"-B",str(tmp/name/"run.py")], check=True, capture_output=True)
            for p in outputs:
                assert p.read_bytes()==(ROOT/name/p.name).read_bytes(),p.name
            print(name,count,"tables reproduced")
        for name in ("pilot/pilot.py","pilot/paired.py","pilot/interface.py","pilot/margins.py","SIEVE/timing.py"):
            subprocess.run([sys.executable,"-B",str(tmp/name)],check=True,capture_output=True)
        for f in (tmp/"pilot/design.sha256").read_text().splitlines():
            expected, name = f.split()
            assert hashlib.sha256((tmp/"pilot"/name).read_bytes()).hexdigest()==expected
    for filename,count in [("scores.jsonl",144),("interface.jsonl",96)]:
        records = [json.loads(l) for l in (ROOT/"pilot"/filename).read_text().splitlines()]
        assert len(records)==count
        for record in records:
            rev=int(record["uid"].split("-")[-2])
            a,b=record["scores"]
            assert (b>a if rev==0 else a>b)
    original = json.loads((ROOT.parents[1]/"pairs/panels.json").read_text())
    assert [{k:p[k] for k in ("id","trace","durations")} for p in original] == json.loads(
        (ROOT/"VELMA/original.json").read_text())
    a,b = [rows("LIMEN/"+p+"cases.csv") for p in ("","shifted_")]
    assert len(a)==len(b)==1024
    assert all(x["fixed_joint"]=="1" and x["M_fixed"]==x["M_min"] for x in a+b)
    assert [sum(int(x["inversion"]) for x in data) for data in (a,b)]==[296,228]
    assert all((x["times"],x["nodes"])==(y["times"],y["nodes"]) for x,y in zip(a,b))
    assert sum(int(x["M_min"])<int(y["M_min"]) for x,y in zip(a,b))==87
    assert all(float(x["W_min"])>=float(y["W_min"]) for x,y in zip(a,b))
    s = rows("SIEVE/cases.csv")
    assert len(s)==5040 and all(r["found"]==r["truth"] for r in s)
    target=[r for r in s if r["cadence"]!="fixed" and r["tau"]=="4"]
    assert len(target)==1200 and sum(r["action"]!="refine" for r in target)==1061
    print("Original traces, policy comparisons, decisions and inference replay checked")


if __name__=="__main__":
    check()
