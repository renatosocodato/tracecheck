"""Paired development analysis. No model dependencies."""
from collections import defaultdict
import json
from statistics import mean, median


def paired(a, b):
    assert set(a) == set(b)
    differences = {k:int(a[k])-int(b[k]) for k in a}
    families = {k.split("-")[0] for k in a}
    omitted = [100*mean(d for k,d in differences.items() if k.split("-")[0] != f)
               for f in families]
    return dict(n=len(a), gained=sum(d>0 for d in differences.values()),
                lost=sum(d<0 for d in differences.values()),
                delta_pp=100*mean(differences.values()),
                loo_pp=[round(min(omitted), 5), round(max(omitted), 5)])


def summarize(rows):
    vals = [r for r in rows if r["value"] is not None]
    shifts = [r["delta"] for r in rows if r["delta"] is not None]
    expected = 0 if rows[0]["task"] == "entry" else 5
    return dict(n=len(rows), valid=len(vals), correct=sum(r["correct"] for r in rows),
                mae_s=mean(abs(r["value"]-r["truth"]) for r in vals) if vals else None,
                expected_shift=expected, shift_valid=len(shifts),
                shift_hits=sum(d == expected for d in shifts),
                median_shift=median(shifts) if shifts else None)


def score(items, log, out, parse, check_tokens, arms):
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items, [r["input_ids"] for r in raw])
    records = defaultdict(dict)
    for job, row in zip(items, raw, strict=True):
        assert job["uid"] == row["uid"] and job["prompt"] == row["prompt"]
        assert row["tokens"] == len(row["input_ids"])
        assert 1 <= len(row["output_ids"]) <= 32 and row["stop"] in ("eog","limit")
        value, status = parse(row["raw"], row["stop"])
        case = {k:v for k,v in job.items() if k != "prompt"}
        case.update(value=value, status=status, correct=value == job["truth"])
        records[job["arm"], job["task"]][job["source"]] = case
    summary = dict(calls=len(raw), input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6),
                   invalid=sum(r["value"] is None for group in records.values() for r in group.values()),
                   conditions={}, contrasts={}, joint={}, families={})
    hits = {}
    joint = []
    sub = records["neutral","subtraction"]
    for arm in arms:
        both = {}
        for key in sorted(sub):
            e, x, d = (records[arm,t][key] for t in ("entry","exit","duration"))
            assert x["truth"]-e["truth"] == d["truth"] == sub[key]["truth"]
            diff = None if None in (x["value"],e["value"]) else x["value"]-e["value"]
            both[key] = e["correct"] and x["correct"]
            records[arm,"difference"][key] = dict(d,uid=key+"-"+arm+"-difference",
                task="difference",status="derived",value=diff,correct=diff==d["truth"])
            joint.append(dict(source=key, arm=arm, family=e["family"], both=both[key],
                              entry=e["value"], exit=x["value"], duration=d["value"],
                              difference=diff, truth=d["truth"], supplied=sub[key]["value"],
                              agreement=diff is not None and diff == d["value"],
                              direct_correct=d["correct"], supplied_correct=sub[key]["correct"]))
        hits[arm,"both"] = both
        group = [r for r in joint if r["arm"] == arm]
        summary["joint"][arm] = dict(both=sum(both.values()),
            agreement=sum(r["agreement"] for r in group),
            both_and_direct=sum(r["both"] and r["direct_correct"] for r in group),
            both_missed_direct_supplied_ok=sum(r["both"] and not r["direct_correct"]
                                              and r["supplied_correct"] for r in group))
    cases = []
    for (arm,task), block in sorted(records.items()):
        assert len(block) == 32
        hits[arm,task] = {k:r["correct"] for k,r in block.items()}
        for k,r in block.items():
            r["delta"] = None
            if r["shift"] == 5:
                old = block[k.replace("-5-trace","-0-trace")]
                assert r["truth"]-old["truth"] == (0 if task == "entry" else 5)
                if None not in (r["value"],old["value"]):
                    r["delta"] = r["value"]-old["value"]
            cases.append(r)
        summary["conditions"][arm+"_"+task] = summarize(list(block.values()))
    for f in sorted({r["family"] for r in cases}):
        summary["families"][f] = {a+"_"+t:sum(v for k,v in g.items() if k.startswith(f+"-"))
                                   for (a,t),g in hits.items()}
    for task in ("entry","exit","duration","difference","both"):
        for control in ("neutral","marked"):
            summary["contrasts"][task+"_vs_"+control] = paired(hits["explicit",task],hits[control,task])
    for arm in arms:
        summary["contrasts"]["supplied_vs_"+arm] = paired(hits["neutral","subtraction"],hits[arm,"duration"])
        summary["contrasts"]["derived_vs_"+arm] = paired(hits[arm,"difference"],hits[arm,"duration"])
    out.mkdir(exist_ok=True, parents=True)
    for name,obj in [("cases",cases),("joint",joint),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["calls"], "calls", summary["invalid"], "invalid", summary["joint"])
