"""More utility engines."""
from common import E, row, show

# ---------------- stopwatch ----------------
e = E('stopwatch'); e.en.update({'lap': 'Lap', 'laps': 'Laps'})
e.write('''<div class="panel center"><div class="big-out mono" id="d" style="font-size:clamp(44px,10vw,88px)">00:00.00</div>
<div class="btns" style="justify-content:center"><button class="btn" id="s">▶ {{ui.start}}</button><button class="btn ghost" id="l">⏱ {{lap}}</button><button class="btn ghost" id="r">↺ {{ui.reset}}</button></div>
<ol id="laps" class="mono" style="text-align:start;max-width:360px;margin:16px auto"></ol></div>
<script>
(()=>{ const {$}=T; let t0=0, acc=0, run=false, raf, laps=[]; const f=ms=>{ const h=Math.floor(ms/36e5), m=Math.floor(ms%36e5/6e4), s=Math.floor(ms%6e4/1e3), c=Math.floor(ms%1e3/10); return (h?String(h).padStart(2,'0')+':':'')+String(m).padStart(2,'0')+':'+String(s).padStart(2,'0')+'.'+String(c).padStart(2,'0'); };
const now=()=>acc+(run?performance.now()-t0:0); const tick=()=>{ $('#d').textContent=f(now()); raf=requestAnimationFrame(tick); };
$('#s').onclick=()=>{ if(run){ acc+=performance.now()-t0; run=false; cancelAnimationFrame(raf); $('#s').textContent='▶ '+UI.start; } else { t0=performance.now(); run=true; tick(); $('#s').textContent='⏸ '+UI.pause; } };
$('#l').onclick=()=>{ if(!run) return; const n=now(); laps.unshift([n, n-(laps[0]?.[0]||0)]); $('#laps').innerHTML=laps.map((x,i)=>`<li value="${laps.length-i}">${f(x[1])} <span class="muted">(${f(x[0])})</span></li>`).join(''); };
$('#r').onclick=()=>{ acc=0; t0=performance.now(); laps=[]; $('#laps').innerHTML=''; $('#d').textContent=f(0); };
document.addEventListener('keydown',e=>{ if(e.code==='Space' && document.activeElement.tagName!=='INPUT'){ e.preventDefault(); $('#s').click(); } }); })();
</script>''', howto='gen')

# ---------------- timer ----------------
e = E('timer'); e.en.update({'h': 'Hours', 'm': 'Minutes', 's': 'Seconds', 'done': '⏰ Time is up!'})
e.write('''<div class="panel center"><div class="row" style="max-width:420px;margin:0 auto"><div class="field"><label>{{h}}</label><input type="number" id="h" value="0" min="0"></div><div class="field"><label>{{m}}</label><input type="number" id="m" value="5" min="0"></div><div class="field"><label>{{s}}</label><input type="number" id="s" value="0" min="0"></div></div>
<div class="btns" style="justify-content:center" id="q"></div>
<div class="big-out mono" id="d" style="font-size:clamp(44px,10vw,88px)">05:00</div><div style="height:8px;border-radius:4px;background:var(--surface-2);max-width:480px;margin:0 auto 16px;overflow:hidden"><div id="bar" style="height:100%;width:100%;background:var(--accent)"></div></div>
<div class="btns" style="justify-content:center"><button class="btn" id="go">▶ {{ui.start}}</button><button class="btn ghost" id="r">↺ {{ui.reset}}</button></div></div>
<script>
(()=>{ const {$,$$}=T; let end=0, total=0, left=0, run=false, iv; const P0=(P.set||{});
const f=s=>{ s=Math.max(0,Math.ceil(s)); const h=Math.floor(s/3600), m=Math.floor(s%3600/60), x=s%60; return (h?h+':':'')+String(m).padStart(2,'0')+':'+String(x).padStart(2,'0'); };
const set=()=>{ total=left=(+$('#h').value||0)*3600+(+$('#m').value||0)*60+(+$('#s').value||0); $('#d').textContent=f(left); $('#bar').style.width='100%'; document.title=f(left); };
$('#q').innerHTML=[1,3,5,10,15,25,30,60].map(m=>`<button class="btn ghost sm" data-m="${m}">${m}m</button>`).join(''); $$('#q button').forEach(b=>b.onclick=()=>{ $('#h').value=Math.floor(b.dataset.m/60); $('#m').value=b.dataset.m%60; $('#s').value=0; stop(); set(); });
function beep(){ try{ const a=new AudioContext(); [0,0.4,0.8,1.2].forEach(t=>{ const o=a.createOscillator(), g=a.createGain(); o.frequency.value=880; o.connect(g); g.connect(a.destination); g.gain.setValueAtTime(0.3,a.currentTime+t); g.gain.exponentialRampToValueAtTime(0.001,a.currentTime+t+0.3); o.start(a.currentTime+t); o.stop(a.currentTime+t+0.3); }); }catch(e){} }
function stop(){ run=false; clearInterval(iv); $('#go').textContent='▶ '+UI.start; }
function tick(){ left=(end-Date.now())/1000; $('#d').textContent=f(left); document.title=f(left); $('#bar').style.width=(left/total*100)+'%'; if(left<=0){ stop(); $('#d').textContent=L.done; beep(); if(Notification?.permission==='granted') new Notification(L.done); } }
$('#go').onclick=()=>{ if(run){ stop(); return; } if(left<=0) set(); if(!total) return; try{ Notification.requestPermission(); }catch(e){} end=Date.now()+left*1000; run=true; iv=setInterval(tick,200); $('#go').textContent='⏸ '+UI.pause; };
$('#r').onclick=()=>{ stop(); set(); }; ['#h','#m','#s'].forEach(s=>$(s).addEventListener('input',()=>{ if(!run) set(); }));
if(P0.m!=null){ $('#m').value=P0.m; } set(); })();
</script>''', howto='gen')

