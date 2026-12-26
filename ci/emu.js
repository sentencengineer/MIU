// Test APK'sini sanal telefonda gezer; ekran goruntusu ve rapor yazar. Sunucuda hesap ACMAZ.
const { execSync, spawn } = require('child_process');
const fs = require('fs');
const sh = c => { try { return execSync(c, { encoding: 'utf8', maxBuffer: 1e8 }).trim(); } catch (e) { return 'HATA ' + String(e.message).slice(0, 200); } };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = [], log = (...a) => { const l = a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' '); out.push(l); console.log(l); fs.writeFileSync('shots/rapor.txt', out.join('\n')); };
fs.mkdirSync('shots', { recursive: true });
let n = 0;
const shot = name => log('ekran', name, 'uygulama-pid=' + sh('adb shell pidof com.miu.oyun || true'), 'kare=' + ++n) || sh(`adb exec-out screencap -p > shots/${String(n).padStart(2, '0')}_${name}.png`);
let ws, id = 0; const wait = new Map(), errors = [];
async function connect() {
  let pid = '';
  for (let i = 0; i < 60 && !/^\d+/.test(pid); i++) { await sleep(1000); pid = sh('adb shell pidof com.miu.oyun'); }
  sh(`adb forward tcp:9222 localabstract:webview_devtools_remote_${pid.split(' ')[0]}`);
  let t;
  for (let i = 0; i < 60 && !t; i++) { await sleep(1000); try { t = (await (await fetch('http://127.0.0.1:9222/json')).json()).find(x => x.type === 'page'); } catch (e) {} }
  if (!t) throw new Error('webview bulunamadi');
  ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { wait.get(d.id)(d); wait.delete(d.id); }
    if (d.method === 'Runtime.exceptionThrown') errors.push((d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 200)); };
  await send('Runtime.enable');
}
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); setTimeout(() => r({ timeout: method }), 20000); });
const js = async e => { const r = await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true, userGesture: true }); return r.result?.exceptionDetails ? 'JSHATA ' + r.result.exceptionDetails.text : r.result?.result?.value; };
async function tap(sel) {
  const p = await js(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});if(!e)return null;const r=e.getBoundingClientRect();return r.width?{x:r.left+r.width/2,y:r.top+r.height/2}:null})()`);
  if (!p) return false;
  await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [p] }); await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  return true;
}
const alive = () => sh('adb get-state') === 'device';
const focus = () => sh("adb shell dumpsys activity activities | grep -m1 -E 'topResumedActivity|mResumedActivity'");
const size = () => js('innerWidth+"x"+innerHeight');
(async () => {
  log('kurulum', sh('adb install -r MIU-test.apk'));
  sh('adb logcat -c');
  spawn('sh', ['-c', 'adb logcat -v time > /tmp/logcat.txt 2>&1'], { detached: true, stdio: 'ignore' }).unref();
  const keep = () => sh("grep -aE 'FATAL|lowmemorykiller|lmkd|Process com.miu|com.miu.oyun.*(died|crash|kill)|Killing .*miu|WIN DEATH|Renderer process|render process|Fatal signal|ANR in|am_crash|Force finishing|chromium.*(ERROR|crash)' /tmp/logcat.txt | tail -150 > shots/logcat.txt");
  setInterval(keep, 5000).unref(); process.on('exit', keep);
  const start = () => sh('adb shell am start -W -n com.miu.oyun/.MainActivity');
  const t0 = Date.now(); log('acilis', start().split('\n').filter(x => /Status|TotalTime/.test(x)).join(' '));
  await connect(); await sleep(8000); shot('acilis');
  log('ortam', await js('({adres:location.href,uygulama:!!(window.Capacitor&&window.Capacitor.isNativePlatform()),boyut:innerWidth+"x"+innerHeight,dpr:devicePixelRatio,kurallarResmi:0})'));
  log('kural resmi', await js(`new Promise(r=>{const i=new Image();i.onload=()=>r('yuklendi '+i.naturalWidth);i.onerror=()=>r('YUKLENMEDI');i.src='rules/kk1.webp'})`));
  log('yazi tipi', await js(`document.fonts.ready.then(()=>document.fonts.check('16px Fredoka'))`));
  log('supabase erisim', await js(`fetch('https://ozukqqjdhqhegrbnezyd.supabase.co/auth/v1/health',{headers:{apikey:'sb_publishable_BKROYZhxJK7os7iEesuQlQ_jse5LQ2C'}}).then(r=>r.status,e=>String(e))`));
  sh('adb shell settings put system accelerometer_rotation 0'); sh('adb shell settings put system user_rotation 1'); await sleep(4000);
  log('yan cevirince', await size()); shot('yan'); sh('adb shell settings put system user_rotation 0'); await sleep(3000);
  await js(`localStorage.setItem('miu-tut-ok','1');launch('ok');1`); await sleep(6000); shot('yazi_tipi_oyun');
  log('yazi tipi oyunda', await js(`document.fonts.ready.then(()=>[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight).slice(0,8))`));
  log('geri tusu oncesi', focus()); sh('adb shell input keyevent 4'); await sleep(2500); log('geri tusu sonrasi', focus()); shot('geri_tusu');
  if (!/com\.miu\.oyun/.test(focus())) { start(); await connect(); await sleep(6000); }
  await js(`localStorage.setItem('emu-kalici','evet');1`); await sleep(2000);
  sh('adb shell am force-stop com.miu.oyun'); await sleep(2000); start(); await connect(); await sleep(6000);
  log('kapat-ac sonrasi veri', await js(`localStorage.getItem('emu-kalici')||'KAYIP'`));
  js(`navigator.mediaDevices.getUserMedia({audio:true}).then(s=>window.__mic='izin verildi, ses kanali '+s.getAudioTracks().length,e=>window.__mic='HATA '+e.name);1`);
  await sleep(5000); shot('mikrofon_izni');
  sh('adb shell uiautomator dump /sdcard/u.xml');
  const xml = sh('adb shell cat /sdcard/u.xml');
  const b = xml.match(/text="While using the app"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"/);
  log('mikrofon penceresi', b ? 'cikti' : 'CIKMADI');
  if (b) { sh(`adb shell input tap ${(+b[1] + +b[3]) / 2} ${(+b[2] + +b[4]) / 2}`); await sleep(4000); }
  log('mikrofon', await js('window.__mic||"cevap yok"'));
  for (const m of ['ok', 'es', 'rd', 'vm', 'rz', 'bl', 'ab', 'yr', 'kk']) {
    if (!alive()) throw new Error('sanal telefon kapandi, mod: ' + m);
    await js('showMenu()'); await sleep(1500);
    await js(`localStorage.removeItem('miu-tut-${m}');launch('${m}');1`); await sleep(5000); shot(m + '_ogretici');
    const a = await js(`document.querySelector('#tbox p')?.textContent||''`);
    const tapped = await tap('#tbox .tnext'); await sleep(3500);
    log(m, { kutu: !!a, dokunma: tapped, sonraDegisti: a !== await js(`document.querySelector('#tbox p')?.textContent||''`) });
    await js(`localStorage.setItem('miu-tut-${m}','1');showMenu()`); await sleep(1500);
    await js(`launch('${m}');1`); await sleep(7000); shot(m + '_oyun');
  }
  log('sayfa hatalari', errors.slice(0, 10));
  log('cokme', sh("adb logcat -d -b crash | grep -c 'com.miu.oyun' || true"));
  process.exit(0);
})().catch(e => { log('TEST DURDU', e.message); shot('durdu'); process.exit(1); });
