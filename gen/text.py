"""Input -> output text engines."""
from common import E, row, show

TPL = '''{opts}
<div class="panel">
<div class="row">
  <div class="field"><label for="in">{{{{ui.input}}}}</label><textarea id="in" class="{cls}" placeholder="{ph}" spellcheck="false"></textarea></div>
  <div class="field"><label for="out">{{{{ui.output}}}}</label><textarea id="out" class="{cls}" readonly spellcheck="false"></textarea></div>
</div>
<div class="btns"><button class="btn" data-copy="#out">📋 {{{{ui.copy}}}}</button><button class="btn ghost" id="dl">⬇ {{{{ui.download}}}}</button><button class="btn ghost" id="swap">⇅ {{{{ui.use_output}}}}</button><button class="btn ghost" id="clr">{{{{ui.clear}}}}</button></div>
<p id="info" class="muted small" style="margin:10px 0 0"></p>
</div>
<script>
(()=>{{ const {{$,$$,opts,bindOpts,applyPresets,download,readAs}} = T;
const F=(s,v={{}})=>String(s).replace(/\\{{(\\w+)\\}}/g,(m,x)=>v[x]??m);
const fn = {fn};
function run(){{ const s=$('#in').value, info=$('#info'); info.textContent='';
  Promise.resolve().then(()=>fn(s, opts(), info)).then(r=>{{ $('#out').value = r ?? ''; $('#out').style.color=''; }})
  .catch(e=>{{ $('#out').value = '⚠️ ' + e.message; $('#out').style.color='var(--err)'; }}); }}
applyPresets(); bindOpts(run);
let t; $('#in').addEventListener('input', ()=>{{ clearTimeout(t); t=setTimeout(run, $('#in').value.length>200000?300:30); }});
$('#in').addEventListener('dragover', e=>e.preventDefault());
$('#in').addEventListener('drop', async e=>{{ const f=e.dataTransfer.files[0]; if(!f) return; e.preventDefault(); $('#in').value = await readAs(f,'text'); run(); }});
$('#swap').onclick = () => {{ $('#in').value = $('#out').value; run(); }};
$('#clr').onclick = () => {{ $('#in').value=''; run(); $('#in').focus(); }};
$('#dl').onclick = () => download(new Blob([$('#out').value],{{type:'text/plain;charset=utf-8'}}), '{ext_name}');
run();
}})();
</script>
'''

def tool(name, fn, opts='', ph='', mono=False, en=None, libs=None, ext_name='result.txt', accept='text'):
    e = E(name) if not isinstance(name, E) else name
    if en: e.en.update(en)
    body = TPL.format(opts=('<div class="panel">' + opts + '</div>') if opts else '', ph=ph or '{{ui.text_ph}}', cls='mono' if mono else '', fn=fn.strip(), ext_name=ext_name)
    e.write(body, howto='text', libs=libs or [], accept=accept)

# ======================= TEXT =======================
e = E('case')
tool(e, r'''(s,o) => { const w = s => s.replace(/([a-z0-9])([A-Z])/g,'$1 $2').split(/[^\p{L}\p{N}]+/u).filter(Boolean);
  const L1 = f => s.split('\n').map(l => f(w(l))).join('\n'), cap = x => x.charAt(0).toUpperCase()+x.slice(1).toLowerCase();
  switch(o.mode){
   case 'upper': return s.toUpperCase(); case 'lower': return s.toLowerCase();
   case 'title': return s.toLowerCase().replace(/(^|[\s\-("'])(\p{L})/gu,(m,a,b)=>a+b.toUpperCase());
   case 'sentence': return s.toLowerCase().replace(/(^\s*|[.!?؟。]\s+|\n\s*)(\p{L})/gu,(m,a,b)=>a+b.toUpperCase());
   case 'camel': return L1(a=>a.map((x,i)=>i?cap(x):x.toLowerCase()).join(''));
   case 'pascal': return L1(a=>a.map(cap).join(''));
   case 'snake': return L1(a=>a.map(x=>x.toLowerCase()).join('_'));
   case 'kebab': return L1(a=>a.map(x=>x.toLowerCase()).join('-'));
   case 'constant': return L1(a=>a.map(x=>x.toUpperCase()).join('_'));
   case 'dot': return L1(a=>a.map(x=>x.toLowerCase()).join('.'));
   case 'alt': { let i=0; return [...s].map(c=>/\p{L}/u.test(c)?(i++%2?c.toUpperCase():c.toLowerCase()):c).join(''); }
   case 'toggle': return [...s].map(c=>c===c.toUpperCase()?c.toLowerCase():c.toUpperCase()).join('');
  } }''',
 e.seg('mode', [('upper','=UPPERCASE'),('lower','=lowercase'),('title','=Title Case'),('sentence','=Sentence case'),('camel','=camelCase'),('pascal','=PascalCase'),('snake','=snake_case'),('kebab','=kebab-case'),('constant','=CONSTANT_CASE'),('dot','=dot.case'),('alt','=aLtErNaTiNg'),('toggle','=tOGGLE cASE')]))

e = E('dedupe'); e.en['m'] = 'Removed {d} duplicate lines — {n} lines left.'
tool(e, r'''(s,o,info) => { const seen=new Set(), out=[]; let d=0;
  for(const l of s.split('\n')){ let k=o.trim?l.trim():l; if(!o.cs) k=k.toLowerCase(); if(o.skip && !k){ out.push(l); continue; }
    if(seen.has(k)){ d++; continue; } seen.add(k); out.push(o.trim?l.trim():l); }
  if(s) info.textContent = F(L.m,{d,n:out.length}); return out.join('\n'); }''',
 e.chk('trim','Ignore spaces at the start and end of lines',True)+' '+e.chk('cs','Case sensitive (A ≠ a)')+' '+e.chk('skip','Keep empty lines'))

e = E('sortlines')
tool(e, r'''(s,o) => { let a = s.split('\n'); if(o.empty) a=a.filter(l=>l.trim()); if(o.trim) a=a.map(l=>l.trim());
  const col = new Intl.Collator([document.documentElement.lang,'en'],{numeric:true,sensitivity:'base'});
  switch(o.mode){ case 'az': a.sort(col.compare); break; case 'za': a.sort(col.compare).reverse(); break;
   case 'num': a.sort((x,y)=>(parseFloat(x.replace(/[^\d.-]/g,''))||0)-(parseFloat(y.replace(/[^\d.-]/g,''))||0)); break;
   case 'len': a.sort((x,y)=>x.length-y.length); break; case 'lenr': a.sort((x,y)=>y.length-x.length); break;
   case 'rev': a.reverse(); break; case 'rand': for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];} break; }
  return a.join('\n'); }''',
 e.seg('mode',[('az','A → Z'),('za','Z → A'),('num','Numeric'),('len','Shortest first'),('lenr','Longest first'),('rev','Reverse order'),('rand','Shuffle')]) + e.chk('empty','Remove empty lines',True) + ' ' + e.chk('trim','Trim lines'))

