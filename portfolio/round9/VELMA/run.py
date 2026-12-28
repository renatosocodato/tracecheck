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
    folder = root/"portfolio/round8/VELMA"
    cases = json.loads((folder/"cases.json").read_text())
    archive = {r["uid"]:r for r in map(json.loads,(folder/"raw.jsonl").read_text().splitlines())}
    jobs = []
    for family in sorted({c["family"] for c in cases}):
        src = min((c for c in cases if c["family"]==family and c["condition"]=="AB" and c["rule"]=="first"),
                  key=lambda c:(c["value"]!=10,c["uid"]))
        original = archive[src["uid"]]["prompt"]
        base = render(src["times"],src["signal"],src["order"],src["distance"])
        i,j = [k for k,x in enumerate(src["signal"]) if x==src["target"]]
        for shifted in (0,1):
            t = [v+shifted if k<i else v for k,v in enumerate(src["times"])]
            t[-1] -= shifted
            assert sorted(set(t))==t and t[i]==src["a"] and t[j]==src["b"]
            for permuted in (0,1):
                order = list(range(8))
                if permuted:
                    for u,v in [(0,1),(6,7),(i,j)]:
                        order[u],order[v]=order[v],order[u]
                times = [t[k] for k in order]
                signal = [src["signal"][k] for k in order]
                data = render(times,signal,src["order"],src["distance"])
                for wording,words in [("ordinal",("first","last")),("temporal",("earliest","latest"))]:
                    for end,word in enumerate(words):
                        prompt = original.replace(base,data).replace("first occurrence",word+" occurrence")
                        jobs.append(dict(uid=f"{family}-{shifted}-{permuted}-{word}",family=family,
                            source=src["uid"],prior_first=src["value"],shifted=shifted,permuted=permuted,
                            wording=wording,word=word,end=end,times=times,signal=signal,target=src["target"],
                            truth=t[(i,j)[end]],other=t[(j,i)[end]],old=(10,90)[end],
                            chronological=t[-end],textual=times[-end],prompt=prompt))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==128
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    lengths = defaultdict(set)
    for job,ids in zip(items,encodings,strict=True):
        lengths[job["word"]].add(len(ids))
    assert len(lengths)==4 and all(len(v)==1 and max(v)<=256 for v in lengths.values())
    print(dict(lengths),flush=True)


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
