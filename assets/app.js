/* shared helpers — everything runs locally in the browser */
(function(){
  const UI = window.UI || {};
  const u = (k, v={}) => (UI[k] || k).replace(/\{(\w+)\}/g, (m, x) => v[x] ?? m);
  const $ = (s, r=document) => r.querySelector(s);
  const $$ = (s, r=document) => Array.from(r.querySelectorAll(s));

  let toastEl, toastT;
  function toast(msg){
    if(!toastEl){ toastEl = document.createElement('div'); toastEl.className='toast'; document.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add('show');
    clearTimeout(toastT); toastT = setTimeout(()=>toastEl.classList.remove('show'), 2400);
  }
  function download(data, name){
    const href = (data instanceof Blob) ? URL.createObjectURL(data) : data;
    const a = document.createElement('a'); a.href = href; a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    if(data instanceof Blob) setTimeout(()=>URL.revokeObjectURL(href), 10000);
  }
  async function copy(text){
    try{ await navigator.clipboard.writeText(text); }
    catch(e){ const t=document.createElement('textarea'); t.value=text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); }
    toast(u('copied'));
  }
  function fmtBytes(b){
    if(!isFinite(b)) return '-';
    const s=['B','KB','MB','GB']; let i=0; while(b>=1024 && i<s.length-1){ b/=1024; i++; }
    return (i? b.toFixed(b<10?2:1) : b) + ' ' + s[i];
  }
  const nf = (x, d=2) => Number(x).toLocaleString('en-US',{maximumFractionDigits:d});
  const baseName = n => n.replace(/\.[^.]+$/, '');
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  /* ---------- file handoff from the home "drop any file" box (IndexedDB) ---------- */
  const IDB = () => new Promise((res, rej) => { const r = indexedDB.open('in3ctor', 1); r.onupgradeneeded = () => r.result.createObjectStore('kv'); r.onsuccess = () => res(r.result); r.onerror = rej; });
  async function idbSet(k, v){ const db = await IDB(); return new Promise(r => { const tx = db.transaction('kv','readwrite'); tx.objectStore('kv').put(v, k); tx.oncomplete = r; }); }
  async function idbTake(k){ const db = await IDB(); return new Promise(r => { const tx = db.transaction('kv','readwrite'), st = tx.objectStore('kv'); const g = st.get(k); g.onsuccess = () => { st.delete(k); r(g.result); }; }); }

  function accepts(accept, f){
    if(!accept) return true;
    return accept.split(',').map(s=>s.trim()).some(a => a.endsWith('/*') ? f.type.startsWith(a.slice(0,-1)) : (a.startsWith('.') ? f.name.toLowerCase().endsWith(a) : f.type===a));
  }
  function dropzone(el, opts){
    const input = el.querySelector('input[type=file]');
    if(opts.accept) input.accept = opts.accept;
    input.multiple = !!opts.multiple;
    const give = files => { files = files.filter(f => accepts(opts.accept, f)); if(!files.length){ toast(u('bad_type')); return; } opts.onFiles(opts.multiple ? files : [files[0]]); };
    el.addEventListener('click', e => { if(e.target!==input) input.click(); });
    el.addEventListener('keydown', e => { if(e.key==='Enter'||e.key===' '){ e.preventDefault(); input.click(); } });
    el.tabIndex = 0; el.setAttribute('role','button');
    input.addEventListener('change', () => { if(input.files.length) give(Array.from(input.files)); input.value=''; });
    ['dragenter','dragover'].forEach(ev => el.addEventListener(ev, e => { e.preventDefault(); el.classList.add('over'); }));
    ['dragleave','drop'].forEach(ev => el.addEventListener(ev, e => { e.preventDefault(); el.classList.remove('over'); }));
    el.addEventListener('drop', e => give(Array.from(e.dataTransfer.files)));
    // paste images/files from clipboard
    document.addEventListener('paste', e => { if(['INPUT','TEXTAREA'].includes(document.activeElement.tagName)) return; const fs = Array.from(e.clipboardData?.files || []); if(fs.length) give(fs); });
    // files handed over from the home page
    idbTake('handoff').then(h => { if(h && Date.now()-h.t < 120000 && h.files?.length){ const fs = h.files.map(x => new File([x.blob], x.name, {type: x.type})); give(fs); } }).catch(()=>{});
  }
  function loadImage(src){
    return new Promise((res, rej) => {
      const img = new Image(); img.onload = () => res(img); img.onerror = () => rej(new Error(u('cant_open')));
      img.src = (src instanceof Blob) ? URL.createObjectURL(src) : src;
    });
  }
  const canvasToBlob = (c, type='image/png', q=0.92) => new Promise(r => c.toBlob(r, type, q));
  const readAs = (file, how='arrayBuffer') => new Promise((res, rej) => {
    const fr = new FileReader(); fr.onload = () => res(fr.result); fr.onerror = rej;
    if(how==='text') fr.readAsText(file); else if(how==='dataURL') fr.readAsDataURL(file); else fr.readAsArrayBuffer(file);
  });
  const extFor = t => ({'image/jpeg':'jpg','image/png':'png','image/webp':'webp','image/avif':'avif','image/gif':'gif','image/bmp':'bmp','image/x-icon':'ico','application/pdf':'pdf','audio/wav':'wav','audio/mpeg':'mp3','video/mp4':'mp4','video/webm':'webm','audio/webm':'webm'}[t] || 'bin');

  /* ---------- tiny ZIP (store) ---------- */
  const crcT = (() => { const t = new Uint32Array(256); for(let n=0;n<256;n++){ let c=n; for(let k=0;k<8;k++) c = c&1 ? 0xEDB88320^(c>>>1) : c>>>1; t[n]=c>>>0; } return t; })();
  const crc32 = b => { let c = 0xFFFFFFFF; for(let i=0;i<b.length;i++) c = crcT[(c^b[i])&255]^(c>>>8); return (c^0xFFFFFFFF)>>>0; };
  async function zip(files){
    const enc = new TextEncoder(), parts = [], cd = []; let off = 0; const used = {};
    for(const f of files){
      let name = f.name; if(used[name]){ const i = name.lastIndexOf('.'); name = (i>0? name.slice(0,i):name) + '-' + (++used[f.name]) + (i>0? name.slice(i):''); } else used[name]=1;
      const data = f.data instanceof Blob ? new Uint8Array(await f.data.arrayBuffer()) : (typeof f.data === 'string' ? enc.encode(f.data) : f.data);
      const nb = enc.encode(name), crc = crc32(data);
      const h = new DataView(new ArrayBuffer(30)); h.setUint32(0,0x04034b50,true); h.setUint16(4,20,true); h.setUint16(6,0x0800,true);
      h.setUint32(14,crc,true); h.setUint32(18,data.length,true); h.setUint32(22,data.length,true); h.setUint16(26,nb.length,true);
      parts.push(h.buffer, nb, data);
      const c = new DataView(new ArrayBuffer(46)); c.setUint32(0,0x02014b50,true); c.setUint16(4,20,true); c.setUint16(6,20,true); c.setUint16(8,0x0800,true);
      c.setUint32(16,crc,true); c.setUint32(20,data.length,true); c.setUint32(24,data.length,true); c.setUint16(28,nb.length,true); c.setUint32(42,off,true);
      cd.push(c.buffer, nb); off += 30 + nb.length + data.length;
    }
    const cdSize = cd.reduce((a,x)=>a+(x.byteLength||x.length),0);
    const end = new DataView(new ArrayBuffer(22)); end.setUint32(0,0x06054b50,true); end.setUint16(8,files.length,true); end.setUint16(10,files.length,true);
    end.setUint32(12,cdSize,true); end.setUint32(16,off,true);
    return new Blob([...parts, ...cd, end.buffer], {type:'application/zip'});
  }

  /* ---------- result list ---------- */
  function resultList(ul, allBtn, zipName){
    const items = [];
    if(allBtn) allBtn.onclick = async () => { if(items.length===1) return download(items[0].blob, items[0].name); download(await zip(items.map(i=>({name:i.name,data:i.blob}))), zipName); };
    return {
      clear(){ items.length = 0; ul.innerHTML = ''; if(allBtn) allBtn.disabled = true; },
      add(name, blob, meta=''){
        items.push({name, blob}); if(allBtn) allBtn.disabled = false;
        const li = document.createElement('li');
        li.innerHTML = (blob.type.startsWith('image/') ? '<img alt="">' : '<span class="fi">📄</span>') + '<span class="name"></span><span class="meta"></span><button class="btn sm">⬇ ' + esc(u('download')) + '</button>';
        if(li.querySelector('img')) li.querySelector('img').src = URL.createObjectURL(blob);
        li.querySelector('.name').textContent = name; li.querySelector('.meta').innerHTML = meta;
        li.querySelector('button').onclick = () => download(blob, name);
        ul.appendChild(li);
      },
      get count(){ return items.length; }
    };
  }

  /* ---------- page ranges & PDF ---------- */
  function parseRanges(spec, n){
    spec = String(spec||'').replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[،؛;]/g, ',').trim();
    if(!spec) return [...Array(n).keys()];
    const out = [];
    for(const part of spec.split(',')){
      const p = part.trim(); if(!p) continue;
      const m = /^(\d*)\s*-\s*(\d*)$/.exec(p);
      let a, b; if(m){ a = m[1] ? +m[1] : 1; b = m[2] ? +m[2] : n; } else if(/^\d+$/.test(p)){ a = b = +p; } else throw new Error(u('range_fmt',{p}));
      if(a < 1 || b > n || a > b) throw new Error(u('range_err',{n,p}));
      for(let i=a;i<=b;i++) out.push(i-1);
    }
    return out;
  }
  async function loadPdf(file){
    const buf = await file.arrayBuffer();
    try{ return await PDFLib.PDFDocument.load(buf, {ignoreEncryption:true}); }
    catch(e){ throw new Error(u('pdf_err')); }
  }
  const pdfBlob = async doc => new Blob([await doc.save()], {type:'application/pdf'});
  let pdfjsP;
  function pdfjs(){
    return pdfjsP || (pdfjsP = import('/assets/lib/pdfjs/pdf.min.js').then(m => { m.GlobalWorkerOptions.workerSrc = '/assets/lib/pdfjs/pdf.worker.min.js'; return m; }));
  }
  let ffP;
  function ffmpeg(onLog){ // lazy-load ffmpeg.wasm (single thread)
    return ffP || (ffP = (async () => {
      const { FFmpeg } = await import('/assets/lib/ffmpeg/ffmpeg/index.js');
      const ff = new FFmpeg();
      await ff.load({ coreURL: '/assets/lib/ffmpeg/core/ffmpeg-core.js', wasmURL: '/assets/lib/ffmpeg/core/ffmpeg-core.wasm' });
      return ff;
    })());
  }

  /* ---------- generic option reader used by many engines ---------- */
  function opts(root=document){
    const o = {};
    $$('[data-opt]', root).forEach(el => o[el.dataset.opt] = el.type==='checkbox' ? el.checked : (el.type==='range'||el.type==='number') ? (el.value===''? NaN : parseFloat(el.value)) : el.value);
    $$('.seg[data-seg]', root).forEach(s => { const a = s.querySelector('.active'); o[s.dataset.seg] = a ? a.dataset.v : ''; });
    $$('[data-show]', root).forEach(el => { const [k,v] = el.dataset.show.split('='); el.style.display = v.split('|').includes(String(o[k])) ? '' : 'none'; });
    $$('[data-val]', root).forEach(el => { const src = $('[data-opt="'+el.dataset.val+'"]', root); if(src) el.textContent = src.value; });
    return o;
  }
  function bindOpts(cb, root=document){
    $$('.seg button', root).forEach(b => b.addEventListener('click', () => { b.parentNode.querySelectorAll('button').forEach(x=>x.classList.remove('active')); b.classList.add('active'); cb(); }));
    $$('[data-opt]', root).forEach(el => el.addEventListener('input', cb));
  }
  // apply page presets P to options: P.set = {opt: value}
  function applyPresets(root=document){
    const set = (window.P && window.P.set) || {};
    for(const [k, v] of Object.entries(set)){
      const seg = $(`.seg[data-seg="${k}"]`, root);
      if(seg){ seg.querySelectorAll('button').forEach(b => b.classList.toggle('active', b.dataset.v === String(v))); continue; }
      const el = $(`[data-opt="${k}"]`, root);
      if(el){ if(el.type==='checkbox') el.checked = !!v; else el.value = v; }
    }
  }


  // ---- swap leading emoji in buttons/labels for vector icons (runtime text included)
  const EMO = {}/*EMO*/;
  const EMO_KEYS = Object.keys(EMO).sort((a,b)=>b.length-a.length);
  const svgIco = n => '<svg class="i" aria-hidden="true"><use href="/assets/icons.svg?v=__ICONV__#i-' + n + '"/></svg>';
  function deco(root){
    const sel = 'button, .btn, label, .seg button, .fi, .big, a, summary, .badge, .lang-bar';
    const els = root.matches && root.matches(sel) ? [root] : [];
    (root.querySelectorAll ? root.querySelectorAll(sel) : []).forEach(e => els.push(e));
    els.forEach(el => {
      const tn = el.firstChild; if(!tn || tn.nodeType !== 3) return;
      const t = tn.nodeValue.replace(/^\s+/, ''); if(!t) return;
      const k = EMO_KEYS.find(k => t.startsWith(k)); if(!k) return;
      let rest = t.slice(k.length).replace(/^️/, '');
      const span = document.createElement('span'); span.innerHTML = svgIco(EMO[k]);
      el.insertBefore(span.firstChild, tn); tn.nodeValue = rest.trim() ? ' ' + rest.replace(/^\s+/, '') : '';
    });
  }
  let decoQ = new Set(), decoT = 0;
  function decoLater(n){ decoQ.add(n); if(!decoT) decoT = requestAnimationFrame(() => { decoT = 0; const q = [...decoQ]; decoQ.clear(); q.forEach(x => x.isConnected && deco(x)); }); }
  document.addEventListener('DOMContentLoaded', () => {
    deco(document.body);
    new MutationObserver(ms => ms.forEach(m => { const t = m.type === 'characterData' ? m.target.parentElement : m.target; if(t) decoLater(t); }))
      .observe(document.body, {childList: true, subtree: true, characterData: true});
  });

  /* ---------- shell: sidebar + theme ---------- */
  document.addEventListener('DOMContentLoaded', () => {
    const root = document.documentElement, scrim = $('#sbScrim');
    const save = (k, v) => { try{ v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); }catch(e){} };
    const closeDrawer = () => { root.classList.remove('sb-open'); if(scrim) scrim.hidden = true; };
    const ob = $('#sbOpen');
    if(ob) ob.addEventListener('click', () => { const o = !root.classList.contains('sb-open'); root.classList.toggle('sb-open', o); if(scrim) scrim.hidden = !o; });
    if(scrim) scrim.addEventListener('click', closeDrawer);
    document.addEventListener('keydown', e => { if(e.key === 'Escape') closeDrawer(); });
    const cb = $('#sbCollapse');
    if(cb) cb.addEventListener('click', () => { const c = root.dataset.sb === 'c'; if(c){ delete root.dataset.sb; save('in3sb', null); } else { root.dataset.sb = 'c'; save('in3sb', 'c'); } });
    const tb = $('#themeBtn');
    if(tb) tb.addEventListener('click', () => {
      const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
      root.dataset.theme = dark ? 'light' : 'dark'; save('in3theme', root.dataset.theme);
    });
    const cur = $('.sb-sub a.on'); if(cur) cur.scrollIntoView({block:'nearest'});
    const sg = $('.search-go'), q = $('#q');
    if(sg && q) sg.addEventListener('click', () => { q.focus(); q.dispatchEvent(new Event('input')); const tl = $('#tools'); if(q.value.trim() && tl) tl.scrollIntoView({behavior:'smooth', block:'start'}); });
    if(q) q.addEventListener('keydown', e => { if(e.key === 'Enter'){ e.preventDefault(); const tl = $('#tools'); if(tl) tl.scrollIntoView({behavior:'smooth', block:'start'}); } });
    if(q && location.hash === '#q') setTimeout(() => q.focus(), 50);
  });
  window.T = { u, $, $$, toast, download, copy, fmtBytes, nf, baseName, esc, dropzone, loadImage, canvasToBlob, readAs, extFor, zip, resultList, parseRanges, loadPdf, pdfBlob, pdfjs, ffmpeg, opts, bindOpts, applyPresets, idbSet };

  /* ---------- global behaviors ---------- */
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-copy]'); if(!b) return;
    const t = $(b.dataset.copy); if(t) copy(t.value !== undefined ? t.value : t.textContent);
  });

  document.addEventListener('DOMContentLoaded', () => {
  // language switcher: go to same page in another language
  const sel = $('#langSel');
  if(sel) sel.addEventListener('change', () => {
    const pre = window.LPRE || ''; let path = location.pathname;
    if(pre && path.startsWith(pre + '/')) path = path.slice(pre.length);
    try{ localStorage.setItem('in3lang', sel.value); }catch(e){}
    location.href = (sel.value === (window.DEFLANG||'en') ? '' : '/' + sel.value) + path + location.search;
  });
  // suggest the visitor's language once (no automatic redirect)
  try{
    const saved = localStorage.getItem('in3lang'); const nav = (navigator.language||'en').slice(0,2);
    const avail = sel ? Array.from(sel.options).map(o=>o.value) : [];
    if(!saved && nav !== window.LANG && avail.includes(nav)){
      const bar = document.createElement('div'); bar.className = 'lang-bar';
      const name = sel.querySelector(`option[value="${nav}"]`).textContent;
      bar.innerHTML = `<span>🌐</span><a href="#">${esc(name)}</a><button aria-label="close">✕</button>`;
      bar.querySelector('a').onclick = e => { e.preventDefault(); sel.value = nav; sel.dispatchEvent(new Event('change')); };
      bar.querySelector('button').onclick = () => { bar.remove(); try{ localStorage.setItem('in3lang', window.LANG); }catch(e){} };
      document.body.appendChild(bar);
    }
  }catch(e){}

  // favorites (tool pages: star button; home: favorites row)
  const favKey = 'in3fav';
  const getFav = () => { try{ return JSON.parse(localStorage.getItem(favKey)||'[]'); }catch(e){ return []; } };
  const head = $('.tool-head');
  if(head && $('.tool')){
    const slug = location.pathname.replace(window.LPRE||'', '').replace(/^\/|\/$/g, '');
    const b = document.createElement('button'); b.className = 'fav-btn';
    const paint = () => { const on = getFav().includes(slug); b.textContent = on ? '★' : '☆'; b.title = on ? u('in_fav') : u('add_fav'); b.classList.toggle('on', on); };
    b.onclick = () => { let f = getFav(); f = f.includes(slug) ? f.filter(x=>x!==slug) : [slug, ...f].slice(0,24); try{ localStorage.setItem(favKey, JSON.stringify(f)); }catch(e){} paint(); };
    paint(); head.appendChild(b);
  }

  // home: search, category filter, universal drop, favorites
  const q = $('#q');
  if(q){
    const cards = $$('#tools .tool-card'), sections = $$('.cat-section'), empty = $('.empty');
    const norm = s => s.toLowerCase().normalize('NFKD').replace(/[̀-ًͯ-ٰٟ]/g,'').replace(/[أإآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/ك/g,'ک');
    cards.forEach(c => c._s = norm(c.dataset.s));
    let cat = 'all';
    function apply(){
      const words = norm(q.value.trim()).split(/\s+/).filter(Boolean); let shown = 0;
      cards.forEach(c => { const ok = words.every(w => c._s.includes(w)) && (cat==='all' || c.dataset.cat===cat); c.style.display = ok?'':'none'; if(ok) shown++; });
      sections.forEach(s => s.style.display = $$('.tool-card', s).some(c => c.style.display!=='none') ? '' : 'none');
      empty.style.display = shown ? 'none' : 'block';
    }
    q.addEventListener('input', apply);
    const qs = new URLSearchParams(location.search).get('q'); if(qs){ q.value = qs; apply(); }
    $$('.cat-btn').forEach(b => b.addEventListener('click', () => { $$('.cat-btn').forEach(x=>x.classList.remove('active')); b.classList.add('active'); cat = b.dataset.cat; apply(); }));
    document.addEventListener('keydown', e => { if((e.key==='k' && (e.metaKey||e.ctrlKey)) || (e.key==='/' && !['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName))){ e.preventDefault(); q.focus(); } });

    const fav = getFav(), fg = $('#favGrid');
    if(fav.length && fg){ fav.forEach(s => { const c = cards.find(c => c.getAttribute('href').replace(window.LPRE||'','').replace(/^\/|\/$/g,'') === s); if(c) fg.appendChild(c.cloneNode(true)); }); if(fg.children.length) $('#recent').hidden = false; }

    const uni = $('#uni');
    if(uni){
      const input = uni.querySelector('input');
      const kind = f => { const t = f.type, n = f.name.toLowerCase();
        if(t==='application/pdf' || n.endsWith('.pdf')) return 'pdf';
        if(t.startsWith('image/') || /\.(svg|heic|ico)$/.test(n)) return 'image';
        if(t.startsWith('video/')) return 'video'; if(t.startsWith('audio/')) return 'audio';
        if(/\.(json|csv|txt|md|xml|yaml|yml|html|css|js|sql|tsv)$/.test(n) || t.startsWith('text/')) return 'text';
        return 'any'; };
      async function handle(files){
        if(!files.length) return; const k = kind(files[0]);
        await idbSet('handoff', {t: Date.now(), files: files.map(f => ({name: f.name, type: f.type, blob: f}))});
        const matches = cards.filter(c => c.dataset.accept && c.dataset.accept.split(' ').includes(k));
        $('#uniName').textContent = files.length > 1 ? files.length + ' files' : files[0].name;
        const g = $('#uniGrid'); g.innerHTML = '';
        if(!matches.length) g.innerHTML = '<p class="muted">' + esc(u('uni_none')) + '</p>';
        matches.slice(0, 24).forEach(c => g.appendChild(c.cloneNode(true)));
        $('#uniRes').hidden = false; $('#uniRes').scrollIntoView({behavior:'smooth', block:'nearest'});
      }
      uni.addEventListener('click', e => { if(e.target!==input) input.click(); });
      input.addEventListener('change', () => { handle(Array.from(input.files)); input.value=''; });
      ['dragenter','dragover'].forEach(ev => uni.addEventListener(ev, e => { e.preventDefault(); uni.classList.add('over'); }));
      ['dragleave','drop'].forEach(ev => uni.addEventListener(ev, e => { e.preventDefault(); uni.classList.remove('over'); }));
      uni.addEventListener('drop', e => handle(Array.from(e.dataTransfer.files)));
    }
  }
  });
})();
