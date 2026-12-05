/* Number to words: ar, en, fr, es, de, tr, id, pt — with optional currency. */
(function(){
const SC = {
 en: ['', ' thousand', ' million', ' billion', ' trillion', ' quadrillion'],
};
function groups(n){ const g=[]; let s=n.toString(); while(s.length){ g.unshift(+s.slice(-3)); s=s.slice(0,-3); } return g; }

/* ---------------- English ---------------- */
const EN1='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(' ');
const EN10=['','','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety'];
function en3(n){ let r=[]; if(n>=100){ r.push(EN1[Math.floor(n/100)]+' hundred'); n%=100; } if(n>=20){ r.push(EN10[Math.floor(n/10)]+(n%10?'-'+EN1[n%10]:'')); } else if(n>0) r.push(EN1[n]); return r.join(' '); }
function en(n){ if(n===0n) return 'zero'; const g=groups(n); return g.map((x,i)=>x?en3(x)+SC.en[g.length-1-i]:'').filter(Boolean).join(' '); }

/* ---------------- French ---------------- */
const FR1='zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf'.split(' ');
const FR10=['','dix','vingt','trente','quarante','cinquante','soixante','soixante','quatre-vingt','quatre-vingt'];
function fr2(n){ if(n<20) return FR1[n]; const t=Math.floor(n/10), u=n%10;
  if(t===7||t===9){ return FR10[t]+(t===7&&u===1?'-et-':'-')+FR1[10+u]; }
  if(u===0) return FR10[t]+(t===8?'s':''); if(u===1&&t!==8) return FR10[t]+'-et-un'; return FR10[t]+'-'+FR1[u]; }
function fr3(n,last){ let h=Math.floor(n/100), r=n%100, s=''; if(h) s=(h>1?FR1[h]+' ':'')+'cent'+(h>1&&r===0&&last?'s':''); if(r) s+=(s?' ':'')+fr2(r); return s; }
function fr(n){ if(n===0n) return 'zéro'; const g=groups(n), out=[]; const big=[['',''],['mille','mille'],['million','millions'],['milliard','milliards'],['billion','billions']];
  g.forEach((x,i)=>{ const k=g.length-1-i; if(!x) return; if(k===1) out.push(x===1?'mille':fr3(x,false)+' mille'); else if(k===0) out.push(fr3(x,true)); else out.push(fr3(x,true)+' '+(x>1?big[k][1]:big[k][0])); }); return out.join(' '); }

/* ---------------- Spanish ---------------- */
const ES1='cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve'.split(' ');
const ES10=['','','','treinta','cuarenta','cincuenta','sesenta','setenta','ochenta','noventa'];
const ES100=['','ciento','doscientos','trescientos','cuatrocientos','quinientos','seiscientos','setecientos','ochocientos','novecientos'];
function es3(n){ if(n===100) return 'cien'; const h=Math.floor(n/100), r=n%100; let s=h?ES100[h]:''; if(r) s+=(s?' ':'')+(r<30?ES1[r]:ES10[Math.floor(r/10)]+(r%10?' y '+ES1[r%10]:'')); return s; }
function es(n){ if(n===0n) return 'cero'; const g=groups(n), out=[]; g.forEach((x,i)=>{ const k=g.length-1-i; if(!x) return;
  if(k===0) out.push(es3(x)); else if(k===1) out.push(x===1?'mil':es3(x).replace(/uno$/,'ún')+' mil'); else if(k===2) out.push(x===1?'un millón':es3(x).replace(/uno$/,'ún')+' millones'); else if(k===3) out.push((x===1?'mil':es3(x)+' mil')+' millones'); else out.push(x===1?'un billón':es3(x)+' billones'); }); return out.join(' '); }

/* ---------------- German ---------------- */
const DE1='null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn'.split(' ');
const DE10=['','','zwanzig','dreißig','vierzig','fünfzig','sechzig','siebzig','achtzig','neunzig'];
function de3(n){ const h=Math.floor(n/100), r=n%100; let s=h?(h===1?'ein':DE1[h])+'hundert':''; if(r) s+= r<20 ? DE1[r] : (r%10?(r%10===1?'ein':DE1[r%10])+'und':'')+DE10[Math.floor(r/10)]; return s; }
function de(n){ if(n===0n) return 'null'; const g=groups(n), out=[]; const big=[['',''],['tausend','tausend'],[' Million ',' Millionen '],[' Milliarde ',' Milliarden '],[' Billion ',' Billionen ']];
  g.forEach((x,i)=>{ const k=g.length-1-i; if(!x) return; if(k===0) out.push(de3(x)); else if(k===1) out.push((x===1?'ein':de3(x))+'tausend'); else out.push((x===1?'eine':de3(x))+(x===1?big[k][0]:big[k][1])); }); return out.join('').replace(/\s+/g,' ').trim(); }

/* ---------------- Turkish ---------------- */
const TR1=['','bir','iki','üç','dört','beş','altı','yedi','sekiz','dokuz'], TR10=['','on','yirmi','otuz','kırk','elli','altmış','yetmiş','seksen','doksan'];
function tr3(n){ const h=Math.floor(n/100), t=Math.floor(n%100/10), u=n%10; return [h?(h===1?'':TR1[h]+' ')+'yüz':'', TR10[t], TR1[u]].filter(Boolean).join(' ').trim(); }
function tr(n){ if(n===0n) return 'sıfır'; const g=groups(n), big=['','bin','milyon','milyar','trilyon']; return g.map((x,i)=>{ const k=g.length-1-i; if(!x) return ''; if(k===1&&x===1) return 'bin'; return tr3(x)+(k?' '+big[k]:''); }).filter(Boolean).join(' '); }

/* ---------------- Indonesian ---------------- */
const ID1=['','satu','dua','tiga','empat','lima','enam','tujuh','delapan','sembilan','sepuluh','sebelas'];
function id3(n){ const h=Math.floor(n/100), r=n%100; let s=h?(h===1?'seratus':ID1[h]+' ratus'):''; let t=''; if(r<12) t=ID1[r]; else if(r<20) t=ID1[r-10]+' belas'; else t=ID1[Math.floor(r/10)]+' puluh'+(r%10?' '+ID1[r%10]:''); return [s,t].filter(Boolean).join(' '); }
function id(n){ if(n===0n) return 'nol'; const g=groups(n), big=['','ribu','juta','miliar','triliun']; return g.map((x,i)=>{ const k=g.length-1-i; if(!x) return ''; if(k===1&&x===1) return 'seribu'; return id3(x)+(k?' '+big[k]:''); }).filter(Boolean).join(' '); }

/* ---------------- Portuguese ---------------- */
const PT1='zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove'.split(' ');
const PT10=['','','vinte','trinta','quarenta','cinquenta','sessenta','setenta','oitenta','noventa'];
const PT100=['','cento','duzentos','trezentos','quatrocentos','quinhentos','seiscentos','setecentos','oitocentos','novecentos'];
function pt3(n){ if(n===100) return 'cem'; const h=Math.floor(n/100), r=n%100; const p=[]; if(h) p.push(PT100[h]); if(r) p.push(r<20?PT1[r]:PT10[Math.floor(r/10)]+(r%10?' e '+PT1[r%10]:'')); return p.join(' e '); }
function pt(n){ if(n===0n) return 'zero'; const g=groups(n), out=[]; g.forEach((x,i)=>{ const k=g.length-1-i; if(!x) return; if(k===0) out.push(pt3(x)); else if(k===1) out.push(x===1?'mil':pt3(x)+' mil'); else { const nm=[[],[],['milhão','milhões'],['bilhão','bilhões'],['trilhão','trilhões']][k]; out.push(pt3(x)+' '+(x===1?nm[0]:nm[1])); } });
  return out.join(out.length>1 && g[g.length-1]<100 && g[g.length-1]>0 ? ' e ' : ' '); }

/* ---------------- Arabic ---------------- */
const AR1=['','واحد','اثنان','ثلاثة','أربعة','خمسة','ستة','سبعة','ثمانية','تسعة','عشرة','أحد عشر','اثنا عشر','ثلاثة عشر','أربعة عشر','خمسة عشر','ستة عشر','سبعة عشر','ثمانية عشر','تسعة عشر'];
const AR10=['','','عشرون','ثلاثون','أربعون','خمسون','ستون','سبعون','ثمانون','تسعون'];
const AR100=['','مائة','مائتان','ثلاثمائة','أربعمائة','خمسمائة','ستمائة','سبعمائة','ثمانمائة','تسعمائة'];
const ARS=[null,['ألف','ألفان','آلاف','ألفاً'],['مليون','مليونان','ملايين','مليوناً'],['مليار','ملياران','مليارات','ملياراً'],['تريليون','تريليونان','تريليونات','تريليوناً']];
function ar3(n){ const h=Math.floor(n/100), r=n%100, p=[]; if(h) p.push(AR100[h]); if(r) p.push(r<20?AR1[r]:(r%10?AR1[r%10]+' و':'')+AR10[Math.floor(r/10)]); return p.join(' و'); }
const arW=n=>n<1000?ar3(n):ar(BigInt(n));
function arForm(n, forms){ const r=n%100; if(n===1) return forms[0]; if(n===2) return forms[1]; if(r>=3&&r<=10) return arW(n)+' '+forms[2]; if(r>=11&&r<=99) return arW(n)+' '+forms[3]; return arW(n)+' '+forms[0]; }
function ar(n){ if(n===0n) return 'صفر'; const g=groups(n), out=[]; g.forEach((x,i)=>{ const k=g.length-1-i; if(!x) return; out.push(k? arForm(x,ARS[k]) : ar3(x)); }); return out.join(' و'); }
const ARCUR={KWD:[['دينار','ديناران','دنانير','ديناراً'],['فلس','فلسان','فلوس','فلساً'],1000,'كويتي'],SAR:[['ريال','ريالان','ريالات','ريالاً'],['هللة','هللتان','هللات','هللة'],100,'سعودي'],
 AED:[['درهم','درهمان','دراهم','درهماً'],['فلس','فلسان','فلوس','فلساً'],100,'إماراتي'],QAR:[['ريال','ريالان','ريالات','ريالاً'],['درهم','درهمان','دراهم','درهماً'],100,'قطري'],
 BHD:[['دينار','ديناران','دنانير','ديناراً'],['فلس','فلسان','فلوس','فلساً'],1000,'بحريني'],OMR:[['ريال','ريالان','ريالات','ريالاً'],['بيسة','بيستان','بيسات','بيسة'],1000,'عماني'],
 EGP:[['جنيه','جنيهان','جنيهات','جنيهاً'],['قرش','قرشان','قروش','قرشاً'],100,'مصري'],JOD:[['دينار','ديناران','دنانير','ديناراً'],['فلس','فلسان','فلوس','فلساً'],1000,'أردني'],
 USD:[['دولار','دولاران','دولارات','دولاراً'],['سنت','سنتان','سنتات','سنتاً'],100,'أمريكي'],EUR:[['يورو','يورو','يورو','يورو'],['سنت','سنتان','سنتات','سنتاً'],100,''],
 GBP:[['جنيه','جنيهان','جنيهات','جنيهاً'],['بنس','بنسان','بنسات','بنساً'],100,'إسترليني']};
const ARCUR_DEC={KWD:3,BHD:3,OMR:3,JOD:3};

/* ---------------- currencies (non-Arabic) ---------------- */
const CUR={KWD:['dinar','fils',1000],SAR:['riyal','halala',100],AED:['dirham','fils',100],QAR:['riyal','dirham',100],BHD:['dinar','fils',1000],OMR:['rial','baisa',1000],EGP:['pound','piastre',100],JOD:['dinar','fils',1000],USD:['dollar','cent',100],EUR:['euro','cent',100],GBP:['pound','penny',100]};
const AND={en:'and',fr:'et',es:'con',de:'und',tr:'',id:'dan',pt:'e'};
const FN={en,fr,es,de,tr,id,pt,ar};

window.N2W = function(str, lang, cur){
  str=String(str).trim().replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[,\s]/g,'');
  if(!/^-?\d+(\.\d+)?$/.test(str)) throw new Error('Invalid number');
  const neg=str.startsWith('-'); if(neg) str=str.slice(1);
  let [ip, fp=''] = str.split('.'); const f=FN[lang]||en; const n=BigInt(ip);
  const minus = neg ? ({ar:'سالب ',en:'minus ',fr:'moins ',es:'menos ',de:'minus ',tr:'eksi ',id:'minus ',pt:'menos '}[lang]||'- ') : '';
  if(!cur){
    let s=minus+f(n); if(fp){ const pointW={ar:' فاصلة ',en:' point ',fr:' virgule ',es:' coma ',de:' Komma ',tr:' virgül ',id:' koma ',pt:' vírgula '}[lang]; s+=pointW+(lang==='en'||lang==='de'||lang==='id'||lang==='tr'?[...fp].map(d=>f(BigInt(d))).join(' '):f(BigInt(fp))); } return s;
  }
  if(lang==='ar'){ const c=ARCUR[cur], d=c[2]===1000?3:2; const sub=Math.round(parseFloat('0.'+(fp||'0'))*c[2]); const mainN=Number(n);
    const idx=k=>{ const r=k%100; return k===1?0:k===2?1:(r>=3&&r<=10)?2:(r>=11&&r<=99)?3:0; }, adj=c[3]?' '+c[3]+['','ان','ة','اً'][idx(mainN)]:'';
    let s='فقط '+minus+(mainN===0?'صفر '+c[0][0]:arForm(mainN,c[0]))+adj;
    if(mainN>999999999999) s='فقط '+ar(n)+' '+c[0][0];
    if(sub) s+=' و'+arForm(sub,c[1]); return s+' لا غير'; }
  const c=CUR[cur]; const sub=Math.round(parseFloat('0.'+(fp||'0'))*c[2]); const pl=(w,k)=>k==1?w:(lang==='en'?(w==='penny'?'pence':w==='fils'||w==='baisa'?w:w+'s'):w+(lang==='de'||lang==='tr'||lang==='id'?'':'s'));
  let s=minus+f(n)+' '+pl(c[0],n); if(sub) s+=' '+AND[lang]+' '+f(BigInt(sub))+' '+pl(c[1],sub); return s.replace(/\s+/g,' ').trim();
};
})();
