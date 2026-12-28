"""Exploratory format comparison on identical numeric series only."""
import argparse
from pathlib import Path
import json

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=here.parents[2])
root = parser.parse_args().root
old = {r["uid"]:r for r in json.loads((root/"portfolio/round6/VELMA/cases.json").read_text())}
rows = json.loads((here/"cases.json").read_text())
for task in sorted({r["task"] for r in rows}):
    pairs = []
    for r in rows:
        if r["count"]==3 and r["layout"]=="lists" and r["task"]==task:
            previous = old[f"{r['family']}-{r['last']}-0-0-{task}"]
            assert all(r[k]==previous[k] for k in ("times","signal","truth","band"))
            pairs.append((previous,r))
    assert len(pairs)==16
    print(task, "correct R6/R7",*(sum(p[i]["correct"] for p in pairs) for i in (0,1)),
          "last R6/R7",*(sum(p[i]["last_hit"] for p in pairs) for i in (0,1)))