e = E('clean')
tool(e, r'''(s,o) => { let r=s;
  if(o.inv) r=r.replace(/[\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF\u00AD]/g,'');
  if(o.tabs) r=r.replace(/\t/g,' ');
  if(o.spaces) r=r.replace(/[ \u00A0\u2000-\u200A\u3000]{2,}/g,' ');
  if(o.trim) r=r.split('\n').map(l=>l.trim()).join('\n');
  if(o.empty) r=r.replace(/\n\s*\n+/g,'\n'); else if(o.multi) r=r.replace(/\n{3,}/g,'\n\n');
  if(o.join) r=r.replace(/\s*\n\s*/g,' ');
  if(o.tatweel) r=r.replace(/\u0640/g,'');
  if(o.quotes) r=r.replace(/[“”«»„]/g,'"').replace(/[‘’‚]/g,"'");
  return r.trim(); }''',
 e.chk('spaces','Merge repeated spaces',True)+' '+e.chk('trim','Trim each line',True)+' '+e.chk('multi','Reduce consecutive empty lines',True)+' '+e.chk('empty','Remove all empty lines')+' '+
 e.chk('join','Join all lines into one (remove line breaks)')+' '+e.chk('tabs','Convert tabs to spaces',True)+' '+e.chk('inv','Remove invisible characters',True)+' '+e.chk('quotes','Straighten smart quotes')+' '+e.chk('tatweel','Remove Arabic tatweel (ـ)'))

e = E('removechars')
tool(e, r'''(s,o) => { const P={num:/[\p{N}]/gu, punct:/[\p{P}]/gu, emoji:/(\p{Extended_Pictographic}|\uFE0F|\u200D|[\u{1F3FB}-\u{1F3FF}])/gu, latin:/[A-Za-z\u00C0-\u024F]/g, arabic:/[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]/g, symbols:/[^\p{L}\p{N}\s]/gu, spaces:/\s+/g, nonascii:/[^\x00-\x7F]/g, html:/<[^>]*>/g};
  let r=s; (o.what||'').split(',').forEach(k=>{ if(P[k]) r=r.replace(P[k], ''); }); if(o.custom) r=r.split('').filter(c=>!o.custom.includes(c)).join(''); return r; }''',
 e.seg('what',[('num','Numbers'),('punct','Punctuation'),('emoji','Emojis'),('symbols','Symbols & special characters'),('latin','Latin letters'),('arabic','Arabic letters'),('nonascii','Non-ASCII'),('spaces','All spaces')]) +
 e.txt('custom','Also remove these characters'))

e = E('reverse')
tool(e, r'''(s,o) => o.mode==='chars' ? [...new Intl.Segmenter().segment(s)].map(x=>x.segment).reverse().join('') : o.mode==='words' ? s.split('\n').map(l=>l.split(/(\s+)/).reverse().join('')).join('\n') : o.mode==='eachword' ? s.replace(/\S+/g,w=>[...w].reverse().join('')) : s.split('\n').reverse().join('\n')''',
 e.seg('mode',[('chars','Characters'),('words','Word order'),('eachword','Each word'),('lines','Line order')]))

e = E('findreplace'); e.en['m']='Matches: {n}'; e.en['bad']='Invalid pattern:'
tool(e, r'''(s,o,info) => { if(!o.find) return s; let re;
  try{ re = new RegExp(o.re ? o.find : o.find.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'), 'g' + (o.cs?'':'i') + 'u' + (o.re?'m':'')); }catch(err){ throw new Error(L.bad+' '+err.message); }
  if(o.whole && !o.re) re = new RegExp('(?<![\\p{L}\\p{N}_])'+re.source+'(?![\\p{L}\\p{N}_])', re.flags);
  info.textContent = F(L.m,{n:(s.match(re)||[]).length});
  return s.replace(re, o.re ? o.rep.replace(/\\n/g,'\n').replace(/\\t/g,'\t') : () => o.rep); }''',
 row(e.txt('find','Find'), e.txt('rep','Replace with')) + e.chk('cs','Case sensitive')+' '+e.chk('whole','Whole words only')+' '+e.chk('re','Regular expression (regex)'))

e = E('linenum')
tool(e, r'''(s,o) => { let i=Number.isFinite(o.start)?o.start:1; const w=String(i+s.split('\n').length).length; return s.split('\n').map(l => (o.skip && !l.trim()) ? l : (o.fmt.replace('n', o.pad?String(i++).padStart(w,'0'):i++) + l)).join('\n'); }''',
 row(e.num('start','Start at',1), e.txt('fmt','Format (n = number)','n. ')) + e.chk('skip','Skip empty lines',True) + ' ' + e.chk('pad','Zero padding (01, 02…)'))

e = E('affix')
tool(e, r'''(s,o) => s.split('\n').map(l => (o.skip && !l.trim()) ? l : o.pre + l + o.suf).join('\n')''',
 row(e.txt('pre','Prefix (added to the start of each line)'), e.txt('suf','Suffix (added to the end of each line)')) + e.chk('skip','Skip empty lines',True))

e = E('joinsplit')
tool(e, r'''(s,o) => { const sep = o.sep.replace(/\\n/g,'\n').replace(/\\t/g,'\t');
  if(o.mode==='join'){ let a=s.split('\n'); if(o.empty) a=a.filter(x=>x.trim()); return a.join(sep); }
  let a = sep ? s.split(sep) : [...s]; if(o.trim) a=a.map(x=>x.trim()); if(o.empty) a=a.filter(x=>x); return a.join('\n'); }''',
 e.seg('mode',[('split','Split into lines'),('join','Join lines')]) + row(e.txt('sep','Separator (\\n = new line, \\t = tab)',', ')) + e.chk('trim','Trim items',True) + ' ' + e.chk('empty','Remove empty items',True))

e = E('repeat')
tool(e, r'''(s,o) => { const n=Math.min(10000,Math.max(1,o.n|0)); const sep=o.sep.replace(/\\n/g,'\n'); return Array(n).fill(s).join(sep); }''',
 row(e.num('n','Repeat count',10,'min="1" max="10000"'), e.txt('sep','Separator (\\n = new line)','\\n')))

