"""PDF engines."""
from common import E, row, show

# ---------- single-PDF template ----------
TPL = '''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">📄</div><strong>{{{{ui.drop_file}}}}</strong><span>PDF · {{{{ui.local_only}}}}</span></div>
  <ul class="files" id="info"></ul>
</div>
<div class="panel" id="set" style="display:none">
{opts}
  <div class="btns"><button class="btn" id="go">{action}</button></div>
  <p class="muted small" id="msg" style="margin:10px 0 0"></p>
</div>
<div class="panel" id="results" style="display:none">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap"><strong>{{{{ui.result}}}}</strong><button class="btn" id="all">⬇ {{{{ui.download_all}}}}</button></div>
  <ul class="files" id="res"></ul>
  <div id="extra"></div>
</div>
<script>
(()=>{{ const {{$,$$,dropzone,loadPdf,pdfBlob,parseRanges,fmtBytes,baseName,resultList,toast,opts,bindOpts,applyPresets,pdfjs,canvasToBlob,extFor}} = T;
let file=null, doc=null; const R=resultList($('#res'), $('#all'), (P.slug||'pdf')+'-in3ctor.zip');
const F=(s,v={{}})=>String(s).replace(/\\{{(\\w+)\\}}/g,(m,x)=>v[x]??m);
const hex2rgb=h=>{{ h=h.replace('#',''); return PDFLib.rgb(parseInt(h.slice(0,2),16)/255,parseInt(h.slice(2,4),16)/255,parseInt(h.slice(4,6),16)/255); }};
const run = {fn};
applyPresets(); bindOpts(()=>opts());
dropzone($('#drop'), {{ accept:'application/pdf,.pdf', onFiles: async fs => {{
  file=fs[0]; R.clear(); $('#results').style.display='none';
  try{{ doc = await loadPdf(file); }}catch(e){{ toast(e.message); return; }}
  $('#info').innerHTML = '<li><span class="fi">📄</span><span class="name"></span><span class="meta">'+doc.getPageCount()+' '+UI.pages+' · '+fmtBytes(file.size)+'</span></li>';
  $('#info .name').textContent = file.name; $('#set').style.display=''; opts(); }} }});
$('#go').onclick = async () => {{ if(!file) return; $('#go').disabled=true; $('#msg').textContent='⏳ '+UI.processing; R.clear(); $('#extra').innerHTML='';
  try{{ const d = await loadPdf(file); const outs = await run(d, opts(), file, m=>$('#msg').textContent='⏳ '+m);
    for(const x of outs) R.add(x.name, x.blob, fmtBytes(x.blob.size) + (x.meta?' · '+x.meta:''));
    $('#msg').textContent=''; $('#results').style.display=''; $('#results').scrollIntoView({{behavior:'smooth',block:'start'}}); }}
  catch(e){{ console.warn(e); $('#msg').innerHTML='<span class="err">⚠️ '+T.esc(e.message)+'</span>'; }}
  $('#go').disabled=false; }};
}})();
</script>
'''
def tool(e, fn, opts, action, libs=('pdf-lib',)):
    e.write(TPL.format(fn=fn.strip(), opts=opts, action=e.s('action', action)), howto='file', libs=list(libs), accept='pdf')

def PAGES(e, label=None):
    return f'<div class="field"><label>{e.s("o_pages", label) if label else "{{ui.pages_all}}"}</label><input type="text" data-opt="pages" placeholder="{{{{ui.pages_ph}}}}" class="ltr"></div>'

# ---- split / extract
e = E('pdfsplit')
tool(e, r'''
async (doc,o,f) => { const n=doc.getPageCount(), base=baseName(f.name), out=[];
  const mk = async idx => { const d=await PDFLib.PDFDocument.create(); (await d.copyPages(doc,idx)).forEach(p=>d.addPage(p)); return pdfBlob(d); };
  if(o.mode==='extract'){ const idx=parseRanges(o.pages,n); out.push({name:`${base}-extracted.pdf`, blob:await mk(idx), meta:idx.length+' '+UI.pages}); }
  else if(o.mode==='every'){ const k=Math.max(1,o.every|0); for(let i=0;i<n;i+=k){ const idx=[...Array(Math.min(k,n-i)).keys()].map(x=>x+i); out.push({name:`${base}-${i+1}-${i+idx.length}.pdf`, blob:await mk(idx)}); } }
  else if(o.mode==='ranges'){ for(const r of o.pages.split(/[,،;]/).map(s=>s.trim()).filter(Boolean)){ const idx=parseRanges(r,n); out.push({name:`${base}-${r.replace(/\s/g,'')}.pdf`, blob:await mk(idx), meta:idx.length+' '+UI.pages}); } if(!out.length) throw new Error(UI.invalid); }
  else if(o.mode==='odd'||o.mode==='even'){ const idx=[...Array(n).keys()].filter(i=>i%2===(o.mode==='odd'?0:1)); out.push({name:`${base}-${o.mode}.pdf`, blob:await mk(idx), meta:idx.length+' '+UI.pages}); }
  else for(let i=0;i<n;i++) out.push({name:`${base}-page-${i+1}.pdf`, blob:await mk([i])});
  return out; }''',
  e.seg('mode', [('all', 'Every page as a separate PDF'), ('extract', 'Extract pages into one PDF'), ('ranges', 'One PDF per range'), ('every', 'Split every N pages'), ('odd', 'Odd pages'), ('even', 'Even pages')]) +
  show('mode=extract|ranges', PAGES(e, 'Pages / ranges')) + show('mode=every', row(e.num('every', 'Pages per file', 2, 'min="1"'))), '✂️ Split')

