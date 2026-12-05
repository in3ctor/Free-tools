"""Utility engines (custom UIs)."""
from common import E, row, show
ACT = ' class="active"'

# ---------------- QR code ----------------
e = E('qr'); e.en.update({'type': 'Type', 'url': 'Link', 'text': 'Text', 'wifi': 'Wi-Fi', 'wa': 'WhatsApp', 'email': 'Email', 'phone': 'Phone', 'sms': 'SMS', 'vcard': 'Contact (vCard)', 'geo': 'Location', 'event': 'Event',
  'ssid': 'Network name (SSID)', 'pass': 'Password', 'sec': 'Security', 'hidden': 'Hidden network', 'num': 'Phone number (with country code)', 'msg': 'Message (optional)', 'to': 'Email address', 'subj': 'Subject', 'body': 'Message',
  'fn': 'First name', 'ln': 'Last name', 'org': 'Company', 'title': 'Job title', 'web': 'Website', 'addr': 'Address', 'lat': 'Latitude', 'lng': 'Longitude', 'ename': 'Event title', 'start': 'Start', 'end': 'End', 'loc': 'Location',
  'fg': 'Foreground', 'bg': 'Background', 'size': 'Size', 'ecc': 'Error correction', 'margin': 'Margin', 'logo': 'Logo in the center (optional)', 'style': 'Style', 'square': 'Square', 'dots': 'Dots', 'rounded': 'Rounded',
  'enter': 'Enter content to generate the QR code', 'static': 'Static QR codes never expire and work forever.', 'ph_url': 'https://example.com', 'transparent': 'Transparent background'})
