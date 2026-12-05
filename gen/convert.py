"""Unit converter + number/date converters."""
import json
from common import E, row, show

# id: (label, factor to base)  — temperature handled specially
UNITS = {
 'length': ('Length', [('mm','Millimeter',0.001),('cm','Centimeter',0.01),('m','Meter',1),('km','Kilometer',1000),('in','Inch',0.0254),('ft','Foot',0.3048),('yd','Yard',0.9144),('mi','Mile',1609.344),('nmi','Nautical mile',1852),('um','Micrometer',1e-6),('nm','Nanometer',1e-9),('ly','Light year',9.4607e15)]),
 'weight': ('Weight / mass', [('mg','Milligram',1e-6),('g','Gram',0.001),('kg','Kilogram',1),('t','Metric ton',1000),('oz','Ounce',0.028349523125),('lb','Pound',0.45359237),('st','Stone',6.35029318),('ct','Carat',0.0002),('ust','US ton',907.18474),('ukt','Imperial ton',1016.0469088),('tola','Tola',0.0116638)]),
 'temperature': ('Temperature', [('c','Celsius',None),('f','Fahrenheit',None),('k','Kelvin',None),('r','Rankine',None)]),
 'area': ('Area', [('mm2','Square millimeter',1e-6),('cm2','Square centimeter',1e-4),('m2','Square meter',1),('km2','Square kilometer',1e6),('ha','Hectare',1e4),('in2','Square inch',0.00064516),('ft2','Square foot',0.09290304),('yd2','Square yard',0.83612736),('ac','Acre',4046.8564224),('mi2','Square mile',2589988.110336),('dunam','Dunam',1000),('feddan','Feddan',4200.83)]),
 'volume': ('Volume', [('ml','Milliliter',0.001),('l','Liter',1),('m3','Cubic meter',1000),('cm3','Cubic centimeter',0.001),('tsp','Teaspoon (US)',0.00492892159375),('tbsp','Tablespoon (US)',0.01478676478125),('floz','Fluid ounce (US)',0.0295735295625),('cup','Cup (US)',0.2365882365),('pt','Pint (US)',0.473176473),('qt','Quart (US)',0.946352946),('gal','Gallon (US)',3.785411784),('ukgal','Gallon (UK)',4.54609),('ft3','Cubic foot',28.316846592),('in3','Cubic inch',0.016387064),('bbl','Oil barrel',158.987294928)]),
 'speed': ('Speed', [('mps','Meters per second',1),('kmh','Kilometers per hour',1/3.6),('mph','Miles per hour',0.44704),('kn','Knot',0.514444444),('fps','Feet per second',0.3048),('mach','Mach',340.29),('c','Speed of light',299792458)]),
 'time': ('Time', [('ms','Millisecond',0.001),('s','Second',1),('min','Minute',60),('h','Hour',3600),('d','Day',86400),('wk','Week',604800),('mo','Month (avg)',2629746),('yr','Year',31556952),('dec','Decade',315569520),('us','Microsecond',1e-6),('ns','Nanosecond',1e-9)]),
 'data': ('Data storage', [('b','Bit',0.125),('B','Byte',1),('KB','Kilobyte (1000)',1e3),('MB','Megabyte (1000²)',1e6),('GB','Gigabyte (1000³)',1e9),('TB','Terabyte (1000⁴)',1e12),('PB','Petabyte',1e15),('KiB','Kibibyte (1024)',1024),('MiB','Mebibyte (1024²)',1048576),('GiB','Gibibyte (1024³)',1073741824),('TiB','Tebibyte (1024⁴)',1099511627776),('Kb','Kilobit',125),('Mb','Megabit',125000),('Gb','Gigabit',125000000)]),
 'speeddata': ('Data transfer rate', [('bps','Bit per second',1),('kbps','Kilobit per second',1e3),('mbps','Megabit per second',1e6),('gbps','Gigabit per second',1e9),('Bps','Byte per second',8),('KBps','Kilobyte per second',8e3),('MBps','Megabyte per second',8e6),('GBps','Gigabyte per second',8e9)]),
 'energy': ('Energy', [('j','Joule',1),('kj','Kilojoule',1000),('cal','Calorie',4.184),('kcal','Kilocalorie',4184),('wh','Watt-hour',3600),('kwh','Kilowatt-hour',3.6e6),('btu','BTU',1055.05585262),('ev','Electronvolt',1.602176634e-19),('ftlb','Foot-pound',1.3558179483)]),
 'pressure': ('Pressure', [('pa','Pascal',1),('kpa','Kilopascal',1000),('mpa','Megapascal',1e6),('bar','Bar',1e5),('mbar','Millibar',100),('psi','PSI',6894.757293168),('atm','Atmosphere',101325),('mmhg','mmHg (Torr)',133.322387415),('inhg','inHg',3386.389)]),
 'power': ('Power', [('w','Watt',1),('kw','Kilowatt',1000),('mw','Megawatt',1e6),('hp','Horsepower (mech.)',745.69987158),('ps','Horsepower (metric)',735.49875),('btuh','BTU per hour',0.29307107),('tr','Ton of refrigeration',3516.8528)]),
 'angle': ('Angle', [('deg','Degree',1),('rad','Radian',57.29577951308232),('grad','Gradian',0.9),('turn','Turn',360),('arcmin','Arcminute',1/60),('arcsec','Arcsecond',1/3600)]),
 'frequency': ('Frequency', [('hz','Hertz',1),('khz','Kilohertz',1e3),('mhz','Megahertz',1e6),('ghz','Gigahertz',1e9),('rpm','RPM',1/60)]),
 'fuel': ('Fuel economy', [('kml','Kilometers per liter',None),('l100','Liters per 100 km',None),('mpg','Miles per gallon (US)',None),('mpguk','Miles per gallon (UK)',None)]),
 'force': ('Force', [('n','Newton',1),('kn','Kilonewton',1000),('kgf','Kilogram-force',9.80665),('lbf','Pound-force',4.4482216153),('dyn','Dyne',1e-5)]),
 'torque': ('Torque', [('nm','Newton meter',1),('kgm','Kilogram-force meter',9.80665),('lbft','Pound-foot',1.3558179483),('lbin','Pound-inch',0.112984829)]),
 'cooking': ('Cooking', [('tsp','Teaspoon',4.92892159375),('tbsp','Tablespoon',14.78676478125),('cup','Cup (US)',236.5882365),('ml','Milliliter',1),('l','Liter',1000),('floz','Fluid ounce',29.5735295625),('pinch','Pinch',0.3080576)]),
}

