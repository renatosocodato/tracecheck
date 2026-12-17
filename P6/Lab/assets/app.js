const $=id=>document.getElementById(id);
const names={hold:'Hold',span:'Observed span',linear:'Linear',ambiguous:'Ask for the rule',unsupported:'Outside scope',unknown:'No overlap'};
const verdicts={supported:'Supported',contradicted:'Contradicted',unresolved:'Unresolved',clarify:'Clarify the convention',outside_scope:'Outside scope'};
const desc={hold:'Use the opening reading',span:'Require both endpoints',linear:'Interpolate crossings'};
const modes=['hold','span','linear'];
const safeNum=s=>{let [a,b]=String(s).split('/');return new R(BigInt(a),BigInt(b||1))};
const fmt=v=>{let n=v instanceof R?v.val():typeof v==='string'?safeNum(v).val():v;return n===0?'0':(Math.abs(n)<.001||Math.abs(n)>=100000? n.toExponential(3):String(+n.toFixed(3)))};
const nice=v=>v.includes('/')?'≈ '+fmt(v):fmt(v);
const options=obj=>Object.entries(obj).map(([v,n])=>'<option value="'+v+'">'+n+'</option>').join('');
const stat=(name,value)=>'<div class="stat"><span>'+name+'</span><b>'+value+'</b></div>';
const val=id=>$(id).value.trim();
let current=null,report=null,translated=null,advice=null,rateChoice=null;
function visit(page){
 document.querySelectorAll('section').forEach(el=>el.hidden=el.id!==page);
 document.querySelectorAll('nav button').forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.page===page)));
 if(page==='motion')physical();
 window.scrollTo(0,0)
}
document.querySelectorAll('[data-page],[data-goto]').forEach(b=>b.onclick=()=>visit(b.dataset.page||b.dataset.goto));
$('dataset').innerHTML=DATA.examples.map((e,i)=>'<option value="'+i+'">'+e.name+'</option>').join('');
$('method').innerHTML=options({ambiguous:'Choose a rule…',hold:'Hold until next sample',span:'Observed span',linear:'Linear interpolation',unsupported:'Outside scope'});
for(let id of ['axis','unit'])$(id).innerHTML=options({s:'Seconds',ms:'Milliseconds',min:'Minutes',frame:'Frames'});
function loadExample(i){
 let c=DATA.examples[i].record,t=c.trace;
 $('series').value=t.time.map((v,j)=>v+','+t.signal[j]).join('\n');
 for(let [id,v] of Object.entries({dataset:i,axis:t.unit,unit:c.claim.unit,claim:c.claim.value,tolerance:c.claim.tolerance??0,err:c.amplitude_error??0,method:c.method,lo:t.band[0],hi:t.band[1],instruction:c.instruction??''}))$(id).value=v;
 $('source').textContent=DATA.examples[i].note||'Public intensity trace · sampled every 20 frames. The example claim uses the held duration.';
 $('csv').value='';$('edit').open=false;
 resetShift();rateChoice=1;refresh()
}
function csvData(text){
 let rows=text.trim().split(/\r?\n/).map(line=>line.split(',').map(s=>s.trim()));
 if(rows.length&&rows[0].join(',').toLowerCase()==='time,signal')rows.shift();
 check(rows.every(line=>line.length===2),'Use exactly two columns per line, separated by a comma.');
 return [rows.map(r=>r[0]),rows.map(r=>r[1])]
}
function readInput(){
 let [time,signal]=csvData(val('series'));
 let c={trace:{time,signal,unit:val('axis'),band:[val('lo'),val('hi')]},claim:{value:val('claim'),unit:val('unit'),tolerance:val('tolerance')},method:val('method'),amplitude_error:val('err')};
 if(val('instruction')){check(!val('instruction').includes('<|'),'Enter plain text only.');c.instruction=val('instruction')}
 return c
}
function message(id,error){$(id).hidden=!error;$(id).textContent=error?.message||''}
function download(name,obj){
 let a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(obj,null,2)],{type:'application/json'}));
 a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)
}
function updateAdvice(){
 let text=val('instruction'),m=DATA.portable;
 advice=predict(text,m);
 $('accept').disabled=advice.label==='unknown';
 $('suggestion').innerHTML='<b>'+names[advice.label]+'</b><br>Score gap '+advice.gap.toFixed(3)+' · '+advice.overlap+' shared features.'+(val('method')!==advice.label&&modes.includes(val('method'))?'<p class="bad">Suggestion differs from the selected rule. Confirm the intended meaning.</p>':'');
 let idx=m.classes.indexOf(advice.label),parts=text.match(/[\p{L}\p{N}]+/gu)||[];
 $('explain').textContent='';
 if(idx<0)return;
 let impacts=parts.slice(0,48).map((w,i)=>[w,advice.scores[idx]-predict(parts.filter((_,j)=>j!==i).join(' '),m).scores[idx]]).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));
 let caption=document.createElement('p');caption.className='note';caption.textContent='Change in the leading score when the word is removed, shown as original minus edited. First 48 words considered.';
 $('explain').append(caption);
 for(let [w,v] of impacts.slice(0,4)){let row=document.createElement('div');row.className='row';row.style.overflowWrap='anywhere';row.textContent=w+'   '+(v>=0?'+':'')+v.toFixed(3);$('explain').append(row)}
}
function draw(z,unit,paths=null){
 const {t,x,a,b}=z, xs=[...x,a,b,...(paths?paths.flat().map(p=>p[1]):[])],low=xs.reduce(mn),high=xs.reduce(mx),dy=high.sub(low);
 let X=v=>85+605*v.sub(t[0]).div(t.at(-1).sub(t[0])).val(),Y=v=>dy.cmp(zero)===0?102:169-135*v.sub(low).div(dy).val();
 let labels=(xx,yy,msg,anchor='middle',fill='#334e56')=>'<text x="'+xx+'" y="'+yy+'" text-anchor="'+anchor+'" fill="'+fill+'">'+msg+'</text>';
 let line=(pts,color,width=2,dash='')=>'<polyline points="'+pts.map(([u,v])=>X(u)+','+Y(v)).join(' ')+'" fill="none" stroke="'+color+'" stroke-width="'+width+'" stroke-dasharray="'+dash+'"/>';
 let svg='<svg role="img" aria-label="Samples in a shaded amplitude band and their time evidence" viewBox="0 0 730 '+(paths?253:335)+'" font-size="13">';
 svg+='<rect x="85" width="605" y="'+Y(b)+'" height="'+Math.max(1,Y(a)-Y(b))+'" fill="#cbeadf"/>';
 for(let v of [a,b])svg+='<path d="M85 '+Y(v)+'h605" stroke="#528a7c" stroke-dasharray="4 4"/>';
 svg+=labels(12,16,'Signal','start')+labels(74,Y(a)+4,fmt(a),'end');
 if(Math.abs(Y(a)-Y(b))>14)svg+=labels(74,Y(b)+4,fmt(b),'end');
 let last=-100;
 t.forEach((v,j)=>{if(j===t.length-1||X(v)-last>55&&X(v)<640){
  svg+=labels(X(v),199,fmt(v))+'<path d="M'+X(v)+' 24V180 '+(paths?'':'M'+X(v)+' 211V320')+'" stroke="#b9c9c7" stroke-dasharray="2 5"/>';last=X(v)
 }});
 svg+=labels(10,199,'Time ('+unit+')','start');
 if(paths){
  svg+=line(paths[1],'#225b99',3)+line(paths[0],'#b04b27',2.5,'7 3');
  svg+=labels(85,233,'- - -  Shortest stay','start','#9f401c')+labels(330,233,'━━  Longest stay','start','#225b99');
 }else{
  let sel=val('method');
  if(sel==='linear')svg+=line(t.map((u,j)=>[u,x[j]]),'#4d749e');
  if(sel==='hold')svg+=line(t.flatMap((u,j)=>j?[[u,x[j-1]],[u,x[j]]]:[[u,x[j]]]),'#5a787b',1.8);
  if(sel==='span')for(let j=1;j<t.length;j++)if([x[j-1],x[j]].every(y=>y.cmp(a)>=0&&y.cmp(b)<=0))svg+=line([[t[j-1],x[j-1]],[t[j],x[j]]],'#536e86',1.5,'3 4');
  modes.forEach((key,i)=>{
   let yy=230+i*38;
   svg+=labels(10,yy+4,key==='span'?'Span':names[key],'start')+'<path d="M85 '+yy+'h605" stroke="#dde5e4" stroke-width="8"/>';
   for(let [,u,v] of report.alternatives[key].evidence){
    let xx=X(safeNum(u)),end=X(safeNum(v));
    svg+='<path d="M'+xx+' '+yy+'H'+end+'" stroke="'+['#00695c','#315775','#9d4e28'][i]+'" stroke-width="10"/><path d="M'+xx+' '+(yy-8)+'v16 M'+end+' '+(yy-8)+'v16" stroke="#273d47"/>'
   }
  })
 }
 t.forEach((v,i)=>{svg+='<circle cx="'+X(v)+'" cy="'+Y(x[i])+'" r="'+(t.length>80?2.8:5.2)+'" fill="'+(x[i].cmp(a)>=0&&x[i].cmp(b)<=0?'#00695c':'#24394a')+'" stroke="white" stroke-width="1"><title>'+v+' '+unit+' · signal '+x[i]+'</title></circle>'});
 return svg+'</svg>'
}
function refresh(){
 updateAdvice();$('valid').hidden=true;current=null;report=null;
 try{
  let c=readInput();report=solve(c);current=c;
  let unit=c.trace.unit,z=trace(c.trace),r=report,choice=r.alternatives[c.method];
  let reason=choice?'Claim '+nice(r.value)+' ± '+nice(r.tolerance)+' '+unit+'. '+names[c.method]+' gives '+nice(choice.duration)+' '+unit+'.':c.method==='ambiguous'?'The duration depends on how gaps are counted. Select the intended convention below.':'This measurement is outside the three supported conventions.';
  $('status').innerHTML='<strong>'+verdicts[r.verdict]+'</strong>'+reason;
  $('status').dataset.kind=r.verdict;
  $('plot').innerHTML=draw(z,unit);
  $('plotNote').textContent='Closed band ['+c.trace.band.join(', ')+'] · '+z.t.length+' observations · dots are samples. Bars show credited gaps.';
  $('methodCards').innerHTML=modes.map(k=>'<button class="method" data-rule="'+k+'" aria-pressed="'+(k===c.method)+'">'+names[k]+'<b>'+nice(r.alternatives[k].duration)+' '+unit+'</b><span class="desc">'+desc[k]+'</span><span class="'+(r.alternatives[k].verdict==='supported'?'good':'bad')+'">'+verdicts[r.alternatives[k].verdict]+'</span></button>').join('');
  document.querySelectorAll('[data-rule]').forEach(btn=>btn.onclick=()=>{$('method').value=btn.dataset.rule;refresh()});
  let gap=safeNum(r.alternatives.hold.duration).sub(safeNum(r.alternatives.span.duration));
  $('contrast').textContent='Exit gaps contribute '+nice(String(gap))+' '+unit+' to hold and zero to observed span. Linear interpolation can also include partial entry gaps.';
  $('evidence').innerHTML=modes.map(k=>{let u=r.alternatives[k];return '<tr><td>'+names[k]+'</td><td>'+(u.evidence.map(([,a,b])=>nice(a)+' → '+nice(b)).join('<br>')||'None')+'</td><td>'+nice(u.duration)+'</td><td>'+u.envelope.map(nice).join(' – ')+'</td></tr>'}).join('');
  $('report').textContent=JSON.stringify({record:c,result:r},null,2);
  $('valid').hidden=false;message('errors',null)
 }catch(e){message('errors',e)}
}
function physical(){
 $('speedValid').hidden=true;
 try{
  check(current,'Fix the measurements on the Verify tab first.');
  check(Q(current.amplitude_error).cmp(zero)===0,'Set amplitude error to zero before using the exact-observation bounds.');
  let z=trace(current.trace),unit=current.trace.unit,req=zero;
  for(let i=1;i<z.t.length;i++)req=mx(req,z.x[i].sub(z.x[i-1]).abs().div(z.t[i].sub(z.t[i-1])));
  $('speedMin').textContent='Minimum feasible rate is '+String(req)+' amplitude units per '+unit+'.';
  let v=rateChoice===null?Q(val('rate')):req.mul(Q(rateChoice));
  if(rateChoice!==null)$('rate').value=String(v);
  let r=speed(z,v);
  $('speedStats').innerHTML=stat('Shortest',nice(r.limits[0])+' '+unit)+stat('Straight segments',nice(report.alternatives.linear.duration)+' '+unit)+stat('Longest',nice(r.limits[1])+' '+unit);
  $('pathPlot').innerHTML=draw(z,unit,r.paths);
  $('knots').textContent=JSON.stringify({limits:r.limits,rate:String(v),paths:r.paths.map(p=>p.map(q=>q.map(String)))},null,2);
  $('speedValid').hidden=false;message('speedError',null)
 }catch(e){message('speedError',e)}
}
function resetShift(){translated=null;$('translate').textContent='Shift band +50'}
$('translate').onclick=()=>{
 if(translated){for(let [id,v] of Object.entries(translated))$(id).value=v;resetShift();refresh();return}
 try{
  let c=readInput(),z=trace(c.trace),shift=y=>String(y.add(Q(50)));
  let next={lo:shift(z.a),hi:shift(z.b),series:z.t.map((t,i)=>c.trace.time[i]+','+shift(z.x[i])).join('\n')};
  [next.lo,next.hi,...csvData(next.series)[1]].forEach(Q);
  translated={series:val('series'),lo:val('lo'),hi:val('hi')};
  for(let [id,v] of Object.entries(next))$(id).value=v;
  $('translate').textContent='Restore original';refresh()
 }catch(e){message('errors',e)}
};
$('csv').onchange=async e=>{
 let f=e.target.files[0];if(!f)return;
 try{check(f.size<=65536,'CSV size limit is 64 KiB.');$('series').value=await f.text();resetShift();rateChoice=1;$('source').textContent='Local CSV · confirm time unit and amplitude band.';refresh()}
 catch(error){message('errors',error)}
};
$('dataset').onchange=()=>loadExample(+$('dataset').value);
$('reset').onclick=()=>loadExample(0);
$('verify').onclick=()=>{refresh();$('valid').hidden||$('status').scrollIntoView({block:'nearest'})};
$('accept').onclick=()=>{if(advice.label!=='unknown'){$('method').value=advice.label;refresh()}};
for(let id of ['series','axis','unit','lo','hi','tolerance','err','method','instruction','claim'])$(id).oninput=()=>{
 if(['series','lo','hi'].includes(id)){resetShift();rateChoice=1;$('source').textContent='Custom settings · review the sample and unit labels.'}
 refresh()
};
$('exportCase').onclick=()=>download('tracecheck-input.json',current);
$('exportProof').onclick=()=>download('tracecheck-output.json',{record:current,result:report});
for(let [id,v] of [['minRate',1],['doubleRate',2],['fourRate',4]])$(id).onclick=()=>{rateChoice=v;physical()};
$('rate').oninput=()=>{rateChoice=null;physical()};
$('updateSpeed').onclick=physical;
loadExample(0);