e.write('''<div class="panel">
<div class="seg" id="types">''' + ''.join(f'<button type="button" data-v="{k}"{ACT if k == "url" else ""}>{ic} {{{{{k}}}}}</button>' for k, ic in [('url', '🔗'), ('text', '📝'), ('wifi', '📶'), ('wa', '💬'), ('email', '📧'), ('phone', '📞'), ('sms', '✉️'), ('vcard', '👤'), ('geo', '📍'), ('event', '📅')]) + '''</div>
<div data-t="url"><div class="field"><input type="url" id="url" placeholder="{{ph_url}}" class="ltr"></div></div>
<div data-t="text"><div class="field"><textarea id="text" style="min-height:90px"></textarea></div></div>
<div data-t="wifi"><div class="row"><div class="field"><label>{{ssid}}</label><input type="text" id="ssid"></div><div class="field"><label>{{pass}}</label><input type="text" id="wpass"></div>
 <div class="field"><label>{{sec}}</label><select id="wsec"><option value="WPA">WPA/WPA2/WPA3</option><option value="WEP">WEP</option><option value="nopass">—</option></select></div></div><label class="check"><input type="checkbox" id="whid"> {{hidden}}</label></div>
<div data-t="wa"><div class="row"><div class="field"><label>{{num}}</label><input type="tel" id="wan" placeholder="+965…" class="ltr"></div><div class="field"><label>{{msg}}</label><input type="text" id="wam"></div></div></div>
<div data-t="email"><div class="row"><div class="field"><label>{{to}}</label><input type="email" id="em" class="ltr"></div><div class="field"><label>{{subj}}</label><input type="text" id="es"></div></div><div class="field"><label>{{body}}</label><textarea id="eb" style="min-height:60px"></textarea></div></div>
<div data-t="phone"><div class="field"><label>{{num}}</label><input type="tel" id="ph" class="ltr"></div></div>
<div data-t="sms"><div class="row"><div class="field"><label>{{num}}</label><input type="tel" id="sn" class="ltr"></div><div class="field"><label>{{msg}}</label><input type="text" id="sm"></div></div></div>
<div data-t="vcard"><div class="row"><div class="field"><label>{{fn}}</label><input type="text" id="vf"></div><div class="field"><label>{{ln}}</label><input type="text" id="vl"></div><div class="field"><label>{{phone}}</label><input type="tel" id="vp" class="ltr"></div><div class="field"><label>{{email}}</label><input type="email" id="ve" class="ltr"></div>
 <div class="field"><label>{{org}}</label><input type="text" id="vo"></div><div class="field"><label>{{title}}</label><input type="text" id="vt"></div><div class="field"><label>{{web}}</label><input type="url" id="vw" class="ltr"></div><div class="field"><label>{{addr}}</label><input type="text" id="va"></div></div></div>
<div data-t="geo"><div class="row"><div class="field"><label>{{lat}}</label><input type="number" step="any" id="glat" value="29.3759"></div><div class="field"><label>{{lng}}</label><input type="number" step="any" id="glng" value="47.9774"></div></div></div>
<div data-t="event"><div class="row"><div class="field"><label>{{ename}}</label><input type="text" id="evn"></div><div class="field"><label>{{start}}</label><input type="datetime-local" id="evs"></div><div class="field"><label>{{end}}</label><input type="datetime-local" id="eve"></div><div class="field"><label>{{loc}}</label><input type="text" id="evl"></div></div></div>
</div>
<div class="panel">
<div class="row"><div class="field"><label>{{fg}}</label><input type="color" id="fg" value="#000000"></div><div class="field"><label>{{bg}}</label><input type="color" id="bg" value="#ffffff"></div>
<div class="field"><label>{{size}}</label><select id="size"><option value="512">512 px</option><option value="1024" selected>1024 px</option><option value="2048">2048 px</option><option value="4096">4096 px</option></select></div>
<div class="field"><label>{{ecc}}</label><select id="ecc"><option value="L">L 7%</option><option value="M" selected>M 15%</option><option value="Q">Q 25%</option><option value="H">H 30%</option></select></div>
<div class="field"><label>{{style}}</label><select id="sty"><option value="square">{{square}}</option><option value="dots">{{dots}}</option><option value="rounded">{{rounded}}</option></select></div>
<div class="field"><label>{{margin}}</label><input type="number" id="mg" value="4" min="0" max="10"></div></div>
<label class="check" style="margin-bottom:10px"><input type="checkbox" id="tr"> {{transparent}}</label>
<div class="field"><label>{{logo}}</label><input type="file" id="logo" accept="image/*"></div>
</div>
<div class="panel center"><div class="preview" style="background:repeating-conic-gradient(#ddd 0 25%,#fff 0 50%) 0/16px 16px"><canvas id="cv" style="width:min(320px,80vw);height:auto"></canvas><p class="muted" id="hint">{{enter}}</p></div>
<div class="btns" style="justify-content:center;margin-top:12px"><button class="btn" id="png">⬇ PNG</button><button class="btn ghost" id="svg">⬇ SVG</button><button class="btn ghost" id="jpg">⬇ JPG</button></div><p class="muted small">{{static}}</p></div>
<script>
(()=>{ const {$,$$,download,loadImage}=T; let type='url', logo=null, last=null; qrcode.stringToBytes=qrcode.stringToBytesFuncs['UTF-8'];
const v=id=>($('#'+id)?.value||'').trim(), esc=s=>s.replace(/([\\\\;,:"])/g,'\\\\$1');
function data(){ switch(type){ case 'url': return v('url'); case 'text': return $('#text').value; case 'wifi': return v('ssid')?`WIFI:T:${$('#wsec').value};S:${esc(v('ssid'))};${$('#wsec').value!=='nopass'?'P:'+esc(v('wpass'))+';':''}${$('#whid').checked?'H:true;':''};`:'';
  case 'wa': { const n=v('wan').replace(/[^\\d]/g,''); return n?`https://wa.me/${n}${v('wam')?'?text='+encodeURIComponent(v('wam')):''}`:''; }
  case 'email': return v('em')?`mailto:${v('em')}?subject=${encodeURIComponent(v('es'))}&body=${encodeURIComponent($('#eb').value)}`:''; case 'phone': return v('ph')?'tel:'+v('ph'):'';
  case 'sms': return v('sn')?`SMSTO:${v('sn')}:${v('sm')}`:''; case 'geo': return v('glat')&&v('glng')?`geo:${v('glat')},${v('glng')}`:'';
  case 'vcard': return (v('vf')||v('vl'))?['BEGIN:VCARD','VERSION:3.0',`N:${v('vl')};${v('vf')}`,`FN:${v('vf')} ${v('vl')}`,v('vo')&&'ORG:'+v('vo'),v('vt')&&'TITLE:'+v('vt'),v('vp')&&'TEL:'+v('vp'),v('ve')&&'EMAIL:'+v('ve'),v('vw')&&'URL:'+v('vw'),v('va')&&'ADR:;;'+v('va'),'END:VCARD'].filter(Boolean).join('\\n'):'';
  case 'event': { const d=s=>s?s.replace(/[-:]/g,'')+'00':''; return v('evn')?['BEGIN:VEVENT','SUMMARY:'+v('evn'),v('evs')&&'DTSTART:'+d(v('evs')),v('eve')&&'DTEND:'+d(v('eve')),v('evl')&&'LOCATION:'+v('evl'),'END:VEVENT'].filter(Boolean).join('\\n'):''; } } return ''; }
function build(){ const s=data(); const cv=$('#cv'); if(!s){ last=null; cv.style.display='none'; $('#hint').style.display=''; return; } $('#hint').style.display='none'; cv.style.display='';
  const q=qrcode(0,$('#ecc').value); q.addData(s); q.make(); const n=q.getModuleCount(), mg=+$('#mg').value||0, size=+$('#size').value, cell=size/(n+mg*2); last={q,n,mg,size,cell};
  cv.width=cv.height=size; const x=cv.getContext('2d'); x.clearRect(0,0,size,size); if(!$('#tr').checked){ x.fillStyle=$('#bg').value; x.fillRect(0,0,size,size); } x.fillStyle=$('#fg').value; const st=$('#sty').value;
  const finder=(r,c)=>(r<7&&c<7)||(r<7&&c>=n-7)||(r>=n-7&&c<7);
  for(let r=0;r<n;r++) for(let c=0;c<n;c++) if(q.isDark(r,c)){ const X=(c+mg)*cell, Y=(r+mg)*cell; if(st==='dots' && !finder(r,c)){ x.beginPath(); x.arc(X+cell/2,Y+cell/2,cell*0.45,0,7); x.fill(); } else if(st==='rounded' && !finder(r,c)){ x.beginPath(); x.roundRect(X+cell*.05,Y+cell*.05,cell*.9,cell*.9,cell*.35); x.fill(); } else x.fillRect(X,Y,Math.ceil(cell),Math.ceil(cell)); }
  if(logo){ const L2=size*0.22, p=L2*0.12; x.fillStyle=$('#bg').value; x.beginPath(); x.roundRect((size-L2)/2-p,(size-L2)/2-p,L2+2*p,L2+2*p,p*1.5); x.fill(); const r=Math.min(L2/logo.width,L2/logo.height); x.drawImage(logo,(size-logo.width*r)/2,(size-logo.height*r)/2,logo.width*r,logo.height*r); } }
function svg(){ const {q,n,mg}=last, N=n+mg*2; let p=''; for(let r=0;r<n;r++) for(let c=0;c<n;c++) if(q.isDark(r,c)) p+=`M${c+mg} ${r+mg}h1v1h-1z`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${N} ${N}" shape-rendering="crispEdges">${$('#tr').checked?'':`<rect width="${N}" height="${N}" fill="${$('#bg').value}"/>`}<path d="${p}" fill="${$('#fg').value}"/></svg>`; }
$$('#types button').forEach(b=>b.onclick=()=>{ $$('#types button').forEach(x=>x.classList.remove('active')); b.classList.add('active'); type=b.dataset.v; $$('[data-t]').forEach(d=>d.style.display=d.dataset.t===type?'':'none'); build(); });
$$('input,select,textarea').forEach(el=>el.addEventListener('input',build));
$('#logo').addEventListener('change',async e=>{ logo=e.target.files[0]?await loadImage(e.target.files[0]):null; if(logo) $('#ecc').value='H'; build(); });
$('#png').onclick=()=>last&&$('#cv').toBlob(b=>download(b,'qr-in3ctor.png'));
$('#jpg').onclick=()=>{ if(!last) return; const c=document.createElement('canvas'); c.width=c.height=last.size; const x=c.getContext('2d'); x.fillStyle=$('#bg').value; x.fillRect(0,0,c.width,c.height); x.drawImage($('#cv'),0,0); c.toBlob(b=>download(b,'qr-in3ctor.jpg'),'image/jpeg',.95); };
$('#svg').onclick=()=>last&&download(new Blob([svg()],{type:'image/svg+xml'}),'qr-in3ctor.svg');
const S=P.set||{}; type=S.type||'url'; $$('#types button').forEach(b=>b.classList.toggle('active',b.dataset.v===type)); $$('[data-t]').forEach(d=>d.style.display=d.dataset.t===type?'':'none');
if(type==='url'&&!S.empty) $('#url').value='https://in3ctor.com'; build();
})();
</script>''', howto='gen', libs=['qrcode'])

