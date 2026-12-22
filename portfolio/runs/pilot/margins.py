"""Post hoc score contrasts. No threshold adjustment or model calls."""
import json
from statistics import median
from pilot import HERE, jobs, digest
import interface


def compare():
    table = {}
    for filename, prompts in [("scores.jsonl",jobs()),("interface.jsonl",interface.jobs())]:
        records = (HERE/filename).read_text().splitlines()
        for line, (uid,text,truth,_) in zip(records,prompts,strict=True):
            r = json.loads(line)
            assert uid==r["uid"] and digest(text)==r["prompt_sha256"]
            arm, _, key = uid.rpartition(":")
            family,sister,shift,claim,order,mode = key.split("-")
            a,b = r["scores"]
            yes = "Yes" if arm in ("yesno","both") else "True"
            assert ("A. "+yes in text)==(order=="0")
            support = (a-b) if "A. "+yes in text else (b-a)
            assert support < 0
            pairs = table.setdefault((arm or "original",mode,shift,order),{})
            pairs.setdefault((family,sister),{})[truth] = support
    for key,pairs in sorted(table.items()):
        diffs = [p[True]-p[False] for p in pairs.values()]
        print(*key,"n",len(diffs),"positive",sum(d>0 for d in diffs),
              "ties",diffs.count(0),"median",round(median(diffs),3))
    return table


if __name__=="__main__":
    compare()
