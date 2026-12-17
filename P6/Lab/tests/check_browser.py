"""Cross-language parity on every rendered teaching and public-data example."""
import json, math
from tracecheck.exact import verify,Trace
from tracecheck.bounds import minimum_speed,bounds
from tracecheck.advice import suggest

def check():
    rows=json.load(open('local/browser.json'))
    assert len(rows)==22
    for row in rows:
        c=row['case']
        expected=verify(c)
        expected.pop('record_sha256');expected.pop('version')
        assert expected==row['answer']
        tr=Trace.read(c['trace'])
        answers=bounds(tr,2*minimum_speed(tr))
        assert row['limits']==[str(v) for v,_ in answers]
        assert row['paths']==[[[str(t),str(x)] for t,x in path] for _,path in answers]
        ml=suggest(c['instruction'])
        assert ml['label']==row['advice']['label']
        assert all(abs(a-b)<1e-10 for a,b in zip(ml['scores'],row['advice']['scores'],strict=True))
    print("22 exact browser and CLI comparisons passed")
if __name__=='__main__':check()
