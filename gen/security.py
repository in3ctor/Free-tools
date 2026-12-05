"""Security & generator engines."""
from common import E, row, show
from calc import calc
from text import tool as ttool

# ---------- password generator ----------
e = E('password'); e.en.update({'strength': 'Strength', 'entropy': '{b} bits of entropy', 'weak': 'Weak', 'fair': 'Fair', 'good': 'Good', 'strong': 'Strong', 'vstrong': 'Very strong', 'again': 'Generate new', 'list': 'Generate a list'})
e.write('''<div class="panel">
<div class="big-out mono" id="pw" style="font-size:clamp(18px,3.4vw,28px);direction:ltr"></div>
<div style="height:8px;border-radius:6px;background:var(--surface-2);overflow:hidden"><div id="bar" style="height:100%;width:0;transition:all .2s"></div></div>
<p class="center small" id="st" style="margin:6px 0 12px"></p>
<div class="btns" style="justify-content:center"><button class="btn" id="cp">📋 {{ui.copy}}</button><button class="btn ghost" id="re">🔄 {{again}}</button></div>
</div>
<div class="panel">
''' + e.seg('kind', [('random', 'Random characters'), ('pin', 'PIN (digits)'), ('memorable', 'Memorable (pronounceable)')]) +
 e.rng('len', 'Length', 4, 128, 16, 1, '') +
 show('kind=random', e.chk('upper', 'Uppercase (A–Z)', True) + ' ' + e.chk('lower', 'Lowercase (a–z)', True) + ' ' + e.chk('digits', 'Numbers (0–9)', True) + ' ' + e.chk('sym', 'Symbols (!@#$…)', True) + ' ' +
      e.chk('amb', 'Avoid ambiguous characters (0 O l 1 I)') + ' ' + e.txt('extra', 'Custom symbols', '!@#$%^&*()-_=+[]{};:,.?')) +
 row(e.num('count', 'How many', 1, 'min="1" max="500"')) + '''
<textarea id="many" class="mono" readonly style="display:none;margin-top:10px"></textarea>
</div>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets,copy} = T;
const R=n=>{ const a=new Uint32Array(1); crypto.getRandomValues(a); return Math.floor(a[0]/2**32*n); };
function gen(o){ const len=o.len|0;
  if(o.kind==='pin') return Array.from({length:len},()=>R(10)).join('');
  if(o.kind==='memorable'){ const c='bcdfghjklmnprstvwz', v='aeiou'; let s=''; while(s.length<len) s+=(s.length%2?v[R(5)]:c[R(c.length)]); s=s.slice(0,len); const i=R(len); return s.slice(0,i)+s[i].toUpperCase()+s.slice(i+1, len-2)+R(10)+R(10); }
  let sets=[]; if(o.upper) sets.push('ABCDEFGHIJKLMNOPQRSTUVWXYZ'); if(o.lower) sets.push('abcdefghijklmnopqrstuvwxyz'); if(o.digits) sets.push('0123456789'); if(o.sym && o.extra) sets.push(o.extra);
  if(o.amb) sets=sets.map(s=>s.replace(/[0Ol1I|]/g,'')); sets=sets.filter(Boolean); if(!sets.length) return '';
  const all=sets.join(''); let p=sets.map(s=>s[R(s.length)]); while(p.length<len) p.push(all[R(all.length)]); p=p.slice(0,len);
  for(let i=p.length-1;i>0;i--){ const j=R(i+1); [p[i],p[j]]=[p[j],p[i]]; } return p.join(''); }
function bits(pw,o){ let pool=0; if(/[a-z]/.test(pw)) pool+=26; if(/[A-Z]/.test(pw)) pool+=26; if(/\\d/.test(pw)) pool+=10; if(/[^a-zA-Z\\d]/.test(pw)) pool+=Math.max(10,(o.extra||'').length); return Math.round(pw.length*Math.log2(pool||1)); }
function run(){ const o=opts(), pw=gen(o); $('#pw').textContent=pw; const b=bits(pw,o); const lv=b<40?['weak','#c4372b',20]:b<60?['fair','#e08a1e',45]:b<80?['good','#c9b300',65]:b<110?['strong','#13865b',85]:['vstrong','#0a6b48',100];
  $('#bar').style.width=lv[2]+'%'; $('#bar').style.background=lv[1]; $('#st').textContent=L.strength+': '+L[lv[0]]+' · '+L.entropy.replace('{b}',b);
  const n=Math.max(1,o.count|0); $('#many').style.display=n>1?'':'none'; if(n>1) $('#many').value=Array.from({length:n},()=>gen(o)).join('\\n'); }
applyPresets(); bindOpts(run); $('#re').onclick=run; $('#cp').onclick=()=>copy(+$('[data-opt=count]').value>1?$('#many').value:$('#pw').textContent); run();
})();
</script>''', howto='gen')

