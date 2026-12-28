"""Matched contrasts on development cases. Omit whole families."""
import json
from statistics import mean
from collections import defaultdict


def estimate(deltas):
    def pp(values):
        return round(100*mean(values), 5)
    loo = [pp(v for key,v in deltas.items() if key[0]!=f)
           for f in sorted({k[0] for k in deltas})]
    return dict(n=len(deltas), pp=pp(deltas.values()), loo_pp=[min(loo),max(loo)])


def describe(rows):
    valid = [r for r in rows if r["value"] is not None]
    return dict(n=len(rows), valid=len(valid), correct=sum(r["correct"] for r in rows),
                last_hits=sum(r["last_hit"] for r in rows),
                mae=mean(abs(r["value"]-r["truth"]) for r in valid) if valid else None)


def compare(blocks, a, b):
    delta = {key:g[a]["correct"]-g[b]["correct"] for key,g in blocks.items()}
    return dict(estimate(delta),gains=sum(v>0 for v in delta.values()),
                losses=sum(v<0 for v in delta.values()),
                changed=sum(g[a]["value"]!=g[b]["value"] for g in blocks.values()),
                both_last=sum(g[a]["last_hit"] and g[b]["last_hit"] for g in blocks.values()))


def summarize(rows):
    matched = defaultdict(dict)
    counts = defaultdict(dict)
    for r in rows:
        matched[r["family"],r["entry"],r["count"]][r["layout"]] = r
        counts[r["family"],r["entry"],r["layout"]][r["count"]] = r
    assert len(matched)==len(counts)==32
    result = dict(pairs_minus_lists=compare(matched,"pairs","lists"))
    for layout in ("lists","pairs"):
        subset = [r for r in rows if r["layout"]==layout]
        g = describe(subset)
        g["three_minus_two"] = compare({k:v for k,v in counts.items() if k[2]==layout},3,2)
        for field in ("entry","count","family"):
            g["by_"+field] = {k:describe([r for r in subset if r[field]==k])
                              for k in sorted({r[field] for r in subset})}
        result[layout] = g
    return result


def score(items, log, out, parse, check_tokens, root):
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items,[r["input_ids"] for r in raw])
    groups = defaultdict(list)
    blocks = defaultdict(dict)
    cases = []
    for job,r in zip(items,raw,strict=True):
        assert job["uid"]==r["uid"] and job["prompt"]==r["prompt"]
        assert r["tokens"]==len(r["input_ids"]) and 1<=len(r["output_ids"])<=32
        assert r["stop"] in ("eog","limit")
        value,status = parse(r["raw"],r["stop"])
        row = {k:v for k,v in job.items() if k!="prompt"}
        t = row["times"]
        position = (value if value in range(1,9) else None) if row["task"]=="index" else (
                    t.index(value)+1 if value in t else None)
        row.update(value=value,status=status,position=position,correct=value==job["truth"],
                   last_hit=position==job["last"],tokens=r["tokens"])
        cases.append(row)
        groups[row["task"]].append(row)
        blocks[row["family"],row["entry"],row["count"]][row["task"],row["layout"]] = row
    assert len(blocks)==32 and all(len(g)==12 for g in blocks.values())
    joint = []
    for (family,entry,count),g in sorted(blocks.items()):
        for task in sorted(groups):
            a,b = g[task,"pairs"],g[task,"lists"]
            assert all(a[k]==b[k] for k in ("times","signal","truth","band","tokens"))
            joint.append(dict(family=family,entry=entry,count=count,task=task,truth=a["truth"],
                              pairs=a["value"],lists=b["value"],delta=a["correct"]-b["correct"]))
    summary = dict(calls=len(raw),invalid=sum(r["value"] is None for r in cases),
                   input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6),
                   tasks={k:summarize(g) for k,g in groups.items()},interactions={})
    for target in ("entry","last"):
        def gain(g, cue):
            key = target+"_"+cue
            return g[key,"pairs"]["correct"]-g[key,"lists"]["correct"]
        diffs = {k:gain(g,"amplitude")-gain(g,"index") for k,g in blocks.items()}
        summary["interactions"][target] = estimate(diffs)
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [("cases",cases),("joint",joint),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["calls"],"calls",summary["invalid"],"invalid",summary["interactions"])
