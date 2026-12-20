"""One offline bilingual casebook. Regenerate from the released scores."""
from score import summary, HERE, read
from html import escape
import json,sys

def conditional(rows,pred):
    out={}
    for name in ('small','large'):
        a,b=pred[name+'A'],pred[name+'B']
        same=[i for i,r in enumerate(rows) if a[i].split()[0]==b[i].split()[0]==r['mode']]
        out[name]={}
        for kind in ('supported','contradicted'):
            ix=[i for i in same if rows[i]['gold'].endswith(' '+kind)]
            out[name][kind]=dict(items=len(ix),families=len({rows[i]['family'] for i in ix}),
                accept_both=sum(a[i]==b[i] and a[i].endswith(' supported') for i in ix),
                reject_both=sum(a[i]==b[i] and a[i].endswith(' contradicted') for i in ix))
        ix=[i for i in same if i%2==0 and i+1 in same]
        out[name]['complete_pairs']=len(ix)
        out[name]['always_accept']=sum(all(v[j].endswith(' supported') for j in (i,i+1) for v in (a,b)) for i in ix)
    return out

def view(rows,pred):
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TraceCheck · 96 pairs</title><style>
body{font:16px/1.5 system-ui;color:#162d44;background:#f6f7fa;margin:auto;padding:4vw;max-width:840px}
summary{cursor:pointer;font-weight:650}details{background:white;border:1px solid #d5dee6;border-radius:10px;padding:14px;margin:10px 0}
table{width:100%;border-collapse:collapse;font-size:clamp(12px,2vw,16px)}td,th{text-align:left;padding:5px;border-bottom:1px solid #ddd}
.ok{color:#006457;background:#e6f7f1}h2{font-size:1.15em;color:#075d64}small{letter-spacing:.08em}p{max-width:72ch}
</style><small>TRACECHECK &nbsp; / &nbsp; 0.4.0</small>
<h1>One rule, two claims</h1>
<p>Choose a trace. Each column was evaluated separately. A tick means the rule and verdict both match the reference. A and B differ only in option order. The last two rows use exact calculation.</p>
<p lang="pt">Escolhe uma trajetória. Cada coluna foi avaliada em separado. ✓ indica regra e veredito corretos. A e B só diferem na ordem das opções. As duas últimas linhas usam cálculo exato.</p>
<p>supported = confirmada · contradicted = refutada · defer = abstenção</p>''']
    for start in range(0,len(rows),12):
        r=rows[start];tr=r['trace']
        parts.append(f'<details {"open" if start==0 else ""}><summary>{r["family"]} &nbsp; · &nbsp; {r["value"]} s / {rows[start+1]["value"]} s</summary>')
        parts.append(f'<p>Band / Faixa &nbsp; {tr["band"]}</p><table>')
        for key in ('time','signal'):
            parts.append('<tr><th>'+key+'</th>'+''.join(f'<td>{x}</td>' for x in tr[key])+'</tr>')
        parts.append('</table>')
        for i in range(start,start+12,2):
            r=rows[i]
            parts.append(f'<h2>{r["lang"].upper()} · {r["mode"]}</h2><p lang="{r["lang"]}">{escape(r["text"])}</p>')
            parts.append('<table><tr><th></th>'+''.join('<th>'+j['value']+' s</th>' for j in rows[i:i+2])+'</tr>')
            for k,title in [('','Reference'),('largeA','7B A'),('largeB','7B B'),('smallA','0.5B A'),('smallB','0.5B B'),('e5','E5 + Ridge'),('lexical','Lexical')]:
                parts.append('<tr><th>'+title+'</th>')
                for j in [i,i+1]:
                    g=rows[j]['gold'];v=pred[k][j] if k else g
                    parts.append(('<td class="ok">✓ ' if k and v==g else '<td>')+escape(v)+'</td>')
                parts.append('</tr>')
            parts.append('</table>')
        parts.append('</details>')
    return '\n'.join(parts+['</html>'])+'\n'

if __name__=='__main__':
    report,rows,pred=summary()
    assert report==read(HERE/'scores.json')
    for file,value in [('conditional.json',json.dumps(conditional(rows,pred),sort_keys=True,indent=2)+'\n'),('Pairs.html',view(rows,pred))]:
        if '--write' in sys.argv:(HERE/file).write_text(value)
        assert value==(HERE/file).read_text()
    print('96 bilingual pairs and conditional counts reproduced.')