# ---- rotate
e = E('pdfrotate')
tool(e, r'''
async (doc,o,f) => { const pages=doc.getPages(), idx=parseRanges(o.pages,pages.length);
  idx.forEach(i=>{ const p=pages[i]; p.setRotation(PDFLib.degrees((p.getRotation().angle + +o.rot) % 360)); });
  return [{name:baseName(f.name)+'-rotated.pdf', blob:await pdfBlob(doc), meta:idx.length+' '+UI.pages}]; }''',
  e.seg('rot', [('90', '↻ 90° right'), ('180', '180°'), ('270', '↺ 90° left')]) + PAGES(e), '🔃 Rotate')

# ---- delete pages
e = E('pdfdelete'); e.en.update({'need': 'Enter the page numbers to delete', 'all': 'You cannot delete every page', 'm': 'deleted {d} — {n} pages left'})
tool(e, r'''
async (doc,o,f) => { const n=doc.getPageCount(); if(!o.pages.trim()) throw new Error(L.need);
  const del=[...new Set(parseRanges(o.pages,n))].sort((a,b)=>b-a); if(del.length>=n) throw new Error(L.all);
  del.forEach(i=>doc.removePage(i)); return [{name:baseName(f.name)+'-edited.pdf', blob:await pdfBlob(doc), meta:F(L.m,{d:del.length,n:n-del.length})}]; }''',
  PAGES(e, 'Pages to delete'), '🗑️ Delete pages')

# ---- reorder
e = E('pdforder'); e.en['need'] = 'Enter the new page order'
tool(e, r'''
async (doc,o,f) => { const n=doc.getPageCount(); let idx;
  if(o.mode==='rev') idx=[...Array(n).keys()].reverse();
  else if(o.mode==='oddeven') idx=[...Array(n).keys()].filter(i=>i%2===0).concat([...Array(n).keys()].filter(i=>i%2===1));
  else if(o.mode==='dup') idx=[...Array(n).keys()].flatMap(i=>Array(Math.max(1,o.times|0)).fill(i));
  else { if(!o.pages.trim()) throw new Error(L.need); idx=parseRanges(o.pages,n); }
  const d=await PDFLib.PDFDocument.create(); (await d.copyPages(doc,idx)).forEach(p=>d.addPage(p));
  return [{name:baseName(f.name)+'-reordered.pdf', blob:await pdfBlob(d), meta:idx.length+' '+UI.pages}]; }''',
  e.seg('mode', [('custom', 'Custom order'), ('rev', 'Reverse order'), ('oddeven', 'Odd pages, then even'), ('dup', 'Duplicate every page')]) +
  show('mode=custom', PAGES(e, 'New order (e.g. 3, 1, 2, 4-10)')) + show('mode=dup', row(e.num('times', 'Copies of each page', 2, 'min="2"'))), '🔀 Reorder')

# ---- page numbers / header-footer text
e = E('pdfnumbers')
tool(e, r'''
async (doc,o,f) => { const font=await doc.embedFont(PDFLib.StandardFonts.Helvetica), pages=doc.getPages(), n=pages.length, idx=new Set(parseRanges(o.pages,n)); let k=Number.isFinite(o.start)?o.start:1;
  const col=hex2rgb(o.color);
  pages.forEach((p,i)=>{ if(!idx.has(i)) return; const t=o.fmt.replace('{n}',k).replace('{total}',n+(k-1-i>0?0:0)); k++; const {width:W,height:H}=p.getSize(), s=o.size||11, w=font.widthOfTextAtSize(t,s), m=o.margin||28;
    const x={l:m,c:(W-w)/2,r:W-m-w}[o.pos[1]], y=o.pos[0]==='b'?m-s/3:H-m; p.drawText(t,{x,y,size:s,font,color:col}); });
  return [{name:baseName(f.name)+'-numbered.pdf', blob:await pdfBlob(doc)}]; }''',
  e.seg('pos', [('bc', 'Bottom center'), ('br', 'Bottom right'), ('bl', 'Bottom left'), ('tc', 'Top center'), ('tr', 'Top right'), ('tl', 'Top left')]) +
  row(e.sel('fmt', 'Format', [('{n}', '=1'), ('{n} / {total}', '=1 / 10'), ('Page {n}', '=Page 1'), ('Page {n} of {total}', '=Page 1 of 10'), ('- {n} -', '=- 1 -')]),
      e.num('start', 'Start numbering at', 1), e.num('size', 'Font size', 11, 'min="6" max="40"'), e.num('margin', 'Margin (pt)', 28), e.color('color', 'Color', '#333333')) + PAGES(e, 'Pages to number (empty = all)'), '#️⃣ Add page numbers')

e = E('pdfheader'); e.en['latin'] = 'PDF text stamping supports Latin characters only. For other scripts, use “Add text to image” on exported pages.'
tool(e, r'''
async (doc,o,f) => { const txt=(o.text||'').replace('{file}',f.name).replace('{date}',new Date().toLocaleDateString('en-CA')); if(/[^\x00-\xFF]/.test(txt)) throw new Error(L.latin);
  const font=await doc.embedFont(PDFLib.StandardFonts.Helvetica), pages=doc.getPages(), idx=new Set(parseRanges(o.pages,pages.length)), col=hex2rgb(o.color);
  pages.forEach((p,i)=>{ if(!idx.has(i)) return; const {width:W,height:H}=p.getSize(), s=o.size||10, w=font.widthOfTextAtSize(txt.replace('{n}',i+1),s), m=24, t=txt.replace('{n}',i+1);
    const x={l:m,c:(W-w)/2,r:W-m-w}[o.pos[1]], y=o.pos[0]==='b'?m-s/3:H-m; p.drawText(t,{x,y,size:s,font,color:col}); });
  return [{name:baseName(f.name)+'-stamped.pdf', blob:await pdfBlob(doc)}]; }''',
  e.txt('text', 'Text ({n} = page number, {date} = today, {file} = file name)', 'Confidential - {date}', 'class="ltr"') +
  e.seg('pos', [('tc', 'Top center'), ('tl', 'Top left'), ('tr', 'Top right'), ('bc', 'Bottom center'), ('bl', 'Bottom left'), ('br', 'Bottom right')]) +
  row(e.num('size', 'Font size', 10), e.color('color', 'Color', '#555555')) + PAGES(e), '🏷️ Add text')

