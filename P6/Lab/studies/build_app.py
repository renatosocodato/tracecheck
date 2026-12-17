from pathlib import Path
import json
from studies.freeze import dump
def read(p):return json.loads(Path(p).read_text())
def create(preview=False):
    first=read('examples/claim.json')
    examples=[dict(name='Teaching trace · 19 seconds',record=first,note='Synthetic example from P6. Change the rule or shift the entire amplitude scale.'),
              dict(name='Unobserved crossing',note='Neither sample is inside the band. A straight connection crosses both boundaries.',record=dict(
                  trace=dict(time=[0,12],signal=[-2,4],unit='s',band=[0,2]),method='linear',
                  instruction='Interpole o sinal por segmentos de reta.',claim=dict(value=4,unit='s')))]
    examples.extend(read('examples/tracks.json'))
    payload=dict(examples=examples,portable=read('tracecheck/portable.json'),benchmark=None if preview else read('reports/benchmark.json'))
    if not preview:
        from studies.score import measurements
        from tracecheck.exact import Trace,measure,METHODS
        b=payload['benchmark']
        import csv
        b['pairs']=list(csv.DictReader(open('reports/selectors.csv')))
        b['selectors']=read('reports/selectors.json')
        b['retrieval']=read('reports/retrieval.json')
        b['swaps']=read('reports/counterfactual.json')
        b['agreement']=read('reports/consensus.json')
        for r in b['cases']:
            trace=measurements(r['family'])
            mode=r['mode']
            proposed=r['dense'] if r['dense'] in METHODS else 'hold'
            value=str(measure(Trace.read(trace),proposed)[0])
            r['example']=dict(name='Test case · '+r['id'],note='Synthetic. Claim computed under '+proposed+'. The assigned rule is '+mode+'.',
                              record=dict(trace=trace,method=mode,instruction=r['text'],claim=dict(value=value,unit='s')))
    page=Path('assets/index.tpl').read_text()
    for k in ('math','app','bench'):
        code=Path(f'assets/{k}.js').read_text() if k!='bench' or not preview else ''
        page=page.replace('__'+k.upper()+'__',code)
    page=page.replace('__PAYLOAD__',dump(payload).replace('</','<\\/'))
    Path('local/preview.html' if preview else 'TraceCheck-Lab.html').write_text(page)
if __name__=='__main__':
    import sys
    create('--preview' in sys.argv)
