"""Generate an English technical brief using the measured results and actual path witnesses."""
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from studies.score import read
from tracecheck.exact import Trace
from tracecheck.bounds import bounds,minimum_speed
from fractions import Fraction as Q
import textwrap

ink='#112E39'; teal='#007364'; rust='#A43E1D'; blue='#345776'; note='#47616c'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':10,'text.color':ink,'axes.edgecolor':note})
metrics=read('reports/metrics.json');data=read('reports/selectors.json')
def label(x,y,text,size=12,color=ink,bold=False):
    fig.text(x,y,text,fontsize=size,color=color,weight='bold' if bold else 'normal',va='top')
def page(num,topic,title):
    global fig
    fig=plt.figure(figsize=(13,9),facecolor='#f6f7f3')
    label(.05,.94,'RENATO SOCODATO    /    SCIENTIFIC AI ENGINEERING',12,teal,True)
    label(.73,.94,f'{topic}     /     0{num}',11,teal,True)
    label(.05,.865,title,23,ink,True)
def para(x,y,text,n=108,size=12):
    label(x,y,textwrap.fill(text,n),size,note)
def finish(caption):
    label(.05,.079,caption,10,note)
    pdf.savefig(fig);plt.close(fig)
with PdfPages('TraceCheck-Brief.pdf',metadata={'Title':'TraceCheck Lab | How scientific AI can verify the wrong quantity','Author':'Renato Socodato'}) as pdf:
    page(1,'MEASUREMENT','What did the reviewer actually verify?')
    para(.05,.790,'A rule-based reviewer, a multilingual encoder and an offline text classifier all chose the same wrong rule. The calculation was exact. The extra three seconds came from two exit gaps.')
    label(.05,.685,'“Time a sequence of valid displays only up to the timestamp of its final valid display, beginning at its first.”',12,ink,True)
    tr=Trace.read(read('examples/disagreement.json')['trace'])
    ax=fig.add_axes([.09,.34,.47,.27],facecolor='none')
    ax.axhspan(18,21,color='#c8e7dc')
    ax.scatter(list(map(float,tr.time)),list(map(float,tr.signal)),color=[teal if 18<=x<=21 else ink for x in tr.signal],s=64,zorder=3)
    ax.set_xticks(list(map(float,tr.time)));ax.set_yticks([16,18,21,24,27]);ax.set_ylabel('Signal');ax.set_ylim(15,28)
    for x in tr.time:ax.axvline(float(x),lw=.7,c='#ccd5d5',ls='--')
    ax.spines[:].set_visible(False);ax.tick_params(length=0,colors=note);ax.set_xlabel('Time (s)')
    label(.62,.610,'4 s    Observed span',17,teal,True)
    para(.62,.555,'Only the interval from 1 to 5 seconds has two qualifying endpoints. The other visits are isolated hits.',42,11)
    label(.62,.437,'7 s    Hold',17,rust,True)
    para(.62,.385,'Carry each reading forward and two extra intervals count, from 5 to 6 and 12 to 14 seconds.',42,11)
    label(.05,.225,'Agreement still needs a coverage denominator.',16,ink,True)
    para(.05,.170,'All three interpreters routed 63 of 320 instructions by consensus. They got 62 of those right and left 257 for a human. The remaining error is the one shown above.',115,11)
    finish('Exploratory example selected after scoring. All three methods use the same numerical solver. Their errors can be correlated.')
    page(2,'AI EVALUATION','Can a model follow a changed reference?')
    para(.05,.79,'A new paired test kept the method descriptions fixed and changed only the selector. Both interpretations had to be right. We evaluated 96 instructions per system in English and Portuguese.')
    label(.05,.68,'A   Hold each sample until the next update.',13,teal,True)
    label(.05,.63,'B   Time each visit from its first to its last observed hit.',13,blue,True)
    label(.05,.55,'Interpreter',11,note,True);label(.39,.55,'Both right across 48 pairs',11,note,True)
    for j,(k,name) in enumerate([('lexical','Rules'),('portable','Portable classifier'),('dense','Multilingual E5'),('small','Qwen 0.5B'),('large','Qwen 7B')]):
        v=data[k]['both']
        y=.49-.055*j
        label(.05,y,name,12,ink,True)
        a=fig.add_axes([.39,y-.017,.43,.018]);a.axis('off');a.set_xlim(0,48)
        a.barh(0,48,color='#dfe6e2');a.barh(0,v,color=teal);label(.84,y,f'{v} / 48',12,ink,True)
    label(.05,.205,'A separate benchmark tested response order.',15,ink,True)
    para(.05,.155,'The smaller model changed its interpretation across rotations on 320 of 320 questions. A power interruption left only 91 full questions for the larger model. The planned size comparison is unresolved.',119,11)
    finish('Selector test completed on eight bilingual frames using one fixed choice order. These data cannot rank models for scientific work generally.')
    page(3,'PHYSICAL BOUNDS','How much time could the signal have spent in range?')
    para(.05,.79,'In a second trace, a straight-line reconstruction gives 4.5 seconds of residence. Two other paths meet every observation and respect the same hypothetical maximum rate of two amplitude units per second.')
    t=Trace.read(read('examples/claim.json')['trace'])
    answers=bounds(t,minimum_speed(t))
    ax=fig.add_axes([.085,.385,.54,.29],facecolor='none')
    ax.axhspan(3,6,color='#c8e7dc')
    for (duration,path),color,line in zip(answers,[rust,blue],['--','-']):
        ax.plot([float(p[0]) for p in path],[float(p[1]) for p in path],color=color,lw=2,ls=line)
    ax.scatter(list(map(float,t.time)),list(map(float,t.signal)),color=ink,s=40,zorder=3)
    ax.set_xticks(list(map(float,t.time)));ax.set_yticks([0,2,3,5,6,7,9]);ax.set_ylabel('Signal');ax.set_xlabel('Time (s)')
    ax.spines[:].set_visible(False);ax.tick_params(length=0,colors=note)
    for i,((v,p),c,n) in enumerate(zip(answers,[rust,blue],['Shortest stay','Longest stay'])):
        label(.70,.65-i*.15,n,12,note,True);label(.70,.60-i*.15,str(v)+' s',24,c,True)
    label(.05,.265,'The data alone do not identify the path.',16,ink,True)
    para(.05,.205,'We verify every knot, slope and interval. A second integrator checks the time within the closed band. The rate cap must come from an independent physical argument. The steepest sampled segment only sets a minimum feasible cap.',115,11)
    finish('TraceCheck Lab 0.2.0    /    Synthetic illustration. Exact observations, continuous scalar paths and no acceleration constraint.')
