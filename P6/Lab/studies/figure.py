"""One-page visual case study from the actual test and rate witnesses."""
import json
from pathlib import Path
from fractions import Fraction as Q
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tracecheck.bounds import bounds,minimum_speed
from tracecheck.exact import Trace
from studies.score import read,measurements
data=read('reports/benchmark.json')
r=next(r for r in data['cases'] if r['lexical']==r['dense']==r['portable'] and r['lexical'] in ['hold','span','linear'] and r['mode']!=r['lexical'])
assert r['family']==18
t=Trace.read(measurements(r['family']))
data['agreement']=read('reports/consensus.json')
ink='#112E39'; teal='#007364'; rust='#A43E1D'; blue='#345776'; note='#47616c'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':10,'text.color':ink,'axes.edgecolor':note})
fig=plt.figure(figsize=(13,9),facecolor='#f6f7f3')
def tx(x,y,s,size=11,color=ink,bold=False):
    fig.text(x,y,s,fontsize=size,color=color,weight='bold' if bold else 'normal')
tx(.05,.94,'RENATO SOCODATO    /    SCIENTIFIC AI ENGINEERING',12,teal,True)
tx(.79,.94,'TRACECHECK LAB    01',11,teal,True)
tx(.05,.86,'Three reviewers agreed. All three measured the wrong thing.',22,ink,True)
tx(.05,.807,'“'+r['text']+'”',12)
tx(.05,.749,'01    The same seven measurements',14,ink,True)
tx(.55,.749,'02    Which meaning did each model choose?',14,ink,True)
ax=fig.add_axes([.09,.515,.385,.19],facecolor='none')
ax.axhspan(18,21,color='#c8e7dc')
ax.scatter(list(map(float,t.time)),list(map(float,t.signal)),color=[teal if 18<=x<=21 else ink for x in t.signal],s=54,zorder=3)
ax.set_xticks(list(map(float,t.time)));ax.set_yticks([16,18,21,24,27]);ax.set_ylabel('Signal');ax.set_ylim(15,28)
for xx in t.time:ax.axvline(float(xx),lw=.7,c='#ccd5d5',ls='--')
ax.spines[:].set_visible(False);ax.tick_params(length=0,colors=note)
ax.set_xlabel('Time (s)')
tx(.05,.422,'Observed span     4 s',13,teal,True)
tx(.05,.383,'Only the interval from 1 to 5 s has two qualifying endpoints.',10)
tx(.05,.337,'Hold     7 s',13,rust,True)
tx(.05,.298,'The exit gaps from 5 to 6 s and 12 to 14 s add 3 s.',10)
for j,(key,name) in enumerate([('lexical','Keyword rules'),('dense','Multilingual E5'),('portable','Portable classifier')]):
    tx(.55,.678-.048*j,name,11)
    tx(.758,.678-.048*j,'Hold',11,rust,True)
    tx(.836,.678-.048*j,'Accept 7 s',11,rust)
tx(.55,.523,'Assigned meaning',11,teal,True);tx(.758,.523,'Span',11,teal,True);tx(.836,.523,'Reject 7 s',11,teal,True)
tx(.55,.449,'03    How often did agreement help?',14,ink,True)
for j,(k,label) in enumerate([('dense','E5 alone'),('lexical+dense','Rules + E5'),('lexical+dense+portable','All three')]):
    row=data['agreement'][k]
    tx(.55,.391-j*.051,label,10)
    ab=fig.add_axes([.658,.388-j*.051,.185,.021]);ab.axis('off');ab.set_xlim(0,320)
    ab.barh(0,320,color='#dfe6e2');ab.barh(0,row['automatic'],color=rust);ab.barh(0,row['correct'],color=teal)
    tx(.855,.391-j*.051,f"{row['correct']}/{row['automatic']} right",10)
tx(.55,.245,'Correct routes',9,teal,True);tx(.674,.245,'Errors',9,rust,True);tx(.745,.245,'Unrouted in grey · 320 total',9,note)
tx(.05,.181,'The rule matters even when the arithmetic is exact.',17,ink,True)
tx(.05,.133,'With all three in agreement, 62 of 63 numerical routes were correct. The system left 257 instructions to a human.',11)
tx(.05,.080,'Exploratory analysis of 320 synthetic instructions in 32 bilingual families. The displayed error was selected after scoring.',10,note)
tx(.05,.048,'The E5 readout and portable classifier used the same 80 calibration examples. Their errors can be correlated.',10,note)
for ext in ('pdf','png'):fig.savefig('TraceCheck-Case.'+ext,dpi=180)
