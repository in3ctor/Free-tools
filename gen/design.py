"""Design & CSS generator engines."""
from common import E, row, show

CSSOUT = '''<div class="field" style="margin-top:12px"><label>CSS</label><textarea id="css" class="mono" readonly style="min-height:90px"></textarea></div>
<div class="btns"><button class="btn" data-copy="#css">📋 {{ui.copy}}</button></div>'''

def gen(e, controls, preview, js, howto='gen'):
    e.write(f'''<div class="panel"><div class="preview" id="pv" style="min-height:240px">{preview}</div>{CSSOUT}</div>
<div class="panel">{controls}</div>
<script>
(()=>{{ const {{$,$$,opts,bindOpts,applyPresets}} = T;
const hexA=(h,a)=>{{ h=h.replace('#',''); return `rgba(${{parseInt(h.slice(0,2),16)}}, ${{parseInt(h.slice(2,4),16)}}, ${{parseInt(h.slice(4,6),16)}}, ${{+(a).toFixed(2)}})`; }};
{js}
applyPresets(); bindOpts(run); run();
}})();
</script>''', howto=howto)

e = E('gradient')
gen(e, e.seg('type', [('linear', 'Linear'), ('radial', 'Radial'), ('conic', 'Conic')]) +
    row(e.color('c1', 'Color 1', '#5f7fff'), e.color('c2', 'Color 2', '#40dca5'), e.color('c3', 'Color 3 (optional)', '#ffffff')) + e.chk('use3', 'Use 3 colors') +
    row(e.rng('ang', 'Angle', 0, 360, 135, 1, '°'), e.rng('p2', 'Color 2 position', 0, 100, 100, 1, '%')) +
    '<button class="btn ghost" type="button" id="rnd">🎲 Random</button>'.replace('Random', e.s('rnd', 'Random')),
    '<div id="box" style="width:100%;height:240px;border-radius:12px"></div>',
    r'''function run(){ const o=opts(); const stops=o.use3?`${o.c1} 0%, ${o.c2} ${o.p2/2}%, ${o.c3} ${o.p2}%`:`${o.c1} 0%, ${o.c2} ${o.p2}%`;
  const g = o.type==='linear'?`linear-gradient(${o.ang}deg, ${stops})`:o.type==='radial'?`radial-gradient(circle, ${stops})`:`conic-gradient(from ${o.ang}deg, ${stops})`;
  $('#box').style.background=g; $('#css').value=`background: ${o.c1};\nbackground: ${g};`; }
$('#rnd').onclick=()=>{ const r=()=>'#'+Math.floor(Math.random()*0xffffff).toString(16).padStart(6,'0'); $('[data-opt=c1]').value=r(); $('[data-opt=c2]').value=r(); $('[data-opt=ang]').value=Math.floor(Math.random()*360); run(); };''')

e = E('boxshadow')
gen(e, row(e.rng('x', 'Horizontal offset', -100, 100, 0, 1, 'px'), e.rng('y', 'Vertical offset', -100, 100, 12, 1, 'px'), e.rng('blur', 'Blur', 0, 200, 32, 1, 'px'), e.rng('spread', 'Spread', -100, 100, -6, 1, 'px'),
           e.color('color', 'Shadow color', '#1d1b18'), e.rng('op', 'Opacity', 0, 100, 22, 1, '%'), e.color('bg', 'Box color', '#ffffff'), e.rng('r', 'Border radius', 0, 100, 16, 1, 'px')) + e.chk('inset', 'Inset shadow'),
    '<div id="box" style="width:200px;height:140px"></div>',
    r'''function run(){ const o=opts(); const s=`${o.inset?'inset ':''}${o.x}px ${o.y}px ${o.blur}px ${o.spread}px ${hexA(o.color,o.op/100)}`; const b=$('#box'); b.style.boxShadow=s; b.style.background=o.bg; b.style.borderRadius=o.r+'px';
  $('#css').value=`box-shadow: ${s};\nborder-radius: ${o.r}px;`; }''')

e = E('textshadow')
gen(e, row(e.txt('t', 'Preview text', 'in3ctor'), e.rng('x', 'Horizontal offset', -50, 50, 3, 1, 'px'), e.rng('y', 'Vertical offset', -50, 50, 3, 1, 'px'), e.rng('blur', 'Blur', 0, 50, 6, 1, 'px'),
           e.color('color', 'Shadow color', '#000000'), e.rng('op', 'Opacity', 0, 100, 40, 1, '%'), e.color('fg', 'Text color', '#5f7fff'), e.rng('fs', 'Font size', 16, 120, 64, 1, 'px')),
    '<div id="box" style="font-weight:800"></div>',
    r'''function run(){ const o=opts(); const s=`${o.x}px ${o.y}px ${o.blur}px ${hexA(o.color,o.op/100)}`; const b=$('#box'); b.textContent=o.t; b.style.textShadow=s; b.style.color=o.fg; b.style.fontSize=o.fs+'px'; $('#css').value=`text-shadow: ${s};`; }''')