# ---------- passphrase ----------
e = E('passphrase'); e.en.update({'again': 'Generate new', 'bits': '≈ {b} bits of entropy'})
e.write('''<div class="panel"><div class="big-out mono" id="pw" style="font-size:clamp(18px,3vw,26px);direction:ltr"></div><p class="center muted small" id="st"></p>
<div class="btns" style="justify-content:center"><button class="btn" data-copy="#pw">📋 {{ui.copy}}</button><button class="btn ghost" id="re">🔄 {{again}}</button></div></div>
<div class="panel">''' + row(e.num('n', 'Number of words', 5, 'min="3" max="12"'), e.sel('sep', 'Separator', [('-', '=-'), (' ', 'Space'), ('.', '=.'), ('_', '=_'), ('', 'None')])) +
 e.chk('cap', 'Capitalize words', True) + ' ' + e.chk('num', 'Add a number', True) + '''</div>
<script src="/assets/lib/wordlist.js"></script>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets}=T; const R=n=>{ const a=new Uint32Array(1); crypto.getRandomValues(a); return Math.floor(a[0]/2**32*n); };
function run(){ const o=opts(), W=window.WORDS; const w=Array.from({length:Math.max(3,o.n|0)},()=>{ let x=W[R(W.length)]; return o.cap?x[0].toUpperCase()+x.slice(1):x; }); if(o.num) w.push(String(R(100)));
  $('#pw').textContent=w.join(o.sep); $('#st').textContent=L.bits.replace('{b}',Math.round((o.n|0)*Math.log2(W.length)+(o.num?6.6:0))); }
applyPresets(); bindOpts(run); $('#re').onclick=run; run(); })();
</script>''', howto='gen')

# ---------- password strength ----------
e = E('pwcheck'); e.en.update({'ph': 'Type a password to test (never sent anywhere)', 'time': 'Estimated time to crack (offline, 10 billion guesses/s)', 'bits': 'Entropy', 'len': 'Length', 'tips': 'Tips',
  't_len': 'Use at least 12–16 characters.', 't_mix': 'Mix uppercase, lowercase, numbers and symbols.', 't_rep': 'Avoid repeated or sequential characters (aaa, 123, abc).', 't_common': 'This is a very common password — change it now!', 't_ok': 'Looks good. Use a unique password for every site.',
  'inst': 'instantly', 'sec': 'seconds', 'min': 'minutes', 'hr': 'hours', 'day': 'days', 'yr': 'years', 'cent': 'centuries'})