# ---------------- pomodoro ----------------
e = E('pomodoro'); e.en.update({'work': 'Focus', 'short': 'Short break', 'long': 'Long break', 'done': 'Sessions completed: {n}', 'wm': 'Focus (min)', 'sm': 'Short break (min)', 'lm': 'Long break (min)'})
e.write('''<div class="panel center"><div class="seg" id="ph" style="justify-content:center"><button class="active" data-p="work">🍅 {{work}}</button><button data-p="short">☕ {{short}}</button><button data-p="long">🌴 {{long}}</button></div>
<div class="big-out mono" id="d" style="font-size:clamp(56px,12vw,110px)">25:00</div><div class="btns" style="justify-content:center"><button class="btn" id="go">▶ {{ui.start}}</button><button class="btn ghost" id="sk">⏭</button><button class="btn ghost" id="r">↺</button></div><p id="n" class="muted"></p>
<div class="row" style="max-width:480px;margin:10px auto 0"><div class="field"><label>{{wm}}</label><input type="number" id="wm" value="25" min="1"></div><div class="field"><label>{{sm}}</label><input type="number" id="sm" value="5" min="1"></div><div class="field"><label>{{lm}}</label><input type="number" id="lm" value="15" min="1"></div></div></div>
<script>
(()=>{ const {$,$$}=T; let phase='work', left=0, end=0, run=false, iv, done=0; const dur=()=>({work:+$('#wm').value,short:+$('#sm').value,long:+$('#lm').value}[phase]||1)*60;
const f=s=>{ s=Math.max(0,Math.ceil(s)); return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0'); };
function beep(){ try{ const a=new AudioContext(), o=a.createOscillator(), g=a.createGain(); o.frequency.value=660; o.connect(g); g.connect(a.destination); g.gain.setValueAtTime(.3,a.currentTime); g.gain.exponentialRampToValueAtTime(.001,a.currentTime+1); o.start(); o.stop(a.currentTime+1); }catch(e){} }
function setPhase(p){ phase=p; $$('#ph button').forEach(b=>b.classList.toggle('active',b.dataset.p===p)); stop(); left=dur(); show(); }
function show(){ $('#d').textContent=f(left); document.title=f(left)+' · '+L[phase]; $('#n').textContent=L.done.replace('{n}',done); }
function stop(){ run=false; clearInterval(iv); $('#go').textContent='▶ '+UI.start; }
function next(){ if(phase==='work'){ done++; setPhase(done%4===0?'long':'short'); } else setPhase('work'); }
$('#go').onclick=()=>{ if(run){ stop(); return; } end=Date.now()+left*1000; run=true; $('#go').textContent='⏸ '+UI.pause; iv=setInterval(()=>{ left=(end-Date.now())/1000; show(); if(left<=0){ beep(); next(); $('#go').click(); } },250); };
$('#sk').onclick=next; $('#r').onclick=()=>setPhase(phase); $$('#ph button').forEach(b=>b.onclick=()=>setPhase(b.dataset.p)); ['#wm','#sm','#lm'].forEach(s=>$(s).addEventListener('input',()=>{ if(!run){ left=dur(); show(); } })); setPhase('work'); })();
</script>''', howto='gen')