# ---------------- QR reader (camera / image) ----------------
e = E('qrread'); e.en.update({'cam': 'Scan with camera', 'stop': 'Stop camera', 'none': 'No QR code found in this image.', 'res': 'Decoded content', 'open': 'Open link', 'unsupported': 'Your browser cannot decode QR codes natively. Try Chrome, Edge or Safari 17+.'})
e.write('''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">📷</div><strong>{{ui.drop_file}}</strong><span>PNG, JPG · {{ui.local_only}}</span></div>
  <div class="btns" style="margin-top:12px"><button class="btn ghost" id="cam">📷 {{cam}}</button></div>
  <video id="vid" playsinline style="display:none;width:100%;max-width:420px;border-radius:12px;margin-top:10px"></video>
</div>
<div class="panel" id="out" style="display:none"><strong>{{res}}</strong><textarea id="txt" readonly style="margin-top:8px"></textarea><div class="btns"><button class="btn" data-copy="#txt">📋 {{ui.copy}}</button><a class="btn ghost" id="open" target="_blank" rel="noopener noreferrer" style="display:none">↗ {{open}}</a></div></div>
<script>
(()=>{ const {$,dropzone,loadImage,toast}=T; const ok='BarcodeDetector' in window; let det=ok?new BarcodeDetector({formats:['qr_code','ean_13','ean_8','code_128','code_39','upc_a','upc_e','data_matrix','pdf417','aztec']}):null, stream=null;
function show(v){ $('#out').style.display=''; $('#txt').value=v; const isU=/^https?:\\/\\//i.test(v); $('#open').style.display=isU?'':'none'; if(isU) $('#open').href=v; }
if(!ok) $('#drop').insertAdjacentHTML('afterend','<p class="err">'+L.unsupported+'</p>');
dropzone($('#drop'),{accept:'image/*',onFiles:async f=>{ if(!det) return; const img=await loadImage(f[0]); const r=await det.detect(img); if(r.length) show(r.map(x=>x.rawValue).join('\\n\\n')); else toast(L.none); }});
$('#cam').onclick=async()=>{ if(stream){ stream.getTracks().forEach(t=>t.stop()); stream=null; $('#vid').style.display='none'; $('#cam').textContent='📷 '+L.cam; return; }
  if(!det) return; try{ stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}}); }catch(e){ toast(e.message); return; } const v=$('#vid'); v.srcObject=stream; v.style.display=''; await v.play(); $('#cam').textContent='⏹ '+L.stop;
  const loop=async()=>{ if(!stream) return; try{ const r=await det.detect(v); if(r.length){ show(r[0].rawValue); } }catch(e){} requestAnimationFrame(loop); }; loop(); };
})();
</script>''', howto='file', accept='image')

# ---------------- barcode ----------------
e = E('barcode'); e.en.update({'val': 'Value', 'fmt': 'Format', 'h': 'Height', 'w': 'Bar width', 'text': 'Show text', 'bad': 'This value is not valid for the selected format.'})
e.write('''<div class="panel"><div class="row"><div class="field"><label>{{val}}</label><input type="text" id="v" class="mono" value="5901234123457"></div>
<div class="field"><label>{{fmt}}</label><select id="f"><option>EAN13</option><option>EAN8</option><option>UPC</option><option>CODE128</option><option>CODE39</option><option>ITF14</option><option>MSI</option><option>pharmacode</option><option>codabar</option></select></div>
<div class="field"><label>{{h}}</label><input type="number" id="h" value="100" min="20" max="400"></div><div class="field"><label>{{w}}</label><input type="number" id="w" value="2" min="1" max="6"></div>
<div class="field"><label>{{ui.color}}</label><input type="color" id="c" value="#000000"></div></div><label class="check"><input type="checkbox" id="t" checked> {{text}}</label></div>
<div class="panel center"><div class="preview"><svg id="svg"></svg></div><p class="err" id="err"></p><div class="btns" style="justify-content:center"><button class="btn" id="png">⬇ PNG</button><button class="btn ghost" id="dsvg">⬇ SVG</button></div></div>
<script>
(()=>{ const {$,$$,download}=T;
function run(){ $('#err').textContent=''; try{ JsBarcode('#svg',$('#v').value,{format:$('#f').value,height:+$('#h').value,width:+$('#w').value,displayValue:$('#t').checked,lineColor:$('#c').value,background:'#ffffff',margin:12,font:'monospace'}); }catch(e){ $('#err').textContent=L.bad; } }
$$('input,select').forEach(el=>el.addEventListener('input',run));
$('#dsvg').onclick=()=>download(new Blob([new XMLSerializer().serializeToString($('#svg'))],{type:'image/svg+xml'}),'barcode.svg');
$('#png').onclick=()=>{ const s=new XMLSerializer().serializeToString($('#svg')), img=new Image(); img.onload=()=>{ const c=document.createElement('canvas'); c.width=img.width*3; c.height=img.height*3; const x=c.getContext('2d'); x.scale(3,3); x.drawImage(img,0,0); c.toBlob(b=>download(b,'barcode.png')); }; img.src='data:image/svg+xml;base64,'+btoa(unescape(encodeURIComponent(s))); };
const S=P.set||{}; if(S.fmt){ $('#f').value=S.fmt; $('#v').value=S.v||$('#v').value; } run(); })();
</script>''', howto='gen', libs=['barcode'])

