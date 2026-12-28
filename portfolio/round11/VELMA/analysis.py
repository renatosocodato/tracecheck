"""Family-paired factorial analysis."""
from collections import Counter, defaultdict
from statistics import mean
import json



def estimate(d):
    loo = [100*mean(v for k,v in d.items() if k[0]!=f) for f in sorted({k[0] for k in d})]
    return dict(n=len(d),pp=100*mean(d.values()),loo_pp=[round(min(loo),5),round(max(loo),5)])


def compare(blocks,a,b):
    d = {k:g[a]["both"]-g[b]["both"] for k,g in blocks.items()}
    return dict(estimate(d),gains=sum(v>0 for v in d.values()),losses=sum(v<0 for v in d.values()),
                changed_answers=sum(g[a][w]!=g[b][w] for g in blocks.values() for w in ("early","late")))


def classify(x,y,a,b):
    return {(a,b):"correct",(b,a):"reversed",(a,a):"early_twice",(b,b):"late_twice"}.get((x,y),"outside")


def describe(rows):
    return dict(n=len(rows),patterns=dict(Counter(r["pattern"] for r in rows)),
                **{k:sum(r[k] for r in rows) for k in ("both","early_hit","late_hit","other_hits")})


def score(items, log, out, parse, check_tokens, root):
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items,[r["input_ids"] for r in raw])
    groups = defaultdict(dict)
    cases = []
    for job,r in zip(items,raw,strict=True):
        assert job["uid"]==r["uid"] and job["prompt"]==r["prompt"]
        assert r["tokens"]==len(r["input_ids"]) and 1<=len(r["output_ids"])<=32
        assert r["stop"] in ("eog","limit")
        value,status = parse(r["raw"],r["stop"])
        row = {k:v for k,v in job.items() if k!="prompt"}
        row.update(value=value,status=status,correct=value==job["truth"])
        cases.append(row)
        groups[job["family"],job["query"],job["role"]][job["word"]] = row
    blocks = defaultdict(dict)
    joint = []
    for (f,q,role),g in sorted(groups.items()):
        x,y = g["earliest"],g["latest"]
        assert x["times"]==y["times"] and x["signal"]==y["signal"]
        assert x["truth"]==y["other"]<y["truth"]==x["other"]
        pair = dict(family=f,query=q,role=role,arm=x["arm"],slot=x["slot"],swapped=x["swapped"],
                    early=x["value"],late=y["value"],early_hit=x["correct"],late_hit=y["correct"],
                    both=x["correct"] and y["correct"],other_hits=sum(r["value"]==r["other"] for r in (x,y)),
                    pattern=classify(x["value"],y["value"],x["truth"],y["truth"]))
        blocks[f,q][role] = pair
        joint.append(pair)
    assert len(blocks)==16 and len(joint)==64
    summary = dict(calls=len(raw),invalid=sum(r["value"] is None for r in cases),
                   input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6),
                   families={},cells={},contrasts={},swap_effects={})
    roles = ("control","relevant","irrelevant","both")
    families = sorted({r["family"] for r in cases})
    for role in roles:
        rows = [r for r in joint if r["role"]==role]
        cell = describe(rows)
        for field in ("query","slot"):
            cell["by_"+field] = {k:describe([r for r in rows if r[field]==k])
                                 for k in sorted({r[field] for r in rows})}
        summary["cells"][role] = cell
    for f in families:
        summary["families"][f] = {role:describe([blocks[f,q][role] for q in "AB"]) for role in roles}
    for a,b in [("relevant","control"),("irrelevant","control"),("both","relevant"),
                ("both","irrelevant"),("relevant","irrelevant")]:
        summary["contrasts"][a+"_minus_"+b] = compare(blocks,a,b)
    summary["interaction"] = estimate({k:g["both"]["both"]-g["relevant"]["both"]
                                       -g["irrelevant"]["both"]+g["control"]["both"]
                                       for k,g in blocks.items()})
    for label in ("A","B",3,4):
        effects = {k:{} for k in ("relevant","irrelevant")}
        for (f,q),g in blocks.items():
            for role in effects:
                if label in (g[role]["arm"],g[role]["swapped"]):
                    effects[role][f,q] = g[role]["both"]-g["control"]["both"]
        diffs = defaultdict(int)
        for role,values in effects.items():
            assert len(values)==8
            for (f,q),v in values.items():
                diffs[f,0] += v if role=="relevant" else -v
        summary["swap_effects"][str(label)] = dict(
            relevant=estimate(effects["relevant"]),irrelevant=estimate(effects["irrelevant"]),
            difference=estimate(diffs))
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [("cases",cases),("joint",joint),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["calls"],"calls",summary["invalid"],"invalid",summary["contrasts"])
