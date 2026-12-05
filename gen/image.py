"""Batch image engines: drop images -> options -> live preview of first -> process all -> download / zip."""
from common import E, row, show

TPL = '''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">🖼️</div><strong>{{{{ui.drop_files}}}}</strong><span>{accept_label} · {{{{ui.multi_ok}}}}</span></div>
  <ul class="files" id="list"></ul>
</div>
<div class="panel" id="settings" style="display:none">
{opts}
  <div class="preview" id="pv" style="margin-top:6px"><span class="muted">{{{{ui.preview}}}}</span></div>
  <p class="muted small center" id="pvinfo" style="margin:8px 0 0"></p>
  <div class="btns" style="margin-top:14px"><button class="btn" id="go">{action}</button><button class="btn ghost" id="reset">{{{{ui.start_over}}}}</button></div>
</div>
<div class="panel" id="results" style="display:none">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap"><strong>{{{{ui.results}}}}</strong><button class="btn" id="all">⬇ {{{{ui.download_all}}}}</button></div>
  <ul class="files" id="res"></ul>
</div>
<script>
(()=>{{ const {{$,$$,dropzone,loadImage,canvasToBlob,fmtBytes,extFor,baseName,resultList,toast,opts,bindOpts,applyPresets}} = T;
let files = [];
const R = resultList($('#res'), $('#all'), (P.slug||'images')+'-in3ctor.zip');
const mk = (w,h) => {{ const c=document.createElement('canvas'); c.width=Math.max(1,Math.round(w)); c.height=Math.max(1,Math.round(h)); return c; }};
const outType=(o,f)=>{{ const t=o.fmt&&o.fmt!=='keep'?o.fmt:f.type; return ['image/jpeg','image/png','image/webp'].includes(t)?t:'image/png'; }};
const fillBg=(ctx,c,t,bg='#ffffff')=>{{ if(t==='image/jpeg'){{ ctx.fillStyle=bg; ctx.fillRect(0,0,c.width,c.height); }} }};
const encode = async r => r.blob || await canvasToBlob(r.canvas, r.type, r.q);
const process = {fn};
function render(){{ $('#list').innerHTML=''; files.forEach((f,i) => {{ const li=document.createElement('li');
  li.innerHTML='<img alt=""><span class="name"></span><span class="meta"></span><button class="rm" title="'+UI.remove+'">✕</button>';
  li.querySelector('img').src=f.url; li.querySelector('.name').textContent=f.file.name; li.querySelector('.meta').textContent=f.img.naturalWidth+'×'+f.img.naturalHeight+' · '+fmtBytes(f.file.size);
  li.querySelector('.rm').onclick=()=>{{ files.splice(i,1); render(); }}; $('#list').appendChild(li); }});
  $('#settings').style.display = files.length ? '' : 'none'; preview(); }}
let pvT, pvN=0;
function preview(){{ clearTimeout(pvT); pvT=setTimeout(async () => {{ if(!files.length) return; const o=opts(), my=++pvN;
  try{{ const r = await process(files[0].img, o, files[0].file); if(my!==pvN) return; const pv=$('#pv'); pv.innerHTML=''; r.canvas.classList.add('full'); pv.appendChild(r.canvas);
    const b = await encode(r); if(my!==pvN) return; $('#pvinfo').textContent = r.canvas.width+'×'+r.canvas.height+' · '+fmtBytes(b.size)+(files.length>1?' — '+UI.first_preview:''); }}
  catch(e){{ $('#pvinfo').textContent='⚠️ '+e.message; }} }}, 150); }}
dropzone($('#drop'), {{ accept:'{accept}', multiple:true, onFiles: async fs => {{
  for(const f of fs){{ try{{ const img=await loadImage(f); files.push({{file:f, img, url:img.src}}); }}catch(e){{ toast(UI.cant_open+' '+f.name); }} }} render(); }} }});
applyPresets(); bindOpts(preview);
$('#reset').onclick = () => {{ files=[]; R.clear(); $('#results').style.display='none'; render(); }};
$('#go').onclick = async () => {{ const o=opts(); R.clear(); $('#go').disabled=true; $('#results').style.display='';
  for(const f of files){{ try{{ const r=await process(f.img,o,f.file); const b=await encode(r);
    const name = (r.name || baseName(f.file.name)+'{suffix}') + '.' + (r.ext || extFor(b.type));
    const diff = Math.round((1-b.size/f.file.size)*100);
    R.add(name, b, r.canvas.width+'×'+r.canvas.height+' · '+fmtBytes(b.size)+({show_saving} ? ' <b class="'+(diff>0?'ok':'err')+'">'+(diff>0?'−'+diff:'+'+(-diff))+'%</b>' : '')); }}
  catch(e){{ toast(f.file.name+': '+e.message); }} }}
  $('#go').disabled=false; $('#results').scrollIntoView({{behavior:'smooth',block:'start'}}); }};
opts();
}})();
</script>
'''