# ---------------- word counter ----------------
e = E('wordcount'); e.en.update({'words': 'Words', 'chars': 'Characters', 'nospace': 'Characters without spaces', 'sent': 'Sentences', 'para': 'Paragraphs', 'lines': 'Lines', 'read': 'Reading time', 'speak': 'Speaking time', 'min': 'min', 'top': 'Top keywords', 'bytes': 'Bytes (UTF-8)', 'limits': 'Limits'})
e.write('''<div class="panel"><textarea id="in" style="min-height:260px" placeholder="{{ui.text_ph}}"></textarea>
<div class="stats" id="st" style="margin-top:14px"></div></div>
<div class="panel"><strong>{{limits}}</strong><div id="lim" style="margin-top:8px"></div></div>
<div class="panel"><strong>{{top}}</strong><div id="kw" class="small" style="margin-top:8px;display:flex;flex-wrap:wrap;gap:6px"></div></div>
<script>
(()=>{ const {$,esc}=T; const seg=window.Intl&&Intl.Segmenter?new Intl.Segmenter(undefined,{granularity:'word'}):null;
const LIM=[['X / Twitter',280],['Meta description',160],['SEO title',60],['Instagram caption',2200],['SMS',160],['LinkedIn post',3000],['YouTube title',100],['TikTok caption',2200]];
function run(){ const s=$('#in').value; const words=seg?[...seg.segment(s)].filter(x=>x.isWordLike).map(x=>x.segment):(s.match(/[\\p{L}\\p{N}'’-]+/gu)||[]);
  const chars=[...s].length, st=[[L.words,words.length],[L.chars,chars],[L.nospace,[...s.replace(/\\s/g,'')].length],[L.sent,(s.match(/[^.!?؟。]+[.!?؟。]+/g)||[]).length+(s.trim()&&!/[.!?؟。]\\s*$/.test(s)?1:0)],[L.para,s.split(/\\n\\s*\\n/).filter(x=>x.trim()).length],[L.lines,s?s.split('\\n').length:0],[L.read,Math.max(0,Math.ceil(words.length/230))+' '+L.min],[L.speak,Math.max(0,Math.ceil(words.length/140))+' '+L.min],[L.bytes,new TextEncoder().encode(s).length]];
  $('#st').innerHTML=st.map(([k,v])=>`<div class="stat"><b>${v}</b><span>${k}</span></div>`).join('');
  $('#lim').innerHTML=LIM.map(([n,m])=>`<div style="display:flex;gap:10px;align-items:center;margin:4px 0"><span style="min-width:150px">${n}</span><div style="flex:1;height:8px;border-radius:4px;background:var(--surface-2);overflow:hidden"><div style="height:100%;width:${Math.min(100,chars/m*100)}%;background:${chars>m?'var(--err)':'var(--accent)'}"></div></div><span class="mono small">${chars}/${m}</span></div>`).join('');
  const f={}; words.map(w=>w.toLowerCase()).filter(w=>w.length>3).forEach(w=>f[w]=(f[w]||0)+1); $('#kw').innerHTML=Object.entries(f).sort((a,b)=>b[1]-a[1]).slice(0,20).map(([w,c])=>`<span class="badge">${esc(w)} · ${c}</span>`).join(''); }
$('#in').addEventListener('input',run); try{ $('#in').value=sessionStorage.getItem('wc')||''; }catch(e){} $('#in').addEventListener('input',()=>{ try{ sessionStorage.setItem('wc',$('#in').value); }catch(e){} }); run(); })();
</script>''', howto='text', accept='text')

# ---------------- diff checker ----------------
e = E('diff'); e.en.update({'a': 'Original text', 'b': 'Changed text', 'same': 'The texts are identical.', 'stats': '{a} added · {d} removed', 'mode': 'Compare by'})
e.write('''<div class="panel"><div class="row"><div class="field"><label>{{a}}</label><textarea id="a" class="mono"></textarea></div><div class="field"><label>{{b}}</label><textarea id="b" class="mono"></textarea></div></div>
''' + e.seg('mode', [('line', 'Lines'), ('word', 'Words'), ('char', 'Characters')]) + e.chk('ws', 'Ignore whitespace') + ' ' + e.chk('case', 'Ignore case') + '''</div>
<div class="panel"><p class="muted small" id="st"></p><pre id="out" class="out" style="white-space:pre-wrap;font-family:var(--mono);font-size:14px;margin:0;unicode-bidi:plaintext"></pre></div>
<script>
(()=>{ const {$,opts,bindOpts,esc}=T;
function lcs(a,b,eq){ const n=a.length,m=b.length; if(n*m>4e6) return null; const dp=Array.from({length:n+1},()=>new Uint32Array(m+1)); for(let i=n-1;i>=0;i--) for(let j=m-1;j>=0;j--) dp[i][j]=eq(a[i],b[j])?dp[i+1][j+1]+1:Math.max(dp[i+1][j],dp[i][j+1]);
  const out=[]; let i=0,j=0; while(i<n&&j<m){ if(eq(a[i],b[j])){ out.push([0,a[i]]); i++; j++; } else if(dp[i+1][j]>=dp[i][j+1]) out.push([-1,a[i++]]); else out.push([1,b[j++]]); } while(i<n) out.push([-1,a[i++]]); while(j<m) out.push([1,b[j++]]); return out; }
function run(){ const o=opts(); const sp=s=>o.mode==='line'?s.split('\\n').map(x=>x+'\\n'):o.mode==='word'?s.split(/(\\s+)/):[...s]; const norm=x=>{ if(o.ws) x=x.replace(/\\s+/g,' ').trim(); if(o.case) x=x.toLowerCase(); return x; };
  const a=$('#a').value, b=$('#b').value; if(!a&&!b){ $('#out').innerHTML=''; $('#st').textContent=''; return; } const d=lcs(sp(a),sp(b),(x,y)=>norm(x)===norm(y)); if(!d){ $('#out').textContent='Too large'; return; }
  let ad=0, de=0; $('#out').innerHTML=d.map(([t,x])=>{ if(t>0) ad++; if(t<0) de++; return t===0?esc(x):`<span class="${t>0?'diff-add':'diff-del'}">${esc(x)}</span>`; }).join('');
  $('#st').textContent=(ad||de)?L.stats.replace('{a}',ad).replace('{d}',de):L.same; }
['#a','#b'].forEach(s=>$(s).addEventListener('input',run)); bindOpts(run); run(); })();
</script>''', howto='text', accept='text')