e.write('''<div class="panel"><div class="field"><input type="text" id="p" class="mono" placeholder="{{ph}}" autocomplete="off" spellcheck="false" style="font-size:18px"></div>
<div style="height:10px;border-radius:6px;background:var(--surface-2);overflow:hidden"><div id="bar" style="height:100%;width:0;transition:all .2s"></div></div><div id="res" style="margin-top:14px"></div></div>
<script>
(()=>{ const {$,esc}=T; const COMMON=['123456','password','123456789','12345678','12345','qwerty','abc123','111111','1234567','password1','123123','admin','letmein','welcome','iloveyou','000000','qwerty123','1q2w3e4r','dragon','monkey','football','baseball','sunshine','princess','master','shadow','superman','michael','trustno1'];
function run(){ const p=$('#p').value; if(!p){ $('#res').innerHTML=''; $('#bar').style.width=0; return; }
  let pool=0; if(/[a-z]/.test(p)) pool+=26; if(/[A-Z]/.test(p)) pool+=26; if(/\\d/.test(p)) pool+=10; if(/[^a-zA-Z\\d]/.test(p)) pool+=33; if(/[^\\x00-\\x7F]/.test(p)) pool+=100;
  let b=p.length*Math.log2(pool||1); if(/(.)\\1\\1/.test(p)) b*=.8; if(/(012|123|234|345|456|567|678|789|abc|bcd|cde|qwe|asd|zxc)/i.test(p)) b*=.8; const common=COMMON.includes(p.toLowerCase()); if(common) b=Math.min(b,8);
  const s=Math.pow(2,b)/1e10/2; const t= s<1?L.inst : s<60?Math.round(s)+' '+L.sec : s<3600?Math.round(s/60)+' '+L.min : s<86400?Math.round(s/3600)+' '+L.hr : s<31536000?Math.round(s/86400)+' '+L.day : s<3.15e9?Math.round(s/31536000).toLocaleString('en-US')+' '+L.yr : L.cent;
  const pct=Math.min(100,b/1.2); $('#bar').style.width=pct+'%'; $('#bar').style.background=b<40?'#c4372b':b<60?'#e08a1e':b<80?'#c9b300':'#13865b';
  const tips=[]; if(common) tips.push(L.t_common); if(p.length<12) tips.push(L.t_len); if(pool<60) tips.push(L.t_mix); if(/(.)\\1\\1/.test(p)) tips.push(L.t_rep); if(!tips.length) tips.push(L.t_ok);
  $('#res').innerHTML=`<table class="tbl"><tr><td>${L.time}</td><td><b>${esc(t)}</b></td></tr><tr><td>${L.bits}</td><td><b>${Math.round(b)} bits</b></td></tr><tr><td>${L.len}</td><td><b>${p.length}</b></td></tr></table><p><b>${L.tips}:</b></p><ul>${tips.map(x=>'<li>'+esc(x)+'</li>').join('')}</ul>`; }
$('#p').addEventListener('input',run); })();
</script>''', howto='text')

# ---------- hash text ----------
e = E('hash'); e.en.update({'algo': 'Algorithm', 'upper': 'Uppercase', 'b64': 'Base64 output'})
ttool(e, r'''async (s,o) => { if(o.algo==='MD5') { const h=md5(s); return o.upper?h.toUpperCase():h; }
  if(o.algo==='CRC32'){ let c, t=[]; for(let n=0;n<256;n++){ c=n; for(let k=0;k<8;k++) c=c&1?0xEDB88320^(c>>>1):c>>>1; t[n]=c>>>0; } let crc=0xFFFFFFFF; for(const b of new TextEncoder().encode(s)) crc=t[(crc^b)&255]^(crc>>>8); const h=((crc^0xFFFFFFFF)>>>0).toString(16).padStart(8,'0'); return o.upper?h.toUpperCase():h; }
  const buf=await crypto.subtle.digest(o.algo,new TextEncoder().encode(s)); const a=new Uint8Array(buf);
  if(o.b64){ let b=''; a.forEach(x=>b+=String.fromCharCode(x)); return btoa(b); } const h=[...a].map(x=>x.toString(16).padStart(2,'0')).join(''); return o.upper?h.toUpperCase():h; }''',
 e.seg('algo', [('SHA-256', '=SHA-256'), ('SHA-1', '=SHA-1'), ('SHA-384', '=SHA-384'), ('SHA-512', '=SHA-512'), ('MD5', '=MD5'), ('CRC32', '=CRC32')]) + e.chk('upper', 'Uppercase') + ' ' + e.chk('b64', 'Base64 output (SHA only)'),
 mono=True, libs=['md5'])

# ---------- HMAC ----------
e = E('hmac'); e.en['key'] = 'Secret key'
ttool(e, r'''async (s,o) => { if(!o.key) return ''; const k=await crypto.subtle.importKey('raw',new TextEncoder().encode(o.key),{name:'HMAC',hash:o.algo},false,['sign']); const a=new Uint8Array(await crypto.subtle.sign('HMAC',k,new TextEncoder().encode(s)));
  if(o.out==='b64'){ let b=''; a.forEach(x=>b+=String.fromCharCode(x)); return btoa(b); } return [...a].map(x=>x.toString(16).padStart(2,'0')).join(''); }''',
 row(e.txt('key', 'Secret key', '', 'class="mono"'), e.sel('algo', 'Algorithm', [('SHA-256', '=HMAC-SHA256'), ('SHA-1', '=HMAC-SHA1'), ('SHA-384', '=HMAC-SHA384'), ('SHA-512', '=HMAC-SHA512')]), e.sel('out', 'Output', [('hex', '=Hex'), ('b64', '=Base64')])), mono=True)