def tool(e, fn, opts, action, suffix='-in3ctor', accept='image/*', accept_label='=JPG, PNG, WEBP, GIF, BMP, SVG, AVIF', show_saving=False, kinds='image'):
    body = TPL.format(fn=fn.strip(), opts=opts, action=e.s('action', action), suffix=suffix, accept=accept,
                      accept_label=e.s('accept', accept_label), show_saving='true' if show_saving else 'false')
    e.write(body, howto='file', accept=kinds)

def FMT(e, keep='Same as original'):
    return e.sel('fmt', 'Output format', [('keep', keep), ('image/jpeg', '=JPG'), ('image/png', '=PNG'), ('image/webp', '=WEBP')])

# ---- compress (quality or target size)
e = E('compress'); e.en['tgt_fail'] = 'Could not reach the target size; smallest result shown.'
tool(e, r'''
async (img,o,f) => { let w=img.naturalWidth, h=img.naturalHeight; if(o.maxw>0 && w>o.maxw){ h=h*o.maxw/w; w=o.maxw; }
  let t=outType(o,f); if(t==='image/png' && o.fmt==='keep') t='image/webp';
  const draw=(W,H)=>{ const c=mk(W,H), ctx=c.getContext('2d'); fillBg(ctx,c,t); ctx.imageSmoothingQuality='high'; ctx.drawImage(img,0,0,c.width,c.height); return c; };
  let c=draw(w,h);
  if(o.mode==='target'){ const tgt=(o.kb||100)*1024; if(t==='image/png') t='image/webp'; let best=null;
    for(let pass=0; pass<6; pass++){ let lo=0.05, hi=0.95;
      for(let i=0;i<8;i++){ const q=(lo+hi)/2, b=await canvasToBlob(c,t,q); if(b.size<=tgt){ best={b,q,c}; lo=q; } else hi=q; }
      if(best && best.c===c) break; c=draw(c.width*0.8, c.height*0.8); }
    if(!best){ const b=await canvasToBlob(c,t,0.05); T.toast(L.tgt_fail); return {canvas:c, blob:b}; }
    return {canvas:best.c, blob:best.b}; }
  return {canvas:c, type:t, q:o.q/100}; }''',
  e.seg('mode', [('quality', 'By quality'), ('target', 'To a target file size')]) +
  show('mode=quality', e.rng('q', 'Quality', 10, 100, 75, 1, '%')) +
  show('mode=target', row(e.num('kb', 'Target size (KB)', 100, 'min="5"'))) +
  row(FMT(e, 'Auto (best compression)'), e.num('maxw', 'Max width in px (optional)', '', 'placeholder="1920"')),
  '🗜️ Compress', suffix='-compressed', show_saving=True)

# ---- convert
e = E('convert')
tool(e, r'''
async (img,o,f) => { const s=o.scale||1, c=mk((img.naturalWidth||512)*s,(img.naturalHeight||512)*s), ctx=c.getContext('2d');
  if(o.fmt==='image/jpeg' || o.fmt==='image/bmp'){ ctx.fillStyle=o.bg; ctx.fillRect(0,0,c.width,c.height); } ctx.drawImage(img,0,0,c.width,c.height);
  if(o.fmt==='image/bmp') return {canvas:c, blob:bmp(c)};
  if(o.fmt==='image/x-icon') return {canvas:c, blob:await ico(c), ext:'ico'};
  return {canvas:c, type:o.fmt, q:o.q/100}; }
function bmp(c){ const w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data,rs=(w*3+3)&~3,sz=54+rs*h,b=new DataView(new ArrayBuffer(sz));
  b.setUint16(0,0x424D); b.setUint32(2,sz,true); b.setUint32(10,54,true); b.setUint32(14,40,true); b.setInt32(18,w,true); b.setInt32(22,h,true); b.setUint16(26,1,true); b.setUint16(28,24,true); b.setUint32(34,rs*h,true);
  for(let y=0;y<h;y++) for(let x=0;x<w;x++){ const i=((h-1-y)*w+x)*4, o2=54+y*rs+x*3; b.setUint8(o2,d[i+2]); b.setUint8(o2+1,d[i+1]); b.setUint8(o2+2,d[i]); }
  return new Blob([b.buffer],{type:'image/bmp'}); }
async function ico(c){ const s=Math.min(256,Math.max(c.width,c.height)); const k=mk(s,s); const r=Math.min(s/c.width,s/c.height); k.getContext('2d').drawImage(c,(s-c.width*r)/2,(s-c.height*r)/2,c.width*r,c.height*r);
  const png=new Uint8Array(await (await canvasToBlob(k,'image/png')).arrayBuffer()); const h=new DataView(new ArrayBuffer(22)); h.setUint16(2,1,true); h.setUint16(4,1,true); h.setUint8(6,s>=256?0:s); h.setUint8(7,s>=256?0:s); h.setUint16(10,1,true); h.setUint16(12,32,true); h.setUint32(14,png.length,true); h.setUint32(18,22,true);
  return new Blob([h.buffer,png],{type:'image/x-icon'}); }
''',
  e.seg('fmt', [('image/jpeg', '=JPG'), ('image/png', '=PNG'), ('image/webp', '=WEBP'), ('image/bmp', '=BMP'), ('image/x-icon', '=ICO')]) +
  row(e.rng('q', 'Quality (JPG/WEBP)', 10, 100, 92, 1, '%'), e.color('bg', 'Background for transparent areas', '#ffffff'), e.num('scale', 'Scale (useful for SVG)', 1, 'min="0.1" max="10" step="0.5"')),
  '🔄 Convert', suffix='', accept='image/*,.svg,.ico,.bmp,.avif')

