"""Calculators: inputs -> computed results (label, value[, big])."""
from common import E, row, show

TPL = '''<div class="panel">{inputs}</div>
<div class="panel"><div id="res"></div>{after}</div>
<script>
(()=>{{ const {{$,$$,opts,bindOpts,applyPresets,esc,nf}} = T;
const F=(s,v={{}})=>String(s).replace(/\\{{(\\w+)\\}}/g,(m,x)=>v[x]??m);
const n2=(x,d=2)=>Number.isFinite(x)?x.toLocaleString('en-US',{{minimumFractionDigits:0,maximumFractionDigits:d}}):'—';
const money=x=>Number.isFinite(x)?x.toLocaleString('en-US',{{minimumFractionDigits:2,maximumFractionDigits:2}}):'—';
const D=s=>{{ if(!s) return null; const [y,m,d]=s.split('-').map(Number); return new Date(y,m-1,d); }};
const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
const fdate=d=>d.toLocaleDateString(document.documentElement.lang,{{weekday:'long',year:'numeric',month:'long',day:'numeric'}});
const fn = {fn};
function run(){{ const o=opts(); let r; try{{ r=fn(o); }}catch(e){{ $('#res').innerHTML='<p class="err">⚠️ '+esc(e.message)+'</p>'; return; }}
  if(!r) {{ $('#res').innerHTML=''; return; }}
  if(typeof r==='string'){{ $('#res').innerHTML=r; return; }}
  const big=r.filter(x=>x[2]), rest=r.filter(x=>!x[2]);
  $('#res').innerHTML = big.map(x=>`<div class="center"><div class="muted">${{esc(x[0])}}</div><div class="big-out" style="padding:4px 0 12px">${{esc(x[1])}}</div></div>`).join('') +
    (rest.length?'<table class="tbl">'+rest.map(x=>`<tr><td>${{esc(x[0])}}</td><td style="text-align:end"><b class="ltr" style="unicode-bidi:plaintext">${{esc(x[1])}}</b></td></tr>`).join('')+'</table>':''); }}
applyPresets(); bindOpts(run);
$$('input[type=date][data-today]').forEach(el=>{{ if(!el.value) el.value=iso(new Date(Date.now()+(+el.dataset.today||0)*864e5)); }});
run();
}})();
</script>
'''

def calc(e, inputs, fn, after='', howto='calc'):
    e.write(TPL.format(inputs=inputs, fn=fn.strip(), after=after), howto=howto)

def date(e, name, label, offset=0):
    return f'<div class="field"><label>{e.s("o_" + name, label)}</label><input type="date" data-opt="{name}" data-today="{offset}"></div>'
def time_(e, name, label, val):
    return f'<div class="field"><label>{e.s("o_" + name, label)}</label><input type="time" data-opt="{name}" value="{val}"></div>'

# ======================= MATH / PERCENT =======================
e = E('percent'); e.en.update({'r': 'Result', 'inc': 'Increase', 'dec': 'Decrease'})
calc(e, e.seg('mode', [('of', 'X% of Y'), ('is', 'X is what % of Y'), ('chg', '% change from X to Y'), ('add', 'Y plus X%'), ('sub', 'Y minus X%'), ('rev', 'X is Y% of what')]) +
     row(e.num('x', 'X', 20, 'step="any"'), e.num('y', 'Y', 150, 'step="any"')),
 r'''o => { const x=o.x, y=o.y; if(!Number.isFinite(x)||!Number.isFinite(y)) return null; let v, s='';
  switch(o.mode){ case 'of': v=x/100*y; s=`${n2(x,4)}% × ${n2(y,4)} = ${n2(v,6)}`; break;
   case 'is': v=x/y*100; s=`${n2(v,4)}%`; break;
   case 'chg': v=(y-x)/Math.abs(x)*100; s=`${v>=0?'+':''}${n2(v,4)}% (${v>=0?L.inc:L.dec})`; break;
   case 'add': v=y*(1+x/100); s=n2(v,6); break; case 'sub': v=y*(1-x/100); s=n2(v,6); break;
   case 'rev': v=x/(y/100); s=n2(v,6); break; }
  return [[L.r, s, 1]]; }''')

e = E('discount'); e.en.update({'final': 'Final price', 'save': 'You save', 'orig': 'Original price'})
calc(e, row(e.num('p', 'Original price', 100, 'step="any"'), e.num('d', 'Discount (%)', 25, 'step="any"'), e.num('d2', 'Extra discount (%)', 0, 'step="any"'), e.num('tax', 'Sales tax / VAT (%)', 0, 'step="any"')),
 r'''o => { if(!Number.isFinite(o.p)) return null; let p=o.p*(1-(o.d||0)/100)*(1-(o.d2||0)/100); const save=o.p-p; p*=1+(o.tax||0)/100; return [[L.final, money(p), 1],[L.save, money(save)+' ('+n2(save/o.p*100)+'%)'],[L.orig, money(o.p)]]; }''')

e = E('vat'); e.en.update({'net': 'Net amount (excl. tax)', 'tax': 'Tax amount', 'gross': 'Total (incl. tax)'})
calc(e, e.seg('mode', [('add', 'Add tax'), ('rem', 'Remove tax (from total)')]) + row(e.num('a', 'Amount', 100, 'step="any"'), e.num('r', 'Tax rate (%)', 15, 'step="any"')),
 r'''o => { if(!Number.isFinite(o.a)) return null; const r=(o.r||0)/100; let net,tax,gross; if(o.mode==='add'){ net=o.a; tax=net*r; gross=net+tax; } else { gross=o.a; net=gross/(1+r); tax=gross-net; }
  return [[o.mode==='add'?L.gross:L.net, money(o.mode==='add'?gross:net), 1],[L.net, money(net)],[L.tax, money(tax)],[L.gross, money(gross)]]; }''')

e = E('tip'); e.en.update({'pp': 'Per person', 'tip': 'Tip', 'total': 'Total'})
calc(e, row(e.num('bill', 'Bill amount', 50, 'step="any"'), e.num('tip', 'Tip (%)', 15, 'step="any"'), e.num('people', 'Number of people', 2, 'min="1"')) + e.chk('round', 'Round up per person'),
 r'''o => { if(!Number.isFinite(o.bill)) return null; const tip=o.bill*(o.tip||0)/100, total=o.bill+tip, n=Math.max(1,o.people|0); let pp=total/n; if(o.round) pp=Math.ceil(pp);
  return [[L.pp, money(pp), 1],[L.tip, money(tip)],[L.total, money(total)]]; }''')

