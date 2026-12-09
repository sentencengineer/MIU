const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
const c=await b.newContext({viewport:{width:1280,height:800}});const p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));
await p.route('**/fonts.g*/**',r=>r.abort());await p.goto('file:///home/claude/miu/art_index.html');await p.waitForTimeout(900);
await p.evaluate(()=>document.querySelector('[data-play="ab"]').click());await p.waitForTimeout(1500);
console.log('↻ tuşu var:',!!(await p.$('#rst')),'| üst çubuk:',await p.evaluate(()=>[...document.querySelectorAll('#hud button')].map(b=>b.textContent.trim()).join(' | ')));
await (await p.$('text=Rastgele')).click();await p.waitForTimeout(300);
await p.evaluate(()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Hazır')?.click());await p.waitForTimeout(2500);
const mine=async()=>{for(let w=0;w<80;w++){if((await p.evaluate(()=>document.querySelector('#abi')?.textContent||'')).includes('Sıra sende'))return true;await p.waitForTimeout(200)}return false};
const geo=()=>p.evaluate(()=>{const r=document.querySelector('#abm').getBoundingClientRect();const h=[...document.querySelector('#hand').children].map(e=>{const q=e.getBoundingClientRect();return[q.x+q.width/2,q.y+q.height/2]});return{m:[r.x,r.y,r.width,r.height],h}});
const cells=[[.1,.1],[.3,.3],[.5,.5],[.7,.7],[.9,.9],[.1,.9]];let ok=0,lock=0,leak=0;
for(let i=0;i<6;i++){await mine();let g=await geo();const before=await p.evaluate(()=>document.querySelectorAll('#abm .mk').length);
 await p.mouse.move(...g.h[i%4]);await p.mouse.down();await p.mouse.move(g.m[0]+g.m[2]*cells[i][0],g.m[1]+g.m[3]*cells[i][1],{steps:6});await p.mouse.up();
 await p.waitForTimeout(600);lock+=(await p.evaluate(()=>[...document.querySelector('#hand').children].every(e=>e.disabled)))?1:0;
 g=await geo();await p.mouse.move(...g.h[1]);await p.mouse.down();await p.mouse.move(g.m[0]+g.m[2]*.4,g.m[1]+g.m[3]*.4,{steps:5});
 const mid=await p.evaluate(()=>({gh:document.querySelectorAll('#abm .abghost > *').length,fl:!![...document.querySelectorAll('body > img')].find(x=>x.style.position==='fixed')}));await p.mouse.up();if(mid.gh>0||mid.fl)leak++;
 for(let w=0;w<20;w++){await p.waitForTimeout(150);if((await p.evaluate(()=>document.querySelectorAll('#abm .mk').length))!==before){ok++;break}}}
console.log('hamle işlendi',ok,'/6 | sıra rakipteyken kilitli',lock,'/6 | sürükleme sızdı',leak);
// yeniden başlat
await p.click('#rst');console.log('1. dokunuş:',await p.textContent('#rst'));await p.click('#rst');await p.waitForTimeout(1800);
console.log('yeniden başladı mı (yerleştirme ekranı):',await p.evaluate(()=>!![...document.querySelectorAll('button')].find(b=>b.textContent.includes('Rastgele'))));
console.log('hatalar',errs.slice(0,3));await b.close()})();
