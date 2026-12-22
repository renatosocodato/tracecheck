"""Exploratory 2 x 2 prompt diagnostic on D01 and D02 only."""
import sys
import json
from pathlib import Path
import pilot

base = pilot.jobs


def variants():
    for uid, text, truth, bucket in base():
        if uid[:3] not in ("D01", "D02") or uid.split("-")[2] != "0":
            continue
        claim = uid.split("-")[3]
        old = f"Claim: The signal spends exactly {claim} seconds in the band."
        new = f"Does the signal spend exactly {claim} seconds in the band?"
        assert text.count(old) == 1
        for arm in ["question", "yesno", "both"]:
            prompt = text.replace(old, new) if arm != "yesno" else text
            if arm != "question":
                prompt = prompt.replace("True", "Yes").replace("False", "No")
            yield arm + ":" + uid, prompt, truth, bucket


def jobs():
    requests = list(variants())
    assert len(requests) == len(set(r[1] for r in requests)) == 96
    pilot.random.Random(pilot.SEED+1).shuffle(requests)
    return requests


def results(path):
    table = {}
    for file, inputs in [(pilot.HERE/"scores.jsonl",base()),(path,jobs())]:
        for row, (uid, text, gold, _) in zip(file.read_text().splitlines(),inputs,strict=True):
            r = json.loads(row)
            assert uid == r["uid"] and pilot.digest(text)==r["prompt_sha256"]
            arm, _, key = uid.rpartition(":")
            family, sister, shift, claim, rev, mode = key.split("-")
            if family not in ("D01","D02") or shift!="0":
                continue
            a,b = r["scores"]
            assert a!=b and pilot.math.isfinite(a) and pilot.math.isfinite(b)
            table[arm or "original",mode,rev,family,sister,gold] = (b>a)==bool(int(rev))
    assert len(table)==128
    return table


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    if len(sys.argv)==3:
        directory, path = map(Path,sys.argv[1:])
        pilot.jobs = jobs
        pilot.infer(directory,path)
    else:
        path = pilot.HERE/"interface.jsonl"
    data = results(path)
    for arm in ["original","question","yesno","both"]:
        for mode in ["given","trace"]:
            for rev in "01":
                pairs = [(data[arm,mode,rev,f,s,True],data[arm,mode,rev,f,s,False])
                         for f in ("D01","D02") for s in "01"]
                print(arm,mode,rev,"pairs",pairs.count((True,False)),
                      "true accepted",sum(p[0] for p in pairs),"false accepted",sum(p[1] for p in pairs))