# ---------------- world clock / time zone converter ----------------
e = E('tzconv'); e.en.update({'from': 'Time zone', 'dt': 'Date & time', 'add': 'Add a time zone', 'now': 'Now', 'diff': '{h} h'})
e.write('''<div class="panel"><div class="row"><div class="field"><label>{{dt}}</label><input type="datetime-local" id="dt"></div><div class="field"><label>{{from}}</label><select id="src"></select></div></div>
<div class="btns"><button class="btn ghost sm" id="now">🕒 {{now}}</button></div></div>
<div class="panel"><table class="tbl" id="tb"></table><div class="row" style="margin-top:12px"><div class="field"><label>{{add}}</label><select id="add"></select></div></div></div>
<script>
(()=>{ const {$}=T; const ZS=(Intl.supportedValuesOf?Intl.supportedValuesOf('timeZone'):['UTC','Asia/Kuwait','Asia/Riyadh','Asia/Dubai','Europe/London','Europe/Paris','America/New_York','America/Los_Angeles','Asia/Tokyo','Asia/Kolkata']);
const here=Intl.DateTimeFormat().resolvedOptions().timeZone; let list=(P.set&&P.set.zones)||[here,'UTC','Asia/Kuwait','Asia/Riyadh','Asia/Dubai','Europe/London','Europe/Paris','America/New_York','America/Los_Angeles','Asia/Tokyo','Asia/Kolkata','Asia/Jakarta','Europe/Istanbul','Asia/Tehran','Asia/Karachi','Europe/Moscow'];
try{ const s=JSON.parse(localStorage.getItem('in3tz')); if(Array.isArray(s)&&s.length) list=s; }catch(e){}
list=[...new Set(list)]; const opt=z=>`<option value="${z}">${z.replace(/_/g,' ')}</option>`; $('#src').innerHTML=ZS.map(opt).join(''); $('#add').innerHTML='<option value=""></option>'+ZS.map(opt).join(''); $('#src').value=(P.set&&P.set.src)||here;
const off=(z,d)=>{ const p=new Intl.DateTimeFormat('en-US',{timeZone:z,hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'}).formatToParts(d); const g=t=>+p.find(x=>x.type===t).value; return (Date.UTC(g('year'),g('month')-1,g('day'),g('hour'),g('minute'),g('second'))-d.getTime())/6e4; };
function inst(){ const v=$('#dt').value; if(!v) return new Date(); const [a,b]=v.split('T'); const [y,m,d]=a.split('-').map(Number), [h,mi]=b.split(':').map(Number); const guess=Date.UTC(y,m-1,d,h,mi); let t=new Date(guess-off($('#src').value,new Date(guess))*6e4); t=new Date(guess-off($('#src').value,t)*6e4); return t; }
function run(){ const t=inst(), so=off($('#src').value,t); $('#tb').innerHTML=list.map((z,i)=>{ const o=off(z,t), dh=(o-so)/60; return `<tr><td>${z.replace(/_/g,' ')}<br><small class="muted">UTC${o>=0?'+':'−'}${String(Math.floor(Math.abs(o)/60)).padStart(2,'0')}:${String(Math.abs(o)%60).padStart(2,'0')}</small></td><td><b>${t.toLocaleTimeString(document.documentElement.lang,{timeZone:z,hour:'2-digit',minute:'2-digit'})}</b><br><small class="muted">${t.toLocaleDateString(document.documentElement.lang,{timeZone:z,weekday:'short',month:'short',day:'numeric'})}</small></td><td class="muted">${dh?(dh>0?'+':'')+L.diff.replace('{h}',dh):''}</td><td><button class="rm btn ghost sm" data-i="${i}">✕</button></td></tr>`; }).join('');
  $('#tb').querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{ list.splice(+b.dataset.i,1); save(); run(); }); }
const save=()=>{ try{ localStorage.setItem('in3tz',JSON.stringify(list)); }catch(e){} };
const setNow=()=>{ const d=new Date(), z=$('#src').value, o=off(z,d), l=new Date(d.getTime()+o*6e4); $('#dt').value=l.toISOString().slice(0,16); run(); };
$('#add').onchange=()=>{ if($('#add').value){ list.push($('#add').value); list=[...new Set(list)]; save(); $('#add').value=''; run(); } }; $('#dt').oninput=run; $('#src').onchange=run; $('#now').onclick=setNow; setNow(); setInterval(()=>{ if(!$('#dt').matches(':focus')) run(); },30000); })();
</script>''', howto='calc')

# ---------------- notepad ----------------
e = E('notepad'); e.en.update({'saved': 'Saved in this browser', 'ph': 'Start typing… your notes are saved automatically in this browser only.', 'dl': 'Download .txt'})
e.write('''<div class="panel"><textarea id="t" style="min-height:420px;font-size:16px" placeholder="{{ph}}"></textarea><div class="btns"><button class="btn" id="dl">⬇ {{dl}}</button><button class="btn ghost" data-copy="#t">📋 {{ui.copy}}</button><button class="btn ghost" id="c">{{ui.clear}}</button><span class="muted small" id="st"></span></div></div>
<script>
(()=>{ const {$,download}=T; const k='in3note'; try{ $('#t').value=localStorage.getItem(k)||''; }catch(e){} let tm;
$('#t').addEventListener('input',()=>{ clearTimeout(tm); tm=setTimeout(()=>{ try{ localStorage.setItem(k,$('#t').value); $('#st').textContent='✓ '+L.saved; }catch(e){} },400); });
$('#dl').onclick=()=>download(new Blob([$('#t').value],{type:'text/plain;charset=utf-8'}),'notes.txt'); $('#c').onclick=()=>{ if(confirm('?')){ $('#t').value=''; try{ localStorage.removeItem(k); }catch(e){} } }; })();
</script>''', howto='text')