e = E('wrap')
tool(e, r'''(s,o) => { const w=Math.max(1,o.w|0); return s.split('\n').map(line => { if(line.length<=w) return line; const out=[]; let cur='';
  for(const word of line.split(/(\s+)/)){ if(o.hard && word.length>w){ for(let i=0;i<word.length;i+=w){ const ch=word.slice(i,i+w); if((cur+ch).length>w){ out.push(cur.trimEnd()); cur=''; } cur+=ch; } continue; }
    if((cur+word).length>w && cur.trim()){ out.push(cur.trimEnd()); cur=word.trimStart(); } else cur+=word; }
  if(cur) out.push(cur.trimEnd()); return out.join('\n'); }).join('\n'); }''',
 row(e.num('w','Max characters per line',80,'min="1"')) + e.chk('hard','Break long words'))

e = E('striphtml')
tool(e, r'''(s) => { const d = new DOMParser().parseFromString(s,'text/html'); d.querySelectorAll('script,style,noscript').forEach(x=>x.remove());
  d.querySelectorAll('br,p,div,li,h1,h2,h3,h4,h5,h6,tr,section,article').forEach(x=>x.append('\n'));
  return (d.body.textContent||'').replace(/[ \t]+/g,' ').replace(/\n\s*\n+/g,'\n\n').trim(); }''', mono=True)

e = E('extract')
tool(e, r'''(s,o,info) => { const pat = {email:/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, url:/https?:\/\/[^\s<>"'`)\]]+/g, phone:/\+?[\d\u0660-\u0669\u06F0-\u06F9(][\d\u0660-\u0669\u06F0-\u06F9\s().-]{6,}[\d\u0660-\u0669\u06F0-\u06F9]/g, num:/-?\d+(?:[.,]\d+)*/g, hashtag:/#[\p{L}\p{N}_]+/gu, mention:/@[\w.]+/g, ip:/\b(?:\d{1,3}\.){3}\d{1,3}\b/g, domain:/\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b/gi}[o.mode];
  let m = (s.match(pat) || []).map(x=>x.trim().replace(/[.,;:]+$/,'')); if(o.uniq) m=[...new Set(m)]; if(o.sort) m.sort(); info.textContent = F(UI.found,{n:m.length}); return m.join('\n'); }''',
 e.seg('mode',[('email','📧 Emails'),('url','🔗 URLs'),('phone','📱 Phone numbers'),('num','🔢 Numbers'),('hashtag','# Hashtags'),('mention','@ Mentions'),('ip','IP addresses'),('domain','Domains')]) + e.chk('uniq','Remove duplicates',True) + ' ' + e.chk('sort','Sort'))

e = E('upside')
tool(e, r'''(s,o) => { const a='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?\'"()[]{}<>&_;', b='ɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇnʌʍxʎz∀ꓭƆꓷƎℲ⅁HIſꓘ⅂WNOԀꝹꓤSꓕՈɅMX⅄Z0ƖᄅƐㄣϛ9ㄥ86˙\'¡¿,„)(][}{><⅋‾؛';
  const m={}; [...a].forEach((c,i)=>m[c]=[...b][i]); const r=[...s].map(c=>m[c]??c); return o.mode==='flip' ? r.reverse().join('') : o.mode==='mirror' ? [...s].reverse().join('') : r.join(''); }''',
 e.seg('mode',[('flip','Upside down'),('noflip','Upside down (keep order)'),('mirror','Mirror')]))

e = E('morse'); e.en['bad']='Unknown symbol'
tool(e, r'''(s,o) => { const M={a:'.-',b:'-...',c:'-.-.',d:'-..',e:'.',f:'..-.',g:'--.',h:'....',i:'..',j:'.---',k:'-.-',l:'.-..',m:'--',n:'-.',o:'---',p:'.--.',q:'--.-',r:'.-.',s:'...',t:'-',u:'..-',v:'...-',w:'.--',x:'-..-',y:'-.--',z:'--..',
  0:'-----',1:'.----',2:'..---',3:'...--',4:'....-',5:'.....',6:'-....',7:'--...',8:'---..',9:'----.','.':'.-.-.-',',':'--..--','?':'..--..',"'":'.----.','!':'-.-.--','/':'-..-.','(':'-.--.',')':'-.--.-','&':'.-...',':':'---...',';':'-.-.-.','=':'-...-','+':'.-.-.','-':'-....-','_':'..--.-','"':'.-..-.','$':'...-..-','@':'.--.-.',
  'ا':'.-','ب':'-...','ت':'-','ث':'-.-.','ج':'.---','ح':'....','خ':'---','د':'-..','ذ':'--..','ر':'.-.','ز':'---.','س':'...','ش':'----','ص':'-..-','ض':'...-','ط':'..-','ظ':'-.--','ع':'.-.-','غ':'--.','ف':'..-.','ق':'--.-','ك':'-.-','ل':'.-..','م':'--','ن':'-.','ه':'..-..','و':'.--','ي':'..'};
  if(o.mode==='enc') return s.toLowerCase().split('\n').map(l=>l.split(/\s+/).map(w=>[...w].map(c=>M[c]??'').filter(Boolean).join(' ')).join(' / ')).join('\n');
  const R={}; for(const [k,v] of Object.entries(M)) if(!(v in R) && !/[\u0600-\u06FF]/.test(k)) R[v]=k;
  return s.split('\n').map(l=>l.trim().split(/\s*\/\s*|\s{3,}/).map(w=>w.split(/\s+/).map(c=>c?(R[c]??'?'):'').join('')).join(' ')).join('\n').toUpperCase(); }''',
 e.seg('mode',[('enc','Text → Morse'),('dec','Morse → Text')]), mono=True)

e = E('nato')
tool(e, r'''(s) => { const N='Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey X-ray Yankee Zulu'.split(' '), D='Zero One Two Three Four Five Six Seven Eight Nine'.split(' ');
  return [...s].map(c=>{ const u=c.toUpperCase(); if(/[A-Z]/.test(u)) return N[u.charCodeAt(0)-65]; if(/\d/.test(c)) return D[+c]; if(c===' ') return '/'; if(c==='\n') return '\n'; return c; }).join(' ').replace(/ ?\n ?/g,'\n'); }''')