e = E('loan'); e.en.update({'pay': 'Monthly payment', 'total': 'Total paid', 'int': 'Total interest', 'loan': 'Loan amount', 'year': 'Year', 'bal': 'Remaining balance', 'princ': 'Principal paid', 'sched': 'Yearly schedule'})
calc(e, row(e.num('price', 'Price / loan amount', 200000, 'step="any"'), e.num('down', 'Down payment', 0, 'step="any"'), e.num('rate', 'Annual interest rate (%)', 5, 'step="any"'),
            e.num('years', 'Term (years)', 20, 'step="any"'), e.sel('type', 'Interest type', [('reducing', 'Reducing balance (bank loans)'), ('flat', 'Flat rate (common for car loans)')])),
 r'''o => { const P=(o.price||0)-(o.down||0), n=Math.round((o.years||0)*12); if(!(P>0)||!(n>0)) return null; const i=(o.rate||0)/100/12; let pay;
  if(o.type==='flat') pay=(P+P*(o.rate||0)/100*o.years)/n; else pay = i ? P*i/(1-Math.pow(1+i,-n)) : P/n;
  const total=pay*n; let rows=[[L.pay, money(pay), 1],[L.loan, money(P)],[L.total, money(total)],[L.int, money(total-P)]];
  if(o.type!=='flat'){ let bal=P, html='<table class="tbl" style="margin-top:12px"><tr><th>'+L.year+'</th><th>'+L.princ+'</th><th>'+L.int+'</th><th>'+L.bal+'</th></tr>';
    for(let y=1;y<=Math.ceil(n/12);y++){ let pp=0, ii=0; for(let m=0;m<12 && (y-1)*12+m<n;m++){ const it=bal*i; ii+=it; pp+=pay-it; bal-=pay-it; } html+=`<tr><td>${y}</td><td>${money(pp)}</td><td>${money(ii)}</td><td>${money(Math.max(0,bal))}</td></tr>`; }
    setTimeout(()=>{ document.getElementById('sched').innerHTML='<details><summary>'+L.sched+'</summary>'+html+'</table></details>'; }); }
  else setTimeout(()=>{ document.getElementById('sched').innerHTML=''; });
  return rows; }''', after='<div id="sched" style="margin-top:12px"></div>')

e = E('compound'); e.en.update({'fv': 'Future value', 'dep': 'Total deposits', 'int': 'Total interest earned', 'year': 'Year', 'bal': 'Balance'})
calc(e, row(e.num('p', 'Initial amount', 10000, 'step="any"'), e.num('m', 'Monthly contribution', 200, 'step="any"'), e.num('r', 'Annual interest rate (%)', 7, 'step="any"'),
            e.num('y', 'Years', 10, 'step="any"'), e.sel('c', 'Compounding', [('12', 'Monthly'), ('4', 'Quarterly'), ('1', 'Yearly'), ('365', 'Daily')])),
 r'''o => { const y=o.y||0, c=+o.c, r=(o.r||0)/100; if(!(y>0)) return null; let bal=o.p||0, dep=bal; const months=Math.round(y*12); const yearly=[];
  for(let m=1;m<=months;m++){ bal += (o.m||0); dep += (o.m||0); bal *= Math.pow(1+r/c, c/12); if(m%12===0) yearly.push(bal); }
  setTimeout(()=>{ const el=document.getElementById('chart'); if(!el) return; const W=600,H=160,mx=Math.max(...yearly,1); el.innerHTML='<svg viewBox="0 0 '+W+' '+(H+20)+'" style="width:100%;height:auto">'+yearly.map((v,i)=>{ const w=W/yearly.length, h=v/mx*H; return `<rect x="${i*w+2}" y="${H-h}" width="${w-4}" height="${h}" rx="3" fill="var(--accent)" opacity=".85"><title>${i+1}: ${money(v)}</title></rect>`; }).join('')+'</svg>'; });
  return [[L.fv, money(bal), 1],[L.dep, money(dep)],[L.int, money(bal-dep)]]; }''', after='<div id="chart" style="margin-top:14px"></div>')

e = E('simpleint'); e.en.update({'int': 'Interest', 'total': 'Total amount'})
calc(e, row(e.num('p', 'Principal', 1000, 'step="any"'), e.num('r', 'Annual rate (%)', 5, 'step="any"'), e.num('t', 'Time', 3, 'step="any"'), e.sel('u', 'Time unit', [('y', 'Years'), ('m', 'Months'), ('d', 'Days')])),
 r'''o => { if(!Number.isFinite(o.p)) return null; const t=o.u==='m'?o.t/12:o.u==='d'?o.t/365:o.t; const i=o.p*(o.r||0)/100*(t||0); return [[L.total, money(o.p+i), 1],[L.int, money(i)]]; }''')

e = E('savings'); e.en.update({'need': 'You need to save per month', 'pw': 'Per week', 'pd': 'Per day'})
calc(e, row(e.num('goal', 'Savings goal', 10000, 'step="any"'), e.num('have', 'Already saved', 0, 'step="any"'), e.num('months', 'Months to reach the goal', 12, 'min="1"'), e.num('r', 'Annual interest (%)', 0, 'step="any"')),
 r'''o => { const need=(o.goal||0)-(o.have||0), n=Math.max(1,o.months|0), i=(o.r||0)/100/12; if(!(need>0)) return null; const fvHave=(o.have||0)*Math.pow(1+i,n), rem=(o.goal-fvHave); const pm = i? rem*i/(Math.pow(1+i,n)-1) : rem/n;
  return [[L.need, money(Math.max(0,pm)), 1],[L.pw, money(Math.max(0,pm)*12/52)],[L.pd, money(Math.max(0,pm)*12/365)]]; }''')

e = E('roi'); e.en.update({'roi': 'Return on investment (ROI)', 'gain': 'Net gain', 'ann': 'Annualized return'})
calc(e, row(e.num('inv', 'Amount invested', 1000, 'step="any"'), e.num('ret', 'Amount returned', 1500, 'step="any"'), e.num('y', 'Investment length (years, optional)', '', 'step="any"')),
 r'''o => { if(!(o.inv>0)||!Number.isFinite(o.ret)) return null; const g=o.ret-o.inv, roi=g/o.inv*100; const r=[[L.roi, n2(roi)+'%', 1],[L.gain, money(g)]]; if(o.y>0) r.push([L.ann, n2((Math.pow(o.ret/o.inv,1/o.y)-1)*100)+'%']); return r; }''')

e = E('margin'); e.en.update({'price': 'Selling price', 'profit': 'Profit', 'margin': 'Gross margin', 'markup': 'Markup', 'cost': 'Cost'})
calc(e, e.seg('mode', [('cp', 'Cost + selling price'), ('cm', 'Cost + desired margin'), ('cu', 'Cost + desired markup')]) +
     row(e.num('cost', 'Cost', 60, 'step="any"'), show('mode=cp', e.num('price', 'Selling price', 100, 'step="any"')), show('mode=cm', e.num('m', 'Margin (%)', 40, 'step="any"')), show('mode=cu', e.num('u', 'Markup (%)', 50, 'step="any"'))),
 r'''o => { const c=o.cost; if(!Number.isFinite(c)) return null; let p= o.mode==='cp'?o.price : o.mode==='cm' ? c/(1-(o.m||0)/100) : c*(1+(o.u||0)/100); if(!Number.isFinite(p)) return null;
  return [[L.price, money(p), o.mode!=='cp'],[L.profit, money(p-c), o.mode==='cp'],[L.margin, n2((p-c)/p*100)+'%'],[L.markup, n2((p-c)/c*100)+'%'],[L.cost, money(c)]]; }''')