# ---------------- typing test ----------------
e = E('typing'); e.en.update({'wpm': 'WPM', 'acc': 'Accuracy', 'time': 'Time', 'restart': 'Restart', 'lang': 'Language', 'dur': 'Duration', 'start': 'Start typing to begin…'})
e.write('''<div class="panel"><div class="row"><div class="field"><label>{{lang}}</label><select id="lg"><option value="en">English</option><option value="ar">العربية</option><option value="fr">Français</option><option value="es">Español</option><option value="de">Deutsch</option><option value="tr">Türkçe</option><option value="id">Indonesia</option><option value="pt">Português</option><option value="ru">Русский</option></select></div>
<div class="field"><label>{{dur}}</label><select id="du"><option value="30">30 s</option><option value="60" selected>60 s</option><option value="120">120 s</option></select></div></div>
<div class="stats"><div class="stat"><b id="w">0</b><span>{{wpm}}</span></div><div class="stat"><b id="a">100%</b><span>{{acc}}</span></div><div class="stat"><b id="tm">60</b><span>{{time}}</span></div></div>
<div id="txt" class="out" style="font-size:22px;line-height:1.9;margin:14px 0;min-height:120px;unicode-bidi:plaintext"></div><input type="text" id="in" autocomplete="off" spellcheck="false" placeholder="{{start}}" style="font-size:20px">
<div class="btns"><button class="btn ghost" id="re">↺ {{restart}}</button></div></div>
<script>
(()=>{ const {$}=T; const W={en:'the be to of and a in that have it for not on with he as you do at this but his by from they we say her she or an will my one all would there their what so up out if about who get which go me when make can like time no just him know take people into year your good some could them see other than then now look only come its over think also back after use two how our work first well way even new want because any these give day most us',
 ar:'في من على أن إلى هذا كان التي الذي ما هو عن مع لا كل بعد قد ذلك بين عند يوم كما بها وقت عمل حتى أو أول عام ثم بعض هذه لكن الناس العمل غير منذ دون كانت يمكن خلال هناك مثل حيث أكثر بين المدينة البيت الكتاب المدرسة الطريق السماء الشمس القمر الماء الحياة العالم الوقت الجديد الكبير الصغير',
 fr:'le de un être et à il avoir ne je son que se qui ce dans en du elle au pour pas que vous par sur faire plus dire me on mon lui nous comme mais pouvoir avec tout y aller voir en bien où sans tu ou leur homme si deux mari moi vouloir te femme venir quand grand celui notre devoir là jour prendre même votre tout rien petit encore aussi quelque',
 es:'de la que el en y a los se del las un por con no una su para es al lo como más pero sus le ya o este sí porque esta entre cuando muy sin sobre también me hasta hay donde quien desde todo nos durante todos uno les ni contra otros ese eso ante ellos e esto mí antes algunos qué unos yo otro otras otra él tanto esa estos mucho',
 de:'der die und in den von zu das mit sich des auf für ist im dem nicht ein eine als auch es an werden aus er hat dass sie nach wird bei einer um am sind noch wie einem über einen so zum war haben nur oder aber vor zur bis mehr durch man sein wurde sei hier immer schon gut heute Zeit Jahr Haus Welt Leben',
 tr:'bir bu ve da de için ile çok ne ama daha gibi kadar olan sonra şey her ben sen o biz siz onlar var yok iyi büyük küçük yeni eski gün zaman yıl insan ev iş yol su göz el baş dünya hayat çocuk kadın adam şehir okul kitap',
 id:'yang dan di itu dengan untuk tidak ini dari dalam akan pada juga saya ke karena tersebut bisa ada mereka lebih kata tahun sudah atau saat oleh menjadi orang kami telah hanya kita dia baru harus hari rumah besar kecil baik air jalan kota',
 pt:'de a o que e do da em um para é com não uma os no se na por mais as dos como mas foi ao ele das tem à seu sua ou ser quando muito há nos já está eu também só pelo pela até isso ela entre era depois sem mesmo aos ter seus quem nas me esse eles estão você tinha foram essa num nem',
 ru:'и в не на я быть он с что а по это она этот к но они мы как из у который то за свой что весь год от так о для ты же все тот мочь вы человек такой его сказать только или ещё бы себя один как уже до время если сам когда другой вот говорить наш мой знать стать при чтобы дело жизнь'};
let words=[], pos=0, t0=0, iv, ok=0, typed=0;
function gen(){ const w=W[$('#lg').value].split(' '); words=Array.from({length:120},()=>w[Math.floor(Math.random()*w.length)]); pos=0; ok=0; typed=0; t0=0; clearInterval(iv); $('#tm').textContent=$('#du').value; $('#w').textContent=0; $('#a').textContent='100%'; $('#in').value=''; $('#in').disabled=false; draw(); $('#txt').dir=['ar'].includes($('#lg').value)?'rtl':'ltr'; }
function draw(){ $('#txt').innerHTML=words.slice(Math.max(0,pos-3),pos+40).map((w,i)=>{ const k=i+Math.max(0,pos-3); return `<span style="${k===pos?'background:var(--accent-soft);border-radius:4px;padding:0 2px':''};${k<pos?(words[k]._ok?'color:var(--ok)':'color:var(--err);text-decoration:line-through'):''}">${w}</span>`; }).join(' '); }
function stats(){ const s=(Date.now()-t0)/1000; $('#w').textContent=Math.round(ok/5/(s/60)||0); $('#a').textContent=typed?Math.round(ok/typed*100)+'%':'100%'; }
$('#in').addEventListener('input',e=>{ if(!t0){ t0=Date.now(); const D=+$('#du').value; iv=setInterval(()=>{ const l=D-(Date.now()-t0)/1000; $('#tm').textContent=Math.max(0,Math.ceil(l)); stats(); if(l<=0){ clearInterval(iv); $('#in').disabled=true; } },200); }
  const v=$('#in').value; if(v.endsWith(' ')){ const w=v.trim(); const good=w===words[pos]; words[pos]=Object.assign(new String(words[pos]),{_ok:good}); typed+=words[pos].length+1; if(good) ok+=w.length+1; pos++; $('#in').value=''; draw(); stats(); } });
$('#re').onclick=gen; $('#lg').onchange=gen; $('#du').onchange=gen; if(W[LANG]) $('#lg').value=LANG; gen(); })();
</script>''', howto='gen')