e = E('radius')
gen(e, row(e.rng('tl', 'Top left', 0, 150, 30, 1, 'px'), e.rng('tr', 'Top right', 0, 150, 30, 1, 'px'), e.rng('br', 'Bottom right', 0, 150, 30, 1, 'px'), e.rng('bl', 'Bottom left', 0, 150, 30, 1, 'px')) + e.chk('link', 'Same value for all corners', True),
    '<div id="box" style="width:220px;height:160px;background:linear-gradient(135deg,#5f7fff,#40dca5)"></div>',
    r'''function run(){ const o=opts(); let v=[o.tl,o.tr,o.br,o.bl]; if(o.link){ v=[o.tl,o.tl,o.tl,o.tl]; ['tr','br','bl'].forEach(k=>{ $(`[data-opt=${k}]`).value=o.tl; $(`[data-val=${k}]`).textContent=o.tl; }); }
  const s=v.every(x=>x===v[0])?v[0]+'px':v.map(x=>x+'px').join(' '); $('#box').style.borderRadius=s; $('#css').value=`border-radius: ${s};`; }''')

e = E('glass')
gen(e, row(e.rng('blur', 'Blur', 0, 40, 12, 1, 'px'), e.rng('op', 'Transparency', 0, 100, 20, 1, '%'), e.color('c', 'Tint color', '#ffffff'), e.rng('sat', 'Saturation', 100, 200, 160, 1, '%'), e.rng('r', 'Border radius', 0, 50, 18, 1, 'px')) + e.chk('border', 'Light border', True),
    '<div style="width:100%;height:240px;border-radius:12px;display:grid;place-items:center;background:url(&quot;data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%27400%27 height=%27240%27%3E%3Ccircle cx=%2790%27 cy=%2790%27 r=%2770%27 fill=%27%235f7fff%27/%3E%3Ccircle cx=%27300%27 cy=%27160%27 r=%2780%27 fill=%27%2340dca5%27/%3E%3Ccircle cx=%27220%27 cy=%2760%27 r=%2740%27 fill=%27%23ff8a5b%27/%3E%3C/svg%3E&quot;) center/cover"><div id="box" style="width:240px;height:150px"></div></div>',
    r'''function run(){ const o=opts(); const css=`background: ${hexA(o.c,o.op/100)};\nbackdrop-filter: blur(${o.blur}px) saturate(${o.sat}%);\n-webkit-backdrop-filter: blur(${o.blur}px) saturate(${o.sat}%);\nborder-radius: ${o.r}px;`+(o.border?`\nborder: 1px solid ${hexA(o.c,Math.min(1,o.op/100+.15))};`:'');
  $('#box').style.cssText='width:240px;height:150px;'+css.replace(/\n/g,''); $('#css').value=css; }''')

e = E('neumorph')
gen(e, row(e.color('bg', 'Background', '#e0e5ec'), e.rng('size', 'Size', 60, 260, 160, 1, 'px'), e.rng('r', 'Radius', 0, 130, 30, 1, 'px'), e.rng('d', 'Distance', 2, 40, 14, 1, 'px'), e.rng('i', 'Intensity', 5, 40, 15, 1, '%')) +
    e.seg('shape', [('flat', 'Flat'), ('pressed', 'Pressed'), ('convex', 'Convex'), ('concave', 'Concave')]),
    '<div id="wrap" style="width:100%;height:280px;display:grid;place-items:center;border-radius:12px"><div id="box"></div></div>',
    r'''function run(){ const o=opts(); const sh=(h,p)=>{ h=h.replace('#',''); return '#'+[0,2,4].map(i=>Math.max(0,Math.min(255,Math.round(parseInt(h.slice(i,i+2),16)*(1+p))))).map(x=>x.toString(16).padStart(2,'0')).join(''); };
  const dk=sh(o.bg,-o.i/100), lt=sh(o.bg,o.i/100), d=o.d, b=d*2; let bg=o.bg, s=`${d}px ${d}px ${b}px ${dk}, -${d}px -${d}px ${b}px ${lt}`;
  if(o.shape==='pressed') s=`inset ${d}px ${d}px ${b}px ${dk}, inset -${d}px -${d}px ${b}px ${lt}`; if(o.shape==='convex') bg=`linear-gradient(145deg, ${lt}, ${dk})`; if(o.shape==='concave') bg=`linear-gradient(145deg, ${dk}, ${lt})`;
  $('#wrap').style.background=o.bg; const css=`border-radius: ${o.r}px;\nbackground: ${bg};\nbox-shadow: ${s};`; $('#box').style.cssText=`width:${o.size}px;height:${o.size}px;`+css.replace(/\n/g,''); $('#css').value=css; }''')

