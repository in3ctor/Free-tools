"""Web/SEO generators, image utilities, references."""
from common import E, row, show
from text import tool as ttool

def outbox(e, h=140):
    return f'<div class="field" style="margin-top:12px"><label>{{{{ui.result}}}}</label><textarea id="out" class="mono" readonly style="min-height:{h}px"></textarea></div><div class="btns"><button class="btn" data-copy="#out">📋 {{{{ui.copy}}}}</button></div>'

def formgen(e, inputs, fn, after='', h=140, howto='gen'):
    e.write(f'''<div class="panel">{inputs}{outbox(e, h)}{after}</div>
<script>
(()=>{{ const {{$,$$,opts,bindOpts,applyPresets,esc}}=T; const fn={fn.strip()};
function run(){{ try{{ $('#out').value=fn(opts()); }}catch(err){{ $('#out').value='⚠️ '+err.message; }} }} applyPresets(); bindOpts(run); run(); }})();
</script>''', howto=howto)

e = E('utm')
formgen(e, e.txt('url', 'Website URL', 'https://in3ctor.com', 'class="ltr"') + row(e.txt('src', 'Campaign source (utm_source)', 'newsletter'), e.txt('med', 'Medium (utm_medium)', 'email'), e.txt('camp', 'Campaign name (utm_campaign)', 'winter_sale'),
            e.txt('term', 'Term (utm_term, optional)', ''), e.txt('cont', 'Content (utm_content, optional)', '')),
 r'''o => { if(!o.url) return ''; const u=new URL(o.url.includes('://')?o.url:'https://'+o.url); [['utm_source',o.src],['utm_medium',o.med],['utm_campaign',o.camp],['utm_term',o.term],['utm_content',o.cont]].forEach(([k,v])=>{ if(v) u.searchParams.set(k,v.trim().replace(/\s+/g,'_')); }); return u.toString(); }''', h=80)

e = E('metatags')
formgen(e, row(e.txt('title', 'Page title', 'My Awesome Page'), e.txt('url', 'Page URL', 'https://example.com/', 'class="ltr"'), e.txt('img', 'Image URL (1200×630)', 'https://example.com/og.png', 'class="ltr"'), e.txt('site', 'Site name', 'Example'),
            e.txt('tw', 'X / Twitter @username', ''), e.txt('lang', 'Language code', 'en'), e.sel('type', 'Type', [('website', '=website'), ('article', '=article'), ('product', '=product')])) +
 '<div class="field"><label>' + e.s('o_desc', 'Description (50–160 characters)') + '</label><textarea data-opt="desc" style="min-height:70px">A short description of the page for search engines and social media.</textarea></div>' +
 e.chk('noindex', 'Hide from search engines (noindex)'),
 r'''o => { const x=s=>String(s||'').replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;'); return [`<meta charset="utf-8">`,`<meta name="viewport" content="width=device-width, initial-scale=1">`,`<title>${x(o.title)}</title>`,`<meta name="description" content="${x(o.desc)}">`,o.noindex?`<meta name="robots" content="noindex, nofollow">`:'',o.url&&`<link rel="canonical" href="${x(o.url)}">`,'',
  `<!-- Open Graph -->`,`<meta property="og:type" content="${o.type}">`,`<meta property="og:title" content="${x(o.title)}">`,`<meta property="og:description" content="${x(o.desc)}">`,o.url&&`<meta property="og:url" content="${x(o.url)}">`,o.img&&`<meta property="og:image" content="${x(o.img)}">`,o.site&&`<meta property="og:site_name" content="${x(o.site)}">`,o.lang&&`<meta property="og:locale" content="${x(o.lang)}">`,'',
  `<!-- X / Twitter -->`,`<meta name="twitter:card" content="${o.img?'summary_large_image':'summary'}">`,`<meta name="twitter:title" content="${x(o.title)}">`,`<meta name="twitter:description" content="${x(o.desc)}">`,o.img&&`<meta name="twitter:image" content="${x(o.img)}">`,o.tw&&`<meta name="twitter:site" content="@${x(o.tw.replace('@',''))}">`].filter(v=>v!==false&&v!==undefined&&v!==null).join('\n').replace(/\n{3,}/g,'\n\n'); }''',
 after='<div class="panel" style="margin-top:14px;padding:0;overflow:hidden;max-width:520px"><img id="ogi" style="width:100%;aspect-ratio:1.91;object-fit:cover;background:var(--surface-2);display:block" alt=""><div style="padding:10px 14px"><small class="muted" id="ogu"></small><div style="font-weight:700" id="ogt"></div><small class="muted" id="ogd"></small></div></div><script>(()=>{const u=()=>{const o=T.opts();T.$("#ogi").src=o.img||"";T.$("#ogu").textContent=(o.url||"").replace(/^https?:\\/\\//,"").split("/")[0];T.$("#ogt").textContent=o.title;T.$("#ogd").textContent=o.desc;};document.addEventListener("input",u);setTimeout(u,50);})()</script>', h=300)

e = E('robots')
formgen(e, row(e.sel('def', 'Default for all robots', [('allow', 'Allow all'), ('deny', 'Disallow all')]), e.txt('sitemap', 'Sitemap URL', 'https://example.com/sitemap.xml', 'class="ltr"'), e.num('delay', 'Crawl-delay (seconds, optional)', '')) +
 '<div class="field"><label>' + e.s('o_dis', 'Disallowed paths (one per line)') + '</label><textarea data-opt="dis" class="mono" style="min-height:80px">/admin/\n/private/</textarea></div>' +
 e.chk('ai', 'Block AI crawlers (GPTBot, CCBot, Google-Extended…)'),
 r'''o => { const out=['User-agent: *', o.def==='deny'?'Disallow: /':'Allow: /']; (o.dis||'').split('\n').map(s=>s.trim()).filter(Boolean).forEach(p=>out.push('Disallow: '+p)); if(o.delay>0) out.push('Crawl-delay: '+o.delay);
  if(o.ai) ['GPTBot','ChatGPT-User','CCBot','Google-Extended','anthropic-ai','ClaudeBot','PerplexityBot','Bytespider'].forEach(b=>out.push('','User-agent: '+b,'Disallow: /')); if(o.sitemap) out.push('','Sitemap: '+o.sitemap); return out.join('\n'); }''', h=220)

