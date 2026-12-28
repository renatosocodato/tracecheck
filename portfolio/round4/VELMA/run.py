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
ARMS = ("neutral", "marked", "explicit")
QUESTIONS = dict(entry="At what time in seconds does the signal first enter the band?",
                 exit="At what time in seconds does the signal first exit the band after entering it?",
                 duration="How many seconds does the signal spend in the band?")


def load(root):
    folder = root / "portfolio/round3/VELMA"
    cases = {c["uid"]: c for c in json.loads((folder/"cases.json").read_text())}
    jobs = []
    for line in (folder/"raw.jsonl").read_text().splitlines():
        row = json.loads(line)
        c = cases[row["uid"]]
        if c["arm"] != "neutral":
            continue
        p = row["prompt"]
        t = list(map(int, re.findall(r"normal (\d+)", p)))
        x, (lo, hi) = map(json.loads, re.findall(r"\[[\d, ]+\]", p))
        assert [i for i,v in enumerate(x) if lo <= v <= hi] == [1,2,3]
        assert len(t) == 6 and t[4]-t[1] == c["truth"]
        gold = dict(entry=t[1], exit=t[4], duration=c["truth"], subtraction=c["truth"])
        base = p.replace("Calculate the duration. ", "")
        assert base != p and QUESTIONS["duration"] in base
        for arm in ARMS:
            tags = ["normal"]*6
            if arm != "neutral":
                tags[1], tags[4] = ("entry", "exit") if arm == "explicit" else ("marked", "marked")
            labels = iter(tags)
            context = re.sub(r"normal (?=\d)", lambda m: next(labels)+" ", base)
            queries = QUESTIONS.copy()
            if arm == "neutral":
                queries["subtraction"] = f"What is {t[4]} minus {t[1]}?"
            for task, question in queries.items():
                jobs.append(dict(uid=f"{c['source']}-{arm}-{task}", source=c["source"],
                                 family=c["family"], sister=c["sister"], shift=c["shift"],
                                 arm=arm, task=task, truth=gold[task],
                                 prompt=context.replace(QUESTIONS["duration"], question)))
    assert len(jobs) == len({j["uid"] for j in jobs}) == len({j["prompt"] for j in jobs}) == 320
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    groups = defaultdict(dict)
    for job, ids in zip(items, encodings, strict=True):
        assert len(ids) <= 256
        groups[job["source"],job["task"]][job["arm"]] = ids
    patterns = set()
    for (_, task), arms in groups.items():
        if task == "subtraction":
            assert set(arms) == {"neutral"}
            continue
        a, b, c = (arms[k] for k in ARMS)
        assert len(a) == len(b) == len(c)
        changes = [(x,y,z) for x,y,z in zip(a,b,c) if x != y or x != z]
        assert len(changes) == 2 and all(len(set(triple)) == 3 for triple in changes)
        assert changes[0][:2] == changes[1][:2] and changes[0][2] != changes[1][2]
        patterns.add(tuple(changes))
    assert len(patterns) == 1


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
    print("All 32 groups token matched", flush=True)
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
    score(items, args.log, args.out, parse, check_tokens, ARMS)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
