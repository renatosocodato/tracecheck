"""Exploratory VELMA pilot. Offline by default. Optional fresh Qwen inference."""
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "VELMA"))
from run import decisions, hold, sisters

SEED = 15122026


def jobs():
    jobs = []
    for n in range(8):
        for j, (tr, span, k) in enumerate(sisters(n)):
            for shift in (0, 5):
                t = tr["time"].copy()
                t[4] += shift
                signal = dict(tr, time=t)
                truth = hold(signal)
                assert truth == hold(tr) + shift
                for c in (span+1+shift, span+k+shift):
                    for reverse in (0, 1):
                        for mode in (["trace", "given"] if n < 2 and shift == 0 else ["trace"]):
                            data = (f"Time (s): {t}. Signal: {tr['signal']}. Closed band: {tr['band']}. "
                                    "Each reading holds until the next timestamp. Count only time up to the last timestamp."
                                    if mode == "trace" else f"The exact duration in the band is {truth} seconds.")
                            menu = "A. False\nB. True" if reverse else "A. True\nB. False"
                            text = ("<|im_start|>system\nCheck the claim. Answer with one letter only.<|im_end|>\n"
                                    f"<|im_start|>user\n{data}\nClaim: The signal spends exactly {c} seconds in the band.\n"
                                    f"{menu}<|im_end|>\n<|im_start|>assistant\n")
                            uid = f"D{n+1:02d}-{j}-{shift}-{c}-{reverse}-{mode}"
                            bucket = decisions(signal, "hold", c)["bucket"]
                            jobs.append((uid, text, truth == c, bucket))
    random.Random(SEED).shuffle(jobs)
    assert len(jobs) == len({x[1] for x in jobs}) == 144
    return jobs


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def infer(directory, dest):
    import llama_cpp
    assert llama_cpp.__version__ == "0.3.16"
    assets = HERE.parents[2] / "P6/Lab/studies/commit.json"
    files = json.loads(assets.read_text())["large"]
    for file, expected in files.items():
        with (directory/file).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == expected
    model = llama_cpp.Llama(model_path=str(directory/sorted(files)[0]), n_ctx=512,
                            n_batch=256, n_threads=4, n_threads_batch=4, n_gpu_layers=-1,
                            seed=SEED, verbose=False)
    def enc(s):
        return model.tokenize(s.encode(), add_bos=False, special=True)
    letters = [enc(c) for c in "AB"]
    assert all(len(x) == 1 for x in letters) and letters[0] != letters[1]
    with dest.open("x") as f:
        for i, (uid, text, _, _) in enumerate(jobs()):
            ids = enc(text)
            assert len(ids) <= 256
            start = time.perf_counter()
            model.reset()
            model.eval(ids)
            logits = model._ctx.get_logits()
            scores = [float(logits[x[0]]) for x in letters]
            row = dict(uid=uid, prompt_sha256=digest(text), scores=scores,
                       tokens=len(ids), seconds=round(time.perf_counter()-start, 6))
            print(json.dumps(row), file=f, flush=True)
            if (i+1) % 16 == 0:
                print(i+1, flush=True)
    model.close()


def score(path):
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    groups = {}
    for (uid, text, label, bucket), r in zip(jobs(), rows, strict=True):
        assert r["uid"] == uid and digest(text) == r["prompt_sha256"]
        family, sister, shift, claim, rev, mode = uid.split("-")
        a, b = r["scores"]
        assert math.isfinite(a) and math.isfinite(b) and a != b
        answer = (b > a) == bool(int(rev))
        key = (mode, shift, rev)
        pairs = groups.setdefault(key, {})
        pairs.setdefault((family, sister), []).append((label, answer, bucket))
    for k, pairs in sorted(groups.items()):
        assert all(sorted(x[0] for x in p)==[False, True] for p in pairs.values())
        print(k, len(pairs), "pairs | false accepts | false rejects | bucket pairs")
        print(sum(all(t==a for t,a,_ in p) for p in pairs.values()),
              sum(a and not t for p in pairs.values() for t,a,_ in p),
              sum(t and not a for p in pairs.values() for t,a,_ in p),
              sum(all(t==b for t,_,b in p) for p in pairs.values()))
    print("tokens",sum(r["tokens"] for r in rows),"seconds",round(sum(r["seconds"] for r in rows),3))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    if len(sys.argv) == 3:
        directory, dest = map(Path, sys.argv[1:])
        infer(directory, dest)
    else:
        dest = HERE/"scores.jsonl"
    score(dest)