# ---- resize
e = E('resize')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight; let w,h;
  if(o.mode==='pct'){ w=W*o.pct/100; h=H*o.pct/100; }
  else if(o.mode==='print'){ const k=o.u==='cm'?o.dpi/2.54:o.u==='mm'?o.dpi/25.4:o.dpi; w=(o.pw||0)*k; h=(o.ph||0)*k; if(w&&!h) h=H*w/W; if(h&&!w) w=W*h/H; }
  else { w=o.w||0; h=o.h||0; if(o.keep){ if(w&&!h) h=H*w/W; else if(h&&!w) w=W*h/H; else if(w&&h){ const r=Math.min(w/W,h/H); w=W*r; h=H*r; } } if(!w) w=W; if(!h) h=H; }
  const c=mk(w,h), ctx=c.getContext('2d'); ctx.imageSmoothingQuality='high'; const t=outType(o,f); fillBg(ctx,c,t);
  if(o.mode==='px' && !o.keep && o.fit==='cover' && o.w && o.h){ const r=Math.max(c.width/W,c.height/H); ctx.drawImage(img,(c.width-W*r)/2,(c.height-H*r)/2,W*r,H*r); }
  else ctx.drawImage(img,0,0,c.width,c.height);
  return {canvas:c,type:t,q:.92}; }''',
  e.seg('mode', [('px', 'Pixels'), ('pct', 'Percentage'), ('print', 'Print size (cm / inch)')]) +
  show('mode=px', row(e.num('w', 'Width (px)', 1080), e.num('h', 'Height (px)', '', 'placeholder="auto"')) + e.chk('keep', 'Keep aspect ratio', True) + ' ' +
       e.sel('fit', 'If ratio is not kept', [('stretch', 'Stretch'), ('cover', 'Crop to fill')])) +
  show('mode=pct', e.rng('pct', 'Percentage', 5, 400, 50, 5, '%')) +
  show('mode=print', row(e.num('pw', 'Width', 10), e.num('ph', 'Height', '', 'placeholder="auto"'), e.sel('u', 'Unit', [('cm', '=cm'), ('mm', '=mm'), ('in', '=inch')]), e.num('dpi', 'DPI', 300))) +
  row(FMT(e)),
  '📐 Resize', suffix='-resized')

# ---- rotate / flip
e = E('rotate')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight, a=+o.rot||0, rad=a*Math.PI/180;
  const cw=Math.abs(W*Math.cos(rad))+Math.abs(H*Math.sin(rad)), ch=Math.abs(W*Math.sin(rad))+Math.abs(H*Math.cos(rad));
  const c=mk(cw,ch), ctx=c.getContext('2d'); const t=outType(o,f); fillBg(ctx,c,t,o.bg);
  ctx.translate(c.width/2,c.height/2); ctx.rotate(rad); ctx.scale(o.fh?-1:1, o.fv?-1:1); ctx.drawImage(img,-W/2,-H/2); return {canvas:c,type:t,q:.95}; }''',
  e.seg('rot', [('0', 'No rotation'), ('90', '↻ 90°'), ('180', '180°'), ('270', '↺ 90°')], '90') +
  row(e.num('rot', 'Custom angle (°)', '', 'placeholder="e.g. 15"')) +
  e.chk('fh', 'Flip horizontally ↔') + ' ' + e.chk('fv', 'Flip vertically ↕') + row(FMT(e), e.color('bg', 'Background (JPG / custom angles)', '#ffffff')),
  '🔃 Apply', suffix='-rotated')

