"""Descriptive paired contrasts on eight development families."""
from collections import Counter, defaultdict
from statistics import mean
import json


def contrast(rows, field):
    def estimate(group):
        return round(100*mean(r[field] for r in group), 5)
    families = {r["family"] for r in rows}
    loo = [estimate([r for r in rows if r["family"] != f]) for f in families]
    return dict(n=len(rows), delta_pp=estimate(rows), loo_pp=[min(loo),max(loo)])


def describe(rows):
    counts = Counter(str(r["position"]) if r["position"] else "other" for r in rows)
    return dict(n=len(rows), correct=sum(r["correct"] for r in rows),
                fourth=sum(r["fourth"] for r in rows), last_in=sum(r["last_in"] for r in rows),
                positions=dict(counts))


def summarize(rows):
    separated = [r for r in rows if r["last"] != 4]
    paths = defaultdict(list)
    pairs = defaultdict(dict)
    for r in rows:
        paths[r["family"],r["sister"],r["kind"]].append(r)
        pairs[r["family"],r["sister"],r["last"]][r["kind"]] = r
    assert len(paths)==32 and all({r["last"] for r in p}=={4,5,6} for p in paths.values())
    assert len(pairs)==48
    differences = []
    for pair in pairs.values():
        a,b = pair["inside"],pair["boundary"]
        assert a["times"]==b["times"] and a["gold_index"]==b["gold_index"]
        differences.append(dict(family=a["family"], change=a["correct"]-b["correct"],
                                changed=a["value"]!=b["value"]))
    return dict(total=describe(rows), discriminating=describe(separated),
                fourth_minus_last=contrast(separated,"advantage"),
                by_last={i:describe([r for r in rows if r["last"]==i]) for i in (4,5,6)},
                by_family={f:describe([r for r in separated if r["family"]==f])
                           for f in sorted({r["family"] for r in rows})},
                all_three={k:sum(all(r[k] for r in p) for p in paths.values())
                           for k in ("fourth","last_in","correct")},
                inside_minus_boundary=dict(contrast(differences,"change"),
                    gains=sum(d["change"]>0 for d in differences),
                    losses=sum(d["change"]<0 for d in differences),
                    changed=sum(d["changed"] for d in differences)),
                by_kind={k:describe([r for r in rows if r["kind"]==k])
                         for k in ("inside","boundary")})


def decode(job,value):
    if job["unit"]=="index":
        return value if value in range(1,9) else None
    return job["times"].index(value)+1 if value in job["times"] else None


def score(items, log, out, parse, check_tokens):
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items,[r["input_ids"] for r in raw])
    cases, joint = [], []
    groups = defaultdict(list)
    matching = defaultdict(dict)
    for job,r in zip(items,raw,strict=True):
        assert r["uid"]==job["uid"] and r["prompt"]==job["prompt"]
        assert r["tokens"]==len(r["input_ids"]) and 1<=len(r["output_ids"])<=32
        assert r["stop"] in ("limit","eog")
        value,status = parse(r["raw"],r["stop"])
        pos = decode(job,value)
        row = {k:v for k,v in job.items() if k!="prompt"}
        row.update(value=value,status=status,position=pos,correct=pos==job["gold_index"],
                   fourth=pos==4,last_in=pos==job["last"],advantage=(pos==4)-(pos==job["last"]),
                   truth=job["gold_index"] if job["unit"]=="index" else job["times"][job["gold_index"]-1])
        cases.append(row)
        groups[job["event"]+"_"+job["unit"]].append(row)
        matching[job["uid"].rsplit("-",1)[0]][job["unit"]] = row
    for key,pair in sorted(matching.items()):
        a,b = pair["index"],pair["time"]
        assert a["times"]==b["times"] and a["signal"]==b["signal"]
        joint.append(dict(key=key,family=a["family"],event=a["event"],last=a["last"],kind=a["kind"],
                          index=a["value"], time=b["value"], gold_index=a["truth"], gold_time=b["truth"],
                          agreement=a["position"] is not None and a["position"]==b["position"],
                          both=a["correct"] and b["correct"],index_only=a["correct"] and not b["correct"],
                          time_only=b["correct"] and not a["correct"], neither=not (a["correct"] or b["correct"])))
    assert len(joint)==192
    summary = dict(calls=len(raw),invalid=sum(c["value"] is None for c in cases),
                   input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6),
                   groups={name:summarize(g) for name,g in groups.items()},
                   joint={event:{k:sum(r[k] for r in joint if r["event"]==event)
                        for k in ("agreement","both","index_only","time_only","neither")}
                        for event in ("entry","exit")})
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [("cases",cases),("joint",joint),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["calls"],"calls",summary["invalid"],"invalid",summary["joint"])