# ---------- bcrypt ----------
e = E('bcrypt'); e.en.update({'match': '✓ Password matches the hash', 'nomatch': '✗ Does not match', 'hashph': 'Paste a bcrypt hash to verify against (optional)'})
ttool(e, r'''async (s,o,info) => { if(!s) return ''; const B=dcodeIO.bcrypt; if(o.verify && o.verify.startsWith('$2')){ const ok=B.compareSync(s,o.verify); info.innerHTML=ok?'<span class="ok">'+L.match+'</span>':'<span class="err">'+L.nomatch+'</span>'; return o.verify; }
  return B.hashSync(s, Math.min(14,Math.max(4,o.rounds|0))); }''',
 row(e.num('rounds', 'Cost (rounds)', 10, 'min="4" max="14"'), e.txt('verify', 'Hash to verify (optional)', '', 'class="mono"')), mono=True, libs=['bcrypt'])

# ---------- AES text encryption ----------
e = E('aes'); e.en.update({'pass': 'Password', 'bad': 'Wrong password or corrupted data', 'need': 'Enter a password'})
ttool(e, r'''async (s,o) => { if(!s) return ''; if(!o.pass) throw new Error(L.need); const enc=new TextEncoder();
  const key=async salt=>{ const k=await crypto.subtle.importKey('raw',enc.encode(o.pass),'PBKDF2',false,['deriveKey']); return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:200000,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['encrypt','decrypt']); };
  const b64=a=>{ let b=''; a.forEach(x=>b+=String.fromCharCode(x)); return btoa(b); }, ub=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  if(o.mode==='enc'){ const salt=crypto.getRandomValues(new Uint8Array(16)), iv=crypto.getRandomValues(new Uint8Array(12)); const ct=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},await key(salt),enc.encode(s)));
    const all=new Uint8Array(28+ct.length); all.set(salt); all.set(iv,16); all.set(ct,28); return b64(all); }
  try{ const all=ub(s.trim().replace(/\s/g,'')); const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:all.slice(16,28)},await key(all.slice(0,16)),all.slice(28)); return new TextDecoder().decode(pt); }catch(err){ throw new Error(L.bad); } }''',
 e.seg('mode', [('enc', 'Encrypt'), ('dec', 'Decrypt')]) + row('<div class="field"><label>' + e.s('o_pass', 'Password') + '</label><input type="password" data-opt="pass" autocomplete="new-password"></div>'))

# ---------- file encryption ----------
e = E('fileenc'); e.en.update({'pass': 'Password', 'bad': 'Wrong password or not an in3ctor-encrypted file', 'need': 'Enter a password', 'note': 'AES-256-GCM with PBKDF2 (200,000 iterations). Keep your password safe — it cannot be recovered.'})
e.write('''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">🔐</div><strong>{{ui.drop_files}}</strong><span>{{ui.local_only}}</span></div>
  <ul class="files" id="list"></ul>
</div>
<div class="panel">''' + e.seg('mode', [('enc', 'Encrypt'), ('dec', 'Decrypt')]) + row('<div class="field"><label>{{pass}}</label><input type="password" id="pw" autocomplete="new-password"></div>') + '''
<p class="muted small">{{note}}</p><div class="btns"><button class="btn" id="go">''' + e.s('action', '🔐 Run') + '''</button></div><p id="msg" class="small"></p></div>
<div class="panel" id="results" style="display:none"><ul class="files" id="res"></ul></div>
<script>
(()=>{ const {$,dropzone,opts,bindOpts,resultList,fmtBytes,toast}=T; let files=[]; const R=resultList($('#res'),null,''); const enc=new TextEncoder(); const MAGIC=enc.encode('IN3CTOR1');
const key=async(salt,p)=>{ const k=await crypto.subtle.importKey('raw',enc.encode(p),'PBKDF2',false,['deriveKey']); return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:200000,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['encrypt','decrypt']); };
dropzone($('#drop'),{multiple:true,onFiles:fs=>{ files=fs; $('#list').innerHTML=fs.map(f=>`<li><span class="fi">📄</span><span class="name">${T.esc(f.name)}</span><span class="meta">${fmtBytes(f.size)}</span></li>`).join(''); }});
bindOpts(()=>opts());
$('#go').onclick=async()=>{ const p=$('#pw').value, o=opts(); if(!p){ toast(L.need); return; } R.clear(); $('#results').style.display='';
  for(const f of files){ try{ const data=new Uint8Array(await f.arrayBuffer());
    if(o.mode==='enc'){ const salt=crypto.getRandomValues(new Uint8Array(16)), iv=crypto.getRandomValues(new Uint8Array(12)); const ct=await crypto.subtle.encrypt({name:'AES-GCM',iv},await key(salt,p),data);
      R.add(f.name+'.enc', new Blob([MAGIC,salt,iv,ct],{type:'application/octet-stream'}), fmtBytes(ct.byteLength+36)); }
    else { if(new TextDecoder().decode(data.slice(0,8))!=='IN3CTOR1') throw new Error(L.bad); const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:data.slice(24,36)},await key(data.slice(8,24),p),data.slice(36));
      R.add(f.name.replace(/\\.enc$/,''), new Blob([pt]), fmtBytes(pt.byteLength)); } }
    catch(e){ toast(f.name+': '+(e.message||L.bad)); } } };
})();
</script>''', howto='file', accept='any')