e = E('cssbutton')
gen(e, row(e.txt('t', 'Text', 'Click me'), e.color('bg', 'Background', '#5f7fff'), e.color('fg', 'Text color', '#ffffff'), e.rng('px', 'Horizontal padding', 4, 60, 22, 1, 'px'), e.rng('py', 'Vertical padding', 2, 30, 12, 1, 'px'),
           e.rng('r', 'Radius', 0, 40, 10, 1, 'px'), e.rng('fs', 'Font size', 10, 32, 16, 1, 'px'), e.rng('sh', 'Shadow', 0, 30, 8, 1, 'px')) + e.chk('outline', 'Outline style') + ' ' + e.chk('grad', 'Gradient'),
    '<button id="box" type="button" style="font-family:inherit;cursor:pointer;font-weight:600;border:0;transition:transform .1s"></button>',
    r'''function run(){ const o=opts(); const bg=o.grad?`linear-gradient(135deg, ${o.bg}, ${hexA(o.bg,.65)})`:o.outline?'transparent':o.bg;
  const css=`background: ${bg};\ncolor: ${o.outline?o.bg:o.fg};\npadding: ${o.py}px ${o.px}px;\nborder: ${o.outline?'2px solid '+o.bg:'0'};\nborder-radius: ${o.r}px;\nfont-size: ${o.fs}px;\nfont-weight: 600;\ncursor: pointer;`+(o.sh?`\nbox-shadow: 0 ${Math.round(o.sh/2)}px ${o.sh*2}px ${hexA(o.bg,.35)};`:'');
  const b=$('#box'); b.textContent=o.t; b.style.cssText='font-family:inherit;transition:transform .1s;'+css.replace(/\n/g,''); $('#css').value=`.btn {\n  ${css.replace(/\n/g,'\n  ')}\n}\n.btn:hover { filter: brightness(1.08); transform: translateY(-1px); }`; }''')

e = E('cubic')
gen(e, row(e.rng('x1', 'x1', 0, 1, 0.25, 0.01, ''), e.rng('y1', 'y1', -1, 2, 0.1, 0.01, ''), e.rng('x2', 'x2', 0, 1, 0.25, 0.01, ''), e.rng('y2', 'y2', -1, 2, 1, 0.01, ''), e.rng('dur', 'Duration', 200, 3000, 1000, 50, 'ms')),
    '<svg id="sv" viewBox="-10 -60 220 320" style="width:200px;height:260px"></svg><div style="flex:1;min-width:120px"><div id="ball" style="width:36px;height:36px;border-radius:50%;background:var(--accent)"></div></div>',
    r'''function run(){ const o=opts(); const X=v=>v*200, Y=v=>200-v*200; $('#sv').innerHTML=`<rect x="0" y="0" width="200" height="200" fill="none" stroke="var(--border)"/><line x1="0" y1="200" x2="${X(o.x1)}" y2="${Y(o.y1)}" stroke="#e08a1e"/><line x1="200" y1="0" x2="${X(o.x2)}" y2="${Y(o.y2)}" stroke="#e08a1e"/><path d="M0 200 C ${X(o.x1)} ${Y(o.y1)}, ${X(o.x2)} ${Y(o.y2)}, 200 0" fill="none" stroke="var(--accent)" stroke-width="3"/><circle cx="${X(o.x1)}" cy="${Y(o.y1)}" r="6" fill="#e08a1e"/><circle cx="${X(o.x2)}" cy="${Y(o.y2)}" r="6" fill="#e08a1e"/>`;
  const f=`cubic-bezier(${o.x1}, ${o.y1}, ${o.x2}, ${o.y2})`; $('#css').value=`transition-timing-function: ${f};`; const b=$('#ball'); b.animate([{transform:'translateX(0)'},{transform:'translateX(min(300px, 40vw))'}],{duration:o.dur,easing:f,iterations:Infinity,direction:'alternate'}); $('#pv').style.display='flex'; $('#pv').style.gap='16px'; $('#pv').style.alignItems='center'; }''')