# ---------------- dice / coin ----------------
e = E('dice'); e.en.update({'roll': 'Roll', 'n': 'Number of dice', 'sides': 'Sides', 'total': 'Total', 'flip': 'Flip coin', 'heads': 'Heads', 'tails': 'Tails', 'stats': 'Heads {h} · Tails {t}'})
e.write('''<div class="panel center">''' + e.seg('mode', [('dice', '🎲 Dice'), ('coin', '🪙 Coin')]) + '''
<div data-show="mode=dice"><div class="row" style="max-width:420px;margin:0 auto"><div class="field"><label>{{n}}</label><input type="number" data-opt="n" value="2" min="1" max="20"></div><div class="field"><label>{{sides}}</label><select data-opt="sides"><option>4</option><option selected>6</option><option>8</option><option>10</option><option>12</option><option>20</option><option>100</option></select></div></div></div>
<div id="out" style="font-size:64px;min-height:110px;margin:10px 0"></div><p id="tot" class="muted"></p><button class="btn" id="go" style="font-size:18px">🎲 {{roll}}</button></div>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets}=T; const R=n=>{ const a=new Uint32Array(1); crypto.getRandomValues(a); return Math.floor(a[0]/2**32*n); }; let h=0,t=0; const F='⚀⚁⚂⚃⚄⚅';
function roll(){ const o=opts(); if(o.mode==='coin'){ const x=R(2); x?h++:t++; $('#out').innerHTML=`<div style="font-size:90px">🪙</div><b style="font-size:32px">${x?L.heads:L.tails}</b>`; $('#tot').textContent=L.stats.replace('{h}',h).replace('{t}',t); $('#go').textContent='🪙 '+L.flip; return; }
  const r=Array.from({length:Math.min(20,Math.max(1,o.n|0))},()=>1+R(+o.sides)); $('#out').innerHTML=r.map(v=>+o.sides===6?`<span>${F[v-1]}</span>`:`<span class="badge" style="font-size:36px;margin:4px">${v}</span>`).join(' '); $('#tot').textContent=L.total+': '+r.reduce((a,b)=>a+b,0); $('#go').textContent='🎲 '+L.roll; }
$('#go').onclick=roll; applyPresets(); bindOpts(()=>{ opts(); roll(); }); opts(); roll(); })();
</script>''', howto='gen')