e = E('walink'); e.en.update({'open': 'Open chat'})
formgen(e, row(e.txt('num', 'Phone number with country code', '+965 5000 0000', 'class="ltr"')) + '<div class="field"><label>' + e.s('o_msg', 'Pre-filled message (optional)') + '</label><textarea data-opt="msg" style="min-height:70px"></textarea></div>',
 r'''o => { const n=(o.num||'').replace(/[^\d]/g,''); if(!n) return ''; const u='https://wa.me/'+n+(o.msg?'?text='+encodeURIComponent(o.msg):''); const a=document.getElementById('open'); if(a) a.href=u; return u; }''',
 after='<a class="btn ghost" id="open" target="_blank" rel="noopener">💬 {{open}}</a>', h=70)

e = E('mailto')
formgen(e, row(e.txt('to', 'To', 'hello@example.com', 'class="ltr"'), e.txt('cc', 'CC', '', 'class="ltr"'), e.txt('bcc', 'BCC', '', 'class="ltr"'), e.txt('subj', 'Subject', 'Hello')) +
 '<div class="field"><label>' + e.s('o_body', 'Body') + '</label><textarea data-opt="body" style="min-height:70px"></textarea></div>',
 r'''o => { if(!o.to) return ''; const q=[['cc',o.cc],['bcc',o.bcc],['subject',o.subj],['body',o.body]].filter(x=>x[1]).map(([k,v])=>k+'='+encodeURIComponent(v)).join('&'); const u='mailto:'+o.to.replace(/\s/g,'')+(q?'?'+q:''); return u+'\n\n<a href="'+u.replace(/"/g,'&quot;')+'">Email us</a>'; }''', h=100)

e = E('ytthumb'); e.en.update({'url': 'YouTube video URL or ID', 'bad': 'Could not find a video ID in this link.', 'note': 'Thumbnails are loaded from YouTube’s image server (i.ytimg.com).'})
e.write('''<div class="panel"><div class="field"><label>{{url}}</label><input type="text" id="u" class="ltr" value="https://www.youtube.com/watch?v=dQw4w9WgXcQ"></div><p class="err" id="err"></p><div class="grid" id="out"></div><p class="muted small">{{note}}</p></div>
<script>
(()=>{ const {$,esc}=T; function run(){ const v=$('#u').value.trim(); const m=v.match(/(?:v=|youtu\\.be\\/|shorts\\/|embed\\/|live\\/)([\\w-]{11})/)||v.match(/^([\\w-]{11})$/); $('#out').innerHTML=''; $('#err').textContent=''; if(!m){ if(v) $('#err').textContent=L.bad; return; }
  const id=m[1]; $('#out').innerHTML=[['maxresdefault','1280×720'],['sddefault','640×480'],['hqdefault','480×360'],['mqdefault','320×180'],['default','120×90']].map(([k,s])=>`<a class="card" style="display:block" href="https://i.ytimg.com/vi/${id}/${k}.jpg" target="_blank" rel="noopener" download><img src="https://i.ytimg.com/vi/${id}/${k}.jpg" style="width:100%;border-radius:8px" loading="lazy" alt=""><p>${s} · ${k}.jpg</p></a>`).join(''); }
$('#u').addEventListener('input',run); run(); })();
</script>''', howto='gen', network=True)