e = E('caesar')
tool(e, r'''(s,o) => { let k=((o.mode==='rot13'?13:o.mode==='rot47'?0:(o.k|0))%26+26)%26; if(o.dir==='dec') k=(26-k)%26;
  if(o.mode==='rot47') return [...s].map(c=>{ const x=c.charCodeAt(0); return x>=33&&x<=126?String.fromCharCode(33+((x+14)%94)):c; }).join('');
  if(o.mode==='atbash') return s.replace(/[a-z]/gi,c=>{ const b=c<='Z'?65:97; return String.fromCharCode(b+25-(c.charCodeAt(0)-b)); });
  return s.replace(/[a-z]/gi,c=>{ const b=c<='Z'?65:97; return String.fromCharCode(b+(c.charCodeAt(0)-b+k)%26); }); }''',
 e.seg('mode',[('caesar','=Caesar'),('rot13','=ROT13'),('rot47','=ROT47'),('atbash','=Atbash')]) + show('mode=caesar', row(e.num('k','Shift',3), e.sel('dir','Direction',[('enc','Encode'),('dec','Decode')]))))

e = E('accents')
tool(e, r'''(s) => s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss').replace(/[Ææ]/g,m=>m==='Æ'?'AE':'ae').replace(/[Øø]/g,m=>m==='Ø'?'O':'o').replace(/[Łł]/g,m=>m==='Ł'?'L':'l').replace(/ı/g,'i')''')

e = E('wordfreq'); e.en['h']='word'; e.en['c']='count'
tool(e, r'''(s,o) => { const words = (s.toLowerCase().match(/[\p{L}\p{N}'’-]+/gu)||[]).filter(w=>w.length>=(o.min|0)); const m=new Map(); words.forEach(w=>m.set(w,(m.get(w)||0)+1));
  return [...m].sort((a,b)=>b[1]-a[1]).slice(0,o.top|0||1000).map(([w,c])=>`${w}\t${c}\t${(c/words.length*100).toFixed(1)}%`).join('\n'); }''',
 row(e.num('min','Minimum word length',1,'min="1"'), e.num('top','Show top',100,'min="1"')))

e = E('unicodeesc')
tool(e, r'''(s,o) => { if(o.mode==='dec') return s.replace(/\\u\{([0-9a-f]+)\}|\\u([0-9a-f]{4})|\\x([0-9a-f]{2})|&#x([0-9a-f]+);|&#(\d+);|U\+([0-9a-f]{4,6})/gi,(m,a,b,c,d,e2,f)=>String.fromCodePoint(parseInt(a||b||c||d||f,16)||parseInt(e2,10)));
  return [...s].map(c=>{ const p=c.codePointAt(0); if(o.keep && p<128) return c; const h=p.toString(16).toUpperCase();
    return o.mode==='js' ? (p>0xffff?`\\u{${h}}`:'\\u'+h.padStart(4,'0')) : o.mode==='html' ? `&#x${h};` : o.mode==='css' ? `\\${h} ` : o.mode==='py' ? (p>0xffff?'\\U'+h.padStart(8,'0'):'\\u'+h.padStart(4,'0')) : 'U+'+h.padStart(4,'0')+' '; }).join(''); }''',
 e.seg('mode',[('js','=\\uXXXX (JS/JSON)'),('html','=&#xXXXX; (HTML)'),('css','=\\XXXX (CSS)'),('py','=\\uXXXX (Python)'),('cp','=U+XXXX'),('dec','Decode')]) + e.chk('keep','Keep ASCII characters',True), mono=True)

e = E('jsonesc')
tool(e, r'''(s,o) => { if(o.mode==='enc'){ const r=JSON.stringify(s); return o.q ? r : r.slice(1,-1); } let t=s.trim(); if(!t.startsWith('"')) t='"'+t+'"'; try{ return JSON.parse(t); }catch(err){ throw new Error(UI.invalid); } }''',
 e.seg('mode',[('enc','Escape'),('dec','Unescape')]) + e.chk('q','Wrap in quotes'), mono=True)

# ======================= LANGUAGE =======================
e = E('tashkeel')
tool(e, r'''(s,o) => { let r = s.replace(/[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u08D3-\u08FF]/g,'');
  if(o.tat) r=r.replace(/\u0640/g,''); if(o.alef) r=r.replace(/[أإآٱ]/g,'ا'); if(o.ya) r=r.replace(/ى/g,'ي'); if(o.ta) r=r.replace(/ة(?=[^\u0600-\u06FF]|$)/g,'ه'); if(o.hamza) r=r.replace(/[ؤئ]/g,'ء'); return r; }''',
 e.chk('tat','Remove tatweel (ـ)',True)+' '+e.chk('alef','Normalize alef (أ إ آ → ا)')+' '+e.chk('ya','Alef maqsura → ya (ى → ي)')+' '+e.chk('ta','Ta marbuta → ha (ة → ه)')+' '+e.chk('hamza','Normalize hamza (ؤ ئ → ء)'),
 ph='بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ')

e = E('digits')
tool(e, r'''(s,o) => { const ar='٠١٢٣٤٥٦٧٨٩', fa='۰۱۲۳۴۵۶۷۸۹', hi='०१२३४५६७८९', bn='০১২৩৪৫৬৭৮৯';
  let r = s.replace(/[٠-٩]/g,d=>ar.indexOf(d)).replace(/[۰-۹]/g,d=>fa.indexOf(d)).replace(/[०-९]/g,d=>hi.indexOf(d)).replace(/[০-৯]/g,d=>bn.indexOf(d)).replace(/٫/g,'.').replace(/٬/g,',');
  const T={ar,fa,hi,bn}[o.mode]; if(T){ r = r.replace(/\d/g,d=>T[d]); if(o.sep && (o.mode==='ar'||o.mode==='fa')) r=r.replace(/(?<=[٠-٩۰-۹])\.(?=[٠-٩۰-۹])/g,'٫'); } return r; }''',
 e.seg('mode',[('en','→ 0123456789'),('ar','→ ٠١٢٣٤٥٦٧٨٩'),('fa','→ ۰۱۲۳۴۵۶۷۸۹'),('hi','→ ०१२३४५६७८९'),('bn','→ ০১২৩৪৫৬৭৮৯')]) + e.chk('sep','Also convert the decimal point (٫)'), ph='١٢٣ / 123 / ۱۲۳')