# ---------- file checksum ----------
e = E('checksum'); e.en.update({'cmp': 'Compare with expected hash (optional)', 'match': '✓ Match', 'nomatch': '✗ No match'})
e.write('''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">🧮</div><strong>{{ui.drop_files}}</strong><span>{{ui.local_only}}</span></div>
  <div class="field" style="margin-top:12px"><label>{{cmp}}</label><input type="text" id="cmp" class="mono"></div>
  <div id="out"></div>
</div>
<script src="/assets/lib/md5.min.js"></script>
<script>
(()=>{ const {$,dropzone,fmtBytes,esc}=T;
async function hashes(f){ const buf=await f.arrayBuffer(); const r={}; for(const a of ['SHA-1','SHA-256','SHA-512']) r[a]=[...new Uint8Array(await crypto.subtle.digest(a,buf))].map(x=>x.toString(16).padStart(2,'0')).join('');
  if(buf.byteLength<300*1024*1024){ let s=''; const u=new Uint8Array(buf); for(let i=0;i<u.length;i+=0x8000) s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000)); r.MD5=md5(s,null,true).split('').map(c=>c.charCodeAt(0).toString(16).padStart(2,'0')).join(''); } return r; }
dropzone($('#drop'),{multiple:true,onFiles:async fs=>{ $('#out').innerHTML=''; for(const f of fs){ const h=await hashes(f), c=$('#cmp').value.trim().toLowerCase();
  $('#out').insertAdjacentHTML('beforeend',`<h3 style="font-size:16px;margin:16px 0 6px">${esc(f.name)} <small class="muted">${fmtBytes(f.size)}</small></h3><div class="kv">`+Object.entries(h).map(([k,v])=>`<span>${k}</span><b>${v}</b><span>${c?(c===v?'<span class="ok">'+L.match+'</span>':''):`<button class="btn ghost sm" onclick="T.copy('${v}')">📋</button>`}</span>`).join('')+'</div>'+(c&&!Object.values(h).includes(c)?'<p class="err">'+L.nomatch+'</p>':'')); } }});
})();
</script>''', howto='file', accept='any')

# ---------- UUID / random string / TOTP ----------
e = E('uuid'); e.en.update({'again': 'Generate new'})
ttool(e, r'''(s,o) => { const n=Math.min(1000,Math.max(1,o.n|0)), out=[];
  for(let i=0;i<n;i++){ let u; if(o.v==='7'){ const b=crypto.getRandomValues(new Uint8Array(16)), t=Date.now(); for(let k=0;k<6;k++) b[k]=Number((BigInt(t)>>BigInt(8*(5-k)))&255n); b[6]=(b[6]&15)|0x70; b[8]=(b[8]&63)|128; u=[...b].map(x=>x.toString(16).padStart(2,'0')).join('').replace(/(.{8})(.{4})(.{4})(.{4})(.{12})/,'$1-$2-$3-$4-$5'); }
    else if(o.v==='nil') u='00000000-0000-0000-0000-000000000000'; else u=crypto.randomUUID();
    if(o.upper) u=u.toUpperCase(); if(o.nodash) u=u.replace(/-/g,''); if(o.braces) u='{'+u+'}'; out.push(u); } return out.join('\n'); }''',
 row(e.num('n', 'How many', 5, 'min="1" max="1000"'), e.sel('v', 'Version', [('4', '=v4 (random)'), ('7', '=v7 (time-ordered)'), ('nil', '=Nil')])) + e.chk('upper', 'Uppercase') + ' ' + e.chk('nodash', 'No hyphens') + ' ' + e.chk('braces', 'Braces { }'), mono=True)