e = E('breakeven'); e.en.update({'units': 'Break-even units', 'rev': 'Break-even revenue', 'cm': 'Contribution margin per unit'})
calc(e, row(e.num('fixed', 'Fixed costs', 10000, 'step="any"'), e.num('price', 'Price per unit', 50, 'step="any"'), e.num('var', 'Variable cost per unit', 30, 'step="any"')),
 r'''o => { const cm=o.price-o.var; if(!(cm>0)) return null; const u=o.fixed/cm; return [[L.units, n2(Math.ceil(u),0), 1],[L.rev, money(Math.ceil(u)*o.price)],[L.cm, money(cm)]]; }''')

e = E('cagr'); e.en.update({'cagr': 'CAGR', 'total': 'Total growth'})
calc(e, row(e.num('a', 'Start value', 1000, 'step="any"'), e.num('b', 'End value', 2000, 'step="any"'), e.num('y', 'Years', 5, 'step="any"')),
 r'''o => { if(!(o.a>0)||!(o.y>0)||!Number.isFinite(o.b)) return null; return [[L.cagr, n2((Math.pow(o.b/o.a,1/o.y)-1)*100,3)+'%', 1],[L.total, n2((o.b/o.a-1)*100)+'%']]; }''')

e = E('salary'); e.en.update({'h': 'Hourly', 'd': 'Daily', 'w': 'Weekly', 'm': 'Monthly', 'y': 'Yearly'})
calc(e, row(e.num('a', 'Amount', 5000, 'step="any"'), e.sel('per', 'Per', [('m', 'Month'), ('y', 'Year'), ('w', 'Week'), ('d', 'Day'), ('h', 'Hour')]), e.num('hpd', 'Hours per day', 8, 'step="any"'), e.num('dpw', 'Days per week', 5, 'step="any"')),
 r'''o => { if(!Number.isFinite(o.a)) return null; const hpw=(o.hpd||8)*(o.dpw||5), f={h:1,d:o.hpd||8,w:hpw,m:hpw*52/12,y:hpw*52}; const hr=o.a/f[o.per];
  return ['y','m','w','d','h'].map(k=>[L[k], money(hr*f[k]), k===(o.per==='y'?'m':'y')]); }''')

e = E('unitprice'); e.en.update({'better': 'Better deal', 'a': 'Option A', 'b': 'Option B', 'pu': 'Price per unit', 'same': 'Same price per unit', 'cheaper': '{p}% cheaper per unit'})
calc(e, row(e.num('pa', 'A — price', 3.5, 'step="any"'), e.num('qa', 'A — quantity', 500, 'step="any"'), e.num('pb', 'B — price', 6, 'step="any"'), e.num('qb', 'B — quantity', 1000, 'step="any"')),
 r'''o => { const a=o.pa/o.qa, b=o.pb/o.qb; if(!Number.isFinite(a)||!Number.isFinite(b)) return null; const best=a<b?L.a:a>b?L.b:L.same; const p=Math.abs(a-b)/Math.max(a,b)*100;
  return [[L.better, best+(a!==b?' — '+F(L.cheaper,{p:n2(p,1)}):''), 1],[L.a+' — '+L.pu, n2(a,5)],[L.b+' — '+L.pu, n2(b,5)]]; }''')

e = E('fuelcost'); e.en.update({'cost': 'Trip fuel cost', 'fuel': 'Fuel needed', 'pp': 'Cost per person'})
calc(e, row(e.num('d', 'Distance (km)', 300, 'step="any"'), e.num('eff', 'Consumption (L / 100 km)', 8, 'step="any"'), e.num('price', 'Fuel price per liter', 0.1, 'step="any"'), e.num('people', 'People sharing', 1, 'min="1"')) + e.chk('rt', 'Round trip'),
 r'''o => { const d=(o.d||0)*(o.rt?2:1), l=d*(o.eff||0)/100, c=l*(o.price||0); if(!(d>0)) return null; return [[L.cost, money(c), 1],[L.fuel, n2(l)+' L'],[L.pp, money(c/Math.max(1,o.people|0))]]; }''')

e = E('electricity'); e.en.update({'day': 'Cost per day', 'month': 'Cost per month', 'year': 'Cost per year', 'kwh': 'Energy per month'})
calc(e, row(e.num('w', 'Power (watts)', 1500, 'step="any"'), e.num('h', 'Hours used per day', 8, 'step="any"'), e.num('p', 'Price per kWh', 0.03, 'step="any"'), e.num('q', 'Quantity of devices', 1, 'min="1"')),
 r'''o => { const kwh=(o.w||0)*(o.h||0)*(o.q||1)/1000; return [[L.month, money(kwh*30*(o.p||0)), 1],[L.day, money(kwh*(o.p||0))],[L.year, money(kwh*365*(o.p||0))],[L.kwh, n2(kwh*30)+' kWh']]; }''')

e = E('zakat'); e.en.update({'zakat': 'Zakat due (2.5%)', 'total': 'Total zakatable wealth', 'nisab': 'Nisab (85 g of gold)', 'below': 'Below nisab — no zakat is due', 'note': 'This is an estimate. Please consult a scholar for your specific case.'})
calc(e, row(e.num('cash', 'Cash & bank balances', 10000, 'step="any"'), e.num('gold', 'Gold & silver value', 0, 'step="any"'), e.num('inv', 'Investments & shares', 0, 'step="any"'),
            e.num('trade', 'Business goods for sale', 0, 'step="any"'), e.num('recv', 'Money owed to you', 0, 'step="any"'), e.num('debt', 'Debts due now', 0, 'step="any"'), e.num('gp', 'Gold price per gram', 75, 'step="any"')),
 r'''o => { const t=(o.cash||0)+(o.gold||0)+(o.inv||0)+(o.trade||0)+(o.recv||0)-(o.debt||0), nis=85*(o.gp||0);
  return [[t>=nis?L.zakat:L.below, t>=nis?money(t*0.025):'0', 1],[L.total, money(t)],[L.nisab, money(nis)]]; }''', after='<p class="muted small">{{note}}</p>')

# ======================= HEALTH =======================
e = E('bmi'); e.en.update({'bmi': 'Your BMI', 'cat': 'Category', 'range': 'Healthy weight for your height', 'u': 'Underweight', 'n': 'Normal weight', 'o': 'Overweight', 'ob': 'Obese'})
calc(e, e.seg('units', [('m', 'Metric (kg, cm)'), ('i', 'Imperial (lb, ft/in)')]) +
     show('units=m', row(e.num('kg', 'Weight (kg)', 70, 'step="any"'), e.num('cm', 'Height (cm)', 175, 'step="any"'))) +
     show('units=i', row(e.num('lb', 'Weight (lb)', 154, 'step="any"'), e.num('ft', 'Height (ft)', 5, 'step="any"'), e.num('in', 'Height (in)', 9, 'step="any"'))),
 r'''o => { const kg=o.units==='m'?o.kg:o.lb*0.45359237, m=o.units==='m'?o.cm/100:((o.ft||0)*12+(o.in||0))*0.0254; if(!(kg>0)||!(m>0)) return null; const b=kg/m/m;
  const c=b<18.5?L.u:b<25?L.n:b<30?L.o:L.ob; const lo=18.5*m*m, hi=24.9*m*m; const f=x=>o.units==='m'?n2(x,1)+' kg':n2(x/0.45359237,1)+' lb';
  return [[L.bmi, n2(b,1), 1],[L.cat, c],[L.range, f(lo)+' – '+f(hi)]]; }''')

