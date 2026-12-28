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



def prior(root):
    folder = root/"portfolio/round11/VELMA"
    cases = json.loads((folder/"cases.json").read_text())
    archive = {r["uid"]:r for r in map(json.loads,(folder/"raw.jsonl").read_text().splitlines())}
    assert len(archive)==len(cases)==128
    return cases,archive


def load(root):
    cases,archive = prior(root)
    targets = {(c["family"],c["query"]):c["target"] for c in cases}
    switch = {"A":"B","B":"A","C":"C","AB":"AB"}
    jobs = []
    for c in sorted(cases,key=lambda r:r["uid"]):
        f,word = c["family"],c["word"]
        query,arm = switch[c["query"]],switch[c["arm"]]
        a,b = targets[f,"A"],targets[f,"B"]
        change = {a:b,b:a}
        x = [change.get(v,v) for v in c["signal"]]
        assert [i for i,v in enumerate(x) if v!=c["signal"][i]]==[2,3,4,5]
        z = targets[f,query]
        text = archive[c["uid"]]["prompt"]
        prompt = re.sub(r"signal (\d+)",lambda m:"signal "+str(change.get(int(m[1]),int(m[1]))),text)
        prompt = prompt.replace(f"signal value {c['target']}?",f"signal value {z}?")
        hits = sorted(t for t,v in zip(c["times"],x,strict=True) if v==z)
        assert len(hits)==2 and hits[int(word=="latest")]==c["truth"]
        jobs.append(dict(uid=f"{f}-{arm}-{query}-{word}",source=c["uid"],family=f,arm=arm,
                         query=query,role=c["role"],slot=c["slot"],swapped=c["swapped"],
                         word=word,target=z,times=c["times"],signal=x,truth=c["truth"],
                         other=c["other"],prompt=prompt))
    assert len(jobs)==len({j["uid"] for j in jobs})==len({j["prompt"] for j in jobs})==128
    assert not {j["prompt"] for j in jobs} & {r["prompt"] for r in archive.values()}
    random.Random(SEED).shuffle(jobs)
    return jobs


def check_tokens(items, encodings):
    groups = defaultdict(dict)
    for job,ids in zip(items,encodings,strict=True):
        assert len(ids)==190
        groups[job["family"],job["word"]][job["arm"],job["query"]] = ids
    assert len(groups)==16
    for g in groups.values():
        def changes(a,b):
            return {i for i,(u,v) in enumerate(zip(g[a],g[b])) if u!=v}
        q = changes(("C","A"),("C","B"))
        assert 1<=len(q)<=2 and min(q)>160
        for arm in ("A","B","AB"):
            assert changes((arm,"A"),(arm,"B"))==q
        a,b = [changes(("C","A"),(arm,"A")) for arm in ("A","B")]
        assert a and b and not a&b and not (a|b)&q
        assert changes(("C","A"),("AB","A"))==a|b
    print("16 factorial blocks checked",flush=True)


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
