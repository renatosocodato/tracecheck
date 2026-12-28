"""Exploratory error locations, after the planned paired analysis."""
from collections import Counter
import json
from pathlib import Path
rows=json.loads((Path(__file__).parent/"cases.json").read_text())
for rule in ("first","last"):
    errors=[r for r in rows if r["condition"]=="AB" and r["rule"]==rule and not r["correct"]]
    print(rule, len(errors), "other occurrence",sum(r["value"] in (r["a"],r["b"]) for r in errors),
          "positions",Counter(r["times"].index(r["value"])+1 if r["value"] in r["times"] else "absent"
                              for r in errors), "values",Counter(r["value"] for r in errors))
for rule in ("first","last"):
    errors=[r for r in rows if r["condition"]!="AB" and r["rule"]==rule and not r["correct"]]
    print("unique",rule,len(errors),Counter(r["value"] for r in errors))