# ---------------- regex tester ----------------
e = E('regex'); e.en.update({'pat': 'Regular expression', 'flags': 'Flags', 'test': 'Test text', 'm': '{n} matches', 'groups': 'Groups', 'rep': 'Replace with (optional)', 'result': 'Replace result', 'cheat': 'Cheat sheet'})
e.write('''<div class="panel"><div class="row"><div class="field" style="flex:3"><label>{{pat}}</label><input type="text" id="p" class="mono" value="(\\w+)@(\\w+)\\.com"></div><div class="field"><label>{{flags}}</label><input type="text" id="f" class="mono" value="gi"></div></div>
<div class="field"><label>{{test}}</label><textarea id="t" class="mono">Contact: sara@example.com, ali@test.com</textarea></div><div class="field"><label>{{rep}}</label><input type="text" id="r" class="mono"></div></div>
<div class="panel"><p id="st" class="small"></p><div id="hl" class="out mono" style="white-space:pre-wrap;unicode-bidi:plaintext"></div><table class="tbl small" id="g" style="margin-top:10px"></table><div id="rr"></div></div>
<details class="panel"><summary>{{cheat}}</summary><pre class="mono small" style="white-space:pre-wrap">.  any character      \\d digit      \\w word char    \\s space
^  start              $  end         \\b word boundary
*  0+                 +  1+          ?  0 or 1         {n,m} n to m
[abc] any of          [^abc] none of (a|b) group/alternation
(?<name>…) named group   (?:…) non-capturing   (?=…) lookahead
flags: g global · i ignore case · m multiline · s dotAll · u unicode</pre></details>
<script>
(()=>{ const {$,$$,esc}=T;
function run(){ let re; try{ re=new RegExp($('#p').value,$('#f').value.replace(/[^gimsuyd]/g,'')); }catch(e){ $('#st').innerHTML='<span class="err">⚠️ '+esc(e.message)+'</span>'; $('#hl').textContent=''; $('#g').innerHTML=''; return; }
  const t=$('#t').value; const ms=re.global?[...t.matchAll(re)]:(t.match(re)?[t.match(re)]:[]); $('#st').textContent=L.m.replace('{n}',ms.length); let out='', last=0;
  for(const m of ms){ if(m[0]==='' ) continue; out+=esc(t.slice(last,m.index))+'<mark style="background:#ffe28a;color:#000;border-radius:3px">'+esc(m[0])+'</mark>'; last=m.index+m[0].length; } out+=esc(t.slice(last)); $('#hl').innerHTML=out;
  $('#g').innerHTML=ms.slice(0,50).map((m,i)=>`<tr><td>#${i+1}</td><td><b>${esc(m[0])}</b></td>${m.slice(1).map((g,k)=>`<td>$${k+1}: ${esc(g??'')}</td>`).join('')}</tr>`).join('');
  $('#rr').innerHTML=$('#r').value?'<p><b>'+L.result+'</b></p><div class="out mono" style="white-space:pre-wrap">'+esc(t.replace(re,$('#r').value))+'</div>':''; }
$$('#p,#f,#t,#r').forEach(el=>el.addEventListener('input',run)); run(); })();
</script>''', howto='text')