# ---- crop
e = E('crop')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight; let r;
  if(o.ratio==='custom') r=(o.cw||1)/(o.ch||1); else if(o.ratio==='free') r=W/H; else { const [a,b]=o.ratio.split(':').map(Number); r=a/b; }
  let cw=W, ch=W/r; if(ch>H){ ch=H; cw=H*r; } cw/=o.zoom; ch/=o.zoom;
  const x=(W-cw)*o.px/100, y=(H-ch)*o.py/100; let ow=cw, oh=ch; if(o.ratio==='custom' && o.exact){ ow=o.cw; oh=o.ch; }
  const c=mk(ow,oh), ctx=c.getContext('2d'); const t=outType(o,f); fillBg(ctx,c,t); ctx.imageSmoothingQuality='high';
  if(o.shape==='circle'){ ctx.beginPath(); ctx.ellipse(c.width/2,c.height/2,c.width/2,c.height/2,0,0,Math.PI*2); ctx.clip(); }
  ctx.drawImage(img,x,y,cw,ch,0,0,c.width,c.height); return {canvas:c,type:o.shape==='circle'?'image/png':t,q:.95}; }''',
  e.seg('ratio', [('1:1', '=1:1'), ('4:5', '=4:5'), ('16:9', '=16:9'), ('9:16', '=9:16'), ('4:3', '=4:3'), ('3:2', '=3:2'), ('2:3', '=2:3'), ('21:9', '=21:9'), ('free', 'Original ratio'), ('custom', 'Custom')]) +
  show('ratio=custom', row(e.num('cw', 'Width', 1200), e.num('ch', 'Height', 630)) + e.chk('exact', 'Output exactly these pixel dimensions', True)) +
  row(e.rng('px', 'Horizontal position', 0, 100, 50, 1, '%'), e.rng('py', 'Vertical position', 0, 100, 50, 1, '%'), e.rng('zoom', 'Zoom', 1, 5, 1, 0.05, '×')) +
  e.seg('shape', [('rect', 'Rectangle'), ('circle', 'Circle / ellipse')]) + row(FMT(e)),
  '✂️ Crop', suffix='-cropped')

# ---- filters
e = E('filters')
tool(e, r'''
async (img,o,f) => { const c=mk(img.naturalWidth,img.naturalHeight), ctx=c.getContext('2d'); const t=outType(o,f); fillBg(ctx,c,t);
  ctx.filter=`brightness(${o.b}%) contrast(${o.c}%) saturate(${o.s}%) grayscale(${o.g}%) sepia(${o.sp}%) hue-rotate(${o.hue}deg) blur(${o.bl}px) invert(${o.inv?100:0}%) opacity(${o.op}%)`;
  ctx.drawImage(img,0,0); ctx.filter='none';
  if(o.sharp>0){ const d=ctx.getImageData(0,0,c.width,c.height), s=new Uint8ClampedArray(d.data), w=c.width, h=c.height, k=o.sharp/100;
    for(let y=1;y<h-1;y++) for(let x=1;x<w-1;x++){ const i=(y*w+x)*4; for(let ch=0;ch<3;ch++){ const v=s[i+ch]*(1+4*k)-k*(s[i-4+ch]+s[i+4+ch]+s[i-w*4+ch]+s[i+w*4+ch]); d.data[i+ch]=v; } }
    ctx.putImageData(d,0,0); }
  if(o.vig>0){ const g=ctx.createRadialGradient(c.width/2,c.height/2,Math.min(c.width,c.height)*.3,c.width/2,c.height/2,Math.hypot(c.width,c.height)/2); g.addColorStop(0,'rgba(0,0,0,0)'); g.addColorStop(1,`rgba(0,0,0,${o.vig/100})`); ctx.fillStyle=g; ctx.fillRect(0,0,c.width,c.height); }
  return {canvas:c,type:o.op<100?'image/png':t,q:.93}; }''',
  row(e.rng('b', 'Brightness', 0, 200, 100, 1, '%'), e.rng('c', 'Contrast', 0, 200, 100, 1, '%'), e.rng('s', 'Saturation', 0, 300, 100, 1, '%'), e.rng('g', 'Grayscale', 0, 100, 0, 1, '%'),
      e.rng('sp', 'Sepia', 0, 100, 0, 1, '%'), e.rng('hue', 'Hue rotate', 0, 360, 0, 1, '°'), e.rng('bl', 'Blur', 0, 20, 0, 0.5, 'px'), e.rng('sharp', 'Sharpen', 0, 100, 0, 1, '%'),
      e.rng('vig', 'Vignette', 0, 100, 0, 1, '%'), e.rng('op', 'Opacity', 0, 100, 100, 1, '%')) +
  e.chk('inv', 'Invert colors (negative)') + row(FMT(e)),
  '🎛️ Apply', suffix='-edited')

# ---- watermark / add text
e = E('watermark')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight, c=mk(W,H), ctx=c.getContext('2d'); const t=outType(o,f); fillBg(ctx,c,t); ctx.drawImage(img,0,0);
  const fs=Math.max(8,W*o.size/100); ctx.font=`${o.bold?700:400} ${fs}px ${o.font}`; ctx.fillStyle=o.color; ctx.globalAlpha=o.op/100; ctx.textBaseline='middle';
  const txt=o.text||'in3ctor.com', lines=txt.split('\n'), lh=fs*1.25, pad=fs*.8, bw=Math.max(...lines.map(l=>ctx.measureText(l).width));
  if(o.shadow){ ctx.shadowColor='rgba(0,0,0,.55)'; ctx.shadowBlur=fs/5; }
  const stroke=(l,x,y)=>{ if(o.outline){ ctx.lineWidth=fs/8; ctx.strokeStyle=o.ocolor; ctx.lineJoin='round'; ctx.strokeText(l,x,y); } ctx.fillText(l,x,y); };
  if(o.pos==='tile'){ ctx.save(); ctx.translate(W/2,H/2); ctx.rotate(-Math.PI/6); ctx.textAlign='center'; const sx=bw+fs*3, sy=fs*4, D=Math.hypot(W,H);
    for(let y=-D;y<D;y+=sy) for(let x=-D;x<D;x+=sx) stroke(lines[0],x+((Math.round(y/sy))%2?sx/2:0),y); ctx.restore(); }
  else { const P={'br':[W-pad,'right',1],'bl':[pad,'left',1],'bc':[W/2,'center',1],'tr':[W-pad,'right',0],'tl':[pad,'left',0],'tc':[W/2,'center',0],'c':[W/2,'center',.5]}[o.pos];
    ctx.textAlign=P[1]; const total=lines.length*lh; const y0 = P[2]===1 ? H-pad-total+lh/2 : P[2]===0 ? pad+lh/2 : H/2-total/2+lh/2;
    lines.forEach((l,i)=>stroke(l,P[0],y0+i*lh)); }
  return {canvas:c,type:t,q:.93}; }''',
  '<div class="field"><label>{{o_text}}</label><textarea data-opt="text" style="min-height:70px">© in3ctor.com</textarea></div>'.replace('{{o_text}}', e.s('o_text', 'Text (Enter = new line)')) +
  e.seg('pos', [('br', 'Bottom right'), ('bl', 'Bottom left'), ('bc', 'Bottom center'), ('c', 'Center'), ('tc', 'Top center'), ('tr', 'Top right'), ('tl', 'Top left'), ('tile', 'Tiled')]) +
  row(e.rng('size', 'Font size', 1, 25, 4, 0.5, '%'), e.rng('op', 'Opacity', 5, 100, 70, 1, '%'), e.color('color', 'Text color', '#ffffff'),
      e.sel('font', 'Font', [('"IBM Plex Sans Arabic",system-ui,sans-serif', 'Sans-serif'), ('Georgia,serif', 'Serif'), ('Impact,"Arial Black",sans-serif', '=Impact'), ('ui-monospace,monospace', 'Monospace'), ('"Comic Sans MS",cursive', 'Handwriting')])) +
  e.chk('bold', 'Bold', True) + ' ' + e.chk('shadow', 'Shadow', True) + ' ' + e.chk('outline', 'Outline') + row(e.color('ocolor', 'Outline color', '#000000'), FMT(e)),
  '✍️ Apply', suffix='-text')

