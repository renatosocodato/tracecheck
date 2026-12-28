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


def render(times, signal, layout):
    t = [f"time {v}" for v in times]
    x = [f"signal {v}" for v in signal]
    if layout == "lists":
        return ", ".join(t)+"; "+", ".join(x)
    return "; ".join(f"{a}, {b}" for a,b in zip(t,x,strict=True))


def load(root):
    folder = root/"portfolio/round6/VELMA"
    jobs = []
    for c in json.loads((folder/"cases.json").read_text()):
        if c["task"]!="direct" or c["advance"] or c["inside"]:
            continue
        entry = c["last"]-2
        family,band = c["family"],c["band"]
        for count in (2,3):
            times,signal = c["times"].copy(), c["signal"].copy()
            if count==2:
                times.pop(entry)
                signal.pop(entry)
                times.insert(-1,times[-2]+1)
                signal.insert(-1,signal[-2])
            last = entry+count-1
            assert len(times)==len(signal)==8 and times==sorted(set(times))
            assert [i+1 for i,v in enumerate(signal) if band[0]<=v<=band[1]]==list(range(entry,last+1))
            assert times[last-1:last+1]==c["times"][c["last"]-1:c["last"]+1]
            assert times[entry-1]==c["times"][entry-1]
            assert signal.count(signal[entry-1])==signal.count(signal[last-1])==1
            questions = dict(index="At what reading index does the signal first enter the band?",
                             direct="At what time in seconds does the signal first enter the band?")
            for name,i in [("entry",entry),("last",last)]:
                questions[name+"_index"] = f"What is the time in seconds at reading index {i}?"
                questions[name+"_amplitude"] = f"What is the time in seconds at signal value {signal[i-1]}?"
            for layout in ("lists","pairs"):
                text = ("<|im_start|>system\nAnswer with one integer only.<|im_end|>\n"
                        "<|im_start|>user\nReadings (time in seconds): "+render(times,signal,layout)+
                        f". Closed band: {band}. Each reading holds until the next timestamp. "
                        "Count only time up to the last timestamp. Reading indices start at 1.\n")
                for task,q in questions.items():
                    target = last if task.startswith("last") else entry
                    jobs.append(dict(uid=f"{family}-{entry}-{count}-{layout}-{task}",
                        family=family,entry=entry,count=count,last=last,layout=layout,task=task,
                        times=times,signal=signal,band=band,truth=entry if task=="index" else times[target-1],
                        prompt=text+q+"<|im_end|>\n<|im_start|>assistant\n"))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==384
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    lengths = defaultdict(set)
    groups = defaultdict(dict)
    for j,ids in zip(items,encodings,strict=True):
        lengths[j["task"]].add(len(ids))
        groups[j["family"],j["entry"],j["count"],j["task"]][j["layout"]] = ids
    assert len(groups)==192 and all(len(v)==1 and max(v)<=256 for v in lengths.values())
    for g in groups.values():
        assert len(g["lists"])==len(g["pairs"]) and g["lists"]!=g["pairs"]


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
    print("192 matched comparisons checked", flush=True)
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