# ---------------- cron explainer ----------------
e = E('cron'); e.en.update({'expr': 'Cron expression', 'means': 'Meaning', 'next': 'Next run times', 'bad': 'Invalid cron expression', 'presets': 'Presets'})
e.write('''<div class="panel"><div class="field"><label>{{expr}}</label><input type="text" id="c" class="mono" value="*/15 9-17 * * 1-5" style="font-size:20px"></div>
<div class="btns" id="pre"></div><div class="big-out" id="m" style="font-size:20px"></div><strong>{{next}}</strong><ol id="nx" class="mono small"></ol></div>
<script>
(()=>{ const {$,esc}=T; const P2=[['* * * * *','every minute'],['*/5 * * * *','*/5'],['0 * * * *','hourly'],['0 0 * * *','daily'],['0 9 * * 1-5','weekdays 9:00'],['0 0 * * 0','weekly'],['0 0 1 * *','monthly'],['0 0 1 1 *','yearly']];
$('#pre').innerHTML=P2.map(p=>`<button class="btn ghost sm" data-c="${p[0]}">${p[0]}</button>`).join(''); $('#pre').querySelectorAll('button').forEach(b=>b.onclick=()=>{ $('#c').value=b.dataset.c; run(); });
function field(s,min,max){ const out=new Set(); for(const part of s.split(',')){ let [r,st]=part.split('/'); st=st?+st:1; let a=min,b=max; if(r!=='*'){ const m=r.split('-').map(Number); a=m[0]; b=m.length>1?m[1]:(part.includes('/')?max:m[0]); } if([a,b,st].some(isNaN)||a<min||b>max) throw 0; for(let i=a;i<=b;i+=st) out.add(i); } return out; }
function run(){ const v=$('#c').value.trim(); try{ $('#m').textContent=cronstrue.toString(v,{locale:{ar:'ar',fr:'fr',es:'es',tr:'tr',id:'id',de:'de',pt:'pt_BR',ru:'ru',hi:'en',ur:'en',fa:'fa'}[LANG]||'en',use24HourTimeFormat:true});
  const p=v.split(/\\s+/); if(p.length!==5) throw 0; const [mi,ho,dm,mo,dw]=[field(p[0],0,59),field(p[1],0,23),field(p[2],1,31),field(p[3],1,12),field(p[4].replace('7','0'),0,6)];
  const res=[]; let d=new Date(); d.setSeconds(0,0); d=new Date(+d+6e4); for(let i=0;i<600000&&res.length<8;i++){ if(mi.has(d.getMinutes())&&ho.has(d.getHours())&&mo.has(d.getMonth()+1)&&(p[2]==='*'||dm.has(d.getDate()))&&(p[4]==='*'||dw.has(d.getDay()))) res.push(d.toLocaleString(document.documentElement.lang)); d=new Date(+d+6e4); }
  $('#nx').innerHTML=res.map(x=>'<li>'+esc(x)+'</li>').join(''); }catch(e){ $('#m').textContent='⚠️ '+L.bad; $('#nx').innerHTML=''; } }
$('#c').addEventListener('input',run); run(); })();
</script>''', howto='text', libs=['cronstrue'])

# ---------------- chmod ----------------
e = E('chmod'); e.en.update({'owner': 'Owner', 'group': 'Group', 'public': 'Public', 'read': 'Read', 'write': 'Write', 'exec': 'Execute', 'num': 'Numeric', 'sym': 'Symbolic'})
e.write('''<div class="panel"><table class="tbl center" id="tb"></table><div class="row" style="margin-top:14px"><div class="field"><label>{{num}}</label><input type="text" id="n" class="mono" value="755" maxlength="4" style="font-size:22px"></div><div class="field"><label>{{sym}}</label><div class="out mono" id="s" style="font-size:22px"></div></div></div>
<div class="out mono" id="cmd"></div><div class="btns"><button class="btn ghost sm" data-copy="#cmd">📋 {{ui.copy}}</button></div></div>
<script>
(()=>{ const {$,$$}=T; const W=['owner','group','public'], B=[['read',4],['write',2],['exec',1]];
$('#tb').innerHTML='<tr><th></th>'+W.map(w=>`<th>${L[w]}</th>`).join('')+'</tr>'+B.map(([b,v])=>`<tr><td>${L[b]}</td>${W.map((w,i)=>`<td><input type="checkbox" data-w="${i}" data-v="${v}"></td>`).join('')}</tr>`).join('');
function fromN(){ const n=$('#n').value.replace(/\\D/g,'').slice(-3).padStart(3,'0'); $$('#tb input').forEach(c=>c.checked=!!(+n[c.dataset.w]&+c.dataset.v)); out(n); }
function fromC(){ const d=[0,0,0]; $$('#tb input').forEach(c=>{ if(c.checked) d[c.dataset.w]+=+c.dataset.v; }); $('#n').value=d.join(''); out(d.join('')); }
function out(n){ $('#s').textContent=[...n].map(x=>(x&4?'r':'-')+(x&2?'w':'-')+(x&1?'x':'-')).join(''); $('#cmd').textContent='chmod '+n+' filename'; }
$('#n').addEventListener('input',fromN); $$('#tb input').forEach(c=>c.addEventListener('change',fromC)); fromN(); })();
</script>''', howto='calc')