e = E('keyboard')
tool(e, r'''(s,o) => { const K = {
  ar: {"`":"ذ","q":"ض","w":"ص","e":"ث","r":"ق","t":"ف","y":"غ","u":"ع","i":"ه","o":"خ","p":"ح","[":"ج","]":"د","a":"ش","s":"س","d":"ي","f":"ب","g":"ل","h":"ا","j":"ت","k":"ن","l":"م",";":"ك","'":"ط","z":"ئ","x":"ء","c":"ؤ","v":"ر","b":"لا","n":"ى","m":"ة",",":"و",".":"ز","/":"ظ","~":"ّ","Q":"َ","W":"ً","E":"ُ","R":"ٌ","T":"لإ","Y":"إ","U":"‘","I":"÷","O":"×","P":"؛","{":"<","}":">","A":"ِ","S":"ٍ","D":"]","F":"[","G":"لأ","H":"أ","J":"ـ","K":"،","L":"/","Z":"~","X":"ْ","C":"}","V":"{","B":"لآ","N":"آ","M":"’","<":",",">":".","?":"؟"},
  fa: {"q":"ض","w":"ص","e":"ث","r":"ق","t":"ف","y":"غ","u":"ع","i":"ه","o":"خ","p":"ح","[":"ج","]":"چ","a":"ش","s":"س","d":"ی","f":"ب","g":"ل","h":"ا","j":"ت","k":"ن","l":"م",";":"ک","'":"گ","z":"ظ","x":"ط","c":"ز","v":"ر","b":"ذ","n":"د","m":"پ",",":"و","\\":"پ","C":"ژ","H":"آ","?":"؟"},
  ru: {"`":"ё","q":"й","w":"ц","e":"у","r":"к","t":"е","y":"н","u":"г","i":"ш","o":"щ","p":"з","[":"х","]":"ъ","a":"ф","s":"ы","d":"в","f":"а","g":"п","h":"р","j":"о","k":"л","l":"д",";":"ж","'":"э","z":"я","x":"ч","c":"с","v":"м","b":"и","n":"т","m":"ь",",":"б",".":"ю","/":".","~":"Ё","Q":"Й","W":"Ц","E":"У","R":"К","T":"Е","Y":"Н","U":"Г","I":"Ш","O":"Щ","P":"З","{":"Х","}":"Ъ","A":"Ф","S":"Ы","D":"В","F":"А","G":"П","H":"Р","J":"О","K":"Л","L":"Д",":":"Ж","\"":"Э","Z":"Я","X":"Ч","C":"С","V":"М","B":"И","N":"Т","M":"Ь","<":"Б",">":"Ю","?":","},
  he: {"q":"/","w":"'","e":"ק","r":"ר","t":"א","y":"ט","u":"ו","i":"ן","o":"ם","p":"פ","a":"ש","s":"ד","d":"ג","f":"כ","g":"ע","h":"י","j":"ח","k":"ל","l":"ך",";":"ף","'":",","z":"ז","x":"ס","c":"ב","v":"ה","b":"נ","n":"מ","m":"צ",",":"ת",".":"ץ","/":"."},
  el: {"q":";","w":"ς","e":"ε","r":"ρ","t":"τ","y":"υ","u":"θ","i":"ι","o":"ο","p":"π","a":"α","s":"σ","d":"δ","f":"φ","g":"γ","h":"η","j":"ξ","k":"κ","l":"λ","z":"ζ","x":"χ","c":"ψ","v":"ω","b":"β","n":"ν","m":"μ"}};
  const map = K[o.lang]; const rev = {}; for(const [k,v] of Object.entries(map)) if(!(v in rev) || k===k.toLowerCase()) rev[v]=k;
  let mode = o.dir; if(mode==='auto'){ const lat=(s.match(/[A-Za-z]/g)||[]).length; mode = lat >= s.replace(/[\sA-Za-z\d]/g,'').length ? 'to' : 'from'; }
  if(mode==='to') return [...s].map(c => map[c] ?? (map[c.toLowerCase()] && o.lang!=='ru' ? map[c.toLowerCase()] : c)).join('');
  let r=''; for(let i=0;i<s.length;i++){ const two=s.slice(i,i+2); if(two.length===2 && rev[two]!==undefined){ r+=rev[two]; i++; } else r += rev[s[i]] ?? s[i]; } return r; }''',
 e.sel('lang','Keyboard language',[('ar','=العربية'),('fa','=فارسی'),('ru','=Русский'),('he','=עברית'),('el','=Ελληνικά')]) +
 e.seg('dir',[('auto','Auto-detect'),('to','English layout → selected language'),('from','Selected language → English layout')]), ph='hgsghl ugdl,l')

# ======================= DEV =======================
e = E('json'); e.en.update({'ok':'✓ Valid JSON', 'bad':'Invalid JSON:', 'at':'(line {l}, column {c})'})
tool(e, r'''(s,o,info) => { if(!s.trim()) return ''; let v;
  try{ v = JSON.parse(s); }catch(err){ let msg=L.bad+' '+err.message; const m=/position (\d+)/.exec(err.message); if(m){ const p=+m[1], pre=s.slice(0,p); msg += ' '+F(L.at,{l:pre.split('\n').length,c:p-pre.lastIndexOf('\n')}); } throw new Error(msg); }
  if(o.sort){ const so = x => Array.isArray(x)?x.map(so):(x&&typeof x==='object')?Object.keys(x).sort().reduce((a,k)=>(a[k]=so(x[k]),a),{}):x; v=so(v); }
  info.innerHTML = '<span class="ok">'+L.ok+'</span>';
  return o.mode==='min' ? JSON.stringify(v) : JSON.stringify(v,null,o.mode==='tab'?'\t':+o.mode); }''',
 e.seg('mode',[('2','Format (2 spaces)'),('4','Format (4 spaces)'),('tab','Format (tab)'),('min','Minify')]) + e.chk('sort','Sort keys alphabetically'), ph='{"name":"in3ctor","tools":540}', mono=True, ext_name='data.json')

e = E('base64'); e.en['bad']='Invalid Base64 text'
tool(e, r'''(s,o) => { if(o.mode==='enc'){ const b=new TextEncoder().encode(s); let bin=''; for(let i=0;i<b.length;i+=0x8000) bin+=String.fromCharCode.apply(null,b.subarray(i,i+0x8000)); let r=btoa(bin); if(o.url) r=r.replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''); if(o.wrap) r=r.replace(/(.{76})/g,'$1\n'); return r; }
  let t=s.trim().replace(/^data:[^,]*,/,'').replace(/\s/g,'').replace(/-/g,'+').replace(/_/g,'/'); while(t.length%4) t+='=';
  let bin; try{ bin=atob(t); }catch(err){ throw new Error(L.bad); }
  return new TextDecoder().decode(Uint8Array.from(bin,c=>c.charCodeAt(0))); }''',
 e.seg('mode',[('enc','Encode → Base64'),('dec','Decode Base64 →')]) + e.chk('url','URL-safe variant') + ' ' + e.chk('wrap','Wrap lines at 76 characters'), mono=True)