e = E('clippath')
gen(e, e.sel('shape', 'Shape', [('polygon(50% 0%, 0% 100%, 100% 100%)', 'Triangle'), ('polygon(50% 0%, 100% 50%, 50% 100%, 0% 50%)', 'Rhombus'), ('polygon(50% 0%, 61% 35%, 98% 35%, 68% 57%, 79% 91%, 50% 70%, 21% 91%, 32% 57%, 2% 35%, 39% 35%)', 'Star'),
           ('polygon(25% 0%, 75% 0%, 100% 50%, 75% 100%, 25% 100%, 0% 50%)', 'Hexagon'), ('polygon(30% 0%, 70% 0%, 100% 30%, 100% 70%, 70% 100%, 30% 100%, 0% 70%, 0% 30%)', 'Octagon'),
           ('circle(50% at 50% 50%)', 'Circle'), ('ellipse(50% 35% at 50% 50%)', 'Ellipse'), ('polygon(0% 0%, 75% 0%, 100% 50%, 75% 100%, 0% 100%)', 'Arrow right'), ('polygon(0% 20%, 60% 20%, 60% 0%, 100% 50%, 60% 100%, 60% 80%, 0% 80%)', 'Arrow'),
           ('polygon(20% 0%, 80% 0%, 100% 100%, 0% 100%)', 'Trapezoid'), ('polygon(25% 0%, 100% 0%, 75% 100%, 0% 100%)', 'Parallelogram'), ('inset(10% 10% 10% 10% round 20px)', 'Inset rounded'),
           ('polygon(0% 0%, 100% 0%, 100% 75%, 75% 75%, 75% 100%, 50% 75%, 0% 75%)', 'Speech bubble'), ('polygon(20% 0%, 0% 20%, 30% 50%, 0% 80%, 20% 100%, 50% 70%, 80% 100%, 100% 80%, 70% 50%, 100% 20%, 80% 0%, 50% 30%)', 'Cross (X)')]),
    '<div id="box" style="width:260px;height:220px;background:linear-gradient(135deg,#5f7fff,#40dca5)"></div>',
    r'''function run(){ const o=opts(); $('#box').style.clipPath=o.shape; $('#css').value=`clip-path: ${o.shape};`; }''')

e = E('svgwave')
gen(e, row(e.color('c', 'Color', '#5f7fff'), e.rng('h', 'Height', 40, 320, 160, 1, 'px'), e.rng('n', 'Waves', 1, 12, 3, 1, ''), e.rng('amp', 'Amplitude', 2, 100, 40, 1, '%'), e.rng('layers', 'Layers', 1, 4, 1, 1, '')) +
    e.seg('style', [('smooth', 'Smooth'), ('peaks', 'Peaks'), ('steps', 'Steps')]) + e.chk('flip', 'Flip vertically') + ' <button class="btn ghost" type="button" id="rnd">🎲</button> <button class="btn" type="button" id="dl">⬇ SVG</button>',
    '<div id="box" style="width:100%"></div>',
    r'''let seed=1; const rnd=()=>{ seed=(seed*9301+49297)%233280; return seed/233280; };
function wave(o,k){ const W=1440, H=o.h, n=o.n*2, pts=[]; seed=k*7+(window._s||1); for(let i=0;i<=n;i++) pts.push([W*i/n, H*(0.45+k*0.12) + (i%2?-1:1)*H*o.amp/100*0.4*(0.5+rnd()*0.5)]);
  let d=`M0 ${H} L0 ${pts[0][1]}`; for(let i=1;i<pts.length;i++){ const [x0,y0]=pts[i-1],[x,y]=pts[i]; if(o.style==='smooth') d+=` C ${(x0+x)/2} ${y0}, ${(x0+x)/2} ${y}, ${x} ${y}`; else if(o.style==='peaks') d+=` L ${x} ${y}`; else d+=` L ${x0} ${y} L ${x} ${y}`; }
  return d+` L ${W} ${H} Z`; }
function run(){ const o=opts(); let p=''; for(let k=0;k<o.layers;k++) p+=`<path d="${wave(o,k)}" fill="${o.c}" fill-opacity="${o.layers>1?(0.35+0.65*(k+1)/o.layers).toFixed(2):1}"/>`;
  const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 ${o.h}" preserveAspectRatio="none"${o.flip?' style="transform:scaleY(-1)"':''}>${p}</svg>`; $('#box').innerHTML=svg.replace('<svg ','<svg style="width:100%;height:'+o.h+'px'+(o.flip?';transform:scaleY(-1)':'')+'" '); $('#css').value=svg; window._svg=svg; }
$('#rnd').onclick=()=>{ window._s=Math.floor(Math.random()*1000); run(); }; $('#dl').onclick=()=>T.download(new Blob([window._svg],{type:'image/svg+xml'}),'wave.svg');''')