# ---------------- lorem ipsum ----------------
e = E('lorem'); e.en.update({'n': 'Amount', 'unit': 'Unit', 'para': 'Paragraphs', 'sent': 'Sentences', 'words': 'Words', 'lang': 'Language', 'html': 'Wrap in <p> tags', 'start': 'Start with “Lorem ipsum…”'})
e.write('''<div class="panel"><div class="row"><div class="field"><label>{{n}}</label><input type="number" id="n" value="3" min="1" max="100"></div>
<div class="field"><label>{{unit}}</label><select id="u"><option value="p">{{para}}</option><option value="s">{{sent}}</option><option value="w">{{words}}</option></select></div>
<div class="field"><label>{{lang}}</label><select id="lg"><option value="la">Latin (Lorem ipsum)</option><option value="ar">العربية</option><option value="fa">فارسی</option><option value="en">English</option></select></div></div>
<label class="check"><input type="checkbox" id="h"> {{html}}</label> <label class="check"><input type="checkbox" id="st" checked> {{start}}</label>
<textarea id="out" readonly style="min-height:240px;margin-top:12px"></textarea><div class="btns"><button class="btn" data-copy="#out">📋 {{ui.copy}}</button><button class="btn ghost" id="re">🔄</button></div></div>
<script>
(()=>{ const {$,$$}=T; const W={la:'lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua enim ad minim veniam quis nostrud exercitation ullamco laboris nisi aliquip ex ea commodo consequat duis aute irure in reprehenderit voluptate velit esse cillum fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt culpa qui officia deserunt mollit anim id est laborum',
 ar:'هذا النص هو مثال لنص يمكن أن يستبدل في نفس المساحة لقد تم توليد هذا من مولد النص العربى حيث يمكنك أن تولد مثل هذا أو العديد من النصوص الأخرى إضافة إلى زيادة عدد الحروف التى يولدها التطبيق إذا كنت تحتاج إلى عدد أكبر من الفقرات يتيح لك المولد زيادة الفقرات كما تريد والنص لن يبدو مقسما ولا يحوي أخطاء لغوية ومفيد لمصممي المواقع على وجه الخصوص',
 fa:'لورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ و با استفاده از طراحان گرافیک است چاپگرها و متون بلکه روزنامه و مجله در ستون و سطرآنچنان که لازم است و برای شرایط فعلی تکنولوژی مورد نیاز و کاربردهای متنوع با هدف بهبود ابزارهای کاربردی می باشد',
 en:'the quick brown fox jumps over a lazy dog while bright ideas grow into simple tools that help people work faster every day with clear design honest words and careful details that make the web a better place for everyone'};
const R=n=>Math.floor(Math.random()*n);
function sent(lg){ const w=W[lg].split(' '); const n=8+R(10); let s=Array.from({length:n},()=>w[R(w.length)]).join(' '); s=s[0].toUpperCase()+s.slice(1); return s+(lg==='ar'||lg==='fa'?'.':'.'); }
function run(){ const n=Math.max(1,+$('#n').value||1), lg=$('#lg').value, u=$('#u').value; let out;
  if(u==='w'){ const w=W[lg].split(' '); out=[Array.from({length:n},(_, i)=>$('#st').checked&&lg==='la'&&i<5?w[i]:w[R(w.length)]).join(' ')]; }
  else if(u==='s') out=[Array.from({length:n},()=>sent(lg)).join(' ')]; else out=Array.from({length:n},()=>Array.from({length:4+R(4)},()=>sent(lg)).join(' '));
  if($('#st').checked&&lg==='la') out[0]='Lorem ipsum dolor sit amet, consectetur adipiscing elit. '+out[0].replace(/^Lorem ipsum dolor sit amet /i,'');
  $('#out').value=$('#h').checked?out.map(p=>'<p>'+p+'</p>').join('\\n'):out.join('\\n\\n'); $('#out').dir=lg==='ar'||lg==='fa'?'rtl':'ltr'; }
$$('#n,#u,#lg,#h,#st').forEach(el=>el.addEventListener('input',run)); $('#re').onclick=run; if(['ar','fa'].includes(LANG)) $('#lg').value=LANG; run(); })();
</script>''', howto='gen')

# ---------------- fancy text ----------------
e = E('fancy'); e.en.update({'ph': 'Type your text', 'click': 'Click any style to copy it'})
e.write('''<div class="panel"><input type="text" id="t" value="in3ctor tools" placeholder="{{ph}}" style="font-size:18px"><p class="muted small">{{click}}</p><div id="out"></div></div>
<script>
(()=>{ const {$,copy,esc}=T; const A='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
const mk=(lo,up,dg)=>s=>[...s].map(c=>{ const i=A.indexOf(c); if(i<0) return c; if(i<26) return lo?String.fromCodePoint(lo+i):c; if(i<52) return up?String.fromCodePoint(up+i-26):c; return dg?String.fromCodePoint(dg+i-52):c; }).join('');
const fix={'𝑕':'ℎ','𝒆':'𝒆'}; const map=(f)=>s=>f(s).replace(/./gu,c=>fix[c]||c);
const S=[['Bold',mk(0x1D41A,0x1D400,0x1D7CE)],['Italic',map(mk(0x1D44E,0x1D434))],['Bold italic',mk(0x1D482,0x1D468)],['Script',mk(0x1D4EA,0x1D4D0)],['Fraktur',mk(0x1D586,0x1D56C)],['Double-struck',s=>mk(0x1D552,0x1D538,0x1D7D8)(s).replace(/𝔺/g,'ℂ').replace(/𝔿/g,'ℍ').replace(/𝕅/g,'ℕ').replace(/𝕇/g,'ℙ').replace(/𝕈/g,'ℚ').replace(/𝕉/g,'ℝ').replace(/𝕑/g,'ℤ')],
 ['Sans bold',mk(0x1D5EE,0x1D5D4,0x1D7EC)],['Sans italic',mk(0x1D622,0x1D608)],['Monospace',mk(0x1D68A,0x1D670,0x1D7F6)],['Fullwidth',mk(0xFF41,0xFF21,0xFF10)],['Circled',mk(0x24D0,0x24B6)],['Squared',s=>mk(0,0x1F130)(s.toUpperCase())],['Negative squared',s=>mk(0,0x1F170)(s.toUpperCase())],
 ['Small caps',s=>[...s.toLowerCase()].map(c=>'ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ'['abcdefghijklmnopqrstuvwxyz'.indexOf(c)]||c).join('')],['Superscript',s=>[...s].map(c=>({a:'ᵃ',b:'ᵇ',c:'ᶜ',d:'ᵈ',e:'ᵉ',f:'ᶠ',g:'ᵍ',h:'ʰ',i:'ⁱ',j:'ʲ',k:'ᵏ',l:'ˡ',m:'ᵐ',n:'ⁿ',o:'ᵒ',p:'ᵖ',r:'ʳ',s:'ˢ',t:'ᵗ',u:'ᵘ',v:'ᵛ',w:'ʷ',x:'ˣ',y:'ʸ',z:'ᶻ',0:'⁰',1:'¹',2:'²',3:'³',4:'⁴',5:'⁵',6:'⁶',7:'⁷',8:'⁸',9:'⁹'})[c.toLowerCase()]||c).join('')],
 ['Strikethrough',s=>[...s].map(c=>c+'\\u0336').join('')],['Underline',s=>[...s].map(c=>c+'\\u0332').join('')],['Spaced',s=>[...s].join(' ')],['Bubble',s=>[...s].map(c=>c===' '?c:c+'\\u20DD').join('')],['Wavy',s=>'꧁ '+s+' ꧂'],['Sparkles',s=>'✨ '+s+' ✨'],['Hearts',s=>'♥ '+[...s].join('♥')+' ♥']];
function run(){ const t=$('#t').value; $('#out').innerHTML=S.map(([n,f])=>`<button class="card" style="width:100%;margin-bottom:8px;cursor:pointer;text-align:start;font:inherit" data-v="${esc(f(t))}"><span><p class="small">${n}</p><h3 style="font-size:20px;font-weight:400">${esc(f(t))}</h3></span></button>`).join('');
  $('#out').querySelectorAll('button').forEach(b=>b.onclick=()=>copy(b.dataset.v)); }
$('#t').addEventListener('input',run); run(); })();
</script>''', howto='text')