e = E('bmr'); e.en.update({'bmr': 'BMR (calories at rest)', 'tdee': 'Daily calories to maintain weight', 'lose': 'To lose ~0.5 kg / week', 'gain': 'To gain ~0.5 kg / week'})
calc(e, row(e.sel('sex', 'Sex', [('m', 'Male'), ('f', 'Female')]), e.num('age', 'Age', 30), e.num('kg', 'Weight (kg)', 70, 'step="any"'), e.num('cm', 'Height (cm)', 175, 'step="any"'),
            e.sel('act', 'Activity level', [('1.2', 'Sedentary'), ('1.375', 'Light exercise (1–3 days/week)'), ('1.55', 'Moderate (3–5 days/week)'), ('1.725', 'Very active (6–7 days/week)'), ('1.9', 'Athlete / physical job')], '1.375')),
 r'''o => { if(!(o.kg>0&&o.cm>0&&o.age>0)) return null; const b=10*o.kg+6.25*o.cm-5*o.age+(o.sex==='m'?5:-161), t=b*+o.act;
  return [[L.tdee, n2(t,0)+' kcal', 1],[L.bmr, n2(b,0)+' kcal'],[L.lose, n2(Math.max(1200,t-500),0)+' kcal'],[L.gain, n2(t+500,0)+' kcal']]; }''')

e = E('bodyfat'); e.en.update({'bf': 'Body fat', 'fm': 'Fat mass', 'lm': 'Lean mass'})
calc(e, row(e.sel('sex', 'Sex', [('m', 'Male'), ('f', 'Female')]), e.num('cm', 'Height (cm)', 175, 'step="any"'), e.num('neck', 'Neck (cm)', 38, 'step="any"'), e.num('waist', 'Waist (cm)', 85, 'step="any"'),
            show('sex=f', e.num('hip', 'Hip (cm)', 95, 'step="any"')), e.num('kg', 'Weight (kg)', 75, 'step="any"')),
 r'''o => { const l=Math.log10; let bf = o.sex==='m' ? 495/(1.0324-0.19077*l(o.waist-o.neck)+0.15456*l(o.cm))-450 : 495/(1.29579-0.35004*l(o.waist+o.hip-o.neck)+0.221*l(o.cm))-450; if(!Number.isFinite(bf)) return null;
  return [[L.bf, n2(bf,1)+'%', 1],[L.fm, n2(o.kg*bf/100,1)+' kg'],[L.lm, n2(o.kg*(1-bf/100),1)+' kg']]; }''')

e = E('idealweight'); e.en.update({'devine': 'Devine formula', 'robinson': 'Robinson formula', 'miller': 'Miller formula', 'bmi': 'Healthy BMI range'})
calc(e, row(e.sel('sex', 'Sex', [('m', 'Male'), ('f', 'Female')]), e.num('cm', 'Height (cm)', 175, 'step="any"')),
 r'''o => { const inch=o.cm/2.54-60; if(!(o.cm>0)) return null; const m=o.sex==='m'; const d=(m?50:45.5)+2.3*inch, r=(m?52:49)+(m?1.9:1.7)*inch, mi=(m?56.2:53.1)+(m?1.41:1.36)*inch, h=o.cm/100;
  return [[L.devine, n2(d,1)+' kg', 1],[L.robinson, n2(r,1)+' kg'],[L.miller, n2(mi,1)+' kg'],[L.bmi, n2(18.5*h*h,1)+' – '+n2(24.9*h*h,1)+' kg']]; }''')

e = E('water'); e.en.update({'w': 'Recommended water per day', 'cups': 'Glasses (250 ml)'})
calc(e, row(e.num('kg', 'Weight (kg)', 70, 'step="any"'), e.num('ex', 'Exercise (minutes per day)', 30), e.sel('hot', 'Climate', [('0', 'Normal'), ('1', 'Hot / humid')])),
 r'''o => { if(!(o.kg>0)) return null; const l=o.kg*0.033+(o.ex||0)/30*0.35+(+o.hot?0.5:0); return [[L.w, n2(l,1)+' L', 1],[L.cups, n2(Math.ceil(l*4),0)]]; }''')

e = E('pregnancy'); e.en.update({'due': 'Estimated due date', 'now': 'Current pregnancy', 'weeks': '{w} weeks and {d} days', 'tri': 'Trimester', 'conc': 'Estimated conception date', 'left': 'Days remaining'})
calc(e, row(date(e, 'lmp', 'First day of last period', -60), e.num('cycle', 'Cycle length (days)', 28, 'min="20" max="45"')),
 r'''o => { const l=D(o.lmp); if(!l) return null; const adj=(o.cycle||28)-28; const due=new Date(l.getTime()+(280+adj)*864e5), conc=new Date(l.getTime()+(14+adj)*864e5); const days=Math.floor((Date.now()-l)/864e5)-adj; const w=Math.floor(days/7);
  return [[L.due, fdate(due), 1],[L.now, F(L.weeks,{w:Math.max(0,w),d:Math.max(0,days%7)})],[L.tri, w<13?'1':w<27?'2':'3'],[L.conc, fdate(conc)],[L.left, n2(Math.max(0,Math.ceil((due-Date.now())/864e5)),0)]]; }''')

e = E('ovulation'); e.en.update({'ov': 'Estimated ovulation', 'fert': 'Fertile window', 'next': 'Next period'})
calc(e, row(date(e, 'lmp', 'First day of last period', -7), e.num('cycle', 'Cycle length (days)', 28, 'min="20" max="45"')),
 r'''o => { const l=D(o.lmp); if(!l) return null; const c=o.cycle||28; const ov=new Date(l.getTime()+(c-14)*864e5), a=new Date(ov.getTime()-5*864e5), b=new Date(ov.getTime()+864e5), nx=new Date(l.getTime()+c*864e5);
  const s=d=>d.toLocaleDateString(document.documentElement.lang,{month:'short',day:'numeric'}); return [[L.ov, fdate(ov), 1],[L.fert, s(a)+' – '+s(b)],[L.next, fdate(nx)]]; }''')

