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
    folder = root/"portfolio/round9/VELMA"
    cases = json.loads((folder/"cases.json").read_text())
    archive = {r["uid"]:r["prompt"] for r in map(json.loads,(folder/"raw.jsonl").read_text().splitlines())}
    jobs = []
    for c in cases:
        if c["permuted"] or c["wording"]!="temporal":
            continue
        f,s,w = c["family"],c["shifted"],c["word"]
        head,body = archive[c["uid"]].split("Readings (time in seconds): ")
        data,tail = body.split(". Closed band:")
        records = data.split("; ")
        i,j = [k for k,x in enumerate(c["signal"]) if x==c["target"]]
        assert len(records)==8 and 1<i<j<6 and j-i==2
        for arm in ("C","T","E","TE"):
            order = list(range(8))
            if "T" in arm:
                order[i],order[j] = order[j],order[i]
            if "E" in arm:
                order[0],order[1] = order[1],order[0]
                order[6],order[7] = order[7],order[6]
            prompt = (head+"Readings (time in seconds): "+"; ".join(records[k] for k in order)
                      +". Closed band:"+tail)
            if arm in ("C","TE"):
                assert prompt==archive[f"{f}-{s}-{int(arm=='TE')}-{w}"]
            jobs.append(dict(uid=f"{f}-{s}-{arm}-{w}",family=f,shifted=s,arm=arm,word=w,
                             target=c["target"],times=[c["times"][k] for k in order],
                             signal=[c["signal"][k] for k in order],truth=c["truth"],other=c["other"],
                             prompt=prompt))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==128
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    groups = defaultdict(dict)
    for job,ids in zip(items,encodings,strict=True):
        assert len(ids)==190
        groups[job["family"],job["shifted"],job["word"]][job["arm"]] = ids
    assert len(groups)==32
    for g in groups.values():
        def changes(arm):
            return {i for i,(a,b) in enumerate(zip(g["C"],g[arm])) if a!=b}
        t,e = changes("T"),changes("E")
        assert t and e and not t&e and changes("TE")==t|e
    print("32 matched factorial blocks",flush=True)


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