# ---------------- favicon ----------------
e = E('favicon'); e.en.update({'img': 'From image', 'txt': 'From text / emoji', 'text': 'Text (1–2 characters or emoji)', 'shape': 'Shape', 'rounded': 'Rounded square', 'circle': 'Circle', 'square': 'Square', 'zip': 'Download ZIP package', 'ico': 'favicon.ico only', 'code': 'Paste this inside <head>'})
e.write('''<div class="panel"><div class="seg" id="src"><button class="active" data-v="img">{{img}}</button><button data-v="txt">{{txt}}</button></div>
<div id="imgBox"><div class="drop" id="drop"><input type="file"><div class="big">⭐</div><strong>{{ui.drop_file}}</strong><span>PNG, JPG, SVG, WEBP (512×512+)</span></div></div>
<div id="txtBox" style="display:none"><div class="row"><div class="field"><label>{{text}}</label><input type="text" id="t" value="i3" maxlength="3"></div><div class="field"><label>{{ui.background}}</label><input type="color" id="bg" value="#5f7fff"></div><div class="field"><label>{{ui.color}}</label><input type="color" id="fg" value="#ffffff"></div>
<div class="field"><label>{{shape}}</label><select id="shape"><option value="r">{{rounded}}</option><option value="c">{{circle}}</option><option value="s">{{square}}</option></select></div></div></div></div>
<div class="panel" id="out" style="display:none"><div id="pv" style="display:flex;gap:18px;align-items:flex-end;flex-wrap:wrap"></div>
<div class="btns" style="margin-top:16px"><button class="btn" id="dl">⬇ {{zip}}</button><button class="btn ghost" id="dlico">⬇ {{ico}}</button></div>
<div class="field" style="margin-top:16px"><label>{{code}}</label><textarea id="code" class="mono" readonly style="min-height:100px"></textarea></div><button class="btn ghost sm" data-copy="#code">📋 {{ui.copy}}</button></div>
<script>
(()=>{ const {$,$$,dropzone,loadImage,canvasToBlob,zip,download}=T; const SIZES=[16,32,48,180,192,512]; let src=null, mode='img', outs={};
function draw(s){ const c=document.createElement('canvas'); c.width=c.height=s; const x=c.getContext('2d'); x.imageSmoothingQuality='high';
  if(mode==='img'){ const W=src.naturalWidth||512, H=src.naturalHeight||512, m=Math.min(W,H); x.drawImage(src,(W-m)/2,(H-m)/2,m,m,0,0,s,s); }
  else { const sh=$('#shape').value; x.fillStyle=$('#bg').value; x.beginPath(); if(sh==='c') x.arc(s/2,s/2,s/2,0,7); else x.roundRect(0,0,s,s,sh==='r'?s*.22:0); x.fill(); const t=$('#t').value||'i3'; x.fillStyle=$('#fg').value; x.textAlign='center'; x.textBaseline='middle'; let fs=s*(t.length>1?.5:.66);
    const F=()=>x.font=`700 ${fs}px "IBM Plex Sans Arabic",system-ui,"Segoe UI Emoji","Apple Color Emoji",sans-serif`; F(); while(x.measureText(t).width>s*.82&&fs>4){ fs--; F(); } x.fillText(t,s/2,s/2+s*.04); } return c; }
async function ico(list){ const imgs=await Promise.all(list.map(async b=>new Uint8Array(await b.blob.arrayBuffer()))); const n=imgs.length, h=new DataView(new ArrayBuffer(6+16*n)); h.setUint16(2,1,true); h.setUint16(4,n,true); let off=6+16*n;
  imgs.forEach((d,i)=>{ const s=list[i].s, o=6+16*i; h.setUint8(o,s>=256?0:s); h.setUint8(o+1,s>=256?0:s); h.setUint16(o+4,1,true); h.setUint16(o+6,32,true); h.setUint32(o+8,d.length,true); h.setUint32(o+12,off,true); off+=d.length; }); return new Blob([h.buffer,...imgs],{type:'image/x-icon'}); }
async function build(){ if(mode==='img'&&!src) return; outs={}; $('#pv').innerHTML=''; for(const s of SIZES){ outs[s]=await canvasToBlob(draw(s)); const im=new Image(); im.src=URL.createObjectURL(outs[s]); im.style.width=im.style.height=Math.min(s,96)+'px'; const d=document.createElement('div'); d.className='center'; d.append(im); d.insertAdjacentHTML('beforeend',`<div class="muted small">${s}×${s}</div>`); $('#pv').append(d); }
  outs.ico=await ico([16,32,48].map(s=>({s,blob:outs[s]}))); $('#code').value='<link rel="icon" href="/favicon.ico" sizes="any">\\n<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">\\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\\n<link rel="manifest" href="/site.webmanifest">'; $('#out').style.display=''; }
$('#dl').onclick=async()=>{ const man=JSON.stringify({name:'',short_name:'',icons:[{src:'/android-chrome-192x192.png',sizes:'192x192',type:'image/png'},{src:'/android-chrome-512x512.png',sizes:'512x512',type:'image/png'}],theme_color:'#ffffff',background_color:'#ffffff',display:'standalone'},null,2);
  download(await zip([{name:'favicon.ico',data:outs.ico},{name:'favicon-16x16.png',data:outs[16]},{name:'favicon-32x32.png',data:outs[32]},{name:'favicon-48x48.png',data:outs[48]},{name:'apple-touch-icon.png',data:outs[180]},{name:'android-chrome-192x192.png',data:outs[192]},{name:'android-chrome-512x512.png',data:outs[512]},{name:'site.webmanifest',data:man}]),'favicon-in3ctor.zip'); };
$('#dlico').onclick=()=>download(outs.ico,'favicon.ico');
$$('#src button').forEach(b=>b.onclick=()=>{ $$('#src button').forEach(x=>x.classList.remove('active')); b.classList.add('active'); mode=b.dataset.v; $('#imgBox').style.display=mode==='img'?'':'none'; $('#txtBox').style.display=mode==='txt'?'':'none'; if(mode==='txt'||src) build(); else $('#out').style.display='none'; });
['#t','#bg','#fg','#shape'].forEach(s=>$(s).addEventListener('input',build)); dropzone($('#drop'),{accept:'image/*,.svg',onFiles:async f=>{ src=await loadImage(f[0]); build(); }});
if((P.set||{}).mode==='txt') $$('#src button')[1].click(); })();
</script>''', howto='file', accept='image')

