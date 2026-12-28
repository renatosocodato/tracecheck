"""Offline family-paired replay."""
from collections import Counter, defaultdict
from statistics import mean
import json


def contrast(pairs):
    diffs = [(a["family"],a["both"]-b["both"]) for a,b in pairs]
    assert all(a["family"]==b["family"] for a,b in pairs)
    loo = [100*mean(x for f,x in diffs if f!=omit) for omit in sorted({f for f,x in diffs})]
    return dict(n=len(diffs),gains=sum(x>0 for f,x in diffs),losses=sum(x<0 for f,x in diffs),
                pp=100*mean(x for f,x in diffs),loo_pp=[round(min(loo),5),round(max(loo),5)])


def classify(job,value):
    names = ("truth","other","chronological","textual","old")
    if job["shifted"] and job["permuted"]:
        assert len({job[k] for k in names})==5
    return "+".join(k for k in names if value==job[k]) or "outside"


def score(items, log, out, parse, check_tokens, root):
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items,[r["input_ids"] for r in raw])
    archive = {r["prompt"]:r for r in map(json.loads,(root/"portfolio/round8/VELMA/raw.jsonl").read_text().splitlines())}
    blocks = defaultdict(dict)
    cases = []
    for job,r in zip(items,raw,strict=True):
        assert job["uid"]==r["uid"] and job["prompt"]==r["prompt"]
        assert r["tokens"]==len(r["input_ids"]) and 1<=len(r["output_ids"])<=32
        assert r["stop"] in ("eog","limit")
        value,status = parse(r["raw"],r["stop"])
        row = {k:v for k,v in job.items() if k!="prompt"}
        old = archive.get(r["prompt"])
        assert bool(old)==(job["wording"]=="ordinal" and not job["shifted"] and not job["permuted"])
        if old:
            assert old["input_ids"]==r["input_ids"]
        row.update(value=value,status=status,correct=value==job["truth"],category=classify(job,value),
                   replay=None if not old else r["output_ids"]==old["output_ids"])
        cases.append(row)
        blocks[job["family"],job["shifted"],job["permuted"],job["wording"]][job["end"]] = row
    joint = {}
    for key,g in sorted(blocks.items()):
        f,s,p,w = key
        a,b = g[0],g[1]
        assert a["times"]==b["times"] and a["signal"]==b["signal"]
        joint[key] = dict(family=f,shifted=s,permuted=p,wording=w,both=a["correct"] and b["correct"],
                          early=a["value"],late=b["value"],early_hit=a["correct"],late_hit=b["correct"])
    summary = dict(calls=len(raw),invalid=sum(r["value"] is None for r in cases),
                   input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6),
                   repeated=sum(r["replay"] is not None for r in cases),
                   reproduced=sum(r["replay"] is True for r in cases),families={},cells={},contrasts={})
    for f in sorted({r["family"] for r in cases}):
        rows = [r for r in joint.values() if r["family"]==f]
        summary["families"][f] = dict(correct=sum(r["early_hit"]+r["late_hit"] for r in rows),
                both=sum(r["both"] for r in rows),first=[r["early"] for r in rows if r["wording"]=="ordinal"],
                earliest=[r["early"] for r in rows if r["wording"]=="temporal"])
    for s in (0,1):
        for p in (0,1):
            for w in ("ordinal","temporal"):
                rows = [r for (f,i,j,m),r in joint.items() if (i,j,m)==(s,p,w)]
                cell = {k:sum(r[k] for r in rows) for k in ("both","early_hit","late_hit")}
                for end in (0,1):
                    cell[str(end)] = dict(Counter(g[end]["category"] for (f,i,j,m),g in blocks.items() if (i,j,m)==(s,p,w)))
                summary["cells"][f"{s}{p}_{w}"] = cell
    for axis,name,new,old in [(1,"shift",1,0),(2,"permutation",1,0),(3,"wording","temporal","ordinal")]:
        summary["contrasts"][name] = contrast([(v,joint[k[:axis]+(old,)+k[axis+1:]])
                                                 for k,v in joint.items() if k[axis]==new])
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [("cases",cases),("joint",list(joint.values())),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["calls"],"calls",summary["invalid"],"invalid",summary["contrasts"])