e = E('svgblob')
gen(e, row(e.color('c', 'Color', '#5f7fff'), e.rng('n', 'Complexity', 3, 12, 6, 1, ''), e.rng('rand', 'Randomness', 0, 100, 40, 1, '%')) + e.chk('grad', 'Gradient fill') + ' <button class="btn ghost" type="button" id="rnd">🎲</button> <button class="btn" type="button" id="dl">⬇ SVG</button>',
    '<div id="box" style="width:260px;height:260px"></div>',
    r'''let seed=Date.now()%1000; function run(){ const o=opts(); let s=seed; const r=()=>{ s=(s*9301+49297)%233280; return s/233280; }; const n=o.n|0, pts=[];
  for(let i=0;i<n;i++){ const a=i/n*Math.PI*2, rad=100*(1-o.rand/100*0.5*r()); pts.push([150+Math.cos(a)*rad, 150+Math.sin(a)*rad]); }
  let d=''; for(let i=0;i<n;i++){ const p0=pts[(i-1+n)%n], p1=pts[i], p2=pts[(i+1)%n], p3=pts[(i+2)%n]; if(!i) d=`M${p1[0].toFixed(1)},${p1[1].toFixed(1)}`;
    d+=` C${(p1[0]+(p2[0]-p0[0])/6).toFixed(1)},${(p1[1]+(p2[1]-p0[1])/6).toFixed(1)} ${(p2[0]-(p3[0]-p1[0])/6).toFixed(1)},${(p2[1]-(p3[1]-p1[1])/6).toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`; }
  const fill=o.grad?'url(#g)':o.c; const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300">${o.grad?`<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${o.c}"/><stop offset="1" stop-color="#40dca5"/></linearGradient></defs>`:''}<path d="${d} Z" fill="${fill}"/></svg>`;
  $('#box').innerHTML=svg; $('#css').value=svg; window._svg=svg; }
$('#rnd').onclick=()=>{ seed=Math.floor(Math.random()*100000); run(); }; $('#dl').onclick=()=>T.download(new Blob([window._svg],{type:'image/svg+xml'}),'blob.svg');''')

# ---------- color tools (non-gen layout) ----------
e = E('palette'); e.en.update({'base': 'Base color', 'mode': 'Harmony', 'again': 'Random palette', 'export': 'Export'})
e.write('''<div class="panel">''' + row(e.color('base', 'Base color', '#5f7fff'), e.sel('mode', 'Harmony', [('analog', 'Analogous'), ('mono', 'Monochromatic'), ('comp', 'Complementary'), ('split', 'Split complementary'), ('triad', 'Triadic'), ('tetrad', 'Tetradic'), ('random', 'Random pleasing')])) + '''
<div class="btns"><button class="btn ghost" id="rnd">🎲 {{again}}</button></div>
<div id="pal" style="display:flex;border-radius:14px;overflow:hidden;height:200px;margin-top:14px"></div>
<div class="field" style="margin-top:14px"><label>{{export}}</label><textarea id="css" class="mono" readonly style="min-height:110px"></textarea></div><div class="btns"><button class="btn" data-copy="#css">📋 {{ui.copy}}</button></div></div>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets,copy}=T;
const h2hsl=h=>{ h=h.replace('#',''); let r=parseInt(h.slice(0,2),16)/255,g=parseInt(h.slice(2,4),16)/255,b=parseInt(h.slice(4,6),16)/255; const M=Math.max(r,g,b),m=Math.min(r,g,b); let H=0,S=0,L2=(M+m)/2; if(M!==m){ const d=M-m; S=L2>.5?d/(2-M-m):d/(M+m); H=M===r?(g-b)/d+(g<b?6:0):M===g?(b-r)/d+2:(r-g)/d+4; H*=60; } return [H,S*100,L2*100]; };
const hsl2h=(h,s,l)=>{ h=((h%360)+360)%360; s/=100; l/=100; const k=n=>(n+h/30)%12, a=s*Math.min(l,1-l), f=n=>l-a*Math.max(-1,Math.min(k(n)-3,Math.min(9-k(n),1))); return '#'+[f(0),f(8),f(4)].map(x=>Math.round(x*255).toString(16).padStart(2,'0')).join(''); };
let seed=0;
function run(){ const o=opts(); const [h,s,l]=h2hsl(o.base); let c;
  switch(o.mode){ case 'analog': c=[-40,-20,0,20,40].map(d=>hsl2h(h+d,s,l)); break; case 'mono': c=[-30,-15,0,15,30].map(d=>hsl2h(h,s,Math.max(5,Math.min(95,l+d)))); break;
   case 'comp': c=[hsl2h(h,s,Math.max(10,l-20)),o.base,hsl2h(h,s,Math.min(92,l+25)),hsl2h(h+180,s,l),hsl2h(h+180,s,Math.min(92,l+20))]; break;
   case 'split': c=[o.base,hsl2h(h+150,s,l),hsl2h(h+210,s,l),hsl2h(h,s,Math.min(95,l+30)),hsl2h(h,s,Math.max(8,l-30))]; break;
   case 'triad': c=[o.base,hsl2h(h+120,s,l),hsl2h(h+240,s,l),hsl2h(h,s*.3,95),hsl2h(h,s*.5,15)]; break;
   case 'tetrad': c=[o.base,hsl2h(h+90,s,l),hsl2h(h+180,s,l),hsl2h(h+270,s,l),hsl2h(h,10,96)]; break;
   default: { let x=seed||1; const r=()=>{ x=(x*9301+49297)%233280; return x/233280; }; const b=r()*360; c=[0,1,2,3,4].map(i=>hsl2h(b+i*(25+r()*40), 45+r()*40, 25+i*13+r()*8)); } }
  $('#pal').innerHTML=c.map(x=>`<button style="flex:1;border:0;background:${x};cursor:pointer;display:flex;align-items:flex-end;justify-content:center;padding:10px;font:600 13px var(--mono);color:${h2hsl(x)[2]>60?'#111':'#fff'}" data-h="${x}">${x.toUpperCase()}</button>`).join('');
  $('#pal').querySelectorAll('button').forEach(b=>b.onclick=()=>copy(b.dataset.h.toUpperCase()));
  $('#css').value=':root {\\n'+c.map((x,i)=>`  --color-${i+1}: ${x};`).join('\\n')+'\\n}\\n\\n'+JSON.stringify(c)+'\\n\\n'+c.map(x=>x.slice(1)).join('-'); }
$('#rnd').onclick=()=>{ seed=Math.floor(Math.random()*99999); $('[data-opt=base]').value=hsl2h(Math.random()*360,50+Math.random()*40,40+Math.random()*25); run(); };
applyPresets(); bindOpts(run); run(); })();
</script>''', howto='gen')

