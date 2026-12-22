"""Offline by default. Optional greedy production on 36 development inputs."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import re
import sys
import time

HERE = Path(__file__).resolve().parent
SEED = 15122026


def parse(text, stop):
    if stop == "limit":
        return None, "limit"
    if not re.fullmatch(r"[0-9]+", text.strip()):
        return None, "format"
    return int(text.strip()), "integer"


def load(root):
    folder = root / "portfolio/runs/pilot"
    sys.path.insert(0, str(folder))
    import pilot
    assert pilot.SEED == SEED
    scores = (folder / "scores.jsonl").read_text().splitlines()
    items = {}
    for (uid, prompt, gold, _), line in zip(pilot.jobs(), scores, strict=True):
        row = json.loads(line)
        assert uid == row["uid"] and pilot.digest(prompt) == row["prompt_sha256"]
        family, sister, shift, claim, rev, mode = uid.split("-")
        key = "-".join((family, sister, shift, mode))
        data = prompt.split("<|im_start|>user\n")[1].split("\nClaim:")[0]
        question = ("<|im_start|>system\nCalculate the duration. Answer with one integer only.<|im_end|>\n"
                    f"<|im_start|>user\n{data}\nHow many seconds does the signal spend in the band?"
                    "<|im_end|>\n<|im_start|>assistant\n")
        item = items.setdefault(key, dict(uid=key, family=family, shift=int(shift),
                                mode=mode, prompt=question, orders={"0": [], "1": []}))
        assert item["prompt"] == question and "Claim:" not in question
        a, b = row["scores"]
        assert math.isfinite(a) and math.isfinite(b) and a != b
        item["orders"][rev].append(dict(claim=int(claim), gold=gold,
                                        accept=(b > a) == bool(int(rev))))
    for item in items.values():
        for pair in item["orders"].values():
            pair.sort(key=lambda c: c["claim"])
            assert sorted(c["gold"] for c in pair) == [False, True]
            truth = next(c["claim"] for c in pair if c["gold"])
            assert item.setdefault("truth", truth) == truth
        if item["mode"] == "given":
            assert f"is {truth} seconds." in item["prompt"]
    assert len(items) == 36 and sum(i["mode"] == "trace" for i in items.values()) == 32
    keys = sorted(items)
    random.Random(SEED).shuffle(keys)
    return [items[k] for k in keys]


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
    with dest.open("x") as f:
        for i, item in enumerate(items):
            prompt = item["prompt"]
            ids = model.tokenize(prompt.encode(), add_bos=False, special=True)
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
            record = dict(uid=item["uid"], prompt=prompt, tokens=len(ids),
                          output_ids=generated, raw=raw, stop=stop, seconds=round(seconds, 6))
            print(json.dumps(record), file=f, flush=True)
            print(i+1, flush=True)
    model.close()


def score(items, log, out):
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    cases = []
    for item, row in zip(items, rows, strict=True):
        assert item["uid"] == row["uid"] and item["prompt"] == row["prompt"]
        assert row["stop"] in ("eog", "limit") and 1 <= len(row["output_ids"]) <= 32
        value, status = parse(row["raw"], row["stop"])
        truth = item["truth"]
        for rev, pair in item["orders"].items():
            direct = all(c["accept"] == c["gold"] for c in pair)
            free = value == truth
            assert free == all((value == c["claim"]) == c["gold"] for c in pair)
            cases.append(dict(uid=item["uid"], family=item["family"], shift=item["shift"],
                              mode=item["mode"], order=rev, truth=truth, value=value,
                              parse=status, error_s=None if value is None else value-truth,
                              free=free, direct=direct, pair=pair))
    summary = dict(calls=len(rows), tokens_in=sum(r["tokens"] for r in rows),
                   tokens_out_including_eog=sum(len(r["output_ids"]) for r in rows),
                   seconds=round(sum(r["seconds"] for r in rows), 6), groups={})
    for rev in ("0", "1"):
        for mode, shift in [("given", 0), ("trace", 0), ("trace", 5), ("trace", None)]:
            group = [c for c in cases if c["order"] == rev and c["mode"] == mode
                     and (shift is None or c["shift"] == shift)]
            families = sorted({c["family"] for c in group})
            assert len(group) == (4 if mode == "given" else 32 if shift is None else 16)
            def delta(exclude=None):
                g = [c for c in group if c["family"] != exclude]
                return round(100*sum(c["free"]-c["direct"] for c in g)/len(g), 4)
            loo = [delta(f) for f in families]
            summary["groups"][f"{mode}_{shift}_{rev}"] = dict(
                n=len(group), families=len(families), delta_pp=delta(), loo_pp=[min(loo), max(loo)],
                invalid=sum(c["value"] is None for c in group),
                free=sum(c["free"] for c in group), direct=sum(c["direct"] for c in group),
                gained=sum(c["free"] and not c["direct"] for c in group),
                lost=sum(c["direct"] and not c["free"] for c in group))
    out.mkdir(exist_ok=True, parents=True)
    for name, result in [("cases", cases), ("summary", summary)]:
        (out / f"{name}.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    print(json.dumps(summary))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=HERE.parents[2])
    parser.add_argument("--models", type=Path)
    parser.add_argument("--log", type=Path, default=HERE / "raw.jsonl")
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    items = load(args.root.resolve())
    assert parse(" 12\n", "eog") == (12, "integer")
    for s in ["12 s", "12.0", "12 13", "", "-12"]:
        assert parse(s, "eog")[0] is None
    assert parse("12", "limit")[0] is None
    if args.check:
        print("36 inputs verified")
        return
    if args.models:
        infer(args.root, args.models, args.log, items)
    score(items, args.log, args.out)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
