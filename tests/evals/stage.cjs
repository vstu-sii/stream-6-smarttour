// Run from the repository root with playwright-core and Chromium installed.
// Only normal user requests go to Netlify. Network loss is simulated in the browser.
const {chromium}=require('playwright-core');
const fs=require('node:fs'),assert=require('node:assert/strict');
const {performance}=require('node:perf_hooks');
const url='https://smarttour-volga.netlify.app/';
(async()=>{
 const b=await chromium.launch();
 try{
  const log=[];
  for(let n=1;n<=2;n++){
   const p=await b.newPage({locale:'ru-RU',viewport:{width:1366,height:900}});
   p.setDefaultTimeout(20000);
   const start=performance.now();
   const page=await p.goto(url);
   assert.equal(page.status(),200);
   // Netlify may append a toolbar for browsers after the closing HTML.
   const html=(await page.body()).toString('utf8');
   const clean=html.replace(/<script async src="\/\.netlify\/scripts\/hud\?variant=public" [^>]+><\/script>\n?$/,'');
   assert(clean===fs.readFileSync('demo-netlify/index.html','utf8'),'Public HTML changed');
   const network=[];
   p.on('response',r=>{if(r.request().method()==='POST')network.push(r.status())});
   await p.click('summary');
   await p.click('#parse');
   await p.waitForFunction(()=>document.querySelector('#hint').textContent.includes('Проверь'));
   assert.equal(await p.inputValue('[name=priority]'),'local');
   const steps=[];
   for (const [field,value,expected] of [['','','18:57'],['budget','500','18:41'],['deadline','18:40','Не хватает 1 мин'],['duration','15','18:26']]){
    if(field==='deadline')await p.fill('[name=deadline]',value);
    else if(field)await p.selectOption('[name='+field+']',value);
    const t=performance.now();
    await p.click('form button');
    await p.waitForFunction(x=>document.querySelector('article').textContent.includes(x),expected);
    assert.equal(await p.innerText('#offline'),'');
    steps.push({expected,ms:Math.round(performance.now()-t)});
   }
   assert.deepEqual(network,[200,200,200,200,200]);
   log.push({n,ms:Math.round(performance.now()-start),network,steps});
   await p.context().setOffline(true);
   await p.selectOption('[name=duration]','30');
   await p.fill('[name=deadline]','19:00');
   await p.click('form button');
   await p.waitForFunction(()=>document.querySelector('#offline').textContent.includes('устройстве'));
   assert.equal(await p.innerText('article strong'),'18:41');
   await p.close();
  }
  console.log(JSON.stringify(log,null,2));
 }finally{await b.close()}
})();