# ---- watermark
e = E('pdfwatermark'); e.en['latin'] = 'PDF watermark text supports Latin characters and numbers only.'
tool(e, r'''
async (doc,o,f) => { if(/[^\x00-\xFF]/.test(o.text)) throw new Error(L.latin);
  const font=await doc.embedFont(PDFLib.StandardFonts.HelveticaBold), pages=doc.getPages(), idx=new Set(parseRanges(o.pages,pages.length)), col=hex2rgb(o.color);
  pages.forEach((p,i)=>{ if(!idx.has(i)) return; const {width:W,height:H}=p.getSize(), s=o.size||60, w=font.widthOfTextAtSize(o.text,s);
    if(o.mode==='diag'){ const a=Math.atan2(H,W); p.drawText(o.text,{x:W/2-Math.cos(a)*w/2+Math.sin(a)*s/3,y:H/2-Math.sin(a)*w/2-Math.cos(a)*s/3,size:s,font,color:col,opacity:o.op/100,rotate:PDFLib.radians(a)}); }
    else if(o.mode==='center') p.drawText(o.text,{x:(W-w)/2,y:H/2-s/3,size:s,font,color:col,opacity:o.op/100});
    else for(let y=40;y<H;y+=s*4) for(let x=-w/2+((Math.round(y/(s*4)))%2?w/2:0);x<W;x+=w+s*2) p.drawText(o.text,{x,y,size:s,font,color:col,opacity:o.op/100,rotate:PDFLib.degrees(20)}); });
  return [{name:baseName(f.name)+'-watermarked.pdf', blob:await pdfBlob(doc)}]; }''',
  e.txt('text', 'Watermark text (Latin letters)', 'CONFIDENTIAL', 'class="ltr"') + e.seg('mode', [('diag', 'Diagonal'), ('center', 'Horizontal center'), ('tile', 'Tiled')]) +
  row(e.num('size', 'Size', 60, 'min="8" max="200"'), e.rng('op', 'Opacity', 5, 100, 25, 1, '%'), e.color('color', 'Color', '#c4372b')) + PAGES(e), '💧 Add watermark')

# ---- metadata
e = E('pdfmeta')
tool(e, r'''
async (doc,o,f) => { if(o.clear){ doc.setTitle(''); doc.setAuthor(''); doc.setSubject(''); doc.setKeywords([]); doc.setCreator(''); doc.setProducer(''); }
  else { if(o.title) doc.setTitle(o.title); if(o.author) doc.setAuthor(o.author); if(o.subject) doc.setSubject(o.subject); if(o.keywords) doc.setKeywords(o.keywords.split(/[,،]/).map(s=>s.trim()).filter(Boolean)); if(o.creator) doc.setCreator(o.creator); }
  return [{name:f.name.replace(/\.pdf$/i,'')+'.pdf', blob:await pdfBlob(doc)}]; }''',
  row(e.txt('title', 'Title'), e.txt('author', 'Author'), e.txt('subject', 'Subject'), e.txt('keywords', 'Keywords (comma separated)'), e.txt('creator', 'Creator application')) +
  e.chk('clear', 'Remove all metadata instead'), '🏷️ Save')

# ---- crop margins / resize page size
e = E('pdfresize')
tool(e, r'''
async (doc,o,f) => { const sizes={a4:[595.28,841.89],a3:[841.89,1190.55],a5:[419.53,595.28],letter:[612,792],legal:[612,1008]}; const pages=doc.getPages(), idx=new Set(parseRanges(o.pages,pages.length));
  const out=await PDFLib.PDFDocument.create();
  for(let i=0;i<pages.length;i++){ const src=pages[i];
    if(o.mode==='crop'){ const [cp]=await out.copyPages(doc,[i]); const {width:W,height:H}=cp.getSize(); if(idx.has(i)){ const m=o.m*2.835; cp.setCropBox(m,m,W-2*m,H-2*m); cp.setMediaBox(m,m,W-2*m,H-2*m); } out.addPage(cp); continue; }
    if(!idx.has(i)){ const [cp]=await out.copyPages(doc,[i]); out.addPage(cp); continue; }
    let [w,h]=sizes[o.size]; const e2=await out.embedPage(src); const land = o.orient==='auto' ? e2.width>e2.height : o.orient==='land'; if(land) [w,h]=[h,w];
    const pg=out.addPage([w,h]); const r=Math.min(w/e2.width,h/e2.height)*(o.fit==='fit'?1:1); const dw=e2.width*r, dh=e2.height*r; pg.drawPage(e2,{x:(w-dw)/2,y:(h-dh)/2,width:dw,height:dh}); }
  return [{name:baseName(f.name)+'-'+(o.mode==='crop'?'cropped':o.size)+'.pdf', blob:await pdfBlob(out)}]; }''',
  e.seg('mode', [('resize', 'Change page size'), ('crop', 'Crop margins')]) +
  show('mode=resize', row(e.sel('size', 'Page size', [('a4', '=A4'), ('letter', '=US Letter'), ('a3', '=A3'), ('a5', '=A5'), ('legal', '=Legal')]), e.sel('orient', 'Orientation', [('auto', 'Auto'), ('port', 'Portrait'), ('land', 'Landscape')])) ) +
  show('mode=crop', row(e.num('m', 'Margin to remove (mm)', 10, 'min="0"'))) + PAGES(e), '📐 Apply')

