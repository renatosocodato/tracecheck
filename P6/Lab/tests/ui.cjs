const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),assert=require('assert/strict');
const target=process.argv[2]||'TraceCheck-Lab.html';
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM});
 try {
 const page=await browser.newPage({viewport:{width:1360,height:940},offline:true});
 page.setDefaultTimeout(4000);let errors=[],network=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('request',req=>{if(!req.url().startsWith('file:'))network.push(req.url())});
 await page.goto(require('url').pathToFileURL(path.resolve(target)).href);
 await page.waitForSelector('#methodCards button',{timeout:3500});
 const text=sel=>page.locator(sel).innerText();
 await page.screenshot({path:'local/desktop.png'});
 assert.match(await text('#status'),/Supported/);
 assert.equal(await page.locator('#dataset option').count(),22);
 let before=await text('#evidence');
 await page.click('#translate');assert.equal(await text('#evidence'),before);
 await page.click('#translate');
 await page.click('[data-rule="span"]');assert.match(await text('#status'),/Contradicted/);
 await page.locator('summary').filter({hasText:'Measurement uncertainty'}).click();
 await page.fill('#err','0.5');
 await page.click('[data-page="motion"]');assert.match(await text('#speedError'),/zero/);
 await page.click('[data-page="measure"]');await page.click('#reset');
 await page.click('[data-page="motion"]');
 assert.match(await text('#speedStats'),/16 s/);
 await page.screenshot({path:'local/paths.png'});
 await page.fill('#rate','1');assert.match(await text('#speedError'),/too low/);
 await page.click('#doubleRate');assert.match(await text('#speedStats'),/17.5 s/);
 await page.click('[data-page="measure"]');
 await page.selectOption('#dataset','3');
 assert.match(await text('#methodCards'),/4.782/);
 await page.selectOption('#unit','s');assert.match(await text('#errors'),/Frame/);
 await page.click('#reset');
 await page.fill('#instruction','<img src=x onerror=alert(1)> Conte os intervalos entre observações.');
 assert.equal(await page.locator('img').count(),0);
 await page.locator('#edit summary').click();
 await page.locator('#csv').setInputFiles({name:'new.csv',mimeType:'text/csv',buffer:Buffer.from('time,signal\n0,3\n2,4\n')});
 await page.waitForFunction(()=>document.querySelector('#series').value.startsWith('time,signal'),null,{timeout:3000});
 assert.match(await text('#status'),/Contradicted/);
 await page.fill('#series','0,3\n0,4');assert.match(await text('#errors'),/increase/);
 await page.click('#reset');
 let cases=await page.evaluate(()=>DATA.examples.map(e=>{
   let z=trace(e.record.trace),rate=zero;
   for(let i=1;i<z.t.length;i++)rate=mx(rate,z.x[i].sub(z.x[i-1]).abs().div(z.t[i].sub(z.t[i-1])));
   let data=speed(z,rate.mul(two));
   return {case:e.record,answer:solve(e.record),paths:data.paths.map(p=>p.map(q=>q.map(String))),limits:data.limits,advice:predict(e.record.instruction,DATA.portable)}
 }));
 fs.writeFileSync('local/browser.json',JSON.stringify(cases));
 if(!target.includes('preview')){
  await page.click('[data-page="models"]');
  await page.waitForSelector('#sampleChoice',{timeout:3000});
  await page.screenshot({path:'local/benchmark.png'});
  const audit=await page.evaluate(()=>{
    let checkCount=0;
    for(let i=0;i<48;i++){
      $('stress').value=String(i);$('stress').onchange();
      if($('one').textContent!==bench.pairs[i*2].text||$('two').textContent!==bench.pairs[i*2+1].text||$('pairResults').textContent.includes('undefined'))throw Error('Selector mismatch')
    }
    for(let [i,c] of bench.cases.entries()){
      $('sampleChoice').value=String(i);
      if(predict(c.text,DATA.portable).label!==c.portable)throw Error('portable classifier');
      for(let j=0;j<5;j++){
        $('rotation').value=String(j);showCase();
        if($('question').textContent!==c.text||/NaN|undefined/.test($('pred').textContent))throw Error('invalid display')
        checkCount++
      }
      let v=solve(c.example.record);
      if(c.mode!==v.method)throw Error('wrong convention');
    }
    return checkCount;
  });
  assert.equal(audit,1600); console.log('48 selector pairs, 1600 rotation views and 320 examples checked');
  assert.equal(await page.locator('#sampleChoice option').count(),320);
  await page.selectOption('#sampleChoice','319');assert.ok((await text('#question')).length>8);
 }
 if(!target.includes('preview')){
  await page.click('#trap');
  assert.match(await text('#status'),/Contradicted/);
  assert.match(await text('#status'),/4 s/);
  await page.click('[data-rule="hold"]');
  assert.match(await text('#status'),/Supported/);
  await page.click('#reset');
 }
 await page.setViewportSize({width:390,height:850});
 for(let tab of ['motion','about','models','measure']){
  await page.click('[data-page="'+tab+'"]');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390,tab);
 }
 await page.screenshot({path:'local/mobile.png'});
 await page.click('#tour');
 for(let i=1;i<=4;i++){
  assert.ok((await text('#walkLabel')).includes(i+' OF 4'));
  if(i===4)assert.match(await text('#walkBody'),/16 s/);
  await page.click('#nextTour');
 }
 assert.ok(await page.locator('#walk').isHidden());
 assert.deepEqual(network,[]);assert.deepEqual(errors,[]);
 console.log('Offline Chromium passed',cases.length,'examples. No external requests.')
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exit(1)});
