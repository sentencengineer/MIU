import re
p='art_index.html'
s=open(p,encoding='utf-8').read()
def r(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,('ANKRAJ YOK',old[:70],s.count(old))
    s=s.replace(old,new,1)

# --- 1) kayıt + sürükleme (ilk dragHand = Amiral Battı) ---
logger='''  /* --- Hata koruması: kayıt --- */
  const miuLog=(t,d)=>{try{const a=JSON.parse(localStorage.getItem('miu_errlog')||'[]');a.push({t:new Date().toISOString().slice(11,19),k:t,d:String(d&&d.stack||d).slice(0,400)});while(a.length>30)a.shift();localStorage.setItem('miu_errlog',JSON.stringify(a))}catch(e){}};
  window.__miuLog=miuLog;window.__miuLogGet=()=>{try{return localStorage.getItem('miu_errlog')||'[]'}catch(e){return'[]'}};
  if(!window.__miuLogHook){window.__miuLogHook=1;window.addEventListener('error',e=>miuLog('error',(e.message||'')+' @'+(e.lineno||'')+':'+(e.colno||'')));window.addEventListener('unhandledrejection',e=>miuLog('promise',e.reason))}
'''
newdrag='''  function dragHand(o){
    handEls.forEach((el,uid)=>{const k=CU.get(uid);if(!k)return;el.style.touchAction='none';el.style.userSelect='none';el.style.webkitUserSelect='none';el.style.webkitTouchCallout='none';el.oncontextmenu=ev=>{ev.preventDefault();return false};el.ondragstart=e=>e.preventDefault();el.querySelectorAll('img').forEach(i=>{i.draggable=false});
      el.addEventListener('pointerdown',e=>{if(e.button>0||!o.B())return;
        if(window.__dragEnd)window.__dragEnd(true);/* önceki yarım kalmış sürüklemeyi sessizce temizle */
        const x0=e.clientX,y0=e.clientY,touch=e.pointerType==='touch',pid=e.pointerId;let fl=null,cur=null,B=o.B(),fin=false;
        try{el.setPointerCapture(pid)}catch(_){}
        const lp=ev=>{if(ev.pointerId===pid)up(ev)};el.addEventListener('lostpointercapture',lp);
        const tm=ev=>{if(fl&&ev.cancelable)ev.preventDefault()};
        const mv=ev=>{
          if(ev.pointerId!==pid)return;/* ikinci parmak / avuç yok sayılır */
          if(ev.pointerType==='mouse'&&ev.buttons===0){up(ev);return}/* fare bırakıldı ama up gelmedi */
          if(!fl){if(Math.hypot(ev.clientX-x0,ev.clientY-y0)<8)return;o.pick(k);el.classList.add('picked');el.style.opacity='.35';
            const sc=B.el.getBoundingClientRect().width/B.el.offsetWidth;fl=document.createElement('img');fl.src=k.img;
            fl.style.cssText=`position:fixed;z-index:80;pointer-events:none;width:${B.c*sc}px;height:${(2*B.c+B.g)*sc}px;transform:translate(-50%,-50%) rotate(${o.rot()*90}deg);border-radius:4px;box-shadow:0 6px 14px rgba(0,0,0,.45);opacity:.92`;document.body.appendChild(fl)}
          const px=ev.clientX,py=ev.clientY-(touch?46:0);fl.style.left=px+'px';fl.style.top=py+'px';
          const c=cellsAt(B,px,py,o.rot());cur=c&&o.valid(c[0],c[1])?c:null;B.ghost(cur?k:null,cur?cur[0]:0,cur?cur[1]:0)};
        const off=()=>{window.removeEventListener('pointermove',mv);window.removeEventListener('pointerup',up);window.removeEventListener('pointercancel',up);window.removeEventListener('touchend',tu);window.removeEventListener('touchcancel',tu);window.removeEventListener('touchmove',tm);el.removeEventListener('lostpointercapture',lp);if(window.__dragEnd===end)window.__dragEnd=null;try{el.releasePointerCapture(pid)}catch(_){}};
        const end=silent=>{if(fin)return;fin=true;off();if(fl){miuLog('yarim-kalan',e.pointerType);fl.remove();fl=null}if(silent){B.ghost(null);el.style.opacity='';el.classList.remove('picked')}};
        const up=ev=>{if(ev&&ev.pointerId!==undefined&&ev.pointerId!==pid)return;if(fin)return;
          const had=!!fl,why=ev&&ev.type;fin=true;off();
          if(!had)return;
          const px=parseFloat(fl.style.left)||0,py=parseFloat(fl.style.top)||0;fl.remove();fl=null;lastDrag=Date.now();B.ghost(null);
          if(why==='pointercancel'||why==='touchcancel'||why==='touchend')miuLog('surukleme-'+why,JSON.stringify({cur:!!cur}));
          if(cur)o.drop(cur[0],cur[1]);else{miuLog('drop-yok',JSON.stringify({x:Math.round(px),y:Math.round(py),rot:o.rot()}));o.cancel()}};
        const tu=ev=>{if(ev.touches&&ev.touches.length)return;up(ev)};
        window.__dragEnd=end;
        window.addEventListener('pointermove',mv);window.addEventListener('pointerup',up);window.addEventListener('pointercancel',up);
        window.addEventListener('touchend',tu);window.addEventListener('touchcancel',tu);window.addEventListener('touchmove',tm,{passive:false})})})}'''
i=s.index("  function dragHand(o){");endm="window.addEventListener('pointercancel',up)})})}"
j=s.index(endm,i)+len(endm)
orig=s[i:j]
assert "el.style.touchAction='none';el.ondragstart=e=>e.preventDefault();el.querySelectorAll('img').forEach(i=>{i.draggable=false});" in orig,'dragHand başlığı farklı'
s=s[:i]+logger+newdrag+s[j:]

# --- 2) ana döngü try/catch + kilit ---
r("    const att=turn===mi;paint();actOnly((att?me:opp).cat);\n    let cells,cols,k,res;\n    if(att){","    const att=turn===mi;paint();actOnly((att?me:opp).cat);\n    let spentOk=false;\n    try{\n    let cells,cols,k,res;\n    if(att){")
r("const mv=await pickAttack();k=mv.k;","const mv=await pickAttack();showHand(hands[mi]);btns([]);k=mv.k;")
r("      spend(mi,k);\n      /* kart rakip","      spend(mi,k);spentOk=true;showHand(hands[mi]);\n      /* kart rakip")
r("      spend(oi,k);\n      sideB.ghost","      spend(oi,k);spentOk=true;\n      sideB.ghost")
r("      if(meSunk>=4)winner=opp}\n    turn=1-turn}","""      if(meSunk>=4)winner=opp}
    }catch(err){
      miuLog('hamle',err);console.error('AB hamle hatası',err);
      try{mainB.on(null);mainB.hover=null;mainB.ghost(null);sideB.ghost(null)}catch(e2){}
      try{const m=String(err&&err.message||err).slice(0,80);dock(chip('Hamle işlenemedi, yeniden dene')+chip('<span style="opacity:.7">'+m+'</span>'))}catch(e3){}
      try{sfx('bad')}catch(e4){}
      await sleep(1600);
      if(att&&!spentOk)continue;/* kart harcanmadı: sıra yine sende */
    }
    turn=1-turn}""")

# --- 3) yeniden başlat tuşu ---
r('<button class="ibtn txt" id="back">‹ Menü</button>','<button class="ibtn txt" id="back">‹ Menü</button>\n    <button class="ibtn" id="rst" aria-label="Yeniden başlat" title="Yeniden başlat">↻</button>')
r("  $('#back').onclick=showMenu;","""  $('#back').onclick=showMenu;
  {const rb=$('#rst');let rt=0;const rr=()=>{rb.textContent='↻';rb.classList.remove('arm');rt=0};
   rb.onclick=()=>{if(NETL.phase==='game'){say('Çevrimiçi oyun yeniden başlatılamaz');return}
    if(!rt){rb.textContent='Emin misin?';rb.classList.add('arm');rt=setTimeout(rr,3000);return}
    clearTimeout(rt);rr();if(lastMode)launch(lastMode)}}
""")
r(".ibtn.txt{width:auto;padding:0 12px;font-size:14px}",".ibtn.txt{width:auto;padding:0 12px;font-size:14px}\n#rst.arm{width:auto;padding:0 10px;font-size:13px;white-space:nowrap}")

# --- 4) kovma ---
r("const conns=new Map(),subs=[],psubs=[];let myPres={};","const conns=new Map(),subs=[],psubs=[],ksubs=[],banned=new Set();let myPres={};")
r("      else if(o.k==='m'&&typeof o.f==='string'&&o.f!==myId){subs.slice().forEach(f=>f(o.d,{peer:o.f,isMe:false}))}}};","      else if(o.k==='m'&&typeof o.f==='string'&&o.f!==myId){subs.slice().forEach(f=>f(o.d,{peer:o.f,isMe:false}))}\n      else if(o.k==='x'){ksubs.slice().forEach(f=>{try{f()}catch(e){}})}}};")
r("if(isHost)pc.on('connection',c=>{c.on('open',()=>{if(Object.keys(roster).length>=8){","if(isHost)pc.on('connection',c=>{c.on('open',()=>{if(banned.has(c.peer)||Object.keys(roster).length>=8){")
r("presence:roster[id]||{}}))},\n    onMsg(f){subs.push(f)},onPeers(f){psubs.push(f)},","presence:roster[id]||{}}))},\n    kick(id){if(!isHost||!id||id===myId)return;const c=conns.get(id);banned.add(id);if(c){try{if(c.open)c.send({k:'x'})}catch(e){}setTimeout(()=>{try{c.close()}catch(e){}},400);conns.delete(id)}delete roster[id];pushRoster()},\n    onKick(f){ksubs.push(f)},\n    onMsg(f){subs.push(f)},onPeers(f){psubs.push(f)},")
r("async leave(){subs.length=0;psubs.length=0;conns.forEach","async leave(){subs.length=0;psubs.length=0;ksubs.length=0;conns.forEach")
r("  tr.onMsg((d,m)=>netMsg(d,m));tr.onPeers(c=>netPeers(c));","  NETL.kicked=0;if(tr.onKick)tr.onKick(()=>{NETL.kicked=1});\n  tr.onMsg((d,m)=>netMsg(d,m));tr.onPeers(c=>netPeers(c));")
r("partyFallback('Kurucu ayrıldı, kendi partine döndün');return}","partyFallback(NETL.kicked?'Kurucu seni partiden çıkardı, kendi partine döndün':'Kurucu ayrıldı, kendi partine döndün');return}")
r("NETL.gone=why=>{showMenu();partyFallback('Kurucu oyundan ayrıldı, kendi partine döndün')};","NETL.gone=why=>{showMenu();partyFallback(NETL.kicked?'Kurucu seni partiden çıkardı, kendi partine döndün':'Kurucu oyundan ayrıldı, kendi partine döndün')};")
r("function partyRender(){\n  partyBadge();crewRender();","let kickArm='',kickT=0;\nfunction partyRender(){\n  partyBadge();crewRender();")
r("""${p.presence.h?'<i class="crown">♛</i>':''}${esc(cleanName(p.presence.n))}</div></div>`)).join('');""","""${p.presence.h?'<i class="crown">♛</i>':''}${esc(cleanName(p.presence.n))}</div>${host&&NETL.tr&&NETL.tr.kick&&!p.presence.h?`<button class="kkb${kickArm===p.peer?' arm':''}" data-kick="${esc(p.peer)}">${kickArm===p.peer?'Emin misin?':'Çıkar'}</button>`:''}</div>`)).join('');""")
r("  el.querySelector('#lback').onclick=lobbyHide;","  el.querySelector('#lback').onclick=lobbyHide;\n  el.querySelectorAll('[data-kick]').forEach(b=>b.onclick=()=>{const id=b.dataset.kick;clearTimeout(kickT);if(kickArm===id){kickArm='';if(NETL.tr&&NETL.tr.kick)NETL.tr.kick(id);partyRender()}else{kickArm=id;kickT=setTimeout(()=>{kickArm='';partyRender()},3000);partyRender()}});")
r("#crew{display:none}",".kkb{margin-top:4px;font:inherit;font-size:12px;padding:3px 9px;border-radius:10px;border:0;background:rgba(0,0,0,.35);color:#fff;cursor:pointer}.kkb.arm{background:#c0392b}\n#crew{display:none}")
open(p,'w',encoding='utf-8').write(s)
print('tamam',len(s))
