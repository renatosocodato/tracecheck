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
MARKS = dict(neutral=(), target=(2, 5), early=(1, 4), late=(3, 6), inner=(3, 4))


def load(root):
    folder = root / "portfolio/round2/VELMA"
    truths = {c["uid"]: c["truth"] for c in json.loads((folder/"cases.json").read_text())
              if c["mode"] == "trace" and c["order"] == "0"}
    jobs = []
    for line in (folder/"raw.jsonl").read_text().splitlines():
        src = json.loads(line)
        key = src["uid"]
        if key not in truths:
            continue
        prompt = src["prompt"]
        t, signal, (low, high) = map(json.loads, re.findall(r"\[[\d, ]+\]", prompt))
        active = [i for i, x in enumerate(signal) if low <= x <= high]
        assert active == [1, 2, 3] and len(t) == 6 and t[4]-t[1] == truths[key]
        family, sister, shift, _ = key.split("-")
        for arm, marks in MARKS.items():
            segment = "[" + ", ".join(("marked" if i in marks else "normal")
                                       + " " + str(x) for i, x in enumerate(t, 1)) + "]"
            # Ensure the same leading space for every tag.
            segment = "[ " + segment[1:]
            text = prompt.replace(str(t), segment, 1)
            assert text.replace(segment, str(t), 1) == prompt and text != prompt
            jobs.append(dict(uid=key+"-"+arm, source=key, arm=arm, family=family,
                             sister=sister, shift=int(shift), truth=truths[key], prompt=text,
                             gap=t[marks[1]-1]-t[marks[0]-1] if marks else None))
    assert len(truths) == 32 and len(jobs) == len({j["prompt"] for j in jobs}) == 160
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    groups = defaultdict(dict)
    for job, ids in zip(items, encodings, strict=True):
        groups[job["source"]][job["arm"]] = ids
    positions = {}
    replacements = set()
    for source, arms in groups.items():
        base = arms["neutral"]
        assert set(arms) == set(MARKS) and len(base) <= 256
        slots = {}
        for arm, ids in arms.items():
            assert len(ids) == len(base)
            diff = [i for i, (a, b) in enumerate(zip(base, ids)) if a != b]
            positions[source+"-"+arm] = [i+1 for i in diff]
            for slot, i in zip(MARKS[arm], diff, strict=True):
                assert slots.setdefault(slot, i) == i
                replacements.add((base[i], ids[i]))
        assert all(slots[i] < slots[i+1] for i in range(1, 6))
    assert len(replacements) == 1
    return positions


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
    score(items, args.log, args.out, parse, check_tokens, MARKS)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
