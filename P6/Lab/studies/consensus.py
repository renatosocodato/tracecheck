"""Exploratory agreement versus coverage, using fixed test predictions exactly once."""
import json, csv
from collections import Counter
from pathlib import Path
from tracecheck.router import MODES
from studies.score import DEST, paired, write_csv
from statistics import mean
def run():
    cases=json.load(open(DEST/'benchmark.json'))['cases']
    out={};details=[]
    for members in [['lexical'],['dense'],['portable'],['lexical','dense'],['lexical','portable'],['portable','dense'],['lexical','dense','portable']]:
        policy='+'.join(members)
        counts=Counter()
        for row in cases:
            labels={row[m] for m in members}
            vote=next(iter(labels)) if len(labels)==1 else 'defer'
            eligible=vote in MODES[:3]
            defined=row['mode'] in MODES[:3]
            counts['automatic']+=eligible
            counts['correct']+=eligible and vote==row['mode']
            counts['unsafe']+=eligible and not defined
            counts['false_alarm']+=eligible and defined and vote!=row['mode']
            counts['unresolved']+=defined and not eligible
            details.append(dict(id=row['id'],family=row['family'],policy=policy,mode=row['mode'],vote=vote,accepted=int(eligible)))
        out[policy]=dict(counts)
    write_csv('consensus.csv',details)
    (DEST/'consensus.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':run()