e = E('colorconv'); e.en.update({'in': 'Color (HEX, RGB, HSL or name)', 'bad': 'Unrecognized color'})
e.write('''<div class="panel"><div class="row" style="align-items:end"><div class="field"><label>{{in}}</label><input type="text" id="v" class="mono" value="#5F7FFF"></div><div class="field" style="flex:0 0 80px"><input type="color" id="pick" value="#5f7fff"></div></div>
<div id="sw" style="height:90px;border-radius:12px;border:1px solid var(--border);margin:6px 0 14px"></div><div class="kv" id="out"></div><p class="err" id="err"></p></div>
<script>
(()=>{ const {$}=T; const cv=document.createElement('canvas').getContext('2d');
function parse(s){ cv.fillStyle='#010203'; cv.fillStyle=s; const f=cv.fillStyle; if(f==='#010203' && !/^#?010203$/i.test(s.trim())) return null; cv.fillRect(0,0,1,1); const d=cv.getImageData(0,0,1,1).data; cv.clearRect(0,0,1,1);
  const m=/rgba?\\(([^)]+)\\)/.exec(f); const a=m?parseFloat(m[1].split(',')[3]??1):1; return [d[0],d[1],d[2],isNaN(a)?1:a]; }
function run(){ $('#err').textContent=''; const c=parse($('#v').value.trim()); if(!c){ $('#err').textContent=L.bad; return; } const [r,g,b,a]=c;
  const hex='#'+[r,g,b].map(x=>x.toString(16).padStart(2,'0')).join('').toUpperCase(); const R=r/255,G=g/255,B=b/255,M=Math.max(R,G,B),m=Math.min(R,G,B),d=M-m; let h=0; if(d) h=M===R?((G-B)/d)%6:M===G?(B-R)/d+2:(R-G)/d+4; h=Math.round((h*60+360)%360);
  const l=(M+m)/2, s=d?d/(1-Math.abs(2*l-1)):0, v=M, sv=M?d/M:0, k=1-M, cc=k<1?(1-R-k)/(1-k):0, mm=k<1?(1-G-k)/(1-k):0, yy=k<1?(1-B-k)/(1-k):0;
  const lin=x=>x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4, lum=0.2126*lin(R)+0.7152*lin(G)+0.0722*lin(B);
  const rows=[['HEX',hex],['HEX8',hex+Math.round(a*255).toString(16).padStart(2,'0').toUpperCase()],['RGB',`rgb(${r}, ${g}, ${b})`],['RGBA',`rgba(${r}, ${g}, ${b}, ${a})`],['HSL',`hsl(${h}, ${Math.round(s*100)}%, ${Math.round(l*100)}%)`],['HSV / HSB',`hsv(${h}, ${Math.round(sv*100)}%, ${Math.round(v*100)}%)`],['CMYK',`cmyk(${Math.round(cc*100)}%, ${Math.round(mm*100)}%, ${Math.round(yy*100)}%, ${Math.round(k*100)}%)`],['Android int',String((0xFF000000|(r<<16)|(g<<8)|b)>>>0)],['Luminance',lum.toFixed(4)],['Swift',`UIColor(red: ${(R).toFixed(3)}, green: ${(G).toFixed(3)}, blue: ${(B).toFixed(3)}, alpha: ${a})`]];
  $('#out').innerHTML=rows.map(([k,x])=>`<span>${k}</span><b>${x}</b><button class="btn ghost sm" onclick="T.copy('${x}')">📋</button>`).join(''); $('#sw').style.background=`rgba(${r},${g},${b},${a})`; $('#pick').value=hex.toLowerCase(); }
$('#v').addEventListener('input',run); $('#pick').addEventListener('input',()=>{ $('#v').value=$('#pick').value.toUpperCase(); run(); }); const S=P.set||{}; if(S.v) $('#v').value=S.v; run(); })();
</script>''', howto='calc')

