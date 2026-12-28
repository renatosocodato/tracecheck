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


def effects(d):
    assert set(d)=={"A3","A4","B3","B4"}
    pa = d["A3"]-d["A4"]
    pb = d["B3"]-d["B4"]
    i3 = d["A3"]-d["B3"]
    i4 = d["A4"]-d["B4"]
    return dict(position_A=pa,position_B=pb,identity_3=i3,identity_4=i4,
                position=(pa+pb)/2,identity=(i3+i4)/2,interaction=pa-pb)


def score(items, log, out, parse, check_tokens, root):
    folder = root/"portfolio/round11/VELMA"
    archive = {r["uid"]:r for r in map(json.loads,(folder/"raw.jsonl").read_text().splitlines())}
    old = json.loads((folder/"cases.json").read_text())
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items,[r["input_ids"] for r in raw])
    groups = defaultdict(dict)
    cases = []
    for c in old:
        value,_ = parse(archive[c["uid"]]["raw"],archive[c["uid"]]["stop"])
        assert value==c["value"] and c["correct"]==(value==c["truth"])
        groups[11,c["family"],c["query"],c["role"]][c["word"]] = c
    for job,r in zip(items,raw,strict=True):
        assert job["uid"]==r["uid"] and job["prompt"]==r["prompt"]
        assert r["tokens"]==len(r["input_ids"]) and 1<=len(r["output_ids"])<=32
        assert r["stop"] in ("eog","limit")
        value,status = parse(r["raw"],r["stop"])
        row = {k:v for k,v in job.items() if k!="prompt"}
        row.update(value=value,status=status,correct=value==job["truth"])
        cases.append(row)
        groups[12,job["family"],job["query"],job["role"]][job["word"]] = row
    blocks = defaultdict(dict)
    joint = []
    for (rnd,f,q,role),g in sorted(groups.items()):
        x,y = g["earliest"],g["latest"]
        assert x["times"]==y["times"] and x["signal"]==y["signal"]
        assert x["truth"]==y["other"]<y["truth"]==x["other"]
        pair = dict(round=rnd,family=f,query=q,role=role,arm=x["arm"],slot=x["slot"],swapped=x["swapped"],
                    early=x["value"],late=y["value"],early_hit=x["correct"],late_hit=y["correct"],
                    both=x["correct"] and y["correct"],other_hits=sum(r["value"]==r["other"] for r in (x,y)),
                    pattern=classify(x["value"],y["value"],x["truth"],y["truth"]))
        blocks[f,rnd,q][role] = pair
        joint.append(pair)
    assert len(blocks)==32 and len(joint)==128
    summary = dict(new_calls=len(raw),invalid=sum(r["value"] is None for r in cases),
                   input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6),
                   families={},cells={},by_round={},contrasts={})
    roles = ("control","relevant","irrelevant","both")
    for rnd in (11,12):
        g = {k:v for k,v in blocks.items() if k[1]==rnd}
        summary["by_round"][rnd] = {role:describe([b[role] for b in g.values()]) for role in roles}
    families = sorted({r["family"] for r in cases})
    crossed = {}
    for (f,rnd,q),g in blocks.items():
        key = q+str(g["relevant"]["slot"])
        other = blocks[f,rnd,"B" if q=="A" else "A"]
        assert other["irrelevant"]["arm"]==q
        assert other["irrelevant"]["swapped"]==g["relevant"]["slot"]
        rel = g["relevant"]["both"]-g["control"]["both"]
        irr = other["irrelevant"]["both"]-other["control"]["both"]
        crossed[f,key] = dict(round=rnd,relevant=rel,irrelevant=irr,D=rel-irr,
                              rc=g["control"]["both"],ri=g["relevant"]["both"],
                              ic=other["control"]["both"],ii=other["irrelevant"]["both"])
    assert len(crossed)==32
    for f in families:
        data = {k:v for (family,k),v in crossed.items() if family==f}
        summary["families"][f] = dict(cells=data,effects=effects({k:v["D"] for k,v in data.items()}))
    for k in ("A3","A4","B3","B4"):
        g = {f:crossed[f,k] for f in families}
        summary["cells"][k] = dict(**{a:sum(v[a] for v in g.values()) for a in ("rc","ri","ic","ii")},
            D=estimate({(f,):v["D"] for f,v in g.items()}))
    for field in summary["families"][families[0]]["effects"]:
        summary["contrasts"][field] = estimate({(f,):summary["families"][f]["effects"][field] for f in families})
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [("cases",cases),("joint",joint),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["new_calls"],"calls",summary["invalid"],"invalid",summary["contrasts"])
