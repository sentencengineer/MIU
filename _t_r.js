const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1280,height:800}})).newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/fonts.g*/**',r=>r.abort());await p.goto('file:///home/claude/miu/art_index.html');await p.waitForTimeout(900);
for(const m of ['ab','yr','kk','ok']){
 await p.evaluate(m=>document.querySelector('[data-play="'+m+'"]').click(),m);await p.waitForTimeout(2500);
 const a=await p.evaluate(()=>({t:document.querySelector('#table')?.hidden,say:document.querySelector('#say')?.textContent?.slice(0,40),btns:[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.textContent.trim()).filter(Boolean).slice(0,8)}));
 if(m==='ab'){await (await p.$('text=Rastgele')).click();await p.waitForTimeout(400);await p.evaluate(()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Hazır')?.click());await p.waitForTimeout(3000)}
 const before=await p.evaluate(()=>document.querySelector('#center')?.innerText.slice(0,60));
 await p.click('#rst');await p.click('#rst');await p.waitForTimeout(3000);
 const after=await p.evaluate(()=>({btns:[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.textContent.trim()).filter(Boolean).slice(0,8),table:document.querySelector('#table')?.hidden}));
 console.log(m,'sonra:',JSON.stringify(after));
 await p.click('#back');await p.waitForTimeout(600)}
console.log(errs.slice(0,3));await b.close()})();
