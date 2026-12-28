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
    folder = root/"portfolio/round5/VELMA"
    jobs = []
    for line in (folder/"raw.jsonl").read_text().splitlines():
        row = json.loads(line)
        family, side, pos, kind, event, unit = row["uid"].split("-")
        if (side,kind,event,unit)!=("0","boundary","entry","time") or pos=="4":
            continue
        last = int(pos)
        src = row["prompt"]
        t = list(map(int,re.findall(r"normal (\d+)",src)))
        x, band = map(json.loads,re.findall(r"\[[\d, ]+\]",src))
        lo,hi = band
        entry = last-2
        assert x[last-1] in band and x[entry-1] in band
        for advance in (0,1):
            for inside in (0,1):
                times, signal = t.copy(), x.copy()
                times[last-1] -= advance
                signal[last-1] += inside*(1 if x[last-1]==lo else -1)
                assert len(times)==len(signal)==8 and times==sorted(set(times))
                assert [i+1 for i,v in enumerate(signal) if lo<=v<=hi]==list(range(entry,last+1))
                assert signal.count(signal[entry-1])==signal.count(signal[last-1])==1
                assert sum(b-a for a,b,v in zip(times,times[1:],signal) if lo<=v<=hi)==t[last]-t[entry-1]
                context = src.split("\nAt what")[0].replace(str(x),str(signal))
                context = context.replace(f"normal {t[last-1]},",f"normal {times[last-1]},")
                questions = dict(index="At what reading index does the signal first enter the band?",
                                 direct="At what time in seconds does the signal first enter the band?")
                for name,i in [("entry",entry),("last",last)]:
                    questions[name+"_index"] = f"What is the time in seconds at reading index {i}?"
                    questions[name+"_amplitude"] = f"What is the time in seconds at signal value {signal[i-1]}?"
                for task,q in questions.items():
                    prompt = context+"\n"+q+"<|im_end|>\n<|im_start|>assistant\n"
                    if task=="direct" and not advance and not inside:
                        assert prompt==src
                    idx = last if task.startswith("last") else entry
                    jobs.append(dict(uid=f"{family}-{last}-{advance}-{inside}-{task}", family=family,
                                     last=last, advance=advance, inside=inside, times=times, signal=signal,
                                     band=band, task=task, prompt=prompt,
                                     truth=entry if task=="index" else times[idx-1]))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==384
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    groups = defaultdict(dict)
    lengths = defaultdict(set)
    for j,ids in zip(items,encodings,strict=True):
        groups[j["family"],j["last"],j["task"]][j["advance"],j["inside"]] = ids
        lengths[j["task"]].add(len(ids))
    assert len(groups)==96 and all(len(v)==1 and max(v)<=256 for v in lengths.values())
    for (_,_,task),g in groups.items():
        def changed(a,b):
            return {i for i,(u,v) in enumerate(zip(g[a],g[b],strict=True)) if u!=v}
        time = changed((0,0),(1,0))
        amp = changed((0,0),(0,1))
        assert len(time)==1 and time==changed((0,1),(1,1))
        assert len(amp) in ((2,4) if task=="last_amplitude" else (1,2))
        assert amp==changed((1,0),(1,1)) and not amp & time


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
    print("96 factorial blocks checked", flush=True)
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