e = E('randstr')
ttool(e, r'''(s,o) => { let cs=''; if(o.u) cs+='ABCDEFGHIJKLMNOPQRSTUVWXYZ'; if(o.l) cs+='abcdefghijklmnopqrstuvwxyz'; if(o.d) cs+='0123456789'; if(o.h) cs='0123456789abcdef'; if(o.c) cs+=o.c; if(!cs) return '';
  const R=n=>{ const a=new Uint32Array(1); crypto.getRandomValues(a); return Math.floor(a[0]/2**32*n); };
  return Array.from({length:Math.min(1000,Math.max(1,o.n|0))},()=>Array.from({length:Math.min(4096,o.len|0)},()=>cs[R(cs.length)]).join('')).join('\n'); }''',
 row(e.num('len', 'Length', 32, 'min="1"'), e.num('n', 'How many', 5, 'min="1"'), e.txt('c', 'Extra characters', '')) + e.chk('u', 'A–Z', True) + ' ' + e.chk('l', 'a–z', True) + ' ' + e.chk('d', '0–9', True) + ' ' + e.chk('h', 'Hex only (0–9 a–f)'), mono=True)

e = E('totp'); e.en.update({'secret': 'Secret key (Base32)', 'code': 'Current code', 'next': 'Next code', 'left': 'Expires in {s}s', 'bad': 'Invalid Base32 secret', 'note': 'Use this to test 2FA setups. Never paste secrets on websites you do not trust — this tool runs entirely in your browser.'})
e.write('''<div class="panel">''' + row(e.txt('secret', 'Secret key (Base32)', 'JBSWY3DPEHPK3PXP', 'class="mono"'), e.sel('digits', 'Digits', [('6', '=6'), ('8', '=8')]), e.sel('period', 'Period', [('30', '=30 s'), ('60', '=60 s')]), e.sel('algo', 'Algorithm', [('SHA-1', '=SHA-1'), ('SHA-256', '=SHA-256'), ('SHA-512', '=SHA-512')])) + '''
<div class="big-out mono" id="code" style="letter-spacing:6px"></div><p class="center muted" id="left"></p><p class="center small">{{next}}: <b class="mono" id="next"></b></p>
<div class="btns" style="justify-content:center"><button class="btn" data-copy="#code">📋 {{ui.copy}}</button></div><p class="muted small">{{note}}</p></div>
<script>
(()=>{ const {$,opts}=T; const A='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
const b32=s=>{ s=s.toUpperCase().replace(/[\\s=-]/g,''); let bits=0,v=0; const o=[]; for(const c of s){ const i=A.indexOf(c); if(i<0) throw 0; v=(v<<5)|i; bits+=5; if(bits>=8){ o.push((v>>>(bits-8))&255); bits-=8; } } return new Uint8Array(o); };
async function code(key,ctr,o){ const k=await crypto.subtle.importKey('raw',key,{name:'HMAC',hash:o.algo},false,['sign']); const b=new ArrayBuffer(8); new DataView(b).setUint32(4,ctr); const h=new Uint8Array(await crypto.subtle.sign('HMAC',k,b)); const off=h[h.length-1]&15;
  const n=((h[off]&127)<<24|h[off+1]<<16|h[off+2]<<8|h[off+3])%10**o.digits; return String(n).padStart(+o.digits,'0'); }
async function run(){ const o=opts(); let key; try{ key=b32(o.secret); if(!key.length) throw 0; }catch(e){ $('#code').textContent='—'; $('#left').textContent=L.bad; return; }
  const p=+o.period, t=Date.now()/1000, c=Math.floor(t/p); $('#code').textContent=await code(key,c,o); $('#next').textContent=await code(key,c+1,o); $('#left').textContent=L.left.replace('{s}',Math.ceil(p-t%p)); }
document.querySelectorAll('[data-opt]').forEach(el=>el.addEventListener('input',run)); setInterval(run,1000); run(); })();
</script>''', howto='gen')
print('security engines ok')