e = E('sleep'); e.en.update({'bed': 'Go to bed at', 'wake': 'Wake up at', 'c': '{n} cycles · {h} h'})
calc(e, e.seg('mode', [('wake', 'I want to wake up at…'), ('bed', 'I go to bed at…')]) + row(time_(e, 't', 'Time', '07:00'), e.num('fall', 'Minutes to fall asleep', 15)),
 r'''o => { if(!o.t) return null; const [h,m]=o.t.split(':').map(Number); const base=new Date(); base.setHours(h,m,0,0); const f=(o.fall||0)*6e4, out=[];
  for(const n of [6,5,4,3]){ const d = o.mode==='wake' ? new Date(base - n*90*6e4 - f) : new Date(+base + n*90*6e4 + f); out.push([F(L.c,{n,h:n*1.5}), d.toLocaleTimeString(document.documentElement.lang,{hour:'2-digit',minute:'2-digit'}), n===6||n===5]); }
  return [[o.mode==='wake'?L.bed:L.wake, '', 0], ...out]; }''')

# ======================= DATES =======================
e = E('age'); e.en.update({'age': 'Your age', 'ymd': '{y} years, {m} months, {d} days', 'months': 'Total months', 'weeks': 'Total weeks', 'days': 'Total days', 'hours': 'Total hours', 'next': 'Next birthday', 'in': 'in {n} days', 'born': 'Day of birth'})
calc(e, row(date(e, 'dob', 'Date of birth', -9131), date(e, 'at', 'Age at date', 0)),
 r'''o => { const a=D(o.dob), b=D(o.at)||new Date(); if(!a||b<a) return null; let y=b.getFullYear()-a.getFullYear(), m=b.getMonth()-a.getMonth(), d=b.getDate()-a.getDate();
  if(d<0){ m--; d+=new Date(b.getFullYear(), b.getMonth(), 0).getDate(); } if(m<0){ y--; m+=12; } const days=Math.round((b-a)/864e5);
  let nb=new Date(b.getFullYear(), a.getMonth(), a.getDate()); if(nb<b) nb.setFullYear(nb.getFullYear()+1); const left=Math.round((nb-b)/864e5);
  return [[L.age, F(L.ymd,{y,m,d}), 1],[L.months, n2(y*12+m,0)],[L.weeks, n2(Math.floor(days/7),0)],[L.days, n2(days,0)],[L.hours, n2(days*24,0)],[L.next, fdate(nb)+' — '+F(L.in,{n:left})],[L.born, a.toLocaleDateString(document.documentElement.lang,{weekday:'long'})]]; }''')

e = E('datediff'); e.en.update({'diff': 'Difference', 'ymd': '{y} years, {m} months, {d} days', 'days': 'Days', 'weeks': 'Weeks', 'wd': 'Working days (Mon–Fri)', 'wdfs': 'Working days (Sun–Thu)', 'hours': 'Hours'})
calc(e, row(date(e, 'a', 'Start date', 0), date(e, 'b', 'End date', 100)) + e.chk('incl', 'Include the end date'),
 r'''o => { let a=D(o.a), b=D(o.b); if(!a||!b) return null; if(b<a) [a,b]=[b,a]; const days=Math.round((b-a)/864e5)+(o.incl?1:0);
  let y=b.getFullYear()-a.getFullYear(), m=b.getMonth()-a.getMonth(), d=b.getDate()-a.getDate()+(o.incl?1:0); if(d<0){ m--; d+=new Date(b.getFullYear(), b.getMonth(), 0).getDate(); } if(m<0){ y--; m+=12; }
  let wd=0, wd2=0; for(let i=0;i<days;i++){ const k=new Date(a.getTime()+i*864e5).getDay(); if(k>0&&k<6) wd++; if(k<5) wd2++; }
  return [[L.days, n2(days,0), 1],[L.diff, F(L.ymd,{y,m,d})],[L.weeks, n2(days/7,2)],[L.wd, n2(wd,0)],[L.wdfs, n2(wd2,0)],[L.hours, n2(days*24,0)]]; }''')

e = E('adddays'); e.en.update({'res': 'Resulting date'})
calc(e, row(date(e, 'a', 'Start date', 0), e.sel('op', 'Operation', [('+', 'Add'), ('-', 'Subtract')]), e.num('n', 'Amount', 30), e.sel('u', 'Unit', [('d', 'Days'), ('w', 'Weeks'), ('m', 'Months'), ('y', 'Years'), ('b', 'Business days (Mon–Fri)')])),
 r'''o => { const a=D(o.a); if(!a||!Number.isFinite(o.n)) return null; const s=o.op==='-'?-1:1, n=o.n*s, d=new Date(a);
  if(o.u==='d') d.setDate(d.getDate()+n); else if(o.u==='w') d.setDate(d.getDate()+7*n); else if(o.u==='m') d.setMonth(d.getMonth()+n); else if(o.u==='y') d.setFullYear(d.getFullYear()+n);
  else { let k=Math.abs(n); while(k>0){ d.setDate(d.getDate()+s); const w=d.getDay(); if(w>0&&w<6) k--; } }
  return [[L.res, fdate(d), 1],['ISO', iso(d)]]; }''')

e = E('weekday'); e.en.update({'day': 'Day of the week', 'week': 'ISO week number', 'doy': 'Day of the year', 'q': 'Quarter', 'leap': 'Leap year'})
calc(e, row(date(e, 'a', 'Date', 0)),
 r'''o => { const d=D(o.a); if(!d) return null; const t=new Date(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())); const dn=t.getUTCDay()||7; t.setUTCDate(t.getUTCDate()+4-dn); const wk=Math.ceil(((t-Date.UTC(t.getUTCFullYear(),0,1))/864e5+1)/7);
  const doy=Math.round((d-new Date(d.getFullYear(),0,1))/864e5)+1, y=d.getFullYear(), leap=(y%4===0&&y%100!==0)||y%400===0;
  return [[L.day, d.toLocaleDateString(document.documentElement.lang,{weekday:'long'}), 1],[L.week, wk],[L.doy, doy],[L.q, 'Q'+(Math.floor(d.getMonth()/3)+1)],[L.leap, leap?UI.yes:UI.no]]; }''')