e = E('units')
for cat, (clabel, units) in UNITS.items():
    e.en['c_' + cat] = clabel
    for uid, ulabel, _ in units: e.en[f'u_{cat}_{uid}'] = ulabel
e.en.update({'all': 'All conversions', 'formula': 'Formula'})
data = {cat: [[u, f] for u, _, f in units] for cat, (_, units) in UNITS.items()}
body = '''<div class="panel">
  <div class="row"><div class="field"><label>{{ui.unit}}</label><select id="cat"></select></div></div>
  <div class="row" style="align-items:end">
    <div class="field"><label>{{ui.value}}</label><input type="number" id="v" value="1" step="any"></div>
    <div class="field"><label>{{ui.from}}</label><select id="f"></select></div>
    <div class="field" style="flex:0"><button class="btn ghost" id="sw" title="{{ui.swap}}" style="height:44px">⇄</button></div>
    <div class="field"><label>{{ui.to}}</label><select id="t"></select></div>
  </div>
  <div class="big-out" id="out"></div>
  <div class="btns" style="justify-content:center"><button class="btn ghost sm" data-copy="#out">📋 {{ui.copy}}</button></div>
</div>
<div class="panel"><strong>{{all}}</strong><table class="tbl" id="tbl" style="margin-top:8px"></table></div>
<script>
(()=>{ const {$} = T; const D=''' + json.dumps(data) + ''';
const lab=(c,u)=>L['u_'+c+'_'+u]||u;
const temp={c:[v=>v,v=>v],f:[v=>(v-32)*5/9,v=>v*9/5+32],k:[v=>v-273.15,v=>v+273.15],r:[v=>(v-491.67)*5/9,v=>(v+273.15)*9/5]};
const fuel={kml:[v=>v,v=>v],l100:[v=>100/v,v=>100/v],mpg:[v=>v*0.425143707,v=>v/0.425143707],mpguk:[v=>v*0.354006189,v=>v/0.354006189]};
function conv(c,x,a,b){ if(c==='temperature') return temp[b][1](temp[a][0](x)); if(c==='fuel') return fuel[b][1](fuel[a][0](x)); const m=Object.fromEntries(D[c]); return x*m[a]/m[b]; }
const fmt=x=>{ if(!isFinite(x)) return '—'; const a=Math.abs(x); if(a!==0 && (a<1e-6||a>=1e15)) return x.toExponential(6).replace(/\\.?0+e/,'e'); return x.toLocaleString('en-US',{maximumFractionDigits:a<1?10:6}); };
const cat=$('#cat'); Object.keys(D).forEach(c=>cat.add(new Option(L['c_'+c],c)));
function fill(){ const c=cat.value; ['#f','#t'].forEach((s,i)=>{ const el=$(s); el.innerHTML=''; D[c].forEach(([u])=>el.add(new Option(lab(c,u)+' ('+u+')',u))); el.selectedIndex=Math.min(i,D[c].length-1); }); }
function run(){ const c=cat.value, x=parseFloat($('#v').value), a=$('#f').value, b=$('#t').value; if(isNaN(x)){ $('#out').textContent='—'; return; }
  $('#out').textContent=`${fmt(x)} ${a} = ${fmt(conv(c,x,a,b))} ${b}`;
  $('#tbl').innerHTML=D[c].filter(([u])=>u!==a).map(([u])=>`<tr><td>${T.esc(lab(c,u))}</td><td class="ltr"><b>${fmt(conv(c,x,a,u))}</b> ${u}</td></tr>`).join(''); }
cat.onchange=()=>{ fill(); run(); }; ['#v','#f','#t'].forEach(s=>$(s).addEventListener('input',run));
$('#sw').onclick=()=>{ const a=$('#f').value; $('#f').value=$('#t').value; $('#t').value=a; run(); };
const S=P.set||{}; cat.value=S.cat||'length'; fill(); if(S.from) $('#f').value=S.from; if(S.to) $('#t').value=S.to; if(S.v!=null) $('#v').value=S.v; run();
})();
</script>'''
e.write(body, howto='calc', accept='')

