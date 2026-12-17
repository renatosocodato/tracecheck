from studies.score import measurements
from tracecheck.reference import partition
from tracecheck.exact import Trace
from complete import read,texts,save
from frontier.agents import Claim,asdict
from fractions import Fraction
keys=read('studies/test_key.json')
families=sorted({x['family'] for x in keys.values()})
cases=[]
for uid,text in texts.items():
    f=keys[uid]['family']
    obj=measurements(f)
    t=Trace.read(obj)
    m=keys[uid]['mode']
    if m in ('unsupported','ambiguous'):m='hold'
    value=sum((b-a for _,a,b in partition(t.time,t.signal,t.low,t.high,m)),Fraction())
    if families.index(f)%2:value+=Fraction(1,2)
    cases.append(asdict(Claim(uid,text,obj,str(value))))
save('inputs.json',cases)
save('methods.json',{c:k['mode'] for c,k in keys.items()})