# ---- meme
e = E('meme')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight, c=mk(W,H), ctx=c.getContext('2d'); ctx.drawImage(img,0,0);
  const fs=W*o.size/100; ctx.font=`900 ${fs}px Impact,"Arial Black","IBM Plex Sans Arabic",sans-serif`; ctx.textAlign='center'; ctx.fillStyle='#fff'; ctx.strokeStyle='#000'; ctx.lineWidth=fs/9; ctx.lineJoin='round';
  const wrap=t=>{ const words=(o.caps?t.toUpperCase():t).split(' '), out=[]; let cur=''; for(const w of words){ const tt=cur?cur+' '+w:w; if(ctx.measureText(tt).width>W*.94 && cur){ out.push(cur); cur=w; } else cur=tt; } if(cur) out.push(cur); return out; };
  const draw=(t,top)=>{ const ls=wrap(t); ls.forEach((l,i)=>{ const y= top ? fs*1.05+i*fs*1.05 : H-fs*.35-(ls.length-1-i)*fs*1.05; ctx.textBaseline= 'alphabetic'; ctx.strokeText(l,W/2,y); ctx.fillText(l,W/2,y); }); };
  if(o.top) draw(o.top,true); if(o.bottom) draw(o.bottom,false); return {canvas:c,type:'image/jpeg',q:.92}; }''',
  row(e.txt('top', 'Top text', 'WHEN THE TOOL'), e.txt('bottom', 'Bottom text', 'RUNS IN THE BROWSER')) + row(e.rng('size', 'Font size', 3, 20, 9, 0.5, '%')) + e.chk('caps', 'UPPERCASE', True),
  '😂 Make meme', suffix='-meme')

# ---- round / circle
e = E('round')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight; let c,ctx;
  if(o.mode==='circle'){ const s=Math.min(W,H); c=mk(s,s); ctx=c.getContext('2d'); ctx.beginPath(); ctx.arc(s/2,s/2,s/2,0,Math.PI*2); ctx.clip(); ctx.drawImage(img,(W-s)/2,(H-s)/2,s,s,0,0,s,s);
    if(o.bw>0){ ctx.lineWidth=s*o.bw/100*2; ctx.strokeStyle=o.bc; ctx.stroke(); } }
  else { c=mk(W,H); ctx=c.getContext('2d'); const r=Math.min(W,H)*o.r/100; ctx.beginPath(); ctx.roundRect(0,0,W,H,r); ctx.clip(); ctx.drawImage(img,0,0); if(o.bw>0){ ctx.lineWidth=Math.min(W,H)*o.bw/100*2; ctx.strokeStyle=o.bc; ctx.stroke(); } }
  return {canvas:c,type:'image/png'}; }''',
  e.seg('mode', [('circle', '⭕ Circle'), ('round', '▢ Rounded corners')]) + show('mode=round', e.rng('r', 'Corner radius', 1, 50, 12, 1, '%')) +
  row(e.rng('bw', 'Border width', 0, 10, 0, 0.5, '%'), e.color('bc', 'Border color', '#5f7fff')),
  '⭕ Apply', suffix='-round')

