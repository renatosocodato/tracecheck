"""VELMA, development only. Offline scoring by default."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random
import re
from statistics import mean, median
import time

HERE = Path(__file__).resolve().parent
SEED = 15122026



def load(root):
    folder = root/"portfolio/round10/VELMA"
    cases = json.loads((folder/"cases.json").read_text())
    archive = {r["uid"]:r["prompt"] for r in map(json.loads,(folder/"raw.jsonl").read_text().splitlines())}
    jobs = []
    for c in cases:
        if c["arm"]!="C" or c["shifted"] or c["word"]!="earliest":
            continue
        f = c["family"]
        head,body = archive[c["uid"]].split("Readings (time in seconds): ")
        data,tail = body.split(". Closed band:")
        records = data.split("; ")
        t,x = c["times"],c["signal"].copy()
        i,j = [k for k,v in enumerate(x) if v==c["target"]]
        assert i in (2,3) and j==i+2
        k = 5 if i==2 else 2
        records[k] = records[k].replace(f"signal {x[k]}",f"signal {x[i+1]}")
        x[k] = x[i+1]
        targets = dict(A=x[i],B=x[k])
        slots = {a:[n for n,v in enumerate(x) if v==z] for a,z in targets.items()}
        assert sorted(slots.values())==[[2,4],[3,5]]
        for arm in ("C","A","B","AB"):
            order = list(range(8))
            for a in arm:
                if a!="C":
                    u,v = slots[a]
                    order[u],order[v] = order[v],order[u]
            text = head+"Readings (time in seconds): "+"; ".join(records[n] for n in order)+". Closed band:"+tail
            for query,z in targets.items():
                for end,word in enumerate(("earliest","latest")):
                    prompt = text.replace("earliest occurrence",word+" occurrence").replace(
                        f"signal value {c['target']}?",f"signal value {z}?")
                    role = {"C":"control","AB":"both"}.get(arm,"relevant" if arm==query else "irrelevant")
                    jobs.append(dict(uid=f"{f}-{arm}-{query}-{word}",family=f,arm=arm,query=query,role=role,
                        slot=slots[query][0]+1,swapped=slots[arm][0]+1 if arm in slots else None,
                        word=word,target=z,times=[t[n] for n in order],signal=[x[n] for n in order],
                        truth=t[slots[query][end]],other=t[slots[query][1-end]],prompt=prompt))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==128
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    groups = defaultdict(dict)
    for job,ids in zip(items,encodings,strict=True):
        assert len(ids)==190
        groups[job["family"],job["word"]][job["arm"],job["query"]] = ids
    assert len(groups)==16
    for g in groups.values():
        def changes(a,b):
            return {i for i,(u,v) in enumerate(zip(g[a],g[b])) if u!=v}
        q = changes(("C","A"),("C","B"))
        assert 1<=len(q)<=2 and min(q)>160
        for arm in ("A","B","AB"):
            assert changes((arm,"A"),(arm,"B"))==q
        a,b = [changes(("C","A"),(arm,"A")) for arm in ("A","B")]
        assert a and b and not a&b and not (a|b)&q
        assert changes(("C","A"),("AB","A"))==a|b
    print("16 factorial blocks checked",flush=True)


def parse(text, stop):
    if stop == "limit":
        return None, "limit"
    if not re.fullmatch(r"[0-9]+", text.strip()):
        return None, "format"
    return int(text.strip()), "integer"


def infer(root, directory, dest, items):
    import llama_cpp as ll
    import numpy as np
    assert ll.__version__ == "0.3.16" and ll.llama_supports_gpu_offload()
    files = json.loads((root / "P6/Lab/studies/commit.json").read_text())["large"]
    for name, digest in files.items():
        with (directory / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest
    model = ll.Llama(model_path=str(directory / sorted(files)[0]), n_ctx=512,
                     n_batch=256, n_threads=4, n_threads_batch=4, n_gpu_layers=-1,
                     seed=SEED, verbose=True)
    encodings = [model.tokenize(j["prompt"].encode(), add_bos=False, special=True) for j in items]
    check_tokens(items, encodings)
    assert all(model.detokenize(ids,special=True).decode()==j["prompt"] for ids,j in zip(encodings,items))
    with dest.open("x") as f:
        for i, item in enumerate(items):
            prompt = item["prompt"]
            ids = encodings[i]
            assert len(ids) <= 256
            start = time.perf_counter()
            model.reset()
            model.eval(ids)
            generated = []
            stop = "limit"
            for step in range(32):
                scores = np.ctypeslib.as_array(model._ctx.get_logits(), shape=(model.n_vocab(),))
                assert not np.isnan(scores).any()
                token = int(scores.argmax())
                generated.append(token)
                if ll.llama_token_is_eog(model._model.vocab, token):
                    stop = "eog"
                    break
                if step < 31:
                    model.eval([token])
            seconds = time.perf_counter() - start
            content = generated[:-1] if stop == "eog" else generated
            raw = model.detokenize(content, special=True).decode("utf8", errors="replace")
            record = dict(uid=item["uid"], prompt=prompt, tokens=len(ids), input_ids=ids,
                          output_ids=generated, raw=raw, stop=stop, seconds=round(seconds, 6))
            print(json.dumps(record), file=f, flush=True)
            print(i+1, flush=True)
    model.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=HERE.parents[2])
    parser.add_argument("--models", type=Path)
    parser.add_argument("--log", type=Path, default=HERE/"raw.jsonl")
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    items = load(args.root)
    if args.models:
        infer(args.root, args.models, args.log, items)
    from analysis import score
    score(items, args.log, args.out, parse, check_tokens, args.root)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