# ---------------- image <-> base64 ----------------
e = E('imgb64'); e.en.update({'enc': 'Image → Base64', 'dec': 'Base64 → Image', 'info': '{name} — {size}, Base64 length: {len}', 'paste': 'Paste Base64 or a Data URI', 'bad': 'Not a valid image'})
e.write('''<div class="panel"><div class="seg" id="m"><button class="active" data-v="enc">{{enc}}</button><button data-v="dec">{{dec}}</button></div>
<div id="enc"><div class="drop" id="drop"><input type="file"><div class="big">🧬</div><strong>{{ui.drop_file}}</strong><span>{{ui.local_only}}</span></div>
<div id="eo" style="display:none;margin-top:14px"><p class="muted small" id="ei"></p><div class="seg" id="ef"><button class="active" data-v="uri">Data URI</button><button data-v="raw">Base64</button><button data-v="img">&lt;img&gt;</button><button data-v="css">CSS</button><button data-v="md">Markdown</button></div>
<textarea id="out" class="mono" readonly></textarea><div class="btns"><button class="btn" data-copy="#out">📋 {{ui.copy}}</button></div></div></div>
<div id="dec" style="display:none"><div class="field"><label>{{paste}}</label><textarea id="di" class="mono" placeholder="data:image/png;base64,iVBORw0KGgo..."></textarea></div><div class="preview" id="dpv"></div><div class="btns" style="margin-top:12px"><button class="btn" id="ddl" disabled>⬇ {{ui.download}}</button></div></div></div>
<script>
(()=>{ const {$,$$,dropzone,readAs,fmtBytes,download}=T; let uri='', fmt='uri', blob=null;
const show=()=>{ const raw=uri.split(',')[1]||''; $('#out').value=fmt==='uri'?uri:fmt==='raw'?raw:fmt==='img'?`<img src="${uri}" alt="">`:fmt==='css'?`background-image: url("${uri}");`:`![image](${uri})`; };
dropzone($('#drop'),{accept:'image/*,.svg,.ico',onFiles:async f=>{ uri=await readAs(f[0],'dataURL'); $('#eo').style.display=''; $('#ei').textContent=L.info.replace('{name}',f[0].name).replace('{size}',fmtBytes(f[0].size)).replace('{len}',uri.length.toLocaleString('en')); show(); }});
$$('#ef button').forEach(b=>b.onclick=()=>{ $$('#ef button').forEach(x=>x.classList.remove('active')); b.classList.add('active'); fmt=b.dataset.v; show(); });
const mode=v=>{ $$('#m button').forEach(x=>x.classList.toggle('active',x.dataset.v===v)); $('#enc').style.display=v==='enc'?'':'none'; $('#dec').style.display=v==='dec'?'':'none'; }; $$('#m button').forEach(b=>b.onclick=()=>mode(b.dataset.v));
$('#di').addEventListener('input',async()=>{ let s=$('#di').value.trim().replace(/\\s/g,''); blob=null; $('#ddl').disabled=true; $('#dpv').innerHTML=''; if(!s) return;
  if(!s.startsWith('data:')){ const h=s.slice(0,8), t=h.startsWith('iVBOR')?'png':h.startsWith('/9j/')?'jpeg':h.startsWith('R0lG')?'gif':h.startsWith('UklG')?'webp':h.startsWith('PHN2')||h.startsWith('PD94')?'svg+xml':'png'; s=`data:image/${t};base64,`+s; }
  try{ blob=await (await fetch(s)).blob(); const im=new Image(); im.onload=()=>{ $('#dpv').append(im); $('#ddl').disabled=false; }; im.onerror=()=>$('#dpv').innerHTML='<p class="err">'+L.bad+'</p>'; im.src=s; }catch(e){ $('#dpv').innerHTML='<p class="err">'+L.bad+'</p>'; } });
$('#ddl').onclick=()=>blob&&download(blob,'image.'+(blob.type.split('/')[1]||'png').replace('+xml','').replace('jpeg','jpg')); if((P.set||{}).mode==='dec') mode('dec'); })();
</script>''', howto='file', accept='image')

# ---------------- color picker from image ----------------
e = E('imgcolor'); e.en.update({'hint': 'Click anywhere on the image to pick a color', 'pal': 'Main colors in this image'})
e.write('''<div class="panel"><div class="drop" id="drop"><input type="file"><div class="big">💧</div><strong>{{ui.drop_file}}</strong><span>{{hint}}</span></div>
<div id="box" style="display:none"><div class="preview" style="padding:8px"><canvas id="cv" style="cursor:crosshair;max-width:100%"></canvas></div>
<div style="display:flex;gap:14px;align-items:center;margin-top:14px;flex-wrap:wrap"><div id="sw" style="width:64px;height:64px;border-radius:12px;border:1px solid var(--border)"></div><div class="mono" style="flex:1;min-width:200px"><div>HEX: <b id="hex">-</b></div><div>RGB: <b id="rgb">-</b></div><div>HSL: <b id="hsl">-</b></div></div><button class="btn ghost sm" id="cp">📋 HEX</button></div>
<h3 style="font-size:17px">{{pal}}</h3><div class="swatches" id="pal"></div></div></div>
<script>
(()=>{ const {$,dropzone,loadImage,copy}=T; const cv=$('#cv'), x=cv.getContext('2d',{willReadFrequently:true});
const hex=(r,g,b)=>'#'+[r,g,b].map(v=>v.toString(16).padStart(2,'0')).join('').toUpperCase();
const hsl=(r,g,b)=>{ r/=255;g/=255;b/=255; const M=Math.max(r,g,b),m=Math.min(r,g,b); let h=0,s=0,l=(M+m)/2; if(M!==m){ const d=M-m; s=l>.5?d/(2-M-m):d/(M+m); h=M===r?(g-b)/d+(g<b?6:0):M===g?(b-r)/d+2:(r-g)/d+4; h*=60; } return `hsl(${Math.round(h)}, ${Math.round(s*100)}%, ${Math.round(l*100)}%)`; };
const pick=(r,g,b)=>{ $('#sw').style.background=hex(r,g,b); $('#hex').textContent=hex(r,g,b); $('#rgb').textContent=`rgb(${r}, ${g}, ${b})`; $('#hsl').textContent=hsl(r,g,b); };
function palette(){ const s=document.createElement('canvas'), k=s.getContext('2d'); s.width=s.height=80; k.drawImage(cv,0,0,80,80); const d=k.getImageData(0,0,80,80).data, B={};
  for(let i=0;i<d.length;i+=4){ if(d[i+3]<128) continue; const key=(d[i]>>4)+','+(d[i+1]>>4)+','+(d[i+2]>>4), b=B[key]||(B[key]={n:0,r:0,g:0,b:0}); b.n++; b.r+=d[i]; b.g+=d[i+1]; b.b+=d[i+2]; }
  const all=Object.values(B).sort((a,b)=>b.n-a.n).map(b=>[b.r/b.n|0,b.g/b.n|0,b.b/b.n|0]), out=[]; for(const c of all){ if(out.every(o=>Math.hypot(o[0]-c[0],o[1]-c[1],o[2]-c[2])>48)) out.push(c); if(out.length>=8) break; }
  $('#pal').innerHTML=out.map(c=>`<button class="swatch" data-h="${hex(...c)}"><span style="background:${hex(...c)}"></span><small>${hex(...c)}</small></button>`).join(''); $('#pal').querySelectorAll('button').forEach(b=>b.onclick=()=>copy(b.dataset.h)); }
dropzone($('#drop'),{accept:'image/*',onFiles:async f=>{ const img=await loadImage(f[0]); const r=Math.min(1,1600/Math.max(img.naturalWidth,img.naturalHeight)); cv.width=img.naturalWidth*r; cv.height=img.naturalHeight*r; x.drawImage(img,0,0,cv.width,cv.height); $('#box').style.display=''; palette(); const d=x.getImageData(cv.width/2|0,cv.height/2|0,1,1).data; pick(d[0],d[1],d[2]); }});
const at=e=>{ const b=cv.getBoundingClientRect(); return x.getImageData(Math.floor((e.clientX-b.left)*cv.width/b.width),Math.floor((e.clientY-b.top)*cv.height/b.height),1,1).data; };
cv.addEventListener('click',e=>{ const d=at(e); pick(d[0],d[1],d[2]); copy($('#hex').textContent); }); cv.addEventListener('pointermove',e=>{ if(e.buttons){ const d=at(e); pick(d[0],d[1],d[2]); } }); $('#cp').onclick=()=>copy($('#hex').textContent); })();
</script>''', howto='file', accept='image')