# ---- n-up
e = E('pdfnup')
tool(e, r'''
async (doc,o,f) => { const [cols,rows]=o.grid.split('x').map(Number), per=cols*rows; let [W,H]=o.size==='letter'?[612,792]:[595.28,841.89]; if(o.land) [W,H]=[H,W];
  const out=await PDFLib.PDFDocument.create(), n=doc.getPageCount(), emb=await out.embedPages(doc.getPages()), m=18, cw=(W-m*(cols+1))/cols, ch=(H-m*(rows+1))/rows;
  for(let i=0;i<n;i+=per){ const pg=out.addPage([W,H]); for(let k=0;k<per&&i+k<n;k++){ const e2=emb[i+k], c=k%cols, r=Math.floor(k/cols), s=Math.min(cw/e2.width,ch/e2.height), dw=e2.width*s, dh=e2.height*s;
      const x=m+c*(cw+m)+(cw-dw)/2, y=H-(m+r*(ch+m))-ch+(ch-dh)/2; pg.drawPage(e2,{x,y,width:dw,height:dh}); if(o.border) pg.drawRectangle({x,y,width:dw,height:dh,borderColor:PDFLib.rgb(.6,.6,.6),borderWidth:.5}); } }
  return [{name:baseName(f.name)+'-'+per+'up.pdf', blob:await pdfBlob(out), meta:out.getPageCount()+' '+UI.pages}]; }''',
  row(e.sel('grid', 'Pages per sheet', [('2x1', '=2 (side by side)'), ('1x2', '=2 (stacked)'), ('2x2', '=4'), ('3x2', '=6'), ('3x3', '=9'), ('4x4', '=16')]), e.sel('size', 'Sheet size', [('a4', '=A4'), ('letter', '=US Letter')])) +
  e.chk('land', 'Landscape sheet', True) + ' ' + e.chk('border', 'Draw a thin border'), '🗂️ Combine pages')

# ---- add blank pages
e = E('pdfblank')
tool(e, r'''
async (doc,o,f) => { const n=doc.getPageCount(); const ref=doc.getPage(0).getSize();
  if(o.mode==='every'){ for(let i=n-1;i>=0;i--) doc.insertPage(i+1,[ref.width,ref.height]); }
  else { const at=Math.min(n,Math.max(0,o.mode==='start'?0:o.mode==='end'?n:(o.after|0))); for(let k=0;k<Math.max(1,o.count|0);k++) doc.insertPage(at,[ref.width,ref.height]); }
  return [{name:baseName(f.name)+'-blank.pdf', blob:await pdfBlob(doc), meta:doc.getPageCount()+' '+UI.pages}]; }''',
  e.seg('mode', [('end', 'At the end'), ('start', 'At the start'), ('after', 'After page…'), ('every', 'After every page')]) +
  row(show('mode=after', e.num('after', 'After page number', 1)), show('mode=end|start|after', e.num('count', 'How many', 1, 'min="1"'))), '➕ Add pages')

# ---- unlock / repair (re-save)
e = E('pdfunlock'); e.en['note'] = 'Removes editing/printing restrictions from PDFs that open without a password. Files that need a password to open cannot be unlocked.'
tool(e, r'''
async (doc,o,f) => { const out=await PDFLib.PDFDocument.create(); (await out.copyPages(doc,doc.getPageIndices())).forEach(p=>out.addPage(p)); return [{name:baseName(f.name)+'-unlocked.pdf', blob:await pdfBlob(out), meta:out.getPageCount()+' '+UI.pages}]; }''',
  '<p class="muted small">{{note}}</p>', '🔓 Remove restrictions')

# ---- PDF -> images (pdf.js)
e = E('pdf2img')
tool(e, r'''
async (doc,o,f,prog) => { const lib=await pdfjs(); const pdf=await lib.getDocument({data:new Uint8Array(await f.arrayBuffer())}).promise; const idx=parseRanges(o.pages,pdf.numPages), out=[];
  for(const i of idx){ prog(`${UI.page} ${i+1}/${pdf.numPages}`); const pg=await pdf.getPage(i+1), vp=pg.getViewport({scale:o.dpi/72}); const c=document.createElement('canvas'); c.width=vp.width; c.height=vp.height; const ctx=c.getContext('2d');
    if(o.fmt!=='image/png'){ ctx.fillStyle='#fff'; ctx.fillRect(0,0,c.width,c.height); } await pg.render({canvasContext:ctx,viewport:vp}).promise;
    out.push({name:`${baseName(f.name)}-${String(i+1).padStart(3,'0')}.${extFor(o.fmt)}`, blob:await canvasToBlob(c,o.fmt,o.q/100), meta:c.width+'×'+c.height}); }
  return out; }''',
  e.seg('fmt', [('image/jpeg', '=JPG'), ('image/png', '=PNG'), ('image/webp', '=WEBP')]) +
  row(e.sel('dpi', 'Resolution', [('72', '=72 DPI (screen)'), ('150', '=150 DPI'), ('200', '=200 DPI'), ('300', '=300 DPI (print)')], '150'), e.rng('q', 'Quality', 30, 100, 90, 1, '%')) + PAGES(e), '🖼️ Convert to images', libs=('pdf-lib',))

