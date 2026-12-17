import json,sys
from pathlib import Path
if __name__=='__main__':
    q=json.load(sys.stdin)
    if set(q)!={'uid','field'} or q['field']!='method':sys.exit(2)
    methods=json.loads((Path(__file__).resolve().parents[1]/'methods.json').read_text())
    print(methods[q['uid']])
