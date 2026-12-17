"""Exploratory convention substitution on already evaluated instructions. No new model calls."""
from studies.score import *
from tracecheck.exact import measure
def main():
    rows=read(DEST/'benchmark.json')['cases']
    data=[]
    for r in rows:
        mode=r['mode']
        if mode not in METHODS:continue
        obj=measurements(r['family'])
        trace=Trace.read(obj)
        values={m:measure(trace,m)[0] for m in METHODS}
        for substitute,claim in values.items():
            if substitute==mode:continue
            for arm in ['lexical','portable','small','neighbour','dense','dense_select']:
                choice=r['dense'] if arm=='dense_select' and r['auto'] else ('defer' if arm=='dense_select' else r[arm])
                v='no_decision'
                if choice in METHODS:
                    v=verify(dict(trace=obj,method=choice,claim={'value':str(claim),'unit':'s'}))['verdict']
                data.append(dict(id=r['id'],family=r['family'],arm=arm,mode=mode,substitute=substitute,
                                 equivalent=claim==values[mode],correct=str(values[mode]),offered=str(claim),
                                 choice=choice,verdict=v))
    out={}
    for arm in sorted({r['arm'] for r in data}):
        rows=[r for r in data if r['arm']==arm and not r['equivalent']]
        out[arm]=dict(eligible=len(rows),same_value=384-len(rows),**Counter(r['verdict'] for r in rows))
    write_csv('counterfactual.csv',data)
    (DEST/'counterfactual.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