# ---- PDF -> text
e = E('pdf2text'); e.en['empty'] = 'No text found — this PDF is probably scanned images.'
tool(e, r'''
async (doc,o,f,prog) => { const lib=await pdfjs(); const pdf=await lib.getDocument({data:new Uint8Array(await f.arrayBuffer())}).promise; const idx=parseRanges(o.pages,pdf.numPages); let txt='';
  for(const i of idx){ prog(`${UI.page} ${i+1}/${pdf.numPages}`); const pg=await pdf.getPage(i+1), tc=await pg.getTextContent(); let line='', lastY=null, out=[];
    for(const it of tc.items){ const y=Math.round(it.transform[5]); if(lastY!==null && Math.abs(y-lastY)>2){ out.push(line); line=''; } line+=it.str+(it.hasEOL?'\n':''); lastY=y; } out.push(line);
    txt += (o.sep?`\n----- ${UI.page} ${i+1} -----\n`:'\n') + out.join('\n').replace(/\n{3,}/g,'\n\n'); }
  txt=txt.trim(); const ta=document.createElement('textarea'); ta.value=txt||L.empty; ta.readOnly=true; ta.style.minHeight='300px'; ta.style.marginTop='12px'; $('#extra').append(ta);
  const b=document.createElement('button'); b.className='btn ghost'; b.textContent='📋 '+UI.copy; b.onclick=()=>T.copy(txt); $('#extra').append(b);
  return [{name:baseName(f.name)+'.txt', blob:new Blob([txt],{type:'text/plain;charset=utf-8'})}]; }''',
  e.chk('sep', 'Mark page breaks', True) + PAGES(e), '📝 Extract text')

# ---- compress / grayscale by rasterizing
e = E('pdfraster'); e.en['note'] = 'Pages are re-rendered as images: great for scanned documents; text will no longer be selectable.'
tool(e, r'''
async (doc,o,f,prog) => { const lib=await pdfjs(); const pdf=await lib.getDocument({data:new Uint8Array(await f.arrayBuffer())}).promise; const out=await PDFLib.PDFDocument.create();
  for(let i=1;i<=pdf.numPages;i++){ prog(`${UI.page} ${i}/${pdf.numPages}`); const pg=await pdf.getPage(i), vp1=pg.getViewport({scale:1}), vp=pg.getViewport({scale:o.dpi/72}); const c=document.createElement('canvas'); c.width=vp.width; c.height=vp.height; const ctx=c.getContext('2d');
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,c.width,c.height); await pg.render({canvasContext:ctx,viewport:vp}).promise;
    if(o.gray){ const d=ctx.getImageData(0,0,c.width,c.height), p=d.data; for(let k=0;k<p.length;k+=4){ const l=0.299*p[k]+0.587*p[k+1]+0.114*p[k+2]; p[k]=p[k+1]=p[k+2]=l; } ctx.putImageData(d,0,0); }
    const jpg=await out.embedJpg(await (await canvasToBlob(c,'image/jpeg',o.q/100)).arrayBuffer()); const p2=out.addPage([vp1.width,vp1.height]); p2.drawImage(jpg,{x:0,y:0,width:vp1.width,height:vp1.height}); }
  const b=await pdfBlob(out); const diff=Math.round((1-b.size/f.size)*100);
  return [{name:baseName(f.name)+(o.gray?'-grayscale':'-compressed')+'.pdf', blob:b, meta:'<b class="'+(diff>0?'ok':'err')+'">'+(diff>0?'−'+diff:'+'+(-diff))+'%</b>'}]; }''',
  row(e.sel('dpi', 'Resolution', [('72', '=72 DPI (smallest)'), ('100', '=100 DPI'), ('150', '=150 DPI'), ('200', '=200 DPI (sharp)')], '100'), e.rng('q', 'Image quality', 20, 95, 60, 1, '%')) +
  e.chk('gray', 'Convert to grayscale') + '<p class="muted small">{{note}}</p>', '🗜️ Compress PDF')

# ---- page count / info
e = E('pdfinfo'); e.en.update({'pages': 'Pages', 'size': 'File size', 'title': 'Title', 'author': 'Author', 'creator': 'Creator', 'producer': 'Producer', 'created': 'Created', 'modified': 'Modified', 'dims': 'Page size (first page)', 'version': 'PDF version'})
tool(e, r'''
async (doc,o,f) => { const pg=doc.getPage(0).getSize(); const v=new TextDecoder().decode(new Uint8Array(await f.slice(0,16).arrayBuffer())).match(/%PDF-([\d.]+)/);
  const rows=[[L.pages,doc.getPageCount()],[L.size,T.fmtBytes(f.size)],[L.version,v?v[1]:'-'],[L.dims,`${Math.round(pg.width)}×${Math.round(pg.height)} pt (${(pg.width/72*25.4).toFixed(0)}×${(pg.height/72*25.4).toFixed(0)} mm)`],[L.title,doc.getTitle()||'-'],[L.author,doc.getAuthor()||'-'],[L.creator,doc.getCreator()||'-'],[L.producer,doc.getProducer()||'-'],[L.created,doc.getCreationDate()?.toLocaleString()||'-'],[L.modified,doc.getModificationDate()?.toLocaleString()||'-']];
  $('#extra').innerHTML='<table class="tbl" style="margin-top:12px">'+rows.map(r=>`<tr><th>${T.esc(r[0])}</th><td>${T.esc(r[1])}</td></tr>`).join('')+'</table>';
  return [{name:baseName(f.name)+'-info.txt', blob:new Blob([rows.map(r=>r.join(': ')).join('\n')],{type:'text/plain'})}]; }''',
  '', 'ℹ️ Show info')