# ---- border / padding / square
e = E('border')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight, p=Math.round(Math.max(W,H)*o.p/100); let cw=W+2*p, ch=H+2*p;
  if(o.square){ const s=Math.max(cw,ch); cw=ch=s; } const c=mk(cw,ch), ctx=c.getContext('2d'); ctx.fillStyle=o.bg; ctx.fillRect(0,0,cw,ch);
  const x=(cw-W)/2, y=(ch-H)/2;
  if(o.shadow){ ctx.save(); ctx.shadowColor='rgba(0,0,0,.35)'; ctx.shadowBlur=Math.max(8,p/2); ctx.shadowOffsetY=Math.max(3,p/6); ctx.fillStyle=o.bg; ctx.beginPath(); ctx.roundRect(x,y,W,H,Math.min(W,H)*o.r/100); ctx.fill(); ctx.restore(); }
  ctx.save(); ctx.beginPath(); ctx.roundRect(x,y,W,H,Math.min(W,H)*o.r/100); ctx.clip(); ctx.drawImage(img,x,y); ctx.restore();
  return {canvas:c,type:outType(o,f),q:.93}; }''',
  row(e.rng('p', 'Border / padding size', 0, 40, 5, 0.5, '%'), e.rng('r', 'Image corner radius', 0, 30, 0, 1, '%'), e.color('bg', 'Border color', '#ffffff')) +
  e.chk('square', 'Make it square without cropping') + ' ' + e.chk('shadow', 'Drop shadow') + row(FMT(e)),
  '🖼️ Apply', suffix='-border')

# ---- social media / fixed-size canvas
e = E('fitsize')
tool(e, r'''
async (img,o,f) => { const [w,h]=(o.size==='custom'?`${o.cw}x${o.ch}`:o.size).split('x').map(Number), W=img.naturalWidth, H=img.naturalHeight, c=mk(w,h), ctx=c.getContext('2d'); ctx.imageSmoothingQuality='high';
  if(o.fit==='cover'){ const r=Math.max(w/W,h/H), dw=W*r, dh=H*r; ctx.drawImage(img,(w-dw)*o.px/100,(h-dh)*o.py/100,dw,dh); }
  else { if(o.fit==='blur'){ const r=Math.max(w/W,h/H); ctx.filter='blur(30px) brightness(.85)'; ctx.drawImage(img,(w-W*r)/2,(h-H*r)/2,W*r,H*r); ctx.filter='none'; } else { ctx.fillStyle=o.bg; ctx.fillRect(0,0,w,h); }
    const r=Math.min(w/W,h/H), dw=W*r, dh=H*r; ctx.drawImage(img,(w-dw)/2,(h-dh)/2,dw,dh); }
  return {canvas:c,type:o.fmt==='keep'?'image/jpeg':o.fmt,q:.92}; }''',
  e.sel('size', 'Platform & size', [
    ('1080x1080', '=Instagram — post 1080×1080'), ('1080x1350', '=Instagram — portrait 1080×1350'), ('1080x1920', '=Instagram / TikTok — story & reels 1080×1920'),
    ('1600x900', '=X (Twitter) — post 1600×900'), ('1500x500', '=X (Twitter) — header 1500×500'), ('400x400', '=X (Twitter) — profile 400×400'),
    ('1280x720', '=YouTube — thumbnail 1280×720'), ('2560x1440', '=YouTube — channel banner 2560×1440'),
    ('1200x630', '=Facebook — link / post 1200×630'), ('851x315', '=Facebook — cover 851×315'), ('1200x628', '=LinkedIn — post 1200×628'), ('1584x396', '=LinkedIn — banner 1584×396'),
    ('1000x1500', '=Pinterest — pin 1000×1500'), ('500x500', '=WhatsApp — profile 500×500'), ('1080x1920', '=Snapchat 1080×1920'), ('1920x1080', '=Full HD 1920×1080'), ('3840x2160', '=4K 3840×2160'),
    ('1280x640', '=GitHub — social preview 1280×640'), ('960x540', '=Discord / Twitch — 960×540'), ('custom', 'Custom size')]) +
  show('size=custom', row(e.num('cw', 'Width (px)', 1200), e.num('ch', 'Height (px)', 630))) +
  e.seg('fit', [('cover', 'Fill (crop)'), ('blur', 'Fit + blurred background'), ('contain', 'Fit + solid color')]) +
  row(show('fit=cover', e.rng('px', 'Horizontal position', 0, 100, 50, 1, '%')), show('fit=cover', e.rng('py', 'Vertical position', 0, 100, 50, 1, '%')), show('fit=contain', e.color('bg', 'Background', '#ffffff')),
      e.sel('fmt', 'Output format', [('keep', '=JPG'), ('image/png', '=PNG'), ('image/webp', '=WEBP')])),
  '📱 Resize', suffix='-sized')

# ---- remove EXIF
e = E('exif'); e.en['note'] = 'The image is re-saved without any hidden data (location, device, date…).'
tool(e, r'''
async (img,o,f) => { const c=mk(img.naturalWidth,img.naturalHeight), ctx=c.getContext('2d'); const t=outType({fmt:'keep'},f); fillBg(ctx,c,t); ctx.drawImage(img,0,0); return {canvas:c,type:t,q:o.q/100}; }''',
  e.rng('q', 'Quality', 50, 100, 95, 1, '%') + '<p class="muted small">{{note}}</p>',
  '🕵️ Remove metadata', suffix='-clean')

# ---- pixelate / blur
e = E('pixelate')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight, c=mk(W,H), ctx=c.getContext('2d'); const t=outType({fmt:'keep'},f); fillBg(ctx,c,t);
  if(o.mode==='pix'){ const s=Math.max(1,Math.round(Math.max(W,H)/o.n)); const sm=mk(W/s,H/s); sm.getContext('2d').drawImage(img,0,0,sm.width,sm.height); ctx.imageSmoothingEnabled=false; ctx.drawImage(sm,0,0,W,H); }
  else { ctx.filter=`blur(${Math.max(W,H)/o.n/2}px)`; ctx.drawImage(img,0,0); }
  return {canvas:c,type:t,q:.92}; }''',
  e.seg('mode', [('pix', 'Pixelate'), ('blur', 'Blur')]) + e.rng('n', 'Detail (lower = stronger effect)', 4, 200, 40, 1, ''),
  '🟦 Apply', suffix='-pixelated')

