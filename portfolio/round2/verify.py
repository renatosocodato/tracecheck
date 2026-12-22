"""Offline replay of round two. Preserve measurements, compare regenerated files."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent


def replay():
    if not __debug__:
        raise RuntimeError("Run without -O")
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        for folder,files in [('coverage',['four.csv','triples.csv','witness.json','perturb.csv']),
                             ('LIMEN',['cases.csv','sensitivity.csv','certificates.json']),
                             ('VELMA',['cases.json','summary.json']),('SIEVE',[])]:
            work=base/folder
            shutil.copytree(ROOT/folder,work)
            for name in files:
                (work/name).unlink()
            commands={
                'coverage':[['four.py'],['triples.py'],['perturb.py']],
                'LIMEN':[['run.py','--root',str(ROOT.parents[1])],['test_limen.py']],
                'VELMA':[['run.py','--root',str(ROOT.parents[1])],['diagnostic.py']],
                'SIEVE':[['run.py','--root',str(ROOT.parents[1]),'--check','--archive',file] for file in ('timing.csv','repeat.csv')]}
            for cmd in commands[folder]:
                subprocess.run([sys.executable,'-B',*cmd],cwd=work,check=True,stdout=subprocess.DEVNULL)
            for name in files:
                assert (work/name).read_bytes()==(ROOT/folder/name).read_bytes(),name
            print(folder, "replay OK",flush=True)
    subprocess.run([sys.executable,'-B',str(ROOT/'VELMA/endpoints.py')],check=True)
    cases=json.loads((ROOT/'VELMA/cases.json').read_text())
    truth={r["uid"]:r["truth"] for r in cases if r["mode"]=="trace"}
    logs=[json.loads(line) for line in (ROOT/'VELMA/endpoints.jsonl').read_text().splitlines()]
    assert len(truth)==len(logs)==32 and set(truth)=={r['uid'] for r in logs}
    assert all(r["stop"]=="eog" and int(r["raw"])==truth[r["uid"]] for r in logs)
    assert all(r["free"]==(r["mode"]=="given") and not r['direct'] for r in cases)
    with (ROOT/'coverage/triples.csv').open() as f:
        rows=list(csv.DictReader(f))
        assert len(rows)==5184 and sum(int(r['wins']) for r in rows)==192
    print("Paired comparisons OK")


if __name__=="__main__":
    replay()
