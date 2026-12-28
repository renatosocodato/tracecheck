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



def render(times, signal, order, distance):
    records = []
    for t,x in zip(times,signal,strict=True):
        fields = [f"time {t}",f"signal {x}"]
        if order=="signal_first":
            fields.reverse()
        fields.insert(1 if distance=="far" else 2,"sample status valid")
        records.append(", ".join(fields))
    return "; ".join(records)


def load(root):
    jobs = []
    for c in json.loads((root/"portfolio/round7/VELMA/cases.json").read_text()):
        if c["task"]!="direct" or c["count"]!=3 or c["layout"]!="pairs":
            continue
        family,entry,t = c["family"],c["entry"],c["times"]
        i,j = entry-1,entry+1
        target,other = c["signal"][i],c["signal"][j]
        assert target!=other and {target,other}==set(c["band"])
        for condition in ("A","B","AB"):
            x = c["signal"].copy()
            x[i] = target if "A" in condition else other
            x[j] = target if "B" in condition else other
            hits = [k for k,v in enumerate(x) if v==target]
            assert hits=={"A":[i],"B":[j],"AB":[i,j]}[condition]
            for order in ("time_first","signal_first"):
                for distance in ("near","far"):
                    data = render(t,x,order,distance)
                    for rule in ("first","last"):
                        idx = hits[0] if rule=="first" else hits[-1]
                        prompt = ("<|im_start|>system\nAnswer with one integer only.<|im_end|>\n"
                                  "<|im_start|>user\nReadings (time in seconds): "+data+
                                  f". Closed band: {c['band']}. Each reading holds until the next timestamp. "
                                  "Count only time up to the last timestamp. Reading indices start at 1.\n"
                                  f"What is the time in seconds of the {rule} occurrence of signal value {target}?"
                                  "<|im_end|>\n<|im_start|>assistant\n")
                        jobs.append(dict(uid=f"{family}-{entry}-{condition}-{order}-{distance}-{rule}",
                            family=family,entry=entry,condition=condition,order=order,distance=distance,
                            rule=rule,target=target,times=t,signal=x,band=c["band"],a=t[i],b=t[j],
                            truth=t[idx],prompt=prompt))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==384
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    assert len({len(v) for v in encodings})==1 and len(encodings[0])<=256
    groups = defaultdict(dict)
    for job,ids in zip(items,encodings,strict=True):
        groups[job["uid"].rsplit("-",1)[0]][job["rule"]] = ids
    assert len(groups)==192
    for g in groups.values():
        assert sum(a!=b for a,b in zip(g["first"],g["last"],strict=True))==1


def locations(model, item, ids):
    text = ""
    starts = []
    for i,token in enumerate(ids):
        text += model.detokenize([token],special=True).decode("utf8")
        if re.search(r"(?:time|signal) [0-9]$",text):
            starts.append(i+1)
    assert text==item["prompt"] and len(starts)==16
    assert len({b-a for a,b in zip(starts[::2],starts[1::2])})==1
    assert text.index("time "+str(item["times"][0])) < text.index("signal "+str(item["signal"][0])) if item["order"]=="time_first" else text.index("time "+str(item["times"][0])) > text.index("signal "+str(item["signal"][0]))
    return starts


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
    starts = [locations(model,j,ids) for j,ids in zip(items,encodings,strict=True)]
    gaps = {d:{v[1]-v[0] for j,v in zip(items,starts) if j["distance"]==d} for d in ("near","far")}
    assert len(gaps["near"])==len(gaps["far"])==1 and min(gaps["far"])>max(gaps["near"])
    print("192 pairs checked",len(encodings[0]),gaps,flush=True)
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
            record = dict(uid=item["uid"], prompt=prompt, tokens=len(ids), input_ids=ids, starts=starts[i],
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
