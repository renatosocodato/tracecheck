"""Post hoc location of each numeric answer in the original time list."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re

here = Path(__file__).resolve().parent
prompts = {r["uid"]:r["prompt"] for r in map(json.loads,(here/"raw.jsonl").read_text().splitlines())}
counts = defaultdict(Counter)
for row in json.loads((here/"cases.json").read_text()):
    if row["task"] not in ("entry","exit","duration"):
        continue
    times = list(map(int,re.findall(r"(?:normal|marked|entry|exit) (\d+)",prompts[row["uid"]])))
    assert len(times)==6
    v = row["value"]
    counts[row["arm"],row["task"]][times.index(v)+1 if v in times else "other"] += 1
for key, ctr in sorted(counts.items()):
    print(*key, dict(ctr))