e = E('base32'); e.en['bad']='Invalid Base32 text'
tool(e, r'''(s,o) => { const A='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
  if(o.mode==='enc'){ const b=new TextEncoder().encode(s); let bits=0,val=0,out=''; for(const x of b){ val=(val<<8)|x; bits+=8; while(bits>=5){ out+=A[(val>>>(bits-5))&31]; bits-=5; } } if(bits>0) out+=A[(val<<(5-bits))&31]; while(out.length%8) out+='='; return out; }
  const t=s.toUpperCase().replace(/[\s=]/g,''); let bits=0,val=0; const out=[]; for(const c of t){ const i=A.indexOf(c); if(i<0) throw new Error(L.bad); val=(val<<5)|i; bits+=5; if(bits>=8){ out.push((val>>>(bits-8))&255); bits-=8; } } return new TextDecoder().decode(new Uint8Array(out)); }''',
 e.seg('mode',[('enc','Encode'),('dec','Decode')]), mono=True)

e = E('urlenc'); e.en['bad']='Invalid encoding'
tool(e, r'''(s,o) => { try{ return o.mode==='enc' ? s.split('\n').map(l=>o.full?encodeURI(l):encodeURIComponent(l)).join('\n') : s.split('\n').map(l=>decodeURIComponent(l.replace(/\+/g,' '))).join('\n'); }catch(err){ throw new Error(L.bad); } }''',
 e.seg('mode',[('dec','Decode'),('enc','Encode')]) + e.chk('full','Encode a full URL (keep / : ? & =)'), mono=True)

e = E('htmlent')
tool(e, r'''(s,o) => { if(o.mode==='enc'){ let r=s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); if(o.all) r=r.replace(/[^\x00-\x7F]/gu,c=>'&#'+c.codePointAt(0)+';'); return r; }
  const t=document.createElement('textarea'); t.innerHTML=s; return t.value; }''',
 e.seg('mode',[('enc','Encode'),('dec','Decode')]) + e.chk('all','Encode all non-ASCII characters'), mono=True)

e = E('jsoncsv'); e.en['bad']='Invalid JSON'
tool(e, r'''(s,o) => { if(!s.trim()) return ''; const d=o.d==='tab'?'\t':o.d;
  if(o.mode==='j2c'){ let v; try{ v=JSON.parse(s); }catch(err){ throw new Error(L.bad); } if(!Array.isArray(v)) v=[v];
    const flat=(x,p='',r={})=>{ if(x&&typeof x==='object'&&!Array.isArray(x)) for(const k in x) flat(x[k],p?p+'.'+k:k,r); else r[p||'value']=Array.isArray(x)?JSON.stringify(x):x; return r; };
    const rows=v.map(x=>flat(x)); const cols=[...new Set(rows.flatMap(Object.keys))];
    const q=x=>{ x=x==null?'':String(x); return /[",\n\t;]/.test(x)?'"'+x.replace(/"/g,'""')+'"':x; };
    return [cols.map(q).join(d), ...rows.map(r=>cols.map(c=>q(r[c])).join(d))].join('\n'); }
  const rows=[]; let row=[], f='', q=false;
  for(let i=0;i<s.length;i++){ const c=s[i]; if(q){ if(c==='"'){ if(s[i+1]==='"'){f+='"';i++;} else q=false; } else f+=c; }
    else if(c==='"') q=true; else if(c===d){ row.push(f); f=''; } else if(c==='\n'||c==='\r'){ if(c==='\r'&&s[i+1]==='\n') i++; row.push(f); rows.push(row); row=[]; f=''; } else f+=c; }
  if(f||row.length){ row.push(f); rows.push(row); }
  const all=rows.filter(r=>r.some(x=>x!=='')); if(!all.length) return '[]'; const [h,...b]=all; const num=x=>x!==''&&!isNaN(x)?Number(x):x;
  return JSON.stringify(o.hdr ? b.map(r=>Object.fromEntries(h.map((k,i)=>[k,o.num?num(r[i]??''):(r[i]??'')]))) : all.map(r=>o.num?r.map(num):r),null,2); }''',
 e.seg('mode',[('j2c','=JSON → CSV'),('c2j','=CSV → JSON')]) + row(e.sel('d','Delimiter',[(',','=Comma ,'),(';','=Semicolon ;'),('tab','=Tab'),('|','=Pipe |')])) + e.chk('num','Convert numbers (CSV → JSON)',True) + ' ' + e.chk('hdr','First row is a header (CSV → JSON)',True), mono=True)

e = E('yaml'); e.en['bad']='Invalid input:'
tool(e, r'''(s,o) => { if(!s.trim()) return ''; try{ if(o.mode==='y2j') return JSON.stringify(jsyaml.load(s),null,2); return jsyaml.dump(JSON.parse(s),{indent:2,lineWidth:-1}); }catch(err){ throw new Error(L.bad+' '+err.message); } }''',
 e.seg('mode',[('y2j','=YAML → JSON'),('j2y','=JSON → YAML')]), mono=True, libs=['yaml'])

e = E('xml'); e.en['bad']='Invalid XML:'
tool(e, r'''(s,o) => { if(!s.trim()) return ''; const doc=new DOMParser().parseFromString(s,'application/xml'); const err=doc.querySelector('parsererror'); if(err) throw new Error(L.bad+' '+err.textContent.split('\n')[0]);
  if(o.mode==='min') return new XMLSerializer().serializeToString(doc).replace(/>\s+</g,'><');
  if(o.mode==='json'){ const conv=n=>{ const o2={}; for(const a of n.attributes||[]) o2['@'+a.name]=a.value; const kids=[...n.childNodes]; const els=kids.filter(k=>k.nodeType===1); const txt=kids.filter(k=>k.nodeType===3||k.nodeType===4).map(k=>k.nodeValue).join('').trim();
      if(!els.length && !Object.keys(o2).length) return txt; if(txt) o2['#text']=txt; for(const k of els){ const v=conv(k); if(k.nodeName in o2){ if(!Array.isArray(o2[k.nodeName])) o2[k.nodeName]=[o2[k.nodeName]]; o2[k.nodeName].push(v); } else o2[k.nodeName]=v; } return o2; };
    return JSON.stringify({[doc.documentElement.nodeName]:conv(doc.documentElement)},null,2); }
  const ind=' '.repeat(+o.mode); let out='', lvl=0; const ser=new XMLSerializer().serializeToString(doc).replace(/>\s+</g,'><');
  ser.replace(/(<[^>]+>)|([^<]+)/g,(m,tag,text)=>{ if(text){ out=out.replace(/\n$/,'')+text.trim()+'\n'; return; }
    if(tag.startsWith('</')){ lvl--; if(/>[^<\n]+\n$/.test(out)&&!out.endsWith('>\n')){ out=out.replace(/\n$/,'')+tag+'\n'; } else out+=ind.repeat(Math.max(0,lvl))+tag+'\n'; }
    else if(tag.endsWith('/>')||tag.startsWith('<?')||tag.startsWith('<!')) out+=ind.repeat(lvl)+tag+'\n'; else { out+=ind.repeat(lvl)+tag+'\n'; lvl++; } });
  return out.trim(); }''',
 e.seg('mode',[('2','Format (2 spaces)'),('4','Format (4 spaces)'),('min','Minify'),('json','=XML → JSON')]), mono=True)