# ---------------- text to speech ----------------
e = E('tts'); e.en.update({'voice': 'Voice', 'rate': 'Speed', 'pitch': 'Pitch', 'play': 'Speak', 'none': 'No voices available in this browser.', 'note': 'Uses the voices installed on your device. Available languages depend on your system.'})
e.write('''<div class="panel"><textarea id="t" style="min-height:180px">Hello! This text is read aloud by your browser.</textarea>
<div class="row"><div class="field"><label>{{voice}}</label><select id="v"></select></div><div class="field"><label>{{rate}}: <b id="rv">1</b></label><input type="range" id="r" min="0.5" max="2" step="0.1" value="1"></div><div class="field"><label>{{pitch}}: <b id="pv">1</b></label><input type="range" id="p" min="0" max="2" step="0.1" value="1"></div></div>
<div class="btns"><button class="btn" id="go">▶ {{play}}</button><button class="btn ghost" id="pa">⏸ {{ui.pause}}</button><button class="btn ghost" id="st">⏹ {{ui.stop}}</button></div><p class="muted small">{{note}}</p></div>
<script>
(()=>{ const {$,toast}=T; const ss=window.speechSynthesis; if(!ss){ $('#go').disabled=true; toast(UI.not_supported); return; }
function voices(){ const vs=ss.getVoices().sort((a,b)=>a.lang.localeCompare(b.lang)); $('#v').innerHTML=vs.map((v,i)=>`<option value="${i}">${v.name} (${v.lang})</option>`).join('')||`<option>${L.none}</option>`; const k=vs.findIndex(v=>v.lang.startsWith(LANG)); if(k>=0) $('#v').value=k; window._vs=vs; }
voices(); ss.onvoiceschanged=voices; ['r','p'].forEach(k=>$('#'+k).oninput=()=>$('#'+k+'v').textContent=$('#'+k).value);
$('#go').onclick=()=>{ ss.cancel(); const u=new SpeechSynthesisUtterance($('#t').value); const v=window._vs?.[+$('#v').value]; if(v){ u.voice=v; u.lang=v.lang; } u.rate=+$('#r').value; u.pitch=+$('#p').value; ss.speak(u); };
$('#pa').onclick=()=>ss.paused?ss.resume():ss.pause(); $('#st').onclick=()=>ss.cancel(); if(LANG==='ar') $('#t').value='مرحباً! هذا النص يُقرأ بصوت عالٍ بواسطة متصفحك.'; })();
</script>''', howto='text')

# ---------------- speech to text ----------------
e = E('stt'); e.en.update({'lang': 'Language', 'start': 'Start dictation', 'stop': 'Stop', 'note': 'Uses your browser’s speech recognition (Chrome/Edge/Safari). Some browsers send audio to their own speech service.', 'listening': 'Listening…'})
e.write('''<div class="panel"><div class="row"><div class="field"><label>{{lang}}</label><select id="lg"><option value="ar-SA">العربية</option><option value="en-US">English (US)</option><option value="en-GB">English (UK)</option><option value="fr-FR">Français</option><option value="es-ES">Español</option><option value="tr-TR">Türkçe</option><option value="id-ID">Indonesia</option><option value="de-DE">Deutsch</option><option value="pt-BR">Português</option><option value="ru-RU">Русский</option><option value="hi-IN">हिन्दी</option><option value="ur-PK">اردو</option><option value="fa-IR">فارسی</option></select></div></div>
<div class="btns"><button class="btn" id="go">🎙️ {{start}}</button><span id="st" class="muted"></span></div><textarea id="out" style="min-height:220px;margin-top:12px;unicode-bidi:plaintext"></textarea>
<div class="btns"><button class="btn ghost" data-copy="#out">📋 {{ui.copy}}</button></div><p class="muted small">{{note}}</p></div>
<script>
(()=>{ const {$,toast}=T; const SR=window.SpeechRecognition||window.webkitSpeechRecognition; let rec=null, on=false; const map={ar:'ar-SA',en:'en-US',fr:'fr-FR',es:'es-ES',tr:'tr-TR',id:'id-ID',de:'de-DE',pt:'pt-BR',ru:'ru-RU',hi:'hi-IN',ur:'ur-PK',fa:'fa-IR'}; $('#lg').value=map[LANG]||'en-US';
if(!SR){ $('#go').disabled=true; $('#st').textContent=UI.not_supported; return; }
$('#go').onclick=()=>{ if(on){ rec.stop(); return; } rec=new SR(); rec.lang=$('#lg').value; rec.continuous=true; rec.interimResults=true; let base=$('#out').value;
  rec.onresult=e=>{ let fin='', tmp=''; for(let i=e.resultIndex;i<e.results.length;i++){ if(e.results[i].isFinal) fin+=e.results[i][0].transcript; else tmp+=e.results[i][0].transcript; } if(fin){ base+=(base&&!base.endsWith(' ')?' ':'')+fin; } $('#out').value=base+(tmp?' '+tmp:''); };
  rec.onstart=()=>{ on=true; $('#go').textContent='⏹ '+L.stop; $('#st').textContent=L.listening; }; rec.onend=()=>{ on=false; $('#go').textContent='🎙️ '+L.start; $('#st').textContent=''; }; rec.onerror=e=>toast(e.error); rec.start(); };
})();
</script>''', howto='text', network=True)
print('util engines (1) ok')
