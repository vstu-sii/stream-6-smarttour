// Запуск с работающим приложением и playwright-core.
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
 const p=await browser.newPage({locale:'ru-RU',viewport:{width:1100,height:850}});
 await p.goto(process.env.APP_URL||'http://127.0.0.1:8766/');
 const cases=[['12:00','13:00','fast','12:50'],['12:00','13:00','local','12:57'],
 ['12:00','12:55','local','Предлагаем самый быстрый'],['12:00','12:45','local','Нет подходящего'],
 ['12:00','11:45','fast','позже'],['10:54','11:35','fast','Нет подходящего'],
 ['11:50','12:31','fast','Быстрое кафе'],['11:51','12:32','fast','Нет подходящего'],['14:22','15:12','fast','15:12']];
 for(const [a,b,priority,expected] of cases){
 await p.fill('[name=departure]',a);await p.fill('[name=deadline]',b);
 await p.selectOption('select',priority);
 await p.click('form button');
 await p.waitForFunction(t=>document.querySelector('article').textContent.includes(t),expected,{timeout:5000});
 console.log(a,b,priority,expected);
 }
 await p.click('summary');await p.click('#parse');
 await p.waitForFunction(()=>document.querySelector('#hint').textContent.includes('Проверь'),null,{timeout:30000});
 assert.equal(await p.inputValue('select'),'local');
 await p.click('form button');
 await p.waitForSelector('article strong');
 assert.equal(await p.innerText('article strong'),'12:57');
 await p.screenshot({path:'docs/experiments/results/lab5/prototype.png',fullPage:true});
 await p.route('**/recommend',route=>route.abort());
 await p.click('form button');
 await p.waitForFunction(()=>document.querySelector('article').textContent.includes('недоступен'));
 assert.equal(await p.isEnabled('form button'),true);
 console.log('LLM to form to recommendation and network error passed');
 }finally{await browser.close()}
})();