e = E('json2xml'); e.en['bad']='Invalid JSON'
tool(e, r'''(s,o) => { if(!s.trim()) return ''; let v; try{ v=JSON.parse(s); }catch(err){ throw new Error(L.bad); }
  const x=t=>String(t).replace(/[<>&"]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c])); const nm=k=>String(k).replace(/[^\w.-]/g,'_').replace(/^(\d)/,'_$1');
  const conv=(k,val,l)=>{ const p='  '.repeat(l); if(Array.isArray(val)) return val.map(i=>conv(k,i,l)).join('');
    if(val&&typeof val==='object') return `${p}<${nm(k)}>\n${Object.entries(val).map(([a,b])=>conv(a,b,l+1)).join('')}${p}</${nm(k)}>\n`; return `${p}<${nm(k)}>${x(val??'')}</${nm(k)}>\n`; };
  return '<?xml version="1.0" encoding="UTF-8"?>\n' + conv(o.root||'root', v, 0).trim(); }''',
 row(e.txt('root','Root element name','root')), mono=True)

e = E('beautify')
tool(e, r'''(s,o) => { const opt={indent_size:+o.ind||2, indent_char:o.ind==='tab'?'\t':' ', wrap_line_length:0, preserve_newlines:true, max_preserve_newlines:2};
  if(o.mode==='min'){ if(o.lang==='css') return s.replace(/\/\*[\s\S]*?\*\//g,'').replace(/\s+/g,' ').replace(/\s*([{}:;,>+~])\s*/g,'$1').replace(/;}/g,'}').trim();
    if(o.lang==='html') return s.replace(/<!--(?!\[)[\s\S]*?-->/g,'').replace(/>\s+</g,'><').replace(/\s{2,}/g,' ').trim();
    return s.replace(/\/\*[\s\S]*?\*\//g,'').split('\n').map(l=>l.replace(/(^|[^:'"\\])\/\/.*$/,'$1').trim()).filter(Boolean).join('\n'); }
  return o.lang==='css' ? css_beautify(s,opt) : o.lang==='html' ? html_beautify(s,opt) : js_beautify(s,opt); }''',
 e.seg('lang',[('html','=HTML'),('css','=CSS'),('js','=JavaScript')]) + e.seg('mode',[('pretty','Beautify'),('min','Minify (basic)')]) + row(e.sel('ind','Indent',[('2','=2'),('4','=4'),('tab','=Tab')])), mono=True, libs=['beautify'])

e = E('sqlfmt')
tool(e, r'''(s,o) => s.trim() ? sqlFormatter.format(s,{language:o.dialect, keywordCase:o.kw, tabWidth:+o.ind||2}) : ''  ''',
 row(e.sel('dialect','Dialect',[('sql','=Standard SQL'),('mysql','=MySQL'),('postgresql','=PostgreSQL'),('sqlite','=SQLite'),('tsql','=SQL Server'),('plsql','=Oracle PL/SQL'),('mariadb','=MariaDB'),('bigquery','=BigQuery')]),
     e.sel('kw','Keyword case',[('upper','=UPPER'),('lower','=lower'),('preserve','Keep')]), e.sel('ind','Indent',[('2','=2'),('4','=4')])), mono=True, libs=['sql'])

e = E('md2html')
tool(e, r'''(s,o) => { const h = marked.parse(s,{gfm:true,breaks:o.br}); const pv=document.getElementById('mdpv'); if(pv) pv.srcdoc = '<!doctype html><meta charset=utf-8><meta http-equiv=Content-Security-Policy content="default-src \'none\'; img-src data: https:; style-src \'unsafe-inline\'"><style>body{font:15px/1.6 system-ui,sans-serif;margin:14px;color:#222}img{max-width:100%}pre{background:#f4f4f4;padding:8px;overflow:auto}</style>' + h; return h; }''',
 e.chk('br','Treat single line breaks as <br>') + '<div class="panel" style="margin-top:10px"><strong>{{ui.preview}}</strong><iframe id="mdpv" sandbox="" referrerpolicy="no-referrer" title="preview" style="width:100%;height:360px;border:1px solid var(--line);border-radius:8px;background:#fff"></iframe></div>', mono=True, libs=['marked'], ext_name='result.html')

e = E('html2md')
tool(e, r'''(s,o) => new TurndownService({headingStyle:'atx', codeBlockStyle:'fenced', bulletListMarker:o.b}).turndown(s)''',
 row(e.sel('b','Bullet marker',[('-','=-'),('*','=*'),('+','=+')])), mono=True, libs=['turndown'], ext_name='result.md')

e = E('textbin'); e.en['bad']='Invalid value'
tool(e, r'''(s,o) => { const enc=new TextEncoder(), dec=new TextDecoder();
  if(o.mode==='bin') return [...enc.encode(s)].map(b=>b.toString(2).padStart(8,'0')).join(' ');
  if(o.mode==='hex') return [...enc.encode(s)].map(b=>b.toString(16).padStart(2,'0')).join(o.sp?' ':'');
  if(o.mode==='dec') return [...enc.encode(s)].join(' ');
  if(o.mode==='oct') return [...enc.encode(s)].map(b=>b.toString(8).padStart(3,'0')).join(' ');
  const t=s.trim(); if(!t) return ''; let bytes;
  if(/^[01\s]+$/.test(t)) bytes=t.replace(/\s/g,'').match(/.{1,8}/g).map(p=>parseInt(p,2));
  else if(/^[\d\s]+$/.test(t) && t.includes(' ')) bytes=t.split(/\s+/).map(Number);
  else bytes=t.replace(/0x|\\x/gi,'').replace(/[\s,:]/g,'').match(/.{1,2}/g).map(p=>parseInt(p,16));
  if(bytes.some(x=>isNaN(x)||x>255)) throw new Error(L.bad); return dec.decode(new Uint8Array(bytes)); }''',
 e.seg('mode',[('bin','Text → Binary'),('hex','Text → Hex'),('dec','Text → Decimal'),('oct','Text → Octal'),('text','Binary / Hex / Decimal → Text')]) + e.chk('sp','Space between bytes',True), mono=True)