# =================== multi-file: merge ===================
e = E('pdfmerge'); e.en.update({'need2': 'Add at least 2 files'})
e.write('''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">📚</div><strong>{{ui.drop_files}}</strong><span>PDF + JPG/PNG · {{ui.multi_ok}}</span></div>
  <ul class="files" id="list"></ul>
  <div class="btns" style="margin-top:12px"><button class="btn" id="go" disabled>''' + e.s('action', '📚 Merge files') + '''</button>''' + e.s('sort', '=') + '''<button class="btn ghost" id="az">''' + e.s('az', 'Sort by name') + '''</button></div>
  <p class="muted small" id="msg"></p>
</div>
<div class="panel" id="results" style="display:none"><ul class="files" id="res"></ul></div>
<script>
(()=>{ const {$,dropzone,fmtBytes,resultList,pdfBlob,toast} = T; let items=[]; const R=resultList($('#res'),null,'');
function list(){ $('#list').innerHTML=''; items.forEach((it,i)=>{ const li=document.createElement('li'); li.innerHTML=`<span class="fi">${it.f.type.startsWith('image/')?'🖼️':'📄'}</span><span class="name"></span><span class="meta">${it.n?it.n+' '+UI.pages+' · ':''}${fmtBytes(it.f.size)}</span><button class="rm" data-a="up">▲</button><button class="rm" data-a="dn">▼</button><button class="rm" data-a="x">✕</button>`;
  li.querySelector('.name').textContent=it.f.name; li.querySelectorAll('button').forEach(b=>b.onclick=()=>{ const a=b.dataset.a; if(a==='x') items.splice(i,1); else { const j=a==='up'?i-1:i+1; if(j>=0&&j<items.length) [items[i],items[j]]=[items[j],items[i]]; } list(); }); $('#list').append(li); });
  $('#go').disabled=items.length<1; }
dropzone($('#drop'),{accept:'application/pdf,.pdf,image/jpeg,image/png',multiple:true,onFiles:async fs=>{ for(const f of fs){ let n=0; if(!f.type.startsWith('image/')){ try{ n=(await T.loadPdf(f)).getPageCount(); }catch(e){ toast(e.message+' — '+f.name); continue; } } items.push({f,n}); } list(); }});
$('#az').onclick=()=>{ items.sort((a,b)=>a.f.name.localeCompare(b.f.name,undefined,{numeric:true})); list(); };
$('#go').onclick=async()=>{ if(items.length<2 && !items.some(i=>i.f.type.startsWith('image/'))){ toast(L.need2); return; } $('#go').disabled=true; $('#msg').textContent='⏳ '+UI.processing; R.clear();
  try{ const out=await PDFLib.PDFDocument.create();
    for(const it of items){ if(it.f.type.startsWith('image/')){ const b=await it.f.arrayBuffer(); const im=it.f.type==='image/png'?await out.embedPng(b):await out.embedJpg(b); const p=out.addPage([im.width,im.height]); p.drawImage(im,{x:0,y:0,width:im.width,height:im.height}); }
      else { const d=await T.loadPdf(it.f); (await out.copyPages(d,d.getPageIndices())).forEach(p=>out.addPage(p)); } }
    const b=await pdfBlob(out); R.add('merged-in3ctor.pdf',b,fmtBytes(b.size)+' · '+out.getPageCount()+' '+UI.pages); $('#results').style.display=''; $('#msg').textContent=''; }
  catch(e){ $('#msg').innerHTML='<span class="err">⚠️ '+T.esc(e.message)+'</span>'; } $('#go').disabled=false; };
})();
</script>''', howto='file', libs=['pdf-lib'], accept='pdf image')

# =================== images -> PDF ===================
e = E('img2pdf')
e.write('''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">🖼️➡️📄</div><strong>{{ui.drop_files}}</strong><span>JPG, PNG, WEBP, GIF, HEIC* · {{ui.multi_ok}}</span></div>
  <ul class="files" id="list"></ul>
</div>
<div class="panel" id="set" style="display:none">
''' + row(e.sel('size', 'Page size', [('fit', 'Same as image'), ('a4', '=A4'), ('letter', '=US Letter')], 'a4'), e.sel('orient', 'Orientation', [('auto', 'Auto'), ('port', 'Portrait'), ('land', 'Landscape')]),
          e.num('margin', 'Margin (mm)', 10, 'min="0"'), e.rng('q', 'Image quality', 30, 100, 85, 1, '%')) + '''
  <div class="btns"><button class="btn" id="go">''' + e.s('action', '📄 Create PDF') + '''</button></div><p class="muted small" id="msg"></p>
</div>
<div class="panel" id="results" style="display:none"><ul class="files" id="res"></ul></div>
<script>
(()=>{ const {$,dropzone,fmtBytes,resultList,pdfBlob,loadImage,canvasToBlob,opts,bindOpts,applyPresets,toast} = T; let items=[]; const R=resultList($('#res'),null,'');
function list(){ $('#list').innerHTML=''; items.forEach((it,i)=>{ const li=document.createElement('li'); li.innerHTML='<img alt=""><span class="name"></span><span class="meta"></span><button class="rm" data-a="up">▲</button><button class="rm" data-a="dn">▼</button><button class="rm" data-a="x">✕</button>';
  li.querySelector('img').src=it.img.src; li.querySelector('.name').textContent=it.f.name; li.querySelector('.meta').textContent=it.img.naturalWidth+'×'+it.img.naturalHeight;
  li.querySelectorAll('button').forEach(b=>b.onclick=()=>{ const a=b.dataset.a; if(a==='x') items.splice(i,1); else { const j=a==='up'?i-1:i+1; if(j>=0&&j<items.length) [items[i],items[j]]=[items[j],items[i]]; } list(); }); $('#list').append(li); });
  $('#set').style.display=items.length?'':'none'; }
applyPresets(); bindOpts(()=>opts());
dropzone($('#drop'),{accept:'image/*',multiple:true,onFiles:async fs=>{ for(const f of fs){ try{ items.push({f,img:await loadImage(f)}); }catch(e){ toast(UI.cant_open+' '+f.name); } } list(); }});
$('#go').onclick=async()=>{ const o=opts(); $('#go').disabled=true; $('#msg').textContent='⏳ '+UI.processing; R.clear();
  try{ const out=await PDFLib.PDFDocument.create(), mm=2.835, m=(o.margin||0)*mm;
    for(const it of items){ const c=document.createElement('canvas'); c.width=it.img.naturalWidth; c.height=it.img.naturalHeight; const x=c.getContext('2d'); x.fillStyle='#fff'; x.fillRect(0,0,c.width,c.height); x.drawImage(it.img,0,0);
      const jpg=await out.embedJpg(await (await canvasToBlob(c,'image/jpeg',o.q/100)).arrayBuffer());
      let W,H; if(o.size==='fit'){ W=jpg.width*0.75+2*m; H=jpg.height*0.75+2*m; } else { [W,H]=o.size==='letter'?[612,792]:[595.28,841.89]; const land=o.orient==='auto'?jpg.width>jpg.height:o.orient==='land'; if(land) [W,H]=[H,W]; }
      const s=Math.min((W-2*m)/jpg.width,(H-2*m)/jpg.height), dw=jpg.width*s, dh=jpg.height*s; out.addPage([W,H]).drawImage(jpg,{x:(W-dw)/2,y:(H-dh)/2,width:dw,height:dh}); }
    const b=await pdfBlob(out); R.add('images-in3ctor.pdf',b,fmtBytes(b.size)+' · '+out.getPageCount()+' '+UI.pages); $('#results').style.display=''; $('#msg').textContent=''; }
  catch(e){ $('#msg').innerHTML='<span class="err">⚠️ '+T.esc(e.message)+'</span>'; } $('#go').disabled=false; };
})();
</script>''', howto='file', libs=['pdf-lib'], accept='image')

