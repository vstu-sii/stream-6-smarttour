const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const out='docs/experiments/results/lab5/';
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
  const page=await browser.newPage({locale:'ru-RU',viewport:{width:1160,height:1010}});
  const url=new URL('/trial?simulation',process.env.APP_URL||'http://127.0.0.1:8766/');
  await page.goto(url.href);
  const frame=page.frameLocator('iframe');
  for(let i=0;i<5;i++){
   await page.click('#start');
   const text=await page.innerText('#task');
   const [a,b]=text.match(/\d\d:\d\d/g);
   await frame.locator('[name=departure]').fill(a);
   await frame.locator('[name=deadline]').fill(b);
   await frame.locator('select').selectOption(text.includes('местную')?'local':'fast');
   await frame.locator('form button').click();
   await page.selectOption('#choice',{label:await frame.locator('article h2').innerText()});
   if(i===2)await page.screenshot({path:out+'trial.png'});
   await page.click('#submit');
  }
  const download=page.waitForEvent('download');
  await page.click('#download');
  await (await download).saveAs(out+'simulation.json');
  const results=JSON.parse(fs.readFileSync(out+'simulation.json'));
  console.log(results.mode,results.correct,results.rows.map(r=>r.ms));
  assert.equal(results.mode,'simulation');
  assert.equal(results.correct,5);
  await page.reload();
  for(let i=0;i<5;i++){await page.click('#start');await page.click('#skip');}
  assert.match(await page.innerText('h1'),/0 из 5/);
  if(fs.existsSync('traces.html')){
   await page.goto(pathToFileURL('traces.html').href);
   await page.screenshot({path:out+'traces.png'});
  }
 }finally{await browser.close()}
})();
