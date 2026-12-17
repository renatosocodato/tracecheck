"""Human-confirmed measurement, with optional local model recommendations."""
import json
from pathlib import Path
from statistics import mean
from importlib.resources import files
from .router import MODES
from .portable import recommend

def suggest(text):
    model=json.loads(files('tracecheck').joinpath('portable.json').read_text())
    return recommend(text,model)

def advise(text,weights):
    from .router import Local
    if not Path(weights).is_file():
        raise ValueError('Provide the first local GGUF shard.')
    local=Local(weights)
    rows=[local.score(text,i) for i in range(5)]
    probabilities=[mean(v) for v in zip(*(row['prob'] for row in rows))]
    idx=probabilities.index(max(probabilities))
    votes=sum(row['prob'].index(max(row['prob']))==idx for row in rows)
    return dict(label=MODES[idx],votes=votes,distribution=dict(zip(MODES,probabilities)),orders=rows,
                seconds=sum(row['seconds'] for row in rows),tokens=sum(row['tokens'] for row in rows))