# ---------------- wheel / random picker ----------------
e = E('picker'); e.en.update({'items': 'Items (one per line)', 'spin': 'Spin', 'winner': 'Result', 'remove': 'Remove winner after each spin'})
e.write('''<div class="panel"><div class="row"><div class="field"><label>{{items}}</label><textarea id="it" style="min-height:220px">Sara\nAli\nNoor\nOmar\nHala\nYousef</textarea><label class="check"><input type="checkbox" id="rm"> {{remove}}</label></div>
<div class="field center"><canvas id="cv" width="420" height="420" style="width:100%;max-width:360px"></canvas><div class="big-out" id="w" style="font-size:28px"></div><button class="btn" id="go" style="font-size:18px">🎡 {{spin}}</button></div></div></div>
<script>
(()=>{ const {$}=T; const cv=$('#cv'), x=cv.getContext('2d'); let ang=0, spinning=false; const C=['#5f7fff','#40dca5','#ff8a5b','#f5c542','#c77dff','#4cc9f0','#ef476f','#06d6a0','#ffd166','#118ab2'];
const items=()=>$('#it').value.split('\\n').map(s=>s.trim()).filter(Boolean);
function draw(){ const it=items(), n=it.length||1, r=200; x.clearRect(0,0,420,420); x.save(); x.translate(210,210); x.rotate(ang);
  it.forEach((t,i)=>{ x.beginPath(); x.moveTo(0,0); x.arc(0,0,r,i*2*Math.PI/n,(i+1)*2*Math.PI/n); x.fillStyle=C[i%C.length]; x.fill(); x.save(); x.rotate((i+.5)*2*Math.PI/n); x.fillStyle='#fff'; x.font='600 18px "IBM Plex Sans Arabic",sans-serif'; x.textAlign='right'; x.fillText(t.slice(0,18),r-14,6); x.restore(); });
  x.restore(); x.beginPath(); x.moveTo(400,210); x.lineTo(420,198); x.lineTo(420,222); x.fillStyle='#1d1b18'; x.fill(); x.beginPath(); x.arc(210,210,18,0,7); x.fillStyle='#fff'; x.fill(); }
$('#go').onclick=()=>{ const it=items(); if(spinning||!it.length) return; spinning=true; $('#w').textContent=''; const a=new Uint32Array(1); crypto.getRandomValues(a); const target=ang+Math.PI*2*(5+a[0]/2**32*3), start=ang, t0=performance.now(), D=4200;
  const step=t=>{ const k=Math.min(1,(t-t0)/D), e=1-Math.pow(1-k,4); ang=start+(target-start)*e; draw(); if(k<1) requestAnimationFrame(step); else { spinning=false; const n=it.length, p=((2*Math.PI-(ang%(2*Math.PI)))%(2*Math.PI)); const i=Math.floor(p/(2*Math.PI/n))%n; $('#w').textContent='🎉 '+it[i]; if($('#rm').checked){ it.splice(i,1); $('#it').value=it.join('\\n'); } } };
  requestAnimationFrame(step); };
$('#it').addEventListener('input',draw); draw(); })();
</script>''', howto='gen')

# ---------------- team generator ----------------
e = E('teams'); e.en.update({'names': 'Names (one per line)', 'n': 'Number of teams', 'go': 'Make teams', 'team': 'Team {n}'})
e.write('''<div class="panel"><div class="field"><label>{{names}}</label><textarea id="it" style="min-height:180px">Sara\nAli\nNoor\nOmar\nHala\nYousef\nMona\nKhaled</textarea></div><div class="row"><div class="field"><label>{{n}}</label><input type="number" id="n" value="2" min="2" max="50"></div></div>
<div class="btns"><button class="btn" id="go">🔀 {{go}}</button><button class="btn ghost" id="cp">📋 {{ui.copy}}</button></div></div><div class="panel"><div class="grid" id="out"></div></div>
<script>
(()=>{ const {$,copy,esc}=T; let last=''; $('#go').onclick=()=>{ const a=$('#it').value.split('\\n').map(s=>s.trim()).filter(Boolean); for(let i=a.length-1;i>0;i--){ const r=new Uint32Array(1); crypto.getRandomValues(r); const j=r[0]%(i+1); [a[i],a[j]]=[a[j],a[i]]; }
  const n=Math.max(2,+$('#n').value||2), t=Array.from({length:n},()=>[]); a.forEach((x,i)=>t[i%n].push(x));
  $('#out').innerHTML=t.map((m,i)=>`<div class="card" style="display:block"><h3>${L.team.replace('{n}',i+1)}</h3><p>${m.map(esc).join('<br>')}</p></div>`).join(''); last=t.map((m,i)=>L.team.replace('{n}',i+1)+':\\n'+m.join('\\n')).join('\\n\\n'); };
$('#cp').onclick=()=>copy(last); $('#go').click(); })();
</script>''', howto='gen')

# ---------------- tally counter ----------------
e = E('counter')
e.write('''<div class="panel center"><div class="big-out mono" id="c" style="font-size:clamp(70px,16vw,140px)">0</div>
<div class="btns" style="justify-content:center"><button class="btn ghost" id="m" style="font-size:28px;width:80px">−</button><button class="btn" id="p" style="font-size:28px;width:160px">+</button><button class="btn ghost" id="r">↺</button></div></div>
<script>
(()=>{ const {$}=T; let n=0; try{ n=+localStorage.getItem('in3cnt')||0; }catch(e){} const show=()=>{ $('#c').textContent=n; try{ localStorage.setItem('in3cnt',n); }catch(e){} };
$('#p').onclick=()=>{ n++; show(); navigator.vibrate?.(15); }; $('#m').onclick=()=>{ n--; show(); }; $('#r').onclick=()=>{ n=0; show(); };
document.addEventListener('keydown',e=>{ if(e.code==='Space'||e.key==='ArrowUp'||e.key==='+'){ e.preventDefault(); $('#p').click(); } if(e.key==='ArrowDown'||e.key==='-') $('#m').click(); }); show(); })();
</script>''', howto='gen')

