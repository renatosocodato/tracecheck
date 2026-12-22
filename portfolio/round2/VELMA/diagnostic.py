"""Exploratory paired diagnostics after the frozen scoring run."""
from collections import Counter
import json
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
rows = json.loads((HERE / "cases.json").read_text())
for order in ("0", "1"):
    data = [r for r in rows if r["order"] == order]
    assert len(data) == 36 and all(r["parse"] == "integer" for r in data)
    for mode in ("trace", "given"):
        answers = [c["accept"] == (r["value"] == c["claim"])
                   for r in data if r["mode"] == mode for c in r["pair"]]
        print(order, mode, "agreement", sum(answers), "/", len(answers))
traces = {r["uid"]: r for r in rows if r["mode"] == "trace" and r["order"] == "0"}
deltas = {}
for key, r in sorted(traces.items()):
    if r["shift"] == 0:
        shifted = traces[key.replace("-0-trace", "-5-trace")]
        assert shifted["truth"] - r["truth"] == 5
        deltas[key] = shifted["value"] - r["value"]
assert len(deltas) == 16
print("delta_s", deltas, Counter(deltas.values()), "median", median(deltas.values()))
families = {r["family"] for r in traces.values()}
mae = [mean(abs(r["error_s"]) for r in traces.values() if r["family"] != f)
       for f in sorted(families)]
print("MAE", mean(abs(r["error_s"]) for r in traces.values()), "LOO", min(mae), max(mae))