# ---------------- number base ----------------
e = E('numbase'); e.en.update({'bad': 'Invalid digit for base {b}', 'base': 'Base', 'custom': 'Custom base (2–36)', 'bin': 'Binary', 'oct': 'Octal', 'dec': 'Decimal', 'hex': 'Hexadecimal'})
e.write('''<div class="panel">
<div class="row"><div class="field"><label>{{ui.value}}</label><input type="text" id="v" class="mono" value="255"></div>
<div class="field"><label>{{ui.from}}</label><select id="fb"><option value="2">{{bin}} (2)</option><option value="8">{{oct}} (8)</option><option value="10" selected>{{dec}} (10)</option><option value="16">{{hex}} (16)</option><option value="36">Base 36</option></select></div></div>
<div class="kv" id="out" style="margin-top:6px"></div>
<div class="row" style="margin-top:14px"><div class="field"><label>{{custom}}</label><input type="number" id="cb" value="7" min="2" max="36"></div><div class="field"><label>&nbsp;</label><div class="out mono" id="co"></div></div></div>
<p class="err small" id="err"></p>
</div>
<script>
(()=>{ const {$} = T; const F=(s,v)=>s.replace(/\\{(\\w+)\\}/g,(m,x)=>v[x]??m);
function parse(s,b){ s=s.trim().toLowerCase().replace(/^0[xbo]/,'').replace(/[\\s_]/g,''); if(!s) return null; let neg=s.startsWith('-'); if(neg) s=s.slice(1); let n=0n; const B=BigInt(b);
  for(const c of s){ const d=parseInt(c,36); if(isNaN(d)||d>=b) throw new Error(F(L.bad,{b})); n=n*B+BigInt(d); } return neg?-n:n; }
function run(){ $('#err').textContent=''; let n; try{ n=parse($('#v').value,+$('#fb').value); }catch(e){ $('#err').textContent=e.message; return; } if(n===null){ $('#out').innerHTML=''; return; }
  const rows=[[L.bin,2],[L.oct,8],[L.dec,10],[L.hex,16],['Base 36',36]]; $('#out').innerHTML=rows.map(([l,b])=>{ const v=n.toString(b).toUpperCase(); return `<span>${l}</span><b>${v}</b><button class="btn ghost sm" onclick="T.copy('${v}')">📋</button>`; }).join('');
  const cb=Math.min(36,Math.max(2,+$('#cb').value||2)); $('#co').textContent=n.toString(cb).toUpperCase(); }
['#v','#fb','#cb'].forEach(s=>$(s).addEventListener('input',run)); const S=P.set||{}; if(S.from) $('#fb').value=S.from; if(S.v) $('#v').value=S.v; run();
})();
</script>''', howto='calc')

