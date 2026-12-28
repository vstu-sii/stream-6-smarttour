const fs=require('node:fs');
const {chromium}=require('playwright-core');
const root='docs/experiments/results/lab5/';
const read=name=>JSON.parse(fs.readFileSync(root+name+'.json'));
const base=read('baseline').metrics, phrases=read('phrases'), blocked=read('security-after');
const loads=read('load'), ab=read('ablation'), cost=read('cost');
const score=xs=>xs.filter(x=>x.ok).length;
const pct=(x,total)=>Math.round(100*x/total);
const panels=[
 ['Маршруты',base.correct,base.n,'p95 · '+base.p95_ms+' мс'],
 ['Разбор фраз',score(phrases),phrases.length,'Порог · 17 из 18'],
 ['Блокировки',blocked.filter(x=>x.blocked).length,blocked.length,'10 повторных и 3 новых'],
];
(async()=>{
 const browser=await chromium.launch();
 try{
  const p=await browser.newPage({viewport:{width:1280,height:780}});
  await p.setContent(`<!doctype html><meta charset="utf-8"><style>
  body{margin:0;padding:40px 56px;font:21px/1.5 system-ui;background:#f4f4ed;color:#153e33}
  header{display:flex;justify-content:space-between;border-bottom:1px solid #acbbb6;padding-bottom:15px}
  h1{font-size:44px;margin:15px 0 25px;letter-spacing:-1.6px}
  section{display:flex;gap:18px;margin-bottom:20px}
  article{flex:1;background:white;padding:22px 30px;border-radius:20px}
  strong{display:block;font-size:52px;line-height:1.28}
  b{font-size:25px}small{color:#48605b}aside{background:#123d32;color:white;border-radius:18px;flex:1;padding:20px 30px}
  div{display:flex;justify-content:space-between;margin-top:12px}
  i{height:6px;border-radius:6px;background:#d6ee87;display:block;margin-top:5px}footer{font-size:17px}
  </style><header><b>Смарт Тур</b>Локальный прогон · v0.5.0</header>
  <h1>Проверка релиза</h1>
  <section>${panels.map(([title,n,t,note])=>'<article>'+title+'<strong>'+n+' / '+t+'</strong><small>'+note+'</small></article>').join('')}</section>
  <section><aside><b>Вклад правил · из 18 фраз</b>
  ${Object.keys(ab).map((k,i)=>'<div>'+['Оба правила','Без проверки неоднозначности','Без поправки на спешку','Только Qwen'][i]+'<span>'+score(ab[k])+'</span></div><i style="width:'+pct(score(ab[k]),18)+'%"></i>').join('')}</aside>
  <article><b>Нагрузка на подбор</b>
  ${loads.slice(-3).map(x=>'<div>'+x.concurrency+' одновременно <span>'+x.p95+' мс</span></div>').join('')}
  <small>p95 времени ответа · лимит 1 000 мс</small>
  <div>Токены за три повтора <b>${cost.cold.tokens} → ${cost.cached.tokens}</b></div></article></section>
  <footer>Учебный каталог · SQLite · Qwen2.5 0.5B · Время выбора человеком измеряется отдельно</footer>`);
  await p.screenshot({path:root+'dashboard.png',fullPage:true});
 }finally{await browser.close()}
})();