# =================== text -> PDF (canvas rendering: all scripts) ===================
e = E('text2pdf')
e.write('''<div class="panel">
<div class="field"><label>{{ui.input}}</label><textarea id="in" style="min-height:260px" placeholder="{{ui.text_ph}}"></textarea></div>
''' + row(e.sel('size', 'Page size', [('a4', '=A4'), ('letter', '=US Letter')]), e.num('fs', 'Font size', 12, 'min="6" max="48"'),
          e.sel('font', 'Font', [('"IBM Plex Sans Arabic",system-ui,sans-serif', 'Sans-serif'), ('Georgia,"Times New Roman",serif', 'Serif'), ('ui-monospace,Consolas,monospace', 'Monospace')]),
          e.sel('dir', 'Direction', [('auto', 'Auto'), ('ltr', '=LTR →'), ('rtl', '=← RTL')])) + '''
<div class="btns"><button class="btn" id="go">''' + e.s('action', '📄 Create PDF') + '''</button></div><p class="muted small" id="msg"></p>
</div>
<div class="panel" id="results" style="display:none"><ul class="files" id="res"></ul></div>
<script>
(()=>{ const {$,opts,resultList,pdfBlob,canvasToBlob,fmtBytes} = T; const R=resultList($('#res'),null,'');
$('#go').onclick=async()=>{ const o=opts(), txt=$('#in').value; if(!txt.trim()) return; $('#go').disabled=true; $('#msg').textContent='⏳ '+UI.processing; R.clear();
  const [PW,PH]=o.size==='letter'?[612,792]:[595.28,841.89], S=2.5, M=56, fs=(o.fs||12), lh=fs*1.5;
  const rtl = o.dir==='rtl' || (o.dir==='auto' && (txt.match(/[\\u0590-\\u08FF]/g)||[]).length > (txt.match(/[A-Za-z]/g)||[]).length);
  const c=document.createElement('canvas'); c.width=PW*S; c.height=PH*S; const x=c.getContext('2d'); x.scale(S,S); x.font=`${fs}px ${o.font}`; x.direction=rtl?'rtl':'ltr'; x.textAlign=rtl?'right':'left'; x.textBaseline='top';
  const lines=[]; const maxW=PW-2*M;
  for(const para of txt.split('\\n')){ if(!para){ lines.push(''); continue; } let cur=''; for(const w of para.split(/(\\s+)/)){ const t=cur+w; if(x.measureText(t).width>maxW && cur.trim()){ lines.push(cur.trimEnd()); cur=w.trimStart(); } else cur=t; } lines.push(cur); }
  const perPage=Math.floor((PH-2*M)/lh), out=await PDFLib.PDFDocument.create();
  for(let p=0;p<lines.length;p+=perPage){ x.setTransform(S,0,0,S,0,0); x.fillStyle='#fff'; x.fillRect(0,0,PW,PH); x.fillStyle='#111'; x.font=`${fs}px ${o.font}`;
    lines.slice(p,p+perPage).forEach((l,i)=>x.fillText(l, rtl?PW-M:M, M+i*lh));
    const png=await out.embedPng(await (await canvasToBlob(c,'image/png')).arrayBuffer()); out.addPage([PW,PH]).drawImage(png,{x:0,y:0,width:PW,height:PH}); }
  const b=await pdfBlob(out); R.add('text-in3ctor.pdf',b,fmtBytes(b.size)+' · '+out.getPageCount()+' '+UI.pages); $('#results').style.display=''; $('#msg').textContent=''; $('#go').disabled=false; };
})();
</script>''', howto='text', libs=['pdf-lib'], accept='text')