# ---------------- device info ----------------
e = E('deviceinfo'); e.en.update({'screen': 'Screen resolution', 'viewport': 'Browser window', 'dpr': 'Pixel ratio', 'color': 'Color depth', 'browser': 'Browser', 'os': 'Operating system', 'lang': 'Language', 'tz': 'Time zone', 'cores': 'CPU cores', 'mem': 'Memory (approx.)', 'touch': 'Touch screen', 'online': 'Online', 'cookies': 'Cookies enabled', 'ua': 'User agent', 'dark': 'Dark mode', 'orient': 'Orientation'})
e.write('''<div class="panel"><div class="big-out" id="big"></div><table class="tbl" id="t"></table></div>
<script>
(()=>{ const {$,esc}=T; function run(){ const ua=navigator.userAgent; const br=/Edg\\//.test(ua)?'Edge':/OPR\\//.test(ua)?'Opera':/SamsungBrowser/.test(ua)?'Samsung Internet':/Firefox\\//.test(ua)?'Firefox':/Chrome\\//.test(ua)?'Chrome':/Safari\\//.test(ua)?'Safari':'—';
  const v=(ua.match(/(Edg|OPR|Firefox|Chrome|Version)\\/([\\d.]+)/)||[])[2]||''; const os=/Windows NT 10/.test(ua)?'Windows 10/11':/Windows/.test(ua)?'Windows':/Android ([\\d.]+)/.test(ua)?'Android '+RegExp.$1:/iPhone|iPad/.test(ua)?'iOS '+((ua.match(/OS ([\\d_]+)/)||[])[1]||'').replace(/_/g,'.'):/Mac OS X/.test(ua)?'macOS':/Linux/.test(ua)?'Linux':'—';
  const r=[[L.screen,`${screen.width} × ${screen.height}`],[L.viewport,`${innerWidth} × ${innerHeight}`],[L.dpr,devicePixelRatio],[L.color,screen.colorDepth+'-bit'],[L.orient,screen.orientation?.type||'—'],[L.browser,br+' '+v],[L.os,os],[L.lang,navigator.languages?.join(', ')||navigator.language],[L.tz,Intl.DateTimeFormat().resolvedOptions().timeZone],[L.cores,navigator.hardwareConcurrency||'—'],[L.mem,navigator.deviceMemory?navigator.deviceMemory+' GB':'—'],[L.touch,navigator.maxTouchPoints>0?UI.yes:UI.no],[L.dark,matchMedia('(prefers-color-scheme: dark)').matches?UI.yes:UI.no],[L.online,navigator.onLine?UI.yes:UI.no],[L.cookies,navigator.cookieEnabled?UI.yes:UI.no],[L.ua,ua]];
  $('#big').textContent=`${screen.width} × ${screen.height}`; $('#t').innerHTML=r.map(x=>`<tr><td>${esc(x[0])}</td><td><b class="ltr" style="unicode-bidi:plaintext;word-break:break-all">${esc(x[1])}</b></td></tr>`).join(''); }
addEventListener('resize',run); run(); })();
</script>''', howto='gen')

# ---------------- keyboard tester ----------------
e = E('keytest'); e.en.update({'press': 'Press any key', 'last': 'Last key'})
rows = [['Escape','F1','F2','F3','F4','F5','F6','F7','F8','F9','F10','F11','F12'],['Backquote','Digit1','Digit2','Digit3','Digit4','Digit5','Digit6','Digit7','Digit8','Digit9','Digit0','Minus','Equal','Backspace'],
        ['Tab','KeyQ','KeyW','KeyE','KeyR','KeyT','KeyY','KeyU','KeyI','KeyO','KeyP','BracketLeft','BracketRight','Backslash'],['CapsLock','KeyA','KeyS','KeyD','KeyF','KeyG','KeyH','KeyJ','KeyK','KeyL','Semicolon','Quote','Enter'],
        ['ShiftLeft','KeyZ','KeyX','KeyC','KeyV','KeyB','KeyN','KeyM','Comma','Period','Slash','ShiftRight'],['ControlLeft','MetaLeft','AltLeft','Space','AltRight','MetaRight','ControlRight','ArrowLeft','ArrowUp','ArrowDown','ArrowRight']]
import json as _j
e.write('''<div class="panel"><div class="big-out mono" id="k">{{press}}</div><p class="center muted mono" id="info"></p><div id="kb" dir="ltr" style="display:grid;gap:6px;margin-top:12px"></div><div class="btns"><button class="btn ghost" id="r">↺ {{ui.reset}}</button></div></div>
<script>
(()=>{ const {$,$$}=T; const R=''' + _j.dumps(rows) + ''';
const lab=c=>c.replace(/^Key/,'').replace(/^Digit/,'').replace('Backquote','`').replace('Minus','-').replace('Equal','=').replace('BracketLeft','[').replace('BracketRight',']').replace('Backslash','\\\\').replace('Semicolon',';').replace('Quote',"'").replace('Comma',',').replace('Period','.').replace('Slash','/').replace('Left','').replace('Right','').replace('Arrow','').replace('Control','Ctrl').replace('Meta','⌘').replace('Escape','Esc');
$('#kb').innerHTML=R.map(r=>'<div style="display:flex;gap:6px">'+r.map(c=>`<span data-c="${c}" style="flex:${c==='Space'?6:['Backspace','Tab','CapsLock','Enter','ShiftLeft','ShiftRight'].includes(c)?1.8:1};border:1px solid var(--border);border-radius:8px;padding:8px 4px;text-align:center;font:500 13px var(--mono);background:var(--bg);min-width:0;overflow:hidden">${lab(c)}</span>`).join('')+'</div>').join('');
document.addEventListener('keydown',e=>{ e.preventDefault(); $('#k').textContent=e.key===' '?'Space':e.key; $('#info').textContent=`code: ${e.code} · key: ${e.key} · keyCode: ${e.keyCode}`; const el=$(`[data-c="${e.code}"]`); if(el){ el.style.background='var(--accent)'; el.style.color='#fff'; } });
$('#r').onclick=()=>$$('[data-c]').forEach(x=>{ x.style.background='var(--bg)'; x.style.color=''; }); })();
</script>''', howto='gen')