# ---- SVG to raster
e = E('svgraster')
tool(e, r'''
async (img,o,f) => { let W=img.naturalWidth||512, H=img.naturalHeight||512; const r=o.w/W; const c=mk(o.w,H*r), ctx=c.getContext('2d');
  if(o.fmt==='image/jpeg' || !o.transparent){ ctx.fillStyle=o.bg; ctx.fillRect(0,0,c.width,c.height); } ctx.drawImage(img,0,0,c.width,c.height); return {canvas:c,type:o.fmt,q:.95}; }''',
  row(e.num('w', 'Output width (px)', 1024, 'min="16" max="8000"'), e.sel('fmt', 'Output format', [('image/png', '=PNG'), ('image/jpeg', '=JPG'), ('image/webp', '=WEBP')]), e.color('bg', 'Background', '#ffffff')) +
  e.chk('transparent', 'Transparent background (PNG / WEBP)', True),
  '✒️ Convert', suffix='', accept='.svg,image/svg+xml', accept_label='=SVG')

# ---- make a color transparent (chroma key / remove white background)
e = E('transparent')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight, c=mk(W,H), ctx=c.getContext('2d',{willReadFrequently:true}); ctx.drawImage(img,0,0);
  const d=ctx.getImageData(0,0,W,H), p=d.data; const hx=o.key.replace('#',''), kr=parseInt(hx.slice(0,2),16), kg=parseInt(hx.slice(2,4),16), kb=parseInt(hx.slice(4,6),16), tol=o.tol*4.41, soft=o.soft*4.41+1;
  let key=[kr,kg,kb]; if(o.auto){ key=[p[0],p[1],p[2]]; }
  const dist=i=>Math.hypot(p[i]-key[0],p[i+1]-key[1],p[i+2]-key[2]);
  if(o.flood){ const seen=new Uint8Array(W*H), st=[]; for(let x=0;x<W;x++){ st.push(x, (H-1)*W+x); } for(let y=0;y<H;y++){ st.push(y*W, y*W+W-1); }
    while(st.length){ const k=st.pop(); if(seen[k]) continue; seen[k]=1; const dd=dist(k*4); if(dd>tol+soft) continue; p[k*4+3]=dd<=tol?0:Math.round(255*(dd-tol)/soft); const x=k%W, y=(k/W)|0; if(x>0) st.push(k-1); if(x<W-1) st.push(k+1); if(y>0) st.push(k-W); if(y<H-1) st.push(k+W); } }
  else for(let i=0;i<p.length;i+=4){ const dd=dist(i); if(dd<=tol) p[i+3]=0; else if(dd<tol+soft) p[i+3]=Math.round(p[i+3]*(dd-tol)/soft); }
  ctx.putImageData(d,0,0); return {canvas:c,type:'image/png'}; }''',
  row(e.color('key', 'Color to remove', '#ffffff'), e.rng('tol', 'Tolerance', 0, 100, 12, 1, '%'), e.rng('soft', 'Edge softness', 0, 50, 6, 1, '%')) +
  e.chk('auto', 'Use the top-left pixel color') + ' ' + e.chk('flood', 'Only remove connected background from the edges', True),
  '🪄 Make transparent', suffix='-transparent')

# ---- split image into grid (Instagram grid)
e = E('gridsplit')
tool(e, r'''
async (img,o,f) => { const W=img.naturalWidth, H=img.naturalHeight, cols=Math.max(1,o.cols|0), rows=Math.max(1,o.rows|0);
  const c=mk(W,H), ctx=c.getContext('2d'); ctx.drawImage(img,0,0); ctx.strokeStyle='rgba(255,255,255,.9)'; ctx.lineWidth=Math.max(2,W/300);
  for(let i=1;i<cols;i++){ ctx.beginPath(); ctx.moveTo(W*i/cols,0); ctx.lineTo(W*i/cols,H); ctx.stroke(); } for(let j=1;j<rows;j++){ ctx.beginPath(); ctx.moveTo(0,H*j/rows); ctx.lineTo(W,H*j/rows); ctx.stroke(); }
  const pieces=[]; for(let j=0;j<rows;j++) for(let i=0;i<cols;i++){ const pc=mk(W/cols,H/rows); pc.getContext('2d').drawImage(img,-W*i/cols,-H*j/rows); pieces.push(await canvasToBlob(pc,outType(o,f),.93)); }
  const z=await T.zip(pieces.map((b,k)=>({name:`${baseName(f.name)}-${String(k+1).padStart(2,'0')}.${extFor(b.type)}`, data:b})));
  return {canvas:c, blob:z, ext:'zip', name:baseName(f.name)+'-grid'}; }''',
  row(e.num('cols', 'Columns', 3, 'min="1" max="20"'), e.num('rows', 'Rows', 3, 'min="1" max="20"'), FMT(e)),
  '▦ Split', suffix='-grid')

# ---- image to ASCII art (outputs PNG + text in zip)
e = E('ascii')
tool(e, r'''
async (img,o,f) => { const cols=o.cols|0, W=img.naturalWidth, H=img.naturalHeight, rows=Math.round(cols*H/W*0.5); const s=mk(cols,rows), x=s.getContext('2d'); x.drawImage(img,0,0,cols,rows);
  const d=x.getImageData(0,0,cols,rows).data, ch=o.set==='blocks'?' ░▒▓█':o.set==='simple'?' .:-=+*#%@':' .\'`^",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$'; let out='';
  for(let j=0;j<rows;j++){ for(let i=0;i<cols;i++){ const k=(j*cols+i)*4; let l=(0.299*d[k]+0.587*d[k+1]+0.114*d[k+2])/255; if(o.inv) l=1-l; if(d[k+3]<20) l=1; out+=ch[Math.min(ch.length-1,Math.floor((1-l)*ch.length))]; } out+='\n'; }
  const fs=10, c=mk(cols*fs*0.6, rows*fs), cx=c.getContext('2d'); cx.fillStyle=o.inv?'#000':'#fff'; cx.fillRect(0,0,c.width,c.height); cx.fillStyle=o.inv?'#fff':'#000'; cx.font=`${fs}px monospace`; cx.textBaseline='top';
  out.split('\n').forEach((l,i)=>cx.fillText(l,0,i*fs));
  return {canvas:c, blob:new Blob([out],{type:'text/plain'}), ext:'txt', name:baseName(f.name)+'-ascii'}; }''',
  row(e.rng('cols', 'Width in characters', 20, 300, 100, 5, ''), e.sel('set', 'Characters', [('simple', 'Simple'), ('detailed', 'Detailed'), ('blocks', 'Blocks ░▒▓█')])) + e.chk('inv', 'Dark background'),
  '🔣 Convert', suffix='-ascii')

print('image engines ok')

# ---- color blindness simulator
e = E('colorblind')
tool(e, r'''
async (img,o,f) => { const M={protanopia:[.567,.433,0,.558,.442,0,0,.242,.758],deuteranopia:[.625,.375,0,.7,.3,0,0,.3,.7],tritanopia:[.95,.05,0,0,.433,.567,0,.475,.525],achromatopsia:[.299,.587,.114,.299,.587,.114,.299,.587,.114],protanomaly:[.817,.183,0,.333,.667,0,0,.125,.875],deuteranomaly:[.8,.2,0,.258,.742,0,0,.142,.858],tritanomaly:[.967,.033,0,0,.733,.267,0,.183,.817]}[o.type];
  const c=mk(img.naturalWidth,img.naturalHeight), ctx=c.getContext('2d'); ctx.drawImage(img,0,0); const d=ctx.getImageData(0,0,c.width,c.height), p=d.data;
  for(let i=0;i<p.length;i+=4){ const r=p[i],g=p[i+1],b=p[i+2]; p[i]=r*M[0]+g*M[1]+b*M[2]; p[i+1]=r*M[3]+g*M[4]+b*M[5]; p[i+2]=r*M[6]+g*M[7]+b*M[8]; } ctx.putImageData(d,0,0); return {canvas:c,type:'image/png'}; }''',
  e.seg('type', [('protanopia', 'Protanopia (no red)'), ('deuteranopia', 'Deuteranopia (no green)'), ('tritanopia', 'Tritanopia (no blue)'), ('achromatopsia', 'Achromatopsia (no color)'), ('protanomaly', 'Protanomaly'), ('deuteranomaly', 'Deuteranomaly'), ('tritanomaly', 'Tritanomaly')]),
  '👁️ Simulate', suffix='-colorblind')

# ---- placeholder image generator (no input file: uses a blank canvas)