# ---------------- merge images / collage ----------------
e = E('mergeimg'); e.en.update({'h': '↔ Horizontal', 'v': '↕ Vertical', 'g': '▦ Grid', 'cols': 'Columns', 'gap': 'Gap (px)', 'same': 'Equalize sizes'})
e.write('''<div class="panel"><div class="drop" id="drop"><input type="file"><div class="big">🧩</div><strong>{{ui.drop_files}}</strong><span>{{ui.multi_ok}}</span></div><ul class="files" id="list"></ul></div>
<div class="panel" id="set" style="display:none"><div class="seg" id="dir"><button class="active" data-v="h">{{h}}</button><button data-v="v">{{v}}</button><button data-v="g">{{g}}</button></div>
<div class="row"><div class="field" id="colsF" style="display:none"><label>{{cols}}</label><input type="number" id="cols" value="2" min="1" max="10"></div><div class="field"><label>{{gap}}</label><input type="number" id="gap" value="10" min="0"></div><div class="field"><label>{{ui.background}}</label><input type="color" id="bg" value="#ffffff"></div>
<div class="field"><label>{{ui.format}}</label><select id="fmt"><option value="image/jpeg">JPG</option><option value="image/png">PNG</option><option value="image/webp">WEBP</option></select></div></div>
<label class="check" style="margin-bottom:12px"><input type="checkbox" id="same" checked> {{same}}</label><div class="preview" id="pv"></div><div class="btns" style="margin-top:14px"><button class="btn" id="dl">⬇ {{ui.download}}</button></div></div>
<script>
(()=>{ const {$,$$,dropzone,loadImage,canvasToBlob,download,extFor}=T; let imgs=[], dir=(P.set||{}).dir||'h', last=null;
function list(){ $('#list').innerHTML=''; imgs.forEach((im,i)=>{ const li=document.createElement('li'); li.innerHTML=`<img src="${im.src}" alt=""><span class="name">${i+1}</span><span class="meta">${im.naturalWidth}×${im.naturalHeight}</span><button class="rm" data-a="up">▲</button><button class="rm" data-a="dn">▼</button><button class="rm" data-a="x">✕</button>`;
  li.querySelectorAll('button').forEach(b=>b.onclick=()=>{ const a=b.dataset.a; if(a==='x') imgs.splice(i,1); else { const j=a==='up'?i-1:i+1; if(j>=0&&j<imgs.length) [imgs[i],imgs[j]]=[imgs[j],imgs[i]]; } list(); }); $('#list').append(li); }); $('#set').style.display=imgs.length?'':'none'; draw(); }
function draw(){ if(!imgs.length) return; const gap=+$('#gap').value||0, same=$('#same').checked; let c=document.createElement('canvas'), x;
  if(dir==='g'){ const cols=Math.max(1,+$('#cols').value||2), cell=Math.min(...imgs.map(i=>Math.min(i.naturalWidth,i.naturalHeight)),1200), rows=Math.ceil(imgs.length/cols); c.width=cols*cell+(cols+1)*gap; c.height=rows*cell+(rows+1)*gap; x=c.getContext('2d'); x.fillStyle=$('#bg').value; x.fillRect(0,0,c.width,c.height);
    imgs.forEach((im,i)=>{ const W=im.naturalWidth,H=im.naturalHeight,m=Math.min(W,H); x.drawImage(im,(W-m)/2,(H-m)/2,m,m,gap+(i%cols)*(cell+gap),gap+Math.floor(i/cols)*(cell+gap),cell,cell); }); }
  else { const H=dir==='h', ref=H?Math.min(...imgs.map(i=>i.naturalHeight)):Math.min(...imgs.map(i=>i.naturalWidth)); const dims=imgs.map(i=>same?(H?[i.naturalWidth*ref/i.naturalHeight,ref]:[ref,i.naturalHeight*ref/i.naturalWidth]):[i.naturalWidth,i.naturalHeight]);
    c.width=H?dims.reduce((a,d)=>a+d[0],0)+gap*(imgs.length+1):Math.max(...dims.map(d=>d[0]))+2*gap; c.height=H?Math.max(...dims.map(d=>d[1]))+2*gap:dims.reduce((a,d)=>a+d[1],0)+gap*(imgs.length+1); x=c.getContext('2d'); x.fillStyle=$('#bg').value; x.fillRect(0,0,c.width,c.height); let p=gap;
    imgs.forEach((im,i)=>{ const [w,h]=dims[i]; if(H){ x.drawImage(im,p,gap+(c.height-2*gap-h)/2,w,h); p+=w+gap; } else { x.drawImage(im,gap+(c.width-2*gap-w)/2,p,w,h); p+=h+gap; } }); }
  last=c; c.className='full'; $('#pv').innerHTML=''; $('#pv').append(c); }
dropzone($('#drop'),{accept:'image/*',multiple:true,onFiles:async fs=>{ for(const f of fs) imgs.push(await loadImage(f)); list(); }});
const setDir=v=>{ dir=v; $$('#dir button').forEach(x=>x.classList.toggle('active',x.dataset.v===v)); $('#colsF').style.display=v==='g'?'':'none'; draw(); }; $$('#dir button').forEach(b=>b.onclick=()=>setDir(b.dataset.v)); setDir(dir);
['#gap','#bg','#same','#cols'].forEach(s=>$(s).addEventListener('input',draw)); $('#dl').onclick=async()=>{ const t=$('#fmt').value; download(await canvasToBlob(last,t,.92),'merged-in3ctor.'+extFor(t)); }; })();
</script>''', howto='file', accept='image')