e = E('slug')
tool(e, r'''(s,o) => s.split('\n').map(l => { let r = l.trim(); if(o.lower) r = r.toLowerCase();
  r = r.normalize('NFKD').replace(/[\u0300-\u036f\u064B-\u065F\u0670\u0640]/g,'');
  if(!o.uni) r = r.replace(/[^\x00-\x7F]/g,'');
  const sep=o.sep; return r.replace(/[^\p{L}\p{N}]+/gu, sep).split(sep).filter(Boolean).join(sep).slice(0, o.max||1000); }).join('\n')''',
 row(e.sel('sep','Separator',[('-','=-'),('_','=_'),('.','=.')]), e.num('max','Max length',80)) + e.chk('lower','Lowercase',True)+' '+e.chk('uni','Keep non-Latin letters (Arabic, Cyrillic…)',True))

e = E('jwt'); e.en.update({'bad':'Invalid JWT','exp':'Expires','iat':'Issued','expired':'EXPIRED','valid':'not expired'})
tool(e, r'''(s,o,info) => { const t=s.trim(); if(!t) return ''; const p=t.split('.'); if(p.length<2) throw new Error(L.bad);
  const d=x=>{ x=x.replace(/-/g,'+').replace(/_/g,'/'); while(x.length%4) x+='='; return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(x),c=>c.charCodeAt(0)))); };
  let h,b; try{ h=d(p[0]); b=d(p[1]); }catch(err){ throw new Error(L.bad); }
  const now=Date.now()/1000; const parts=[]; if(b.iat) parts.push(L.iat+': '+new Date(b.iat*1000).toLocaleString()); if(b.exp) parts.push(L.exp+': '+new Date(b.exp*1000).toLocaleString()+' — '+(b.exp<now?L.expired:L.valid)); info.textContent=parts.join(' · ');
  return '// HEADER\n'+JSON.stringify(h,null,2)+'\n\n// PAYLOAD\n'+JSON.stringify(b,null,2)+'\n\n// SIGNATURE\n'+(p[2]||''); }''', mono=True, ph='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...')

e = E('querystr'); e.en['bad']='Invalid input'
tool(e, r'''(s,o) => { if(!s.trim()) return ''; if(o.mode==='q2j'){ let q=s.trim(); try{ if(/^https?:/.test(q)) q=new URL(q).search; }catch(err){} const p=new URLSearchParams(q.replace(/^\?/,'')); const r={}; for(const [k,v] of p){ if(k in r){ if(!Array.isArray(r[k])) r[k]=[r[k]]; r[k].push(v); } else r[k]=v; } return JSON.stringify(r,null,2); }
  let v; try{ v=JSON.parse(s); }catch(err){ throw new Error(L.bad); } const p=new URLSearchParams(); for(const [k,x] of Object.entries(v)) (Array.isArray(x)?x:[x]).forEach(i=>p.append(k, typeof i==='object'?JSON.stringify(i):i)); return p.toString(); }''',
 e.seg('mode',[('q2j','=Query string → JSON'),('j2q','=JSON → Query string')]), mono=True)

e = E('htmlprev')
tool(e, r'''(s) => { const f=document.getElementById('hpv'); if(f) f.srcdoc=s; return s; }''',
 '<div class="panel" style="margin-top:10px"><strong>{{ui.preview}}</strong><iframe id="hpv" sandbox="allow-scripts" style="width:100%;height:420px;border:1px solid var(--border);border-radius:10px;background:#fff;margin-top:8px"></iframe></div>',
 mono=True, ph='<h1>Hello</h1>', ext_name='index.html')

e = E('csvtable'); e.en['bad']='Invalid input'
tool(e, r'''(s,o) => { if(!s.trim()) return ''; const d=o.d==='tab'?'\t':o.d; const rows=s.trim().split(/\r?\n/).map(l=>{ const r=[]; let f='',q=false; for(let i=0;i<l.length;i++){ const c=l[i]; if(q){ if(c==='"'){ if(l[i+1]==='"'){f+='"';i++;} else q=false; } else f+=c; } else if(c==='"') q=true; else if(c===d){ r.push(f.trim()); f=''; } else f+=c; } r.push(f.trim()); return r; });
  const n=Math.max(...rows.map(r=>r.length)); rows.forEach(r=>{ while(r.length<n) r.push(''); });
  if(o.mode==='md'){ const w=[...Array(n).keys()].map(i=>Math.max(3,...rows.map(r=>r[i].length))); const line=r=>'| '+r.map((c,i)=>c.padEnd(w[i])).join(' | ')+' |'; return [line(rows[0]), '| '+w.map(x=>'-'.repeat(x)).join(' | ')+' |', ...rows.slice(1).map(line)].join('\n'); }
  if(o.mode==='html'){ const x=t=>t.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); return '<table>\n  <thead>\n    <tr>'+rows[0].map(c=>`<th>${x(c)}</th>`).join('')+'</tr>\n  </thead>\n  <tbody>\n'+rows.slice(1).map(r=>'    <tr>'+r.map(c=>`<td>${x(c)}</td>`).join('')+'</tr>').join('\n')+'\n  </tbody>\n</table>'; }
  if(o.mode==='sql'){ const q=t=>t===''?'NULL':(!isNaN(t)?t:"'"+t.replace(/'/g,"''")+"'"); return rows.slice(1).map(r=>`INSERT INTO ${o.tbl||'my_table'} (${rows[0].join(', ')}) VALUES (${r.map(q).join(', ')});`).join('\n'); }
  const w=[...Array(n).keys()].map(i=>Math.max(...rows.map(r=>r[i].length))); const sepl='+'+w.map(x=>'-'.repeat(x+2)).join('+')+'+'; return [sepl, '| '+rows[0].map((c,i)=>c.padEnd(w[i])).join(' | ')+' |', sepl, ...rows.slice(1).map(r=>'| '+r.map((c,i)=>c.padEnd(w[i])).join(' | ')+' |'), sepl].join('\n'); }''',
 e.seg('mode',[('md','=Markdown table'),('html','=HTML table'),('ascii','=ASCII table'),('sql','=SQL INSERT')]) + row(e.sel('d','Delimiter',[(',','=,'),(';','=;'),('tab','=Tab'),('|','=|')]), show('mode=sql', e.txt('tbl','Table name','my_table'))), mono=True, ph='name,age\nSara,28\nAli,31')

print('text engines ok')
