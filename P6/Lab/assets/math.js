/* Exact rationals. Floats are only used for display coordinates and ML scores. */
const check=(x,msg)=>{if(!x)throw new Error(msg)};
function gcd(a,b){while(b)[a,b]=[b,a%b];return a<0n?-a:a}
class R {
 constructor(a,b=1n){
  check(b!==0n,'Division by zero.');
  let g=gcd(a,b)*(b<0n?-1n:1n);this.n=a/g;this.d=b/g;
 }
 add(x){return new R(this.n*x.d+x.n*this.d,this.d*x.d)}
 sub(x){return new R(this.n*x.d-x.n*this.d,this.d*x.d)}
 mul(x){return new R(this.n*x.n,this.d*x.d)}
 div(x){return new R(this.n*x.d,this.d*x.n)}
 abs(){return new R(this.n<0n?-this.n:this.n,this.d)}
 cmp(x){let z=this.n*x.d-x.n*this.d;return z>0n?1:z<0n?-1:0}
 toString(){return this.d===1n?String(this.n):this.n+'/'+this.d}
 val(){
  if(this.d.toString().length<260)return Number(this.n)/Number(this.d);
  return Number((this.n*1000000000000n)/this.d)/1e12
 }
}
function Q(v){
 if(v instanceof R)return v;
 let s=String(v);
 check((typeof v==='string'||Number.isSafeInteger(v))&&/^-?(?:0|[1-9]\d{0,11})(?:\.\d{1,12}|\/[1-9]\d{0,11})?$/.test(s),'Use integers, decimals or fractions. Limit each part to 12 digits.');
 if(s.includes('/')){let [a,b]=s.split('/');return new R(BigInt(a),BigInt(b))}
 let [a,b='']=s.split('.');return new R(BigInt(a+b),10n**BigInt(b.length))
}
const zero=Q(0),one=Q(1),two=Q(2),mn=(x,y)=>x.cmp(y)<=0?x:y,mx=(x,y)=>x.cmp(y)>=0?x:y;
const units={ms:Q('1/1000'),s:one,min:Q(60),frame:null};
function convert(v,u,w){
 check(Object.hasOwn(units,u)&&Object.hasOwn(units,w),'Unknown time unit.');
 if(u===w)return v;
 check(u!=='frame'&&w!=='frame','Frame indices have no time conversion without acquisition metadata.');
 return v.mul(units[u]).div(units[w])
}
function trace(o){
 let t=o.time.map(Q), x=o.signal.map(Q), [a,b]=o.band.map(Q);
 check(t.length===x.length&&t.length>=2&&t.length<=256&&o.band.length===2,'Use 2–256 paired measurements and two limits.');
 check(a.cmp(b)<=0,'Lower limit must not exceed the upper limit.');
 check(t.slice(1).every((v,i)=>v.cmp(t[i])>0),'Times must increase strictly in acquisition order.');
 return {t,x,a,b}
}
function integrate({t,x,a,b},method,margin=zero){
 const low=a.sub(margin), high=b.add(margin),ok=y=>y.cmp(low)>=0&&y.cmp(high)<=0;
 let total=zero,evidence=[];
 if(low.cmp(high)>0)return {total,evidence};
 for(let i=0;i<t.length-1;i++){
  let start=t[i],end=t[i+1],u=x[i],v=x[i+1],dt=end.sub(start);
  if(method==='linear'&&v.cmp(u)!==0){
   let p=low.sub(u).div(v.sub(u)),q=high.sub(u).div(v.sub(u));
   end=start.add(dt.mul(mn(one,mx(p,q))));
   start=start.add(dt.mul(mx(zero,mn(p,q))));
  }else if(!ok(u)||(method==='span'&&!ok(v)))continue;
  if(end.cmp(start)>0){
   total=total.add(end.sub(start));
   check(total.d.toString(2).length<=4096,'Exact sum too complex. Try shorter records.');
   evidence.push([i,String(start),String(end)])
  }
 }
 return {total,evidence}
}
function solve(c){
 let z=trace(c.trace),u=c.trace.unit,v=convert(Q(c.claim.value),c.claim.unit,u),e=convert(Q(c.claim.tolerance??0),c.claim.unit,u),error=Q(c.amplitude_error??0);
 check([e,v,error].every(x=>x.cmp(zero)>=0),'Use nonnegative error, tolerance and claim.');
 let alternatives={};
 for(let k of ['hold','span','linear']){
  let {total,evidence}=integrate(z,k),lo=integrate(z,k,zero.sub(error)).total,hi=integrate(z,k,error).total;
  let verdict=lo.cmp(v.sub(e))>=0&&hi.cmp(v.add(e))<=0?'supported':lo.cmp(v.add(e))>0||hi.cmp(v.sub(e))<0?'contradicted':'unresolved';
  alternatives[k]={duration:String(total),envelope:[String(lo),String(hi)],evidence,verdict}
 }
 check(['hold','span','linear','ambiguous','unsupported'].includes(c.method),'Unknown convention.');
 return {method:c.method,unit:u,value:String(v),tolerance:String(e),amplitude_error:String(error),alternatives,verdict:alternatives[c.method]?.verdict??(c.method==='ambiguous'?'clarify':'outside_scope')}
}
function speed(z,v){
 let {t,x,a,b}=z,clamp=x=>mn(b,mx(a,x)),required=zero;
 for(let j=1;j<t.length;j++)required=mx(required,x[j].sub(x[j-1]).abs().div(t[j].sub(t[j-1])));
 check(v.cmp(required)>=0,'Rate too low. The largest measured secant is '+String(required)+'.');
 let paths=[],limits=[];
 for(let upper of [false,true]){
  let path=[[t[0],x[0]]],total=zero;
  const add=(at,y)=>{let [prev,last]=path.at(-1);
   if(at.cmp(prev)===0&&last.cmp(y)===0)return;
   check(at.cmp(prev)>0&&y.sub(last).abs().cmp(v.mul(at.sub(prev)))<=0,'Path violates slope bound.');
   path.push([at,y])
  };
  for(let i=0;i<t.length-1;i++){
   let l=t[i],r=t[i+1],T=r.sub(l),u=x[i],w=x[i+1],p=clamp(u),q=clamp(w);
   if(v.cmp(zero)===0){if(u.cmp(p)===0)total=total.add(T)}
   else if(upper){
    let enter=l.add(u.sub(p).abs().div(v)),exit=r.sub(w.sub(q).abs().div(v));
    if(exit.cmp(enter)>0){add(enter,p);add(exit,q);total=total.add(exit.sub(enter))}
   }else{
    let low=p.sub(a).add(q.sub(a)).div(v), high=b.sub(p).add(b.sub(q)).div(v),val=mn(T,mn(low,high));
    total=total.add(val);
    if(u.cmp(p)!==0)add(r.sub(w.sub(u).abs().div(v)),u);
    else if(w.cmp(q)!==0)add(l.add(w.sub(u).abs().div(v)),w);
    else if(val.cmp(T)<0){
     let down=low.cmp(high)<=0,edge=down?a:b,s=l.add(u.sub(edge).abs().div(v)),e=r.sub(w.sub(edge).abs().div(v)),m=s.add(e).div(two),d=v.mul(m.sub(s));
     add(s,edge);add(m,down?edge.sub(d):edge.add(d));add(e,edge)
    }
   }
   add(r,w)
  }
  let witness={a,b,t:path.map(p=>p[0]),x:path.map(p=>p[1])};
  check(integrate(witness,'linear').total.cmp(total)===0,'Duration verification failed.');
  paths.push(path);limits.push(String(total))
 }
 return {paths,limits,necessary_rate:String(required)}
}
function modelFeatures(text){
 let words=text.toLowerCase().normalize('NFD').replace(/\p{Mn}/gu,'').match(/[a-z0-9]+/g)||[],counts=new Map();
 function add(k){counts.set(k,1+(counts.get(k)||0))}
 for(let word of words){
  add('w:'+word);let padded='^'+word+'$';
  for(let n of [3,4,5])for(let j=0;j<=padded.length-n;j++)add('c:'+padded.slice(j,j+n))
 }
 for(let i=1;i<words.length;i++)add('b:'+words[i-1]+' '+words[i]);
 return counts
}
function predict(text,model){
 let scores=[0,0,0,0,0],norm=0,n=0;
 for(let [k,f] of modelFeatures(text)){
  if(!Object.hasOwn(model.idf,k))continue;
  let val=(1+Math.log(f))*model.idf[k];n++;
  norm+=val*val;
  model.weights[k].forEach((w,i)=>scores[i]+=w*val)
 }
 scores=scores.map(s=>s/(Math.sqrt(norm)||1));
 let order=[0,1,2,3,4].sort((a,b)=>scores[b]-scores[a]);
 return {label:n?model.classes[order[0]]:'unknown',scores,gap:scores[order[0]]-scores[order[1]],overlap:n}
}
