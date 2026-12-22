"""Exploratory follow-up. Supply the two relevant times, keep the same response format."""
import json
import argparse
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location("production", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def inputs(root):
    items = run.load(root)
    from pilot import sisters
    for item in items:
        if item['mode']!='trace':
            continue
        family,side,shift,_ = item['uid'].split('-')
        tr = list(sisters(int(family[1:])-1))[int(side)][0]
        lo,hi = tr['band']
        t = tr['time'][:]
        t[4] += int(shift)
        active = [i for i,v in enumerate(tr['signal']) if lo<=v<=hi]
        start,end = t[active[0]],t[active[-1]+1]
        assert end-start==item['truth']
        head,body = item['prompt'].split('Time (s): ')
        question = body.split('\nHow many')[1]
        item['prompt'] = (head + f"The signal enters the band at {start} seconds and exits at {end} seconds. "
                          "There is only one visit.\nHow many" + question)
        yield item


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--models',type=Path)
    parser.add_argument('--log',type=Path,default=run.HERE/'endpoints.jsonl')
    args=parser.parse_args()
    root=run.HERE.parents[2]
    items=list(inputs(root))
    assert len(items)==32
    if args.models:
        run.infer(root,args.models,args.log,items)
    baseline = {r['uid']:r for r in json.loads((run.HERE/'cases.json').read_text())
                if r['mode']=='trace' and r['order']=='0'}
    rows=[]
    for item,line in zip(items,args.log.read_text().splitlines(),strict=True):
        r=json.loads(line)
        assert r['uid']==item['uid'] and r['prompt']==item['prompt']
        value,_=run.parse(r['raw'],r['stop'])
        old=baseline[r['uid']]
        rows.append((old['family'],value==old['truth'],value,old['truth'],r))
    print("correct",sum(x[1] for x in rows),"invalid",sum(x[2] is None for x in rows))
    print("by family", [sum(x[1] for x in rows if x[0]==f) for f in sorted(set(x[0] for x in rows))])
    print("tokens in/out, seconds",sum(x[4]['tokens'] for x in rows),
          sum(len(x[4]['output_ids']) for x in rows),sum(x[4]['seconds'] for x in rows))
    print("absolute error sum", sum(abs(x[2]-x[3]) for x in rows if x[2] is not None))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