# =================== sign PDF ===================
e = E('pdfsign'); e.en.update({'draw': 'Draw your signature', 'or': 'or type it', 'clear': 'Clear', 'place': 'Click on the page to place the signature', 'pageno': 'Page'})
e.write('''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">✍️</div><strong>{{ui.drop_file}}</strong><span>PDF · {{ui.local_only}}</span></div>
</div>
<div class="panel" id="sig" style="display:none">
  <label>{{draw}}</label>
  <canvas id="pad" width="600" height="180" style="width:100%;max-width:600px;border:1px dashed var(--border);border-radius:10px;background:#fff;touch-action:none;cursor:crosshair"></canvas>
  <div class="row" style="margin-top:8px"><div class="field"><label>{{or}}</label><input type="text" id="typed" placeholder="Your Name" style="font-family:'Brush Script MT','Segoe Script',cursive;font-size:22px"></div>''' + e.color('ink', 'Ink color', '#1a2b8c') + '''</div>
  <button class="btn ghost sm" id="clr">{{clear}}</button>
  <hr style="border:0;border-top:1px solid var(--border);margin:16px 0">
  <div class="row"><div class="field"><label>{{pageno}}</label><input type="number" id="pg" value="1" min="1"></div>''' + e.rng('w', 'Signature width', 5, 60, 25, 1, '%') + '''</div>
  <p class="muted small">{{place}}</p>
  <div class="preview" style="position:relative;padding:0"><canvas id="view" class="full" style="cursor:copy"></canvas></div>
  <div class="btns" style="margin-top:12px"><button class="btn" id="go">''' + e.s('action', '✍️ Sign & download') + '''</button></div>
</div>
<script>
(()=>{ const {$,dropzone,pdfjs,loadPdf,pdfBlob,download,baseName,canvasToBlob} = T; let file, pdf, place={x:.6,y:.85}, drew=false;
const pad=$('#pad'), px=pad.getContext('2d'); let down=false;
const pos=e=>{ const r=pad.getBoundingClientRect(); return [(e.clientX-r.left)*pad.width/r.width,(e.clientY-r.top)*pad.height/r.height]; };
pad.onpointerdown=e=>{ down=true; drew=true; px.beginPath(); px.moveTo(...pos(e)); pad.setPointerCapture(e.pointerId); };
pad.onpointermove=e=>{ if(!down) return; px.lineTo(...pos(e)); px.strokeStyle=$('[data-opt=ink]').value; px.lineWidth=3.2; px.lineCap='round'; px.lineJoin='round'; px.stroke(); };
pad.onpointerup=()=>{ down=false; show(); };
$('#clr').onclick=()=>{ px.clearRect(0,0,pad.width,pad.height); drew=false; $('#typed').value=''; show(); };
$('#typed').oninput=()=>{ px.clearRect(0,0,pad.width,pad.height); px.fillStyle=$('[data-opt=ink]').value; px.font="64px 'Brush Script MT','Segoe Script','Lucida Handwriting',cursive"; px.textBaseline='middle'; px.fillText($('#typed').value,20,95); drew=!!$('#typed').value; show(); };
function trimmed(){ const d=px.getImageData(0,0,pad.width,pad.height).data; let x0=pad.width,y0=pad.height,x1=0,y1=0; for(let y=0;y<pad.height;y++) for(let x=0;x<pad.width;x++) if(d[(y*pad.width+x)*4+3]>10){ x0=Math.min(x0,x); x1=Math.max(x1,x); y0=Math.min(y0,y); y1=Math.max(y1,y); }
  if(x1<=x0) return null; const c=document.createElement('canvas'); c.width=x1-x0+8; c.height=y1-y0+8; c.getContext('2d').drawImage(pad,x0-4,y0-4,c.width,c.height,0,0,c.width,c.height); return c; }
async function show(){ if(!pdf) return; const n=Math.min(pdf.numPages,Math.max(1,+$('#pg').value||1)); const pg=await pdf.getPage(n), vp=pg.getViewport({scale:1.3}); const v=$('#view'); v.width=vp.width; v.height=vp.height; const x=v.getContext('2d'); await pg.render({canvasContext:x,viewport:vp}).promise;
  const s=trimmed(); if(s){ const w=v.width*$('[data-opt=w]').value/100, h=w*s.height/s.width; x.drawImage(s,place.x*v.width-w/2,place.y*v.height-h/2,w,h); } }
$('#view').onclick=e=>{ const r=e.target.getBoundingClientRect(); place={x:(e.clientX-r.left)/r.width,y:(e.clientY-r.top)/r.height}; show(); };
['#pg','[data-opt=w]','[data-opt=ink]'].forEach(s=>$(s).addEventListener('input',()=>{ $('[data-val=w]')&&($('[data-val=w]').textContent=$('[data-opt=w]').value); if(s==='[data-opt=ink]' && $('#typed').value) $('#typed').oninput(); show(); }));
dropzone($('#drop'),{accept:'application/pdf,.pdf',onFiles:async fs=>{ file=fs[0]; const lib=await pdfjs(); pdf=await lib.getDocument({data:new Uint8Array(await file.arrayBuffer())}).promise; $('#pg').max=pdf.numPages; $('#sig').style.display=''; show(); }});
$('#go').onclick=async()=>{ const s=trimmed(); if(!s||!file) return; const doc=await loadPdf(file); const png=await doc.embedPng(await (await canvasToBlob(s,'image/png')).arrayBuffer());
  const p=doc.getPage(Math.min(doc.getPageCount(),Math.max(1,+$('#pg').value||1))-1); const {width:W,height:H}=p.getSize(); const w=W*$('[data-opt=w]').value/100, h=w*s.height/s.width;
  p.drawImage(png,{x:place.x*W-w/2,y:H-place.y*H-h/2,width:w,height:h}); download(await pdfBlob(doc), baseName(file.name)+'-signed.pdf'); };
})();
</script>''', howto='file', libs=['pdf-lib'], accept='pdf')
print('pdf engines ok')
