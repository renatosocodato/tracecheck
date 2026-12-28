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
def variants(prompt):
    t = [int(x)+10 for x in re.findall(r"normal (\d+)", prompt)]
    signal, band = map(json.loads, re.findall(r"\[[\d, ]+\]", prompt))
    x = [v+10 for v in signal]
    lo, hi = [v+10 for v in band]
    assert len(t) == len(x) == 6 and x[1] in (lo, hi)
    for pre in range(3):
        post = 2-pre
        times = [t[0]]+[t[0]+i+1 for i in range(pre)]+t[1:5]+[t[4]+i+1 for i in range(post)]+[t[5]]
        assert len(times) == 8 and times == sorted(set(times))
        for kind in ("boundary", "inside"):
            values = [x[0]]*(1+pre)+x[1:5]+[x[4]]*post+[x[5]]
            if kind == "inside":
                values[pre+1] += 1 if x[1] == lo else -1
                assert lo < values[pre+1] < hi
            active = [i+1 for i,v in enumerate(values) if lo <= v <= hi]
            assert active == [pre+2, pre+3, pre+4]
            duration = sum(b-a for a,b,v in zip(times,times[1:],values) if lo <= v <= hi)
            assert duration == t[4]-t[1] == times[pre+4]-times[pre+1]
            yield dict(times=times, signal=values, band=[lo,hi], kind=kind,
                       last=pre+4, duration=duration)


def load(root):
    jobs = []
    folder = root/"portfolio/round4/VELMA"
    for line in (folder/"raw.jsonl").read_text().splitlines():
        r = json.loads(line)
        if not r["uid"].endswith("-0-trace-neutral-entry"):
            continue
        family, sister = r["uid"].split("-")[:2]
        for data in variants(r["prompt"]):
            context = ("<|im_start|>system\nAnswer with one integer only.<|im_end|>\n"
                       "<|im_start|>user\nTime (s): [ "+", ".join(f"normal {v}" for v in data["times"])+
                       f"]. Signal: {data['signal']}. Closed band: {data['band']}. "
                       "Each reading holds until the next timestamp. Count only time up to the last timestamp. "
                       "Reading indices start at 1.\n")
            for event, body in [("entry","enter the band"),("exit","exit the band after entering it")]:
                idx = data["last"] + (-2 if event=="entry" else 1)
                for unit, name in [("index","reading index"),("time","time in seconds")]:
                    text = context+f"At what {name} does the signal first {body}?<|im_end|>\n<|im_start|>assistant\n"
                    uid = f"{family}-{sister}-{data['last']}-{data['kind']}-{event}-{unit}"
                    jobs.append(dict(data, uid=uid, family=family, sister=sister, event=event,
                                     unit=unit, gold_index=idx, prompt=text))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==384
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    lengths = defaultdict(set)
    groups = defaultdict(dict)
    for job, ids in zip(items, encodings, strict=True):
        lengths[job["event"],job["unit"]].add(len(ids))
        groups[job["uid"].replace("-inside-", "-boundary-")][job["kind"]] = ids
    assert len(lengths)==4 and all(len(v)==1 and max(v)<=256 for v in lengths.values())
    assert len(groups)==192
    for g in groups.values():
        assert sum(a!=b for a,b in zip(g["inside"],g["boundary"],strict=True)) == 1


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
    print("All 192 pairs token matched", flush=True)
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
    score(items, args.log, args.out, parse, check_tokens)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