e = E('contrast'); e.en.update({'fg': 'Text color', 'bg': 'Background color', 'ratio': 'Contrast ratio', 'normal': 'Normal text', 'large': 'Large text', 'ui': 'UI components', 'pass': '✓ Pass', 'fail': '✗ Fail', 'sample': 'The quick brown fox jumps over the lazy dog — نص تجريبي'})
e.write('''<div class="panel">''' + row(e.color('fg', 'Text color', '#1d1b18'), e.color('bg', 'Background color', '#f6f4ef')) + '''<button class="btn ghost sm" id="sw">⇄ {{ui.swap}}</button>
<div id="pv" style="padding:22px;border-radius:12px;margin:14px 0"><div style="font-size:28px;font-weight:700">Aa</div><div id="s"></div></div><div class="big-out" id="r"></div><table class="tbl" id="t"></table></div>
<script>
(()=>{ const {$,opts,bindOpts}=T; const lum=h=>{ h=h.replace('#',''); return [0,2,4].map(i=>parseInt(h.slice(i,i+2),16)/255).map(x=>x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4).reduce((a,x,i)=>a+x*[0.2126,0.7152,0.0722][i],0); };
function run(){ const o=opts(), a=lum(o.fg), b=lum(o.bg), r=(Math.max(a,b)+0.05)/(Math.min(a,b)+0.05); $('#pv').style.color=o.fg; $('#pv').style.background=o.bg; $('#s').textContent=L.sample; $('#r').textContent=r.toFixed(2)+' : 1';
  const P=x=>x?'<span class="ok">'+L.pass+'</span>':'<span class="err">'+L.fail+'</span>'; $('#t').innerHTML=`<tr><th></th><th>AA</th><th>AAA</th></tr><tr><td>${L.normal}</td><td>${P(r>=4.5)}</td><td>${P(r>=7)}</td></tr><tr><td>${L.large}</td><td>${P(r>=3)}</td><td>${P(r>=4.5)}</td></tr><tr><td>${L.ui}</td><td>${P(r>=3)}</td><td>—</td></tr>`; }
$('#sw').onclick=()=>{ const f=$('[data-opt=fg]'), b=$('[data-opt=bg]'); [f.value,b.value]=[b.value,f.value]; run(); }; bindOpts(run); run(); })();
</script>''', howto='calc')

e = E('shades'); e.en.update({'shades': 'Shades (darker)', 'tints': 'Tints (lighter)', 'scale': 'Tailwind-style scale 50–950'})
e.write('''<div class="panel">''' + row(e.color('c', 'Color', '#5f7fff'), e.num('n', 'Steps', 10, 'min="3" max="20"')) + '''
<h3 style="font-size:16px">{{scale}}</h3><div class="swatches" id="sc"></div><h3 style="font-size:16px">{{tints}}</h3><div class="swatches" id="ti"></div><h3 style="font-size:16px">{{shades}}</h3><div class="swatches" id="sh"></div>
<div class="field" style="margin-top:14px"><textarea id="css" class="mono" readonly style="min-height:120px"></textarea></div><button class="btn" data-copy="#css">📋 {{ui.copy}}</button></div>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets,copy}=T; const mix=(h,t,w)=>{ const a=[0,2,4].map(i=>parseInt(h.slice(i+1,i+3),16)), b=[0,2,4].map(i=>parseInt(t.slice(i+1,i+3),16)); return '#'+a.map((x,i)=>Math.round(x+(b[i]-x)*w).toString(16).padStart(2,'0')).join(''); };
const sw=c=>`<button class="swatch" data-h="${c}"><span style="background:${c}"></span><small>${c.toUpperCase()}</small></button>`;
function run(){ const o=opts(), n=Math.max(3,o.n|0); const ti=[...Array(n)].map((_,i)=>mix(o.c,'#ffffff',(i+1)/(n+1))), sh=[...Array(n)].map((_,i)=>mix(o.c,'#000000',(i+1)/(n+1)));
  const keys=[50,100,200,300,400,500,600,700,800,900,950], w=[.95,.9,.75,.6,.3,0,-.15,-.3,-.45,-.6,-.75], sc=w.map(x=>x>=0?mix(o.c,'#ffffff',x):mix(o.c,'#000000',-x));
  $('#ti').innerHTML=ti.map(sw).join(''); $('#sh').innerHTML=sh.map(sw).join(''); $('#sc').innerHTML=sc.map(sw).join('');
  document.querySelectorAll('.swatch').forEach(b=>b.onclick=()=>copy(b.dataset.h.toUpperCase())); $('#css').value=':root {\\n'+sc.map((c,i)=>`  --primary-${keys[i]}: ${c};`).join('\\n')+'\\n}'; }
applyPresets(); bindOpts(run); run(); })();
</script>''', howto='gen')