e = E('hijri'); e.en.update({'g2h': 'Gregorian → Hijri', 'h2g': 'Hijri → Gregorian', 'gdate': 'Gregorian date', 'hy': 'Hijri year', 'hm': 'Hijri month', 'hd': 'Hijri day', 'res': 'Result', 'cal': 'Calendar', 'note': 'Based on the Umm al-Qura calendar; actual dates can differ by a day depending on moon sighting.', 'wd': 'Day'})
calc(e, e.seg('mode', [('g2h', 'Gregorian → Hijri'), ('h2g', 'Hijri → Gregorian')]) +
     show('mode=g2h', row(date(e, 'g', 'Gregorian date', 0))) + show('mode=h2g', row(e.num('hy', 'Hijri year', 1448), e.num('hm', 'Hijri month (1–12)', 6, 'min="1" max="12"'), e.num('hd', 'Hijri day', 1, 'min="1" max="30"'))) +
     row(e.sel('cal', 'Calendar', [('islamic-umalqura', 'Umm al-Qura'), ('islamic-civil', 'Civil (tabular)'), ('islamic', 'Astronomical')])),
 r'''o => { const loc=document.documentElement.lang; const fmt=(d,cal,lang)=>new Intl.DateTimeFormat((lang||loc)+'-u-ca-'+cal,{day:'numeric',month:'long',year:'numeric',weekday:'long'}).format(d);
  const parts=(d,cal)=>{ const p=new Intl.DateTimeFormat('en-u-ca-'+cal+'-nu-latn',{day:'numeric',month:'numeric',year:'numeric'}).formatToParts(d); const g=t=>+p.find(x=>x.type===t).value; return [g('year'),g('month'),g('day')]; };
  if(o.mode==='g2h'){ const d=D(o.g); if(!d) return null; d.setHours(12); const [y,m,dd]=parts(d,o.cal); return [[L.res, fmt(d,o.cal), 1],['', `${dd}/${m}/${y}`],['', fmt(d,o.cal,'ar')]]; }
  const Y=o.hy|0, M=o.hm|0, Dd=o.hd|0; if(!Y||!M||!Dd) return null; let t=new Date(Date.UTC(Math.round(Y*0.970229+621.5643),0,1,12)); let [y,m,d]=parts(t,o.cal);
  let diff=((Y-y)*354.367+(M-m)*29.53+(Dd-d)); t=new Date(t.getTime()+Math.round(diff)*864e5);
  for(let k=0;k<6;k++){ [y,m,d]=parts(t,o.cal); const dd=(Y-y)*354+(M-m)*29.5+(Dd-d); if(Math.abs(dd)<0.5) break; t=new Date(t.getTime()+Math.round(dd)*864e5); }
  [y,m,d]=parts(t,o.cal); if(y!==Y||m!==M||d!==Dd) throw new Error(UI.invalid);
  return [[L.res, t.toLocaleDateString(loc,{weekday:'long',year:'numeric',month:'long',day:'numeric',timeZone:'UTC'}), 1],['ISO', t.toISOString().slice(0,10)],['', fmt(t,o.cal)]]; }''',
 after='<p class="muted small">{{note}}</p>')

e = E('countdown'); e.en.update({'left': 'Time left', 'dhms': '{d} days {h} h {m} min {s} s', 'past': 'This date has passed', 'wk': 'Weeks', 'days': 'Days', 'hours': 'Hours'})
calc(e, row(date(e, 'd', 'Target date', 30), time_(e, 't', 'Time', '00:00')),
 r'''o => { const d=D(o.d); if(!d) return null; const [h,m]=(o.t||'00:00').split(':').map(Number); d.setHours(h,m,0,0); const ms=d-Date.now(); if(!window._cd){ window._cd=setInterval(()=>document.querySelector('[data-opt=d]').dispatchEvent(new Event('input')),1000); }
  if(ms<0) return [[L.past, fdate(d), 1]]; const s=Math.floor(ms/1000); return [[L.left, F(L.dhms,{d:Math.floor(s/86400),h:Math.floor(s%86400/3600),m:Math.floor(s%3600/60),s:s%60}), 1],[L.days, n2(ms/864e5,2)],[L.wk, n2(ms/864e5/7,2)],[L.hours, n2(ms/36e5,1)]]; }''')

e = E('timecalc'); e.en.update({'res': 'Result', 'dec': 'Decimal hours', 'mins': 'Total minutes'})
calc(e, e.seg('mode', [('add', 'Add durations'), ('between', 'Time between two times')]) +
     show('mode=add', '<div class="field"><label>' + e.s('o_list', 'Durations (one per line, hh:mm or hh:mm:ss)') + '</label><textarea data-opt="list" class="mono" style="min-height:120px">1:30\n2:45\n0:50</textarea></div>') +
     show('mode=between', row(time_(e, 'a', 'Start time', '09:00'), time_(e, 'b', 'End time', '17:30'), e.num('brk', 'Break (minutes)', 30))),
 r'''o => { let sec=0; if(o.mode==='add'){ for(const l of (o.list||'').split('\n')){ const t=l.trim(); if(!t) continue; const neg=t.startsWith('-'); const p=t.replace('-','').split(':').map(Number); if(p.some(isNaN)) throw new Error(UI.invalid+': '+t); const s=(p[0]||0)*3600+(p[1]||0)*60+(p[2]||0); sec+=neg?-s:s; } }
  else { if(!o.a||!o.b) return null; const [ah,am]=o.a.split(':').map(Number), [bh,bm]=o.b.split(':').map(Number); let m=(bh*60+bm)-(ah*60+am); if(m<0) m+=1440; sec=(m-(o.brk||0))*60; }
  const neg=sec<0, s=Math.abs(sec); const out=`${neg?'-':''}${Math.floor(s/3600)}:${String(Math.floor(s%3600/60)).padStart(2,'0')}${s%60?':'+String(s%60).padStart(2,'0'):''}`;
  return [[L.res, out, 1],[L.dec, n2(sec/3600,2)],[L.mins, n2(sec/60,0)]]; }''')

e = E('timestamp'); e.en.update({'local': 'Local time', 'utc': 'UTC', 'iso': 'ISO 8601', 'rel': 'Relative', 'now': 'Current Unix timestamp', 'in': 'Timestamp or date'})
calc(e, '<div class="field"><label>' + e.s('o_v', 'Unix timestamp (seconds or milliseconds) or a date') + '</label><input type="text" data-opt="v" class="mono" placeholder="1767225600"></div>',
 r'''o => { let v=(o.v||'').trim(), d; if(!v){ const n=Math.floor(Date.now()/1000); return [[L.now, String(n), 1]]; }
  if(/^-?\d+(\.\d+)?$/.test(v)){ let x=+v; if(Math.abs(x)<1e11) x*=1000; else if(Math.abs(x)>1e14) x/=1000; d=new Date(x); } else d=new Date(v); if(isNaN(d)) throw new Error(UI.invalid);
  const rtf=new Intl.RelativeTimeFormat(document.documentElement.lang,{numeric:'auto'}), diff=(d-Date.now())/1000, A=Math.abs(diff); const rel = A<60?rtf.format(Math.round(diff),'second'):A<3600?rtf.format(Math.round(diff/60),'minute'):A<86400?rtf.format(Math.round(diff/3600),'hour'):A<2592000?rtf.format(Math.round(diff/86400),'day'):A<31536000?rtf.format(Math.round(diff/2592000),'month'):rtf.format(Math.round(diff/31536000),'year');
  return [['Unix (s)', String(Math.floor(d/1000)), 1],['Unix (ms)', String(d.getTime())],[L.local, d.toLocaleString(document.documentElement.lang)],[L.utc, d.toUTCString()],[L.iso, d.toISOString()],[L.rel, rel]]; }''')

