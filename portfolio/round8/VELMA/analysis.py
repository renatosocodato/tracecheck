"""Descriptive paired estimates for the occurrence experiment."""
from collections import Counter, defaultdict
from statistics import mean
import json


def contrast(rows, a, b):
    d = [(r["family"], int(r[a])-int(r[b])) for r in rows]
    loo = [100*mean(x for f,x in d if f!=omit) for omit in sorted({f for f,x in d})]
    return dict(n=len(d),gains=sum(x>0 for f,x in d),losses=sum(x<0 for f,x in d),
                pp=100*mean(x for f,x in d),loo_pp=[round(min(loo),5),round(max(loo),5)])


def classify(first,last,a,b):
    return {(a,b):"correct",(a,a):"always_first",(b,b):"always_last",
            (b,a):"reversed"}.get((first,last),"other")


def describe(rows):
    fields = ("A","B","matched","repeat","first","last","A_first","A_last","B_first","B_last",
              "A_same","B_same")
    return dict(n=len(rows),patterns=dict(Counter(r["pattern"] for r in rows)),
                **{field:sum(r[field] for r in rows) for field in fields})


def effect(rows,field,positive,negative):
    other = "distance" if field=="order" else "order"
    matched = defaultdict(dict)
    for r in rows:
        k = r["family"],r["entry"],r[other]
        matched[k]["family"] = r["family"]
        matched[k][r[field]] = r["repeat"]
        matched[k][r[field]+"_control"] = r["matched"]
    g = list(matched.values())
    return dict(repeat=contrast(g,positive,negative),
                control=contrast(g,positive+"_control",negative+"_control"))


def score(items, log, out, parse, check_tokens, root):
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items,[r["input_ids"] for r in raw])
    blocks = defaultdict(dict)
    cases = []
    for job,r in zip(items,raw,strict=True):
        assert job["uid"]==r["uid"] and job["prompt"]==r["prompt"]
        assert r["tokens"]==len(r["input_ids"]) and 1<=len(r["output_ids"])<=32
        assert r["stop"] in ("eog","limit")
        starts = r["starts"]
        assert len(starts)==16 and starts==sorted(set(starts))
        gap = 5 if job["distance"]=="near" else 9
        assert all(b-a==gap for a,b in zip(starts[::2],starts[1::2]))
        value,status = parse(r["raw"],r["stop"])
        row = {k:v for k,v in job.items() if k!="prompt"}
        row.update(value=value,status=status,correct=value==job["truth"],gap=gap)
        cases.append(row)
        blocks[job["family"],job["entry"],job["order"],job["distance"]][job["condition"],job["rule"]] = row
    assert len(blocks)==64
    joint = []
    for (family,entry,order,distance),group in sorted(blocks.items()):
        assert len(group)==6
        f,l = group["AB","first"],group["AB","last"]
        a,b = f["a"],f["b"]
        assert group["A","first"]["truth"]==f["truth"]==a
        assert group["B","last"]["truth"]==l["truth"]==b
        r = dict(family=family,entry=entry,order=order,distance=distance,
                 first=f["correct"],last=l["correct"],repeat=f["correct"] and l["correct"],
                 pattern=classify(f["value"],l["value"],a,b),a=a,b=b,
                 answers={k+"_"+s:v["value"] for (k,s),v in group.items()})
        for control in ("A","B"):
            x,y = group[control,"first"],group[control,"last"]
            r[control+"_first"],r[control+"_last"] = x["correct"],y["correct"]
            r[control] = x["correct"] and y["correct"]
            r[control+"_same"] = x["value"] is not None and x["value"]==y["value"]
        r["matched"] = r["A_first"] and r["B_last"]
        joint.append(r)
    summary = dict(calls=len(raw),invalid=sum(r["value"] is None for r in cases),
                   input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6), overall=describe(joint),
                   repetition=contrast(joint,"repeat","matched"),
                   first=contrast(joint,"first","A_first"),last=contrast(joint,"last","B_last"),
                   signal_first_minus_time_first=effect(joint,"order","signal_first","time_first"),
                   far_minus_near=effect(joint,"distance","far","near"))
    for field in ("entry","order","distance","family"):
        summary["by_"+field] = {k:describe([r for r in joint if r[field]==k])
                                 for k in sorted({r[field] for r in joint})}
    summary["cells"] = {o+"_"+d:describe([r for r in joint if r["order"]==o and r["distance"]==d])
                       for o in ("time_first","signal_first") for d in ("near","far")}
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [("cases",cases),("joint",joint),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["calls"],"calls",summary["invalid"],"invalid",summary["overall"])
