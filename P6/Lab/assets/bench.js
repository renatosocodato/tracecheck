const bench=DATA.benchmark,cl=[...modes,'ambiguous','unsupported'];
const pretty={lexical:'Keyword rules',portable:'Offline classifier',small_first:'0.5B · first order',small:'0.5B · five orders',large_first:'7B · first order',large:'7B · five orders'};
const pp=x=>(x>=0?'+':'')+x.toFixed(1),pct=(n,d=1)=>d?(100*n/d).toFixed(1)+'%':'—';
const intervalText=x=>pp(x.estimate)+' pp ['+x.interval.map(pp).join(', ')+']';
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(k=>'<td>'+k+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const meter=(label,p)=>'<div class="meter"><span>'+label+'</span><div class="bar"><span style="width:'+pct(p)+'"></span></div><b>'+pct(p)+'</b></div>';
function displayBenchmark(){
 let {arms:a,numerical:n,cases,run}=bench;
 pretty.dense='Multilingual E5 · ridge';pretty.neighbour='E5 · nearest example';
 $('bench').innerHTML='<div class="block"><small>32 held-out families · 320 questions</small><h2>Which rule does the sentence describe?</h2><div class="stats">'+['portable','dense','small'].map(k=>stat(pretty[k],a[k].correct+' / '+a[k].n)).join('')+'</div><p>Dense minus portable accuracy, '+intervalText(bench.dense_minus_portable)+'. The 95% interval resamples 32 paired families. Portuguese and English versions stay together.</p><br>'+
 table(['Method','Correct / available','EN','PT','Hold','Span','Linear','Ambiguous','Other'],Object.keys(pretty).map(k=>[pretty[k],a[k].correct+' / '+a[k].n,...['en','pt'].map(l=>a[k].languages[l].join('/')),...cl.map(m=>(a[k].confusion[m][m]||0)+'/'+Object.values(a[k].confusion[m]).reduce((u,v)=>u+v,0))]))+
 '<p class="warning">Power interruption · '+run.attempted+' of 4,000 scheduled calls were reserved. Only '+a.large.n+' questions have all five 7B readings. No model-size comparison is inferred.</p><p class="note">Both classifiers trained on 80 instructions in eight other families. The Qwen models saw definitions only. The rule author knew the task vocabulary.</p></div>'+
 '<div class="block"><small>Replay local inference</small><div class="pair"><label>Question<select id="sampleChoice"></select></label><label>Answer order<select id="rotation">'+[0,1,2,3,4].map(i=>'<option value="'+i+'">Rotation '+(i+1)+'</option>').join('')+'</select></label></div>'+
 '<div class="example" id="question"></div><p id="ref" class="soft"></p><div id="pred"></div><p class="note">Bars show letter probabilities normalized over the five available choices. The aggregate averages probabilities by meaning after undoing the rotations. Missing readings are unavailable.</p></div>'+
 '<div class="block"><small>Selective interpretation</small><h2>Where would the system ask for help?</h2><p>The E5 readout routed '+a.dense.accepted+' of 320 instructions. It made '+a.dense.wrong+' routing errors, including '+a.dense.unsafe+' automatic decisions on 128 ambiguous or unsupported cases. Its score threshold came from leave-one-family-out calibration on eight separate families.</p><p>The 0.5B model changed its interpretation across orders in '+a.small.changed+' of 320 questions. Its policy requires four agreeing readings and a score threshold of '+a.small.cut+'.</p><details><summary>0.5B risk and coverage</summary>'+table(['Threshold','Routed','Wrong','Risk'],a.small.curve.map(v=>[(v.cut===a.small.cut?'● ':'')+(v.cut>1?'Defer all':v.cut),v.accepted,v.wrong,pct(v.wrong,v.accepted)]))+'</details></div>'+
 '<div class="block"><small>End-to-end simulation</small><h2>What happens to the numerical claim?</h2><p>Each instruction receives a true and a false candidate duration or two distractors if it lacks a supported rule. All arms use the same arithmetic.</p>'+
 table(['Route','Full evidence / 384 defined','False alarm / 192','False accept / 192','Unsafe / 256','Deferred / 640'],Object.keys(n).map(k=>{let r=n[k];return [pretty[k]||pretty[k.split('_')[0]]+' · selective',r.complete_defined,r.false_alarm,r.false_accept,r.danger,r.deferred]}))+
 '<p class="note">Explicit deferral is shown separately. An ambiguous or unsupported classification has no numerical verdict. Unsafe means a number was treated as decisive on a distractor. Pairs share observations.</p></div>';
 $('bench').insertAdjacentHTML('beforeend','<div class="block"><small>Exploratory · wrong convention test</small><h2>When three reviewers agree on the wrong answer</h2><p>The rules, E5 and the portable classifier all interpreted one display instruction as hold. They would accept seven seconds. The wording asks for observed span, which gives four. Select the hold card to see the verdict reverse.</p><br><button class="primary" id="trap">Inspect the 7 s claim →</button><br><br><p>The initial perturbation added 1/7 second. No alternate convention could produce that value on these traces. The harder test substitutes the exact duration from another convention.</p>'+
 table(['Method','Wrong values accepted / 384','Rejected','No decision'],Object.entries(bench.swaps).map(([k,v])=>[pretty[k]||'E5 selective',v.supported||0,v.contradicted,v.no_decision]))+
 '<details><summary>Inspect the coverage cost of requiring agreement</summary>'+table(['Required agreement','Routed / 320','Correct routes','Wrong rule','Out of scope routed'],Object.entries(bench.agreement).map(([k,v])=>[k,v.automatic,v.correct,v.false_alarm,v.unsafe]))+'<p class="note">These policies were examined after reading the results. They require a new independent test before use. Agreement does not guarantee validity.</p></details></div>');
 $('trap').onclick=()=>openRecord(bench.cases.find(r=>r.lexical===r.dense&&r.dense!==r.mode&&modes.includes(r.dense)));
 $('bench').insertAdjacentHTML('afterbegin','<div class="block"><small>New stress test · 48 matched pairs · both checkpoints complete</small><h2>Change one reference. Does the interpretation follow?</h2><p>Both instructions mention the same two methods. A single letter or digit selects or excludes one of them. A pair earns credit only if both interpretations are correct.</p><br><label>Inspect a pair<select id="stress">'+Array.from({length:48},(_,i)=>'<option value="'+i+'">Pair '+(i+1)+' · '+bench.pairs[i*2].lang.toUpperCase()+' · '+(i<30?'direct selection':'exclusion')+'</option>').join('')+'</select></label><div class="twocol"><p id="one" class="example"></p><p id="two" class="example"></p></div><div id="pairResults"></div><p class="note">New diagnostic after the shared error. The two Qwen checkpoints saw the canonical order only. All 96 instructions were evaluated by each system. The pairs reuse eight sentence frames.</p></div>');
 function pairDemo(){
  let id=+$('stress').value*2,x=bench.pairs[id],y=bench.pairs[id+1];
  $('one').textContent=x.text;$('two').textContent=y.text;
  $('pairResults').innerHTML=table(['Interpreter','First text','Second text','Both right / 48','Direct / 30','Exclusion / 18'],[['Assigned',names[x.expected],names[y.expected],'—','—','—'],...['lexical','portable','dense','small','large'].map(k=>[k==='small'?'0.5B':k==='large'?'7B':pretty[k],names[x[k]],names[y[k]],bench.selectors[k].both,bench.selectors[k].direct,bench.selectors[k].exclusion])])
 }
 $('stress').value=String(Math.max(0,Array.from({length:48},(_,i)=>i).find(i=>bench.pairs.slice(2*i,2*i+2).every(r=>r.large===r.expected))??0));
 $('stress').onchange=pairDemo;pairDemo();
 $('bench').insertAdjacentHTML('beforeend','<div class="block"><small>Retrieval · incomplete trial</small><h2>Can a relevant example help?</h2><p>On 132 of 240 planned 7B pairs with both readings available, the nearest examples yielded 72 correct classifications and randomly selected examples matched for language yielded 57. The 0.5B arm did not start. No general recommendation follows from this partial run.</p></div>');
 let choice=$('sampleChoice');
 choice.innerHTML=cases.map((r,i)=>'<option value="'+i+'">'+String(i+1).padStart(3,'0')+' · '+r.language.toUpperCase()+' · family '+r.family+'</option>').join('');
 choice.value=String(Math.max(0,cases.findIndex(c=>c.large_detail.unstable&&c.large===c.mode&&c.large_first!==c.mode)));
 choice.onchange=showCase;$('rotation').onchange=showCase;showCase()
}
function openRecord(r){
 if(DATA.examples.length===22){
  DATA.examples.push(r.example);
  $('dataset').add(new Option('Benchmark instruction',22));
 }else DATA.examples[22]=r.example;
 loadExample(22);visit('measure')
}
function showCase(){
 let c=bench.cases[+$('sampleChoice').value],i=+$('rotation').value;
 $('question').textContent=c.text;
 $('ref').textContent='Assigned meaning · '+names[c.mode]+'     /     Offline suggestion · '+names[c.portable]+'     /     E5 · '+names[c.dense]+'     /     Closest example in the predicted category · '+c.match;
 $('pred').innerHTML='<div class="twocol">'+['small','large'].map(k=>{
  let d=c[k+'_detail'],p=d.orders[i];
  return '<div><br><h3>'+pretty[k]+'</h3>'+(p?[0,1,2,3,4].map(j=>{let l=(j+i)%5;return meter('ABCDE'[j]+' · '+names[cl[l]],p[l])}).join(''):'No output')+
   '<p><b>Current choice</b> '+(names[d.choices[i]]||'Unavailable')+'</p><p><b>Aggregate</b> '+(names[c[k]]||'Unavailable')+' · '+d.votes+'/5 votes</p><p class="note">'+(d.accept?'Automatic route':'Defer to the user')+' · '+d.seconds.toFixed(2)+' s · '+d.tokens+' input tokens</p><br></div>'
 }).join('')+'</div><button id="applyRecord">Test the proposed value on this trace →</button>';
 $('applyRecord').onclick=()=>openRecord(c)
}
displayBenchmark();
let slide=0;
function tourSlide(){
 const pair=bench.cases.find(r=>r.lexical===r.dense&&r.dense===r.portable&&r.dense!==r.mode&&modes.includes(r.dense));
 const tr=trace(DATA.examples[0].record.trace),ext=speed(tr,Q(2));
 const intro=[
 ['Three reviewers accepted seven seconds.',
 '<p class="example">'+pair.text+'</p><p>All three interpreters chose the same rule for this synthetic case. The keyword rules and two trained classifiers treated each reading as valid until the next sample.</p><div class="stats">'+stat('Instructions','320')+stat('Three-way routes','63')+stat('Correct routes','62')+'</div><p class="soft">Here is the one wrong route. The sentence asks us to stop at the final valid display of each visit.</p>'],
 ['Two exit gaps account for the difference.',
 '<p>Seven readings, a closed band of 18 to 21, and one proposed answer of 7 seconds.</p><br>'+table(['Convention','Credited intervals (s)','Duration','Decision'],[['Hold','1–5, 5–6, 12–14','7 s','Accept'],['Observed span','1–5','4 s','Reject'],['Linear','Partial crossings included','9 s','Reject']])+'<br><p>The observed span drops the gaps from 5 to 6 s and 12 to 14 s. The last two visits each contain just one sample. That leaves <b>4 seconds</b>.</p>'],
 ['Can the model follow a changed instruction?',
 '<p>We kept both definitions in the question and changed just the selector. To earn credit, the interpreter had to answer both versions correctly.</p><p class="example">'+bench.pairs[0].text+'<br>'+bench.pairs[1].text+'</p>'+table(['Interpreter','Pairs correct / 48'],[['Keyword rules, portable model, E5','0 each'],['Qwen 0.5B','5'],['Qwen 7B','16']])+'<p class="note">Eight synthetic sentence frames, English and Portuguese. This diagnostic is separate from the interrupted option-order study.</p>'],
 ['Even perfect interpretation leaves uncertainty.',
 '<p>On a different teaching trace, two paths pass through all the same points. Both respect an assumed maximum rate of two amplitude units per second.</p><div class="chart">'+draw(tr,'s',ext.paths)+'</div><p>One path spends <b>3 s</b> inside the band and the other spends <b>16 s</b>. The instrument did not measure what occurred between samples.</p><p class="soft">Engineering decision · Ask for the rule, show the intervals and test which answers remain possible under explicit assumptions.</p>']
 ];
 $('walkLabel').textContent='Renato Socodato  /  '+(slide+1)+' of 4';
 $('walkTitle').textContent=intro[slide][0];$('walkBody').innerHTML=intro[slide][1];
 $('backTour').disabled=slide===0;$('nextTour').textContent=slide===3?'Return to lab':'Next →';
 $('walk').scrollTop=0
}
$('tour').onclick=()=>{slide=0;tourSlide();$('walk').showModal()};
$('endTour').onclick=()=>$('walk').close();
$('backTour').onclick=()=>{if(slide>0){slide--;tourSlide()}};
$('nextTour').onclick=()=>{if(slide===3)$('walk').close();else{slide++;tourSlide()}};
