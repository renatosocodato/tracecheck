"""Descriptive paired analysis. The family is the omission unit."""
import json
from collections import defaultdict, Counter
from statistics import mean


def contrast(pairs, field="correct"):
    diffs = [(a["family"], int(a[field])-int(b[field])) for a,b in pairs]
    assert all(a["family"]==b["family"] for a,b in pairs)
    loo = [100*mean(d for f,d in diffs if f!=omit) for omit in sorted({f for f,d in diffs})]
    return dict(n=len(diffs),gains=sum(d>0 for f,d in diffs),losses=sum(d<0 for f,d in diffs),
                pp=100*mean(d for f,d in diffs),loo_pp=[round(min(loo),5),round(max(loo),5)])


def describe(group):
    valid = [r for r in group if r["value"] is not None]
    return dict(n=len(group),valid=len(valid),correct=sum(r["correct"] for r in group),
                last_hits=sum(r["last_hit"] for r in group),
                mae=mean(abs(r["value"]-r["truth"]) for r in valid) if valid else None)


def summarize(rows):
    by_key = {(r["family"],r["last"],r["advance"],r["inside"]):r for r in rows}
    assert len(by_key)==64
    temporal = [(a,by_key[f,p,0,i]) for (f,p,t,i),a in by_key.items() if t==1]
    amplitude = [(a,by_key[f,p,t,0]) for (f,p,t,i),a in by_key.items() if i==1]
    result = describe(rows)
    result["time_pairs"] = dict(n=len(temporal),
        minus_one=sum(a["value"] is not None and b["value"] is not None and a["value"]==b["value"]-1
                      for a,b in temporal),
        unchanged=sum(a["value"] is not None and a["value"]==b["value"] for a,b in temporal),
        tracks_last=None if rows[0]["task"]=="index" else sum(a["last_hit"] and b["last_hit"] for a,b in temporal))
    result["amplitude_pairs"] = dict(changed=sum(a["value"]!=b["value"] for a,b in amplitude),
                                      accuracy=contrast(amplitude),last_selection=contrast(amplitude,"last_hit"))
    for name in ("family","last","inside","advance"):
        result["by_"+name] = {k:describe([r for r in rows if r[name]==k]) for k in sorted({r[name] for r in rows})}
    return result


def score(items, log, out, parse, check_tokens, root):
    raw = [json.loads(l) for l in log.read_text().splitlines()]
    check_tokens(items,[r["input_ids"] for r in raw])
    old = {r["prompt"]:r for r in map(json.loads,(root/"portfolio/round5/VELMA/raw.jsonl").read_text().splitlines())}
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
        prev = old.get(r["prompt"])
        assert bool(prev)==(not job["advance"] and not job["inside"] and job["task"] in ("index","direct"))
        if prev:
            assert r["input_ids"]==prev["input_ids"]
        row.update(value=value,status=status,position=position,correct=value==job["truth"],
                   last_hit=position==job["last"],tokens=r["tokens"],
                   repeat_match=None if not prev else r["output_ids"]==prev["output_ids"])
        cases.append(row)
        groups[row["task"]].append(row)
        blocks[row["uid"].rsplit("-",1)[0]][row["task"]] = row
    assert len(blocks)==64 and all(len(g)==6 for g in blocks.values())
    joint = []
    for key,b in sorted(blocks.items()):
        index,direct,lookup = b["index"],b["direct"],b["entry_index"]
        joint.append(dict(key=key,index_correct=index["correct"],lookup_correct=lookup["correct"],
                          direct_correct=direct["correct"],agreement=index["position"] is not None
                          and index["position"]==direct["position"],
                          answers={k:v["value"] for k,v in b.items()}))
    summary = dict(calls=len(raw),invalid=sum(r["value"] is None for r in cases),
                   input_tokens=sum(r["tokens"] for r in raw),
                   output_tokens_with_eog=sum(len(r["output_ids"]) for r in raw),
                   seconds=round(sum(r["seconds"] for r in raw),6),
                   repeated=sum(r["repeat_match"] is not None for r in cases),
                   reproduced=sum(r["repeat_match"] is True for r in cases),
                   tasks={k:summarize(g) for k,g in groups.items()},
                   index_lookup_direct=dict(Counter("".join(str(int(r[k])) for k in
                        ("index_correct","lookup_correct","direct_correct")) for r in joint)),
                   index_direct_agreement=sum(r["agreement"] for r in joint),contrasts={})
    for a,b in [("entry_index","entry_amplitude"),("last_index","last_amplitude"),
                ("entry_index","direct"),("entry_amplitude","direct")]:
        summary["contrasts"][a+"_minus_"+b] = contrast([(g[a],g[b]) for g in blocks.values()])
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [("cases",cases),("joint",joint),("summary",summary)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    print(summary["calls"],"calls",summary["invalid"],"invalid",summary["contrasts"])