# ======================= MATH =======================
e = E('stats'); e.en.update({'n': 'Count', 'sum': 'Sum', 'mean': 'Mean (average)', 'median': 'Median', 'mode': 'Mode', 'min': 'Minimum', 'max': 'Maximum', 'range': 'Range', 'sd': 'Standard deviation (sample)', 'psd': 'Standard deviation (population)', 'var': 'Variance (sample)', 'gm': 'Geometric mean'})
calc(e, '<div class="field"><label>' + e.s('o_list', 'Numbers (separated by spaces, commas or new lines)') + '</label><textarea data-opt="list" class="mono" style="min-height:110px">4, 8, 15, 16, 23, 42</textarea></div>',
 r'''o => { const a=(o.list||'').replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).split(/[\s,;،]+/).filter(Boolean).map(Number).filter(Number.isFinite); if(!a.length) return null; const n=a.length, s=a.reduce((x,y)=>x+y,0), m=s/n, so=[...a].sort((x,y)=>x-y);
  const med=n%2?so[(n-1)/2]:(so[n/2-1]+so[n/2])/2, f={}; a.forEach(x=>f[x]=(f[x]||0)+1); const mx=Math.max(...Object.values(f)), mode=mx>1?Object.keys(f).filter(k=>f[k]===mx).join(', '):'—';
  const ss=a.reduce((x,y)=>x+(y-m)**2,0); const gm=a.every(x=>x>0)?Math.exp(a.reduce((x,y)=>x+Math.log(y),0)/n):NaN;
  return [[L.mean, n2(m,6), 1],[L.n, n],[L.sum, n2(s,6)],[L.median, n2(med,6)],[L.mode, mode],[L.min, n2(so[0],6)],[L.max, n2(so[n-1],6)],[L.range, n2(so[n-1]-so[0],6)],[L.sd, n>1?n2(Math.sqrt(ss/(n-1)),6):'—'],[L.psd, n2(Math.sqrt(ss/n),6)],[L.var, n>1?n2(ss/(n-1),6):'—'],[L.gm, n2(gm,6)]]; }''')

e = E('gcdlcm'); e.en.update({'gcd': 'GCD (greatest common divisor)', 'lcm': 'LCM (least common multiple)'})
calc(e, e.txt('list', 'Numbers (separated by commas or spaces)', '12, 18, 30', 'class="mono"'),
 r'''o => { const a=(o.list||'').split(/[\s,;،]+/).filter(Boolean).map(x=>BigInt(x.replace(/\D/g,'')||0)).filter(x=>x>0n); if(a.length<2) return null; const g=(x,y)=>{ while(y){ [x,y]=[y,x%y]; } return x; };
  const G=a.reduce(g), Lc=a.reduce((x,y)=>x/g(x,y)*y); return [[L.gcd, G.toString(), 1],[L.lcm, Lc.toString(), 1]]; }''')

e = E('prime'); e.en.update({'is': 'Is it prime?', 'f': 'Prime factorization', 'div': 'Divisors', 'next': 'Next prime', 'prev': 'Previous prime', 'yes': '✓ Yes, it is prime', 'no': '✗ No'})
calc(e, e.num('n', 'Number', 97, 'min="1"'),
 r'''o => { const n=Math.floor(o.n); if(!(n>=1) || n>1e15) return null; const isP=x=>{ if(x<2) return false; if(x%2===0) return x===2; for(let i=3;i*i<=x;i+=2) if(x%i===0) return false; return true; };
  let f=[], x=n; for(let p=2;p*p<=x;p+= p===2?1:2){ while(x%p===0){ f.push(p); x/=p; } } if(x>1) f.push(x);
  const fac=Object.entries(f.reduce((a,p)=>(a[p]=(a[p]||0)+1,a),{})).map(([p,e2])=>e2>1?p+'^'+e2:p).join(' × ');
  let dv=[]; if(n<=1e9){ for(let i=1;i*i<=n;i++) if(n%i===0){ dv.push(i); if(i!==n/i) dv.push(n/i); } dv.sort((a,b)=>a-b); }
  let nx=n+1; while(!isP(nx)) nx++; let pv=n-1; while(pv>1&&!isP(pv)) pv--;
  return [[L.is, isP(n)?L.yes:L.no, 1],[L.f, n>1?fac:'—'],[L.div, dv.length>60?dv.slice(0,60).join(', ')+'…':dv.join(', ')],[L.next, nx],[L.prev, pv>1?pv:'—']]; }''')

e = E('quadratic'); e.en.update({'roots': 'Roots', 'disc': 'Discriminant', 'vertex': 'Vertex', 'none': 'No real roots'})
calc(e, '<p class="center mono" style="font-size:20px">ax² + bx + c = 0</p>' + row(e.num('a', 'a', 1, 'step="any"'), e.num('b', 'b', -3, 'step="any"'), e.num('c', 'c', 2, 'step="any"')),
 r'''o => { const {a,b,c}=o; if(!a||!Number.isFinite(b)||!Number.isFinite(c)) return null; const d=b*b-4*a*c; let r;
  if(d>0) r=`x₁ = ${n2((-b+Math.sqrt(d))/(2*a),8)},  x₂ = ${n2((-b-Math.sqrt(d))/(2*a),8)}`; else if(d===0) r=`x = ${n2(-b/(2*a),8)}`; else { const re=-b/(2*a), im=Math.sqrt(-d)/(2*a); r=`x = ${n2(re,6)} ± ${n2(Math.abs(im),6)}i`; }
  return [[L.roots, r, 1],[L.disc, n2(d,8)],[L.vertex, `(${n2(-b/(2*a),6)}, ${n2(c-b*b/(4*a),6)})`]]; }''')

e = E('ratio'); e.en.update({'x': 'X'})
calc(e, '<p class="center mono" style="font-size:20px">A : B = C : X</p>' + row(e.num('a', 'A', 3, 'step="any"'), e.num('b', 'B', 4, 'step="any"'), e.num('c', 'C', 9, 'step="any"')),
 r'''o => { if(!o.a||!Number.isFinite(o.b)||!Number.isFinite(o.c)) return null; const g=(x,y)=>{ x=Math.abs(x); y=Math.abs(y); while(y>1e-9){ [x,y]=[y,x%y]; } return x; }; const k=Number.isInteger(o.a)&&Number.isInteger(o.b)?g(o.a,o.b):1;
  return [[L.x, n2(o.b*o.c/o.a,8), 1],['A : B', `${n2(o.a/k,6)} : ${n2(o.b/k,6)}`],['A / B', n2(o.a/o.b,8)]]; }''')

e = E('fraction'); e.en.update({'res': 'Result', 'dec': 'Decimal', 'mixed': 'Mixed number'})
calc(e, row(e.num('a', 'a', 1), e.num('b', 'b', 2), e.sel('op', 'Operation', [('+', '=+'), ('-', '=−'), ('*', '=×'), ('/', '=÷')]), e.num('c', 'c', 1), e.num('d', 'd', 3)),
 r'''o => { let {a,b,c,d}=o; if(![a,b,c,d].every(Number.isInteger)||!b||!d) return null; let n,m; if(o.op==='+'){ n=a*d+c*b; m=b*d; } else if(o.op==='-'){ n=a*d-c*b; m=b*d; } else if(o.op==='*'){ n=a*c; m=b*d; } else { if(!c) return null; n=a*d; m=b*c; }
  if(m<0){ n=-n; m=-m; } const g=(x,y)=>{ x=Math.abs(x); y=Math.abs(y); while(y){ [x,y]=[y,x%y]; } return x||1; }, k=g(n,m); n/=k; m/=k; const w=Math.trunc(n/m), r=Math.abs(n%m);
  return [[L.res, m===1?String(n):`${n}/${m}`, 1],[L.dec, n2(n/m,10)],[L.mixed, r&&w?`${w} ${r}/${m}`:'—']]; }''')

