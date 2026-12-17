"""Optional local agent review with explicit human clarification."""
from pathlib import Path
import sys,json
from tracecheck.exact import verify,digest
from tracecheck.router import MODES,Local
from frontier.agents import Answer,Claim,call,resolve,ROLES,asdict
def review(record,model,respond,infer=call):
    if record['trace']['unit']!='s' or record['method']!='ambiguous':
        raise ValueError('Use a seconds trace and an undecided instruction')
    report=verify(record)
    if report['tolerance']!='0' or report['amplitude_error']!='0':
        raise ValueError('Agent demo requires exact samples and a zero-tolerance claim')
    c=Claim(digest(record['instruction'])[:16],record['instruction'],record['trace'],report['value'])
    log={};answers={}
    for role in ROLES:
        log[role]=infer(model,c,role,answers.get('first'))
        answers[role]=Answer(**log[role]['answer'])
    actions,asked=resolve(c,answers,respond)
    proposal=actions['active'].mode
    return dict(calls=log,actions={k:asdict(v) for k,v in actions.items()},asked=asked,
                original=report['verdict'],proposed=proposal,alternatives=report['alternatives'])
def respond(q):
    print('Which method applies? Choose '+', '.join(MODES),file=sys.stderr)
    value=input().strip()
    if value not in MODES:raise ValueError('unknown method')
    return value
if __name__=='__main__':
    from studies.freeze import sha
    path=Path('../../P5/model.gguf')
    if sha(path)!=json.loads(Path('../Lab/studies/commit.json').read_text())['small']:sys.exit('Wrong checkpoint')
    from frontier.reader import decode
    with open(sys.argv[1]) as f:record=decode(f)['record']
    print(json.dumps(review(record,Local(path),respond),indent=2))