# ---------------- roman ----------------
e = E('roman'); e.en.update({'range': 'Enter a number from 1 to 3,999,999', 'bad': 'Invalid Roman numeral', 'in': 'Number or Roman numeral'})
e.write('''<div class="panel"><div class="field"><label>{{in}}</label><input type="text" id="v" value="" class="mono"></div><div class="big-out" id="out"></div><p class="err small center" id="err"></p>
<div class="btns" style="justify-content:center"><button class="btn ghost sm" data-copy="#out">📋 {{ui.copy}}</button></div></div>
<script>
(()=>{ const {$}=T; const M=[[1000,'M'],[900,'CM'],[500,'D'],[400,'CD'],[100,'C'],[90,'XC'],[50,'L'],[40,'XL'],[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']];
const to=n=>{ let big=Math.floor(n/1000), r=''; if(n>=4000){ let s=''; let b=big; for(const [v,c] of M){ while(b>=v){ s+=c; b-=v; } } r=[...s].map(c=>c+'\\u0305').join(''); n%=1000; } for(const [v,c] of M){ while(n>=v){ r+=c; n-=v; } } return r; };
const from=s=>{ s=s.toUpperCase(); if(!/^[MDCLXVI]+$/.test(s)) return null; let t=0; for(let i=0;i<s.length;i++){ const a=M.find(m=>m[1]===s[i])[0], b=i+1<s.length?M.find(m=>m[1]===s[i+1])[0]:0; t+= a<b?-a:a; } return to(t)===s?t:null; };
function run(){ const v=$('#v').value.trim(); $('#err').textContent=''; $('#out').textContent=''; if(!v) return;
  if(/^\\d+$/.test(v)){ const n=+v; if(n<1||n>3999999){ $('#err').textContent=L.range; return; } $('#out').textContent=to(n); }
  else { const n=from(v); if(n===null) $('#err').textContent=L.bad; else $('#out').textContent=n.toLocaleString('en-US'); } }
if(!$('#v').value) $('#v').value=String(new Date().getFullYear()); $('#v').addEventListener('input',run); run(); })();
</script>''', howto='calc')

# ---------------- number to words (en / ar / fr / es / de / tr ... via custom) ----------------
e = E('num2words'); e.en.update({'lang': 'Language', 'cur': 'Currency (cheques & invoices)', 'none': 'None', 'num': 'Number'})
e.write('''<div class="panel">
<div class="row"><div class="field"><label>{{num}}</label><input type="text" id="v" value="1250.75" class="mono"></div>
<div class="field"><label>{{lang}}</label><select id="lg"><option value="ar">العربية</option><option value="en">English</option><option value="fr">Français</option><option value="es">Español</option><option value="de">Deutsch</option><option value="tr">Türkçe</option><option value="id">Indonesia</option><option value="pt">Português</option></select></div>
<div class="field"><label>{{cur}}</label><select id="cur"><option value="">{{none}}</option><option value="KWD">KWD</option><option value="SAR">SAR</option><option value="AED">AED</option><option value="QAR">QAR</option><option value="BHD">BHD</option><option value="OMR">OMR</option><option value="EGP">EGP</option><option value="JOD">JOD</option><option value="USD">USD</option><option value="EUR">EUR</option><option value="GBP">GBP</option></select></div></div>
<div class="out" id="out" style="font-size:20px;line-height:1.8;unicode-bidi:plaintext"></div>
<div class="btns"><button class="btn ghost sm" data-copy="#out">📋 {{ui.copy}}</button></div></div>
<script src="/assets/lib/num2words.js"></script>
<script>
(()=>{ const {$}=T; function run(){ try{ $('#out').textContent = N2W($('#v').value, $('#lg').value, $('#cur').value); }catch(e){ $('#out').textContent='⚠️ '+e.message; } }
['#v','#lg','#cur'].forEach(s=>$(s).addEventListener('input',run)); const S=P.set||{}; $('#lg').value=S.lang||(['ar','en','fr','es','de','tr','id','pt'].includes(LANG)?LANG:'en'); if(S.cur) $('#cur').value=S.cur; run(); })();
</script>''', howto='calc')
print('convert engines ok')