# ---------------- placeholder image ----------------
e = E('placeholder')
e.write('''<div class="panel">''' + row(e.num('w', 'Width', 1200), e.num('h', 'Height', 630), e.color('bg', 'Background', '#e4dfd4'), e.color('fg', 'Text color', '#6b665c'), e.txt('t', 'Text (empty = size)', ''),
 e.sel('fmt', 'Format', [('image/png', '=PNG'), ('image/jpeg', '=JPG'), ('image/webp', '=WEBP'), ('svg', '=SVG')])) + '''
<div class="preview"><canvas id="cv" class="full"></canvas></div><div class="btns" style="margin-top:12px"><button class="btn" id="dl">⬇ {{ui.download}}</button></div></div>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets,download,canvasToBlob,extFor}=T; const cv=$('#cv');
function run(){ const o=opts(), w=Math.min(8000,Math.max(1,o.w|0)), h=Math.min(8000,Math.max(1,o.h|0)); cv.width=w; cv.height=h; const x=cv.getContext('2d'); x.fillStyle=o.bg; x.fillRect(0,0,w,h); const t=o.t||`${w} × ${h}`; let fs=Math.min(w,h)/5; x.font=`700 ${fs}px "IBM Plex Sans Arabic",sans-serif`; while(x.measureText(t).width>w*.85&&fs>6){ fs--; x.font=`700 ${fs}px "IBM Plex Sans Arabic",sans-serif`; } x.fillStyle=o.fg; x.textAlign='center'; x.textBaseline='middle'; x.fillText(t,w/2,h/2); }
$('#dl').onclick=async()=>{ const o=opts(); if(o.fmt==='svg'){ const t=(o.t||`${o.w} × ${o.h}`).replace(/[<&]/g,''); download(new Blob([`<svg xmlns="http://www.w3.org/2000/svg" width="${o.w}" height="${o.h}"><rect width="100%" height="100%" fill="${o.bg}"/><text x="50%" y="50%" fill="${o.fg}" font-family="sans-serif" font-weight="700" font-size="${Math.min(o.w,o.h)/6}" text-anchor="middle" dominant-baseline="middle">${t}</text></svg>`],{type:'image/svg+xml'}),`placeholder-${o.w}x${o.h}.svg`); return; }
  download(await canvasToBlob(cv,o.fmt,.92),`placeholder-${o.w}x${o.h}.${extFor(o.fmt)}`); }; applyPresets(); bindOpts(run); run(); })();
</script>''', howto='gen')

# ---------------- image compare ----------------
e = E('imgcompare'); e.en.update({'a': 'Before (image A)', 'b': 'After (image B)', 'diff': 'Show differences'})
e.write('''<div class="panel"><div class="row"><div class="drop" id="da"><input type="file"><div class="big">🅰️</div><strong>{{a}}</strong></div><div class="drop" id="db"><input type="file"><div class="big">🅱️</div><strong>{{b}}</strong></div></div></div>
<div class="panel" id="cmp" style="display:none"><label class="check"><input type="checkbox" id="df"> {{diff}}</label><div style="position:relative;margin-top:10px;overflow:hidden;border-radius:12px" id="wrap"><canvas id="ca" class="full" style="display:block"></canvas><canvas id="cb" style="position:absolute;inset:0;width:100%;height:100%;clip-path:inset(0 0 0 50%)"></canvas><div id="ln" style="position:absolute;top:0;bottom:0;left:50%;width:3px;background:#fff;box-shadow:0 0 4px #000"></div></div>
<input type="range" id="sl" min="0" max="100" value="50" style="margin-top:10px"><p class="muted small center" id="info"></p></div>
<script>
(()=>{ const {$,dropzone,loadImage}=T; let A=null,B=null;
function draw(){ if(!A||!B) return; $('#cmp').style.display=''; const w=A.naturalWidth, h=A.naturalHeight; const ca=$('#ca'), cb=$('#cb'); ca.width=cb.width=w; ca.height=cb.height=h; const xa=ca.getContext('2d',{willReadFrequently:true}), xb=cb.getContext('2d',{willReadFrequently:true}); xa.drawImage(A,0,0); xb.drawImage(B,0,0,w,h);
  if($('#df').checked){ const da=xa.getImageData(0,0,w,h), db=xb.getImageData(0,0,w,h); let n=0; for(let i=0;i<da.data.length;i+=4){ const d=Math.abs(da.data[i]-db.data[i])+Math.abs(da.data[i+1]-db.data[i+1])+Math.abs(da.data[i+2]-db.data[i+2]); if(d>30){ n++; db.data[i]=255; db.data[i+1]=0; db.data[i+2]=80; } else { const g=(db.data[i]+db.data[i+1]+db.data[i+2])/3*0.4+150; db.data[i]=db.data[i+1]=db.data[i+2]=g; } } xb.putImageData(db,0,0); $('#info').textContent=(n/(w*h)*100).toFixed(2)+'%'; } else $('#info').textContent=''; slide(); }
const slide=()=>{ const v=$('#sl').value; $('#cb').style.clipPath=`inset(0 0 0 ${v}%)`; $('#ln').style.left=v+'%'; };
dropzone($('#da'),{accept:'image/*',onFiles:async f=>{ A=await loadImage(f[0]); draw(); }}); dropzone($('#db'),{accept:'image/*',onFiles:async f=>{ B=await loadImage(f[0]); draw(); }}); $('#sl').oninput=slide; $('#df').onchange=draw; })();
</script>''', howto='file', accept='image')