# ---------------- mic test ----------------
e = E('mictest'); e.en.update({'start': 'Test microphone', 'level': 'Input level', 'rec': 'Record 5 seconds & play back', 'denied': 'Microphone access was denied.'})
e.write('''<div class="panel center"><button class="btn" id="go">🎙️ {{start}}</button><canvas id="cv" width="800" height="160" style="width:100%;margin-top:16px;border-radius:12px;background:var(--bg)"></canvas><p class="muted" id="lv"></p>
<div class="btns" style="justify-content:center"><button class="btn ghost" id="rec" disabled>⏺ {{rec}}</button></div><audio id="au" controls style="display:none;margin:10px auto;width:100%"></audio></div>
<script>
(()=>{ const {$,toast}=T; let stream;
$('#go').onclick=async()=>{ try{ stream=await navigator.mediaDevices.getUserMedia({audio:true}); }catch(e){ toast(L.denied); return; } $('#rec').disabled=false; const ac=new AudioContext(), an=ac.createAnalyser(); an.fftSize=2048; ac.createMediaStreamSource(stream).connect(an); const d=new Uint8Array(an.fftSize), cv=$('#cv'), x=cv.getContext('2d');
  const draw=()=>{ an.getByteTimeDomainData(d); x.clearRect(0,0,800,160); x.beginPath(); let pk=0; for(let i=0;i<d.length;i++){ const v=(d[i]-128)/128; pk=Math.max(pk,Math.abs(v)); const X=i/d.length*800, Y=80+v*75; i?x.lineTo(X,Y):x.moveTo(X,Y); } x.strokeStyle='#5f7fff'; x.lineWidth=2; x.stroke(); $('#lv').textContent=L.level+': '+Math.round(pk*100)+'%'; requestAnimationFrame(draw); }; draw(); };
$('#rec').onclick=()=>{ const r=new MediaRecorder(stream), ch=[]; r.ondataavailable=e=>ch.push(e.data); r.onstop=()=>{ const a=$('#au'); a.src=URL.createObjectURL(new Blob(ch,{type:r.mimeType})); a.style.display='block'; a.play(); }; r.start(); $('#rec').disabled=true; setTimeout(()=>{ r.stop(); $('#rec').disabled=false; },5000); };
})();
</script>''', howto='gen')

# ---------------- webcam test ----------------
e = E('camtest'); e.en.update({'start': 'Start camera', 'snap': 'Take photo', 'mirror': 'Mirror', 'denied': 'Camera access was denied.', 'res': 'Resolution'})
e.write('''<div class="panel center"><div class="btns" style="justify-content:center"><button class="btn" id="go">📷 {{start}}</button><button class="btn ghost" id="snap" disabled>📸 {{snap}}</button><label class="check"><input type="checkbox" id="mir" checked> {{mirror}}</label></div>
<video id="v" playsinline muted style="width:100%;max-width:720px;border-radius:12px;margin-top:12px;background:#000;display:none"></video><p class="muted" id="info"></p><div id="shots" class="grid"></div></div>
<script>
(()=>{ const {$,toast,download}=T; let s; const v=$('#v'); const mir=()=>v.style.transform=$('#mir').checked?'scaleX(-1)':''; $('#mir').onchange=mir;
$('#go').onclick=async()=>{ try{ s=await navigator.mediaDevices.getUserMedia({video:{width:{ideal:1920},height:{ideal:1080}}}); }catch(e){ toast(L.denied); return; } v.srcObject=s; v.style.display='block'; mir(); await v.play(); const st=s.getVideoTracks()[0].getSettings(); $('#info').textContent=`${L.res}: ${st.width}×${st.height} · ${Math.round(st.frameRate||0)} fps · ${s.getVideoTracks()[0].label}`; $('#snap').disabled=false; };
$('#snap').onclick=()=>{ const c=document.createElement('canvas'); c.width=v.videoWidth; c.height=v.videoHeight; const x=c.getContext('2d'); if($('#mir').checked){ x.translate(c.width,0); x.scale(-1,1); } x.drawImage(v,0,0); c.toBlob(b=>download(b,'webcam-'+Date.now()+'.jpg'),'image/jpeg',.92); };
})();
</script>''', howto='gen')
print('util2 ok')