e = E('shapes'); e.en.update({'area': 'Area', 'per': 'Perimeter / circumference', 'vol': 'Volume', 'surf': 'Surface area', 'circle': 'Circle', 'rect': 'Rectangle', 'tri': 'Triangle', 'sq': 'Square', 'trap': 'Trapezoid', 'ell': 'Ellipse', 'sphere': 'Sphere', 'cube': 'Cube', 'cyl': 'Cylinder', 'cone': 'Cone', 'box': 'Box (cuboid)', 'pyr': 'Pyramid (square base)'})
calc(e, e.sel('s', 'Shape', [(k, v) for k, v in [('circle', 'Circle'), ('sq', 'Square'), ('rect', 'Rectangle'), ('tri', 'Triangle'), ('trap', 'Trapezoid'), ('ell', 'Ellipse'), ('sphere', 'Sphere'), ('cube', 'Cube'), ('box', 'Box (cuboid)'), ('cyl', 'Cylinder'), ('cone', 'Cone'), ('pyr', 'Pyramid (square base)')]]) +
     row(e.num('a', 'a (radius / side / base / length)', 5, 'step="any"'), e.num('b', 'b (width / height / second side)', 3, 'step="any"'), e.num('c', 'c (height / third side)', 4, 'step="any"')),
 r'''o => { const {a,b,c}=o, PI=Math.PI, r=[]; switch(o.s){
  case 'circle': r.push([L.area,PI*a*a,1],[L.per,2*PI*a]); break; case 'sq': r.push([L.area,a*a,1],[L.per,4*a]); break; case 'rect': r.push([L.area,a*b,1],[L.per,2*(a+b)]); break;
  case 'tri': { const s=(a+b+c)/2; r.push([L.area,Math.sqrt(s*(s-a)*(s-b)*(s-c)),1],[L.per,a+b+c]); break; } case 'trap': r.push([L.area,(a+b)/2*c,1]); break;
  case 'ell': r.push([L.area,PI*a*b,1],[L.per,PI*(3*(a+b)-Math.sqrt((3*a+b)*(a+3*b)))]); break; case 'sphere': r.push([L.vol,4/3*PI*a**3,1],[L.surf,4*PI*a*a]); break;
  case 'cube': r.push([L.vol,a**3,1],[L.surf,6*a*a]); break; case 'box': r.push([L.vol,a*b*c,1],[L.surf,2*(a*b+b*c+a*c)]); break;
  case 'cyl': r.push([L.vol,PI*a*a*b,1],[L.surf,2*PI*a*(a+b)]); break; case 'cone': r.push([L.vol,PI*a*a*b/3,1],[L.surf,PI*a*(a+Math.hypot(a,b))]); break;
  case 'pyr': r.push([L.vol,a*a*b/3,1],[L.surf,a*a+2*a*Math.hypot(a/2,b)]); break; }
  return r.map(x=>[x[0],n2(x[1],6),x[2]]); }''')

e = E('average'); e.en.update({'avg': 'Weighted average', 'total': 'Total weight'})
calc(e, '<div class="field"><label>' + e.s('o_list', 'One per line: value, weight (weight optional)') + '</label><textarea data-opt="list" class="mono" style="min-height:120px">90, 3\n75, 2\n82, 4</textarea></div>',
 r'''o => { let s=0, w=0; for(const l of (o.list||'').split('\n')){ const p=l.split(/[,;\t ]+/).filter(Boolean).map(Number); if(!p.length||!Number.isFinite(p[0])) continue; const wt=Number.isFinite(p[1])?p[1]:1; s+=p[0]*wt; w+=wt; }
  if(!w) return null; return [[L.avg, n2(s/w,4), 1],[L.total, n2(w,4)]]; }''')

e = E('gpa'); e.en.update({'gpa': 'GPA', 'credits': 'Total credits', 'note': 'One course per line: grade, credits — grade can be a letter (A, B+, …) or a number on the selected scale.'})
calc(e, row(e.sel('scale', 'Scale', [('4', '=4.0'), ('5', '=5.0'), ('100', '=100')])) +
     '<div class="field"><label>' + e.s('o_list', 'Courses') + '</label><textarea data-opt="list" class="mono" style="min-height:140px">A, 3\nB+, 4\nA-, 3\nC, 2</textarea></div><p class="muted small">{{note}}</p>',
 r'''o => { const L4={'A+':4,'A':4,'A-':3.7,'B+':3.3,'B':3,'B-':2.7,'C+':2.3,'C':2,'C-':1.7,'D+':1.3,'D':1,'D-':0.7,'F':0}, L5={'A+':5,'A':4.75,'B+':4.5,'B':4,'C+':3.5,'C':3,'D+':2.5,'D':2,'F':1};
  let s=0, w=0; for(const l of (o.list||'').split('\n')){ const p=l.split(/[,;\t]+/).map(x=>x.trim()); if(!p[0]) continue; const g=p[0].toUpperCase(); const map=o.scale==='5'?L5:L4; let v=g in map?map[g]:parseFloat(g); if(!Number.isFinite(v)) continue; const cr=parseFloat(p[1])||1; s+=v*cr; w+=cr; }
  if(!w) return null; return [[L.gpa, n2(s/w,2)+' / '+o.scale, 1],[L.credits, n2(w,1)]]; }''', after='')

e = E('random'); e.en.update({'res': 'Result', 'again': 'Generate again'})
calc(e, row(e.num('min', 'Minimum', 1), e.num('max', 'Maximum', 100), e.num('count', 'How many numbers', 1, 'min="1" max="10000"')) + e.chk('uniq', 'No duplicates') + ' ' + e.chk('sort', 'Sort results') +
     '<button class="btn" type="button" onclick="document.querySelector(\'[data-opt=min]\').dispatchEvent(new Event(\'input\'))">🎲 {{again}}</button>',
 r'''o => { const a=Math.ceil(Math.min(o.min,o.max)), b=Math.floor(Math.max(o.min,o.max)), n=Math.min(10000,Math.max(1,o.count|0)); if(!Number.isFinite(a)||!Number.isFinite(b)) return null; if(o.uniq && n>b-a+1) throw new Error(UI.invalid);
  const rnd=()=>{ const u=new Uint32Array(1); crypto.getRandomValues(u); return a+Math.floor(u[0]/2**32*(b-a+1)); }; let out=[]; const seen=new Set();
  while(out.length<n){ const x=rnd(); if(o.uniq){ if(seen.has(x)) continue; seen.add(x); } out.push(x); } if(o.sort) out.sort((x,y)=>x-y);
  return [[L.res, out.join(', '), 1]]; }''')
print('calc engines ok')