# ---------------- image info / EXIF viewer ----------------
e = E('exifview'); e.en.update({'none': 'No EXIF metadata found.', 'map': 'Open location in map', 'basic': 'File info'})
e.write('''<div class="panel"><div class="drop" id="drop"><input type="file"><div class="big">🔎</div><strong>{{ui.drop_file}}</strong><span>JPG, PNG, WEBP, HEIC</span></div><div id="out"></div></div>
<script>
(()=>{ const {$,dropzone,loadImage,fmtBytes,esc}=T;
const TAGS={0x010F:'Make',0x0110:'Model',0x0112:'Orientation',0x0131:'Software',0x0132:'DateTime',0x013B:'Artist',0x8298:'Copyright',0x829A:'ExposureTime',0x829D:'FNumber',0x8827:'ISO',0x9003:'DateTimeOriginal',0x9209:'Flash',0x920A:'FocalLength',0xA002:'PixelXDimension',0xA003:'PixelYDimension',0xA405:'FocalLength35mm',0xA434:'LensModel',0x8822:'ExposureProgram',0x9207:'MeteringMode',0xA403:'WhiteBalance'};
function exif(buf){ const v=new DataView(buf); if(v.getUint16(0)!==0xFFD8) return null; let o=2; while(o<v.byteLength){ const m=v.getUint16(o); if(m===0xFFE1 && v.getUint32(o+4)===0x45786966){ return parse(v,o+10); } if((m&0xFF00)!==0xFF00) break; o+=2+v.getUint16(o+2); } return null; }
function parse(v,s){ const le=v.getUint16(s)===0x4949, u16=o=>v.getUint16(s+o,le), u32=o=>v.getUint32(s+o,le), out={}, gps={};
  const val=(t,c,o)=>{ const sz=[0,1,1,2,4,8,1,1,2,4,8][t]*c; const p=sz>4?u32(o):o; if(t===2){ let r=''; for(let i=0;i<c-1;i++) r+=String.fromCharCode(v.getUint8(s+p+i)); return r.trim(); } if(t===3) return u16(p); if(t===4) return u32(p); if(t===5||t===10){ const a=[]; for(let i=0;i<c;i++){ const n=t===5?u32(p+i*8):v.getInt32(s+p+i*8,le), d=t===5?u32(p+i*8+4):v.getInt32(s+p+i*8+4,le); a.push(d?n/d:0); } return c===1?a[0]:a; } return null; };
  const ifd=(o,tgt,isG)=>{ const n=u16(o); for(let i=0;i<n;i++){ const e=o+2+i*12, tag=u16(e), t=u16(e+2), c=u32(e+4); if(tag===0x8769) ifd(u32(e+8),out); else if(tag===0x8825) ifd(u32(e+8),gps,true); else { const x=val(t,c,e+8); if(isG) tgt[tag]=x; else if(TAGS[tag]) tgt[TAGS[tag]]=x; } } };
  ifd(u32(4),out); if(gps[2]&&gps[4]){ const d=a=>a[0]+a[1]/60+a[2]/3600; out.GPSLatitude=(gps[1]==='S'?-1:1)*d(gps[2]); out.GPSLongitude=(gps[3]==='W'?-1:1)*d(gps[4]); } if(out.ExposureTime&&out.ExposureTime<1) out.ExposureTime='1/'+Math.round(1/out.ExposureTime); if(out.FNumber) out.FNumber='f/'+(+out.FNumber).toFixed(1); return out; }
dropzone($('#drop'),{accept:'image/*',onFiles:async f=>{ const file=f[0]; let img=null; try{ img=await loadImage(file); }catch(e){} const ex=exif(await file.arrayBuffer());
  const rows=[['Name',file.name],['Type',file.type],['Size',fmtBytes(file.size)],['Dimensions',img?img.naturalWidth+' × '+img.naturalHeight:'—'],['Last modified',new Date(file.lastModified).toLocaleString()]];
  let h='<h3>'+L.basic+'</h3><table class="tbl">'+rows.map(r=>`<tr><td>${r[0]}</td><td><b>${esc(r[1])}</b></td></tr>`).join('')+'</table><h3>EXIF</h3>';
  if(ex&&Object.keys(ex).length){ h+='<table class="tbl">'+Object.entries(ex).map(([k,v])=>`<tr><td>${k}</td><td><b>${esc(Array.isArray(v)?v.map(x=>+x.toFixed?.(4)||x).join(', '):typeof v==='number'?+v.toFixed(6):v)}</b></td></tr>`).join('')+'</table>'; if(ex.GPSLatitude) h+=`<p><a class="btn ghost" target="_blank" rel="noopener" href="https://www.openstreetmap.org/?mlat=${ex.GPSLatitude}&mlon=${ex.GPSLongitude}#map=15/${ex.GPSLatitude}/${ex.GPSLongitude}">📍 ${L.map}</a></p>`; }
  else h+='<p class="muted">'+L.none+'</p>'; $('#out').innerHTML=h; }}); })();
</script>''', howto='file', accept='image')

# ---------------- HTTP status codes reference ----------------
codes = [(100,'Continue'),(101,'Switching Protocols'),(200,'OK'),(201,'Created'),(202,'Accepted'),(204,'No Content'),(206,'Partial Content'),(301,'Moved Permanently'),(302,'Found'),(303,'See Other'),(304,'Not Modified'),(307,'Temporary Redirect'),(308,'Permanent Redirect'),
         (400,'Bad Request'),(401,'Unauthorized'),(402,'Payment Required'),(403,'Forbidden'),(404,'Not Found'),(405,'Method Not Allowed'),(406,'Not Acceptable'),(408,'Request Timeout'),(409,'Conflict'),(410,'Gone'),(411,'Length Required'),(413,'Content Too Large'),(414,'URI Too Long'),(415,'Unsupported Media Type'),(418,"I'm a teapot"),(422,'Unprocessable Content'),(425,'Too Early'),(426,'Upgrade Required'),(429,'Too Many Requests'),(431,'Request Header Fields Too Large'),(451,'Unavailable For Legal Reasons'),
         (500,'Internal Server Error'),(501,'Not Implemented'),(502,'Bad Gateway'),(503,'Service Unavailable'),(504,'Gateway Timeout'),(505,'HTTP Version Not Supported'),(511,'Network Authentication Required')]