e = E('pxrem'); e.en.update({'base': 'Root font size (px)', 'table': 'Common values'})
e.write('''<div class="panel">''' + row(e.num('base', 'Root font size (px)', 16)) + e.seg('mode', [('p2r', '=px → rem'), ('r2p', '=rem → px'), ('p2e', '=px → em'), ('p2pt', '=px → pt'), ('pt2p', '=pt → px'), ('p2pc', '=px → %')]) +
 row(e.num('v', 'Value', 24, 'step="any"')) + '''<div class="big-out" id="out"></div><table class="tbl" id="t"></table></div>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets}=T; const f=(x)=>+x.toFixed(4);
function conv(v,o){ const b=o.base||16; return {p2r:[f(v/b),'rem'],r2p:[f(v*b),'px'],p2e:[f(v/b),'em'],p2pt:[f(v*0.75),'pt'],pt2p:[f(v/0.75),'px'],p2pc:[f(v/b*100),'%']}[o.mode]; }
function run(){ const o=opts(); if(!Number.isFinite(o.v)) return; const [r,u]=conv(o.v,o); const ui={p2r:'px',r2p:'rem',p2e:'px',p2pt:'px',pt2p:'pt',p2pc:'px'}[o.mode]; $('#out').textContent=`${o.v}${ui} = ${r}${u}`;
  $('#t').innerHTML='<tr><th>'+L.table+'</th><th></th></tr>'+[8,10,12,14,16,18,20,24,28,32,36,40,48,64].map(v=>{ const [x,uu]=conv(v,o); return `<tr><td>${v}${ui}</td><td><b>${x}${uu}</b></td></tr>`; }).join(''); }
applyPresets(); bindOpts(run); run(); })();
</script>''', howto='calc')

e = E('aspect'); e.en.update({'ratio': 'Aspect ratio', 'h': 'Height for the new width', 'w': 'Width for the new height', 'nw': 'New width', 'nh': 'New height'})
e.write('''<div class="panel">''' + row(e.num('w', 'Original width', 1920), e.num('h', 'Original height', 1080), e.num('nw', 'New width', 1280), e.num('nh', 'New height (optional)', '')) + '''<div class="big-out" id="r"></div><table class="tbl" id="t"></table>
<div id="box" style="margin:16px auto 0;background:linear-gradient(135deg,var(--accent),#40dca5);border-radius:8px;max-width:100%"></div></div>
<script>
(()=>{ const {$,opts,bindOpts,applyPresets}=T; const g=(a,b)=>b?g(b,a%b):a;
function run(){ const o=opts(); if(!(o.w>0&&o.h>0)) return; const k=g(Math.round(o.w),Math.round(o.h)); $('#r').textContent=`${Math.round(o.w)/k} : ${Math.round(o.h)/k}`;
  const rows=[[L.ratio, (o.w/o.h).toFixed(4)]]; if(o.nw>0) rows.push([L.h, Math.round(o.nw*o.h/o.w)+' px']); if(o.nh>0) rows.push([L.w, Math.round(o.nh*o.w/o.h)+' px']);
  $('#t').innerHTML=rows.map(r=>`<tr><td>${r[0]}</td><td><b>${r[1]}</b></td></tr>`).join(''); const bw=Math.min(320,320*o.w/o.h); $('#box').style.width=bw+'px'; $('#box').style.height=bw*o.h/o.w+'px'; }
applyPresets(); bindOpts(run); run(); })();
</script>''', howto='calc')

print('design engines ok')
