const {chromium}=require('playwright'),assert=require('node:assert'),{pathToFileURL}=require('node:url');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true});
try{
for(let width of [1240,390]){
 const page=await browser.newPage({viewport:{width,height:945}});
 let errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
 await page.goto(pathToFileURL(process.argv[2]||'TraceCheck-Final.html').href);
 const measure=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await measure();
 await page.screenshot({path:'/tmp/tc-'+width+'.png',fullPage:true});
 await page.click('#refute');assert.match(await page.innerText('#verdict'),/Contradicts/);
 await page.click('#support');assert.match(await page.innerText('#verdict'),/Supports/);
 await page.locator('nav button').nth(1).click();await measure();
 assert.match(await page.innerText('#integral'),/3 s/);
 await page.selectOption('#slot','4');await page.fill('#epsilon','8');assert.match(await page.innerText('#integral'),/No gap/);
 await page.locator('nav button').nth(2).click();await measure();
 for(let i=0;i<9;i++)await page.selectOption('#case',String(i));
 if(!process.argv[2]){
 await page.locator('nav button').nth(3).click();await measure();
 assert.match(await page.innerText('#view'),/56 of 73 incorrect claims.*22 of 35 correct claims/);
 for(let i=0;i<64;i++){
  await page.selectOption('#pair',String(i));
  assert(await page.evaluate(i=>{
    const v=data.blocks[i],s=document.getElementById('pairview').innerText;
    return v.rows.every(z=>[z.gold,z.A,z.B,z.LA,z.LB,z.ridge,z.text].every(t=>s.includes(t)))&&s.includes('Claim '+v.value+' s');
  },i));
 }
 await page.selectOption('#pair','0');
 assert(await page.evaluate(()=>Array.from(document.querySelectorAll('#view table')).slice(0,3).every((table,i)=>{
 const keys=[['A','B','LA','LB'],['ridge','lex'],['Aexact','Bexact','LAexact','LBexact']][i];
 return keys.every((k,j)=>{
 const v=data.comparison.arms[k],cells=table.tBodies[0].rows[j].cells;
 return [v.joint,v.mode,v.pairs.change.both,v.pairs.retain.both].every((n,b)=>parseInt(cells[b+1].textContent)===n);
 });
 })));
 await page.locator('#view details').first().evaluate(e=>e.open=true);await measure();
 await page.locator('#view details').first().evaluate(e=>e.open=false);
 await measure();
 await page.selectOption('#item','319');assert.match(await page.innerText('#trace'),/Asked user/);
 await page.screenshot({path:'/tmp/tc-ai-'+width+'.png',fullPage:true});
 }
 assert.deepEqual(errors,[]);console.log(width,'passed');await page.close();
}
}finally{await browser.close()}
})()