e = E('httpstatus'); e.en.update({'search': 'Search by code or name', '1': 'Informational', '2': 'Success', '3': 'Redirection', '4': 'Client error', '5': 'Server error'})
import json as _j
e.write('''<div class="panel"><input type="search" id="q" placeholder="{{search}}"><table class="tbl" id="t" style="margin-top:12px"></table></div>
<script>(()=>{ const {$,esc}=T; const C=''' + _j.dumps(codes) + '''; const col={1:'#4cc9f0',2:'#13865b',3:'#e08a1e',4:'#c4372b',5:'#7b2cbf'};
function run(){ const q=$('#q').value.toLowerCase(); $('#t').innerHTML=C.filter(([c,n])=>!q||String(c).includes(q)||n.toLowerCase().includes(q)).map(([c,n])=>{ const g=String(c)[0]; return `<tr><td><b class="mono" style="color:${col[g]}">${c}</b></td><td>${esc(n)}</td><td class="muted small">${L[g]}</td></tr>`; }).join(''); }
$('#q').addEventListener('input',run); run(); })();</script>''', howto='text')

# ---------------- ASCII table ----------------
e = E('asciitable'); e.en['search'] = 'Search'
e.write('''<div class="panel"><input type="search" id="q" placeholder="{{search}}"><table class="tbl mono small" id="t" style="margin-top:12px"></table></div>
<script>(()=>{ const {$,esc}=T; const N=['NUL','SOH','STX','ETX','EOT','ENQ','ACK','BEL','BS','TAB','LF','VT','FF','CR','SO','SI','DLE','DC1','DC2','DC3','DC4','NAK','SYN','ETB','CAN','EM','SUB','ESC','FS','GS','RS','US','Space'];
function run(){ const q=$('#q').value.toLowerCase(); let h='<tr><th>Dec</th><th>Hex</th><th>Oct</th><th>Bin</th><th>Char</th><th>HTML</th></tr>'; for(let i=0;i<128;i++){ const ch=i<33?N[i]:i===127?'DEL':String.fromCharCode(i); if(q&&!(String(i)===q||ch.toLowerCase()===q||i.toString(16)===q||ch.toLowerCase().includes(q)&&q.length>1)) continue;
  h+=`<tr><td>${i}</td><td>${i.toString(16).toUpperCase().padStart(2,'0')}</td><td>${i.toString(8).padStart(3,'0')}</td><td>${i.toString(2).padStart(8,'0')}</td><td><b>${esc(ch)}</b></td><td>&amp;#${i};</td></tr>`; } $('#t').innerHTML=h; }
$('#q').addEventListener('input',run); run(); })();</script>''', howto='text')

# ---------------- user agent parser ----------------
e = E('uaparse'); e.en.update({'browser': 'Browser', 'engine': 'Engine', 'os': 'Operating system', 'device': 'Device type', 'bot': 'Bot / crawler', 'mobile': 'Mobile', 'tablet': 'Tablet', 'desktop': 'Desktop'})
ttool(e, r'''(s,o) => { const ua=s.trim()||navigator.userAgent; const t=(re)=>(ua.match(re)||[])[1]||'';
  const br=/Edg\//.test(ua)?'Edge '+t(/Edg\/([\d.]+)/):/OPR\//.test(ua)?'Opera '+t(/OPR\/([\d.]+)/):/SamsungBrowser/.test(ua)?'Samsung Internet '+t(/SamsungBrowser\/([\d.]+)/):/Firefox\//.test(ua)?'Firefox '+t(/Firefox\/([\d.]+)/):/CriOS/.test(ua)?'Chrome iOS '+t(/CriOS\/([\d.]+)/):/Chrome\//.test(ua)?'Chrome '+t(/Chrome\/([\d.]+)/):/Safari\//.test(ua)?'Safari '+t(/Version\/([\d.]+)/):'—';
  const eng=/Gecko\/\d/.test(ua)&&/Firefox/.test(ua)?'Gecko':/AppleWebKit/.test(ua)?(/Chrome|Edg|OPR/.test(ua)?'Blink':'WebKit'):/Trident/.test(ua)?'Trident':'—';
  const os=/Windows NT 10/.test(ua)?'Windows 10/11':/Windows NT 6\.3/.test(ua)?'Windows 8.1':/Windows NT 6\.1/.test(ua)?'Windows 7':/Android/.test(ua)?'Android '+t(/Android ([\d.]+)/):/iPhone|iPad|iPod/.test(ua)?'iOS '+t(/OS ([\d_]+)/).replace(/_/g,'.'):/Mac OS X/.test(ua)?'macOS '+t(/Mac OS X ([\d_.]+)/).replace(/_/g,'.'):/CrOS/.test(ua)?'ChromeOS':/Linux/.test(ua)?'Linux':'—';
  const dev=/iPad|Tablet/.test(ua)||(/Android/.test(ua)&&!/Mobile/.test(ua))?L.tablet:/Mobi|iPhone|Android/.test(ua)?L.mobile:L.desktop; const bot=/bot|crawl|spider|slurp|facebookexternalhit|curl|wget|python|headless/i.test(ua);
  return [[L.browser,br],[L.engine,eng],[L.os,os],[L.device,dev],[L.bot,bot?UI.yes:UI.no],['UA',ua]].map(r=>r[0]+': '+r[1]).join('\n'); }''', ph='Mozilla/5.0 …', mono=True)
print('util3 ok')
