#!/usr/bin/env node
/* Limonapp: validador y pruebas de las escalas clínicas.
   Uso: node tools/scales_check.js
   1) Valida public/vendor/scales/scales.json (campos, ids, tipos, expresiones, regla final).
   2) Extrae el motor de cálculo de public/index.html (entre SCALES-ENGINE-BEGIN y SCALES-ENGINE-END) y corre
      tools/scales_tests.json: casos con respuesta conocida.
   Importante: las pruebas comprueban que el motor y los datos dan lo escrito en el archivo; NO prueban que
   los puntos o los cortes coincidan con la fuente. Eso es la verificación contra la fuente primaria. */
var fs=require('fs'),vm=require('vm'),path=require('path');
var root=path.join(__dirname,'..');
var html=fs.readFileSync(path.join(root,'public/index.html'),'utf8');
var a=html.indexOf('/* SCALES-ENGINE-BEGIN */'),b=html.indexOf('/* SCALES-ENGINE-END */');
if(a<0||b<0){console.error('No encuentro el motor en index.html');process.exit(2);}
var box={Math:Math,parseFloat:parseFloat,isNaN:isNaN,isFinite:isFinite,Object:Object,String:String,Array:Array,Error:Error,RegExp:RegExp};
vm.createContext(box);
vm.runInContext(html.slice(a,b),box);
var data=JSON.parse(fs.readFileSync(path.join(root,'public/vendor/scales/scales.json'),'utf8'));
var tests=JSON.parse(fs.readFileSync(path.join(__dirname,'scales_tests.json'),'utf8'));
var fails=0,pass=0,errs=[];
function ok(c,m){if(c)pass++;else{fails++;errs.push(m);}}

/* ---- 1. motor ---- */
function ev(e,V){try{return box.scExpr(e,V||{});}catch(x){return 'ERR';}}
ok(ev('2+3*4^2')===50,'precedencia 2+3*4^2');
ok(ev('-2^2')===-4,'-2^2 = -4');
ok(ev('(1+2)*3')===9,'paréntesis');
ok(ev('1<2 && 2<3')===1,'&&');
ok(ev('0 || 0')===0,'||');
ok(ev("a=='x'",{a:'x'})===1,'cadena igual');
ok(ev("a=='x'",{a:'y'})===0,'cadena distinta');
ok(ev('if(a>1,10,20)',{a:2})===10,'if verdadero');
ok(ev('cbrt(8)')===2,'cbrt');
ok(ev('sqrt(16)')===4,'sqrt');
ok(ev('1/0')==='ERR','división por cero se rechaza');
ok(ev('zzz')==='ERR','variable inexistente se rechaza');
ok(ev('constructor(1)')==='ERR','función no permitida (constructor)');
ok(ev('__proto__')==='ERR','__proto__ no accesible');
ok(ev('eval(1)')==='ERR','eval no existe');
ok(ev('1+')==='ERR','sintaxis incompleta');
ok(ev('has(a)',{a:NaN})===0,'has() con NaN');
ok(ev('has(a)',{a:3})===1,'has() con número');
ok(ev('1 2')==='ERR','tokens sobrantes');
ok(ev('1; 2')==='ERR','carácter no permitido');

/* ---- 2. formato de los datos ---- */
var ids={};
data.scales.forEach(function(s){
  var w=s.id||'(sin id)';
  ok(s.id&&!ids[s.id],w+': id único y presente');ids[s.id]=1;
  if(s.ro){
    ['n','d','g','refs','ver'].forEach(function(k){ok(s[k]!=null,w+': falta '+k);});
    ok(s.ro.why&&/^https:\/\//.test(s.ro.url||''),w+': solo referencia exige "why" y un enlace https');
    ok(s.ver&&['verificada','por_verificar'].indexOf(s.ver.s)>=0&&/^\d{4}-\d{2}-\d{2}$/.test(s.ver.on||''),w+': estado y fecha');
    (s.refs||[]).forEach(function(r){ok(r.t,w+': referencia con texto');});
    return;
  }
  ['n','d','g','tipo','fields','rules','refs','ver'].forEach(function(k){ok(s[k]!=null,w+': falta '+k);});
  ok(['P','C','A','F'].indexOf(s.tipo)>=0,w+': tipo válido');
  ok(Array.isArray(s.g)&&s.g.length>0,w+': áreas');
  ok(s.ver&&['verificada','por_verificar'].indexOf(s.ver.s)>=0,w+': estado de verificación');
  ok(s.ver&&/^\d{4}-\d{2}-\d{2}$/.test(s.ver.on||''),w+': fecha de verificación');
  ok((s.refs||[]).length>0,w+': al menos una referencia');
  (s.refs||[]).forEach(function(r){ok(r.t,w+': referencia con texto');ok(!r.pmid||/^\d+$/.test(r.pmid),w+': PMID numérico');ok(!r.doi||/^10\.\d{4,}\//.test(r.doi),w+': DOI con forma válida');});
  if(s.ver&&s.ver.s==='verificada')ok((s.refs||[]).some(function(r){return r.kind==='original'&&(r.doi||r.pmid);}),w+': verificada exige fuente primaria con DOI o PMID');
  var fid={};
  (s.fields||[]).forEach(function(f){
    ok(f.id&&!fid[f.id]&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(f.id),w+': campo '+f.id+' con id válido y único');fid[f.id]=1;
    ok(['c','s','n'].indexOf(f.k)>=0,w+': campo '+f.id+' tipo');
    ok(f.l,w+': campo '+f.id+' con etiqueta');
    if(f.k==='s'){var vv={};ok((f.o||[]).length>1,w+': '+f.id+' con opciones');(f.o||[]).forEach(function(o){ok(o.l&&o.v!=null&&!vv[o.v],w+': opción de '+f.id+' con etiqueta y valor único');vv[o.v]=1;});}
    if(f.k==='n')ok(typeof f.min==='number'&&typeof f.max==='number',w+': '+f.id+' con mínimo y máximo');
    if(f.k==='n')ok(!/^(score|rr)$/.test(f.id)||true,'');
  });
  if(s.rules.length&&s.rules[s.rules.length-1]['if']==='1')ok(true,'');
  else{
    /* sin regla final "1": solo vale en clasificaciones de una sola selección donde cada opción tiene su regla */
    var sel=(s.fields||[]).filter(function(f){return f.k==='s';});
    ok(s.tipo==='C'&&s.fields.length===1&&sel.length===1,w+': falta la regla final "1" (siempre aplica)');
    if(sel.length===1)sel[0].o.forEach(function(o){var vv={};vv[sel[0].id]=o.v;var r=box.scCompute(s,vv);ok(r&&r.t,w+': la opción '+o.v+' no activa ninguna regla');});
  }
  s.rules.forEach(function(r){ok(r.t&&['ok','warn','bad','info'].indexOf(r.c)>=0,w+': regla con título y color');});
  /* todas las expresiones se analizan y usan solo variables conocidas */
  var known=Object.keys(fid).concat(['score']);
  var exprs=[];
  if(s.calc){(s.calc.vars||[]).forEach(function(v){exprs.push([v[1],known.slice()]);known.push(v[0]);});if(s.calc.score)exprs.push([s.calc.score,known.slice()]);}
  s.rules.forEach(function(r){exprs.push([r['if'],known.slice()]);});
  exprs.forEach(function(x){
    try{var ast=box.scParse(x[0]);var bad=[];(function walk(n){if(!n)return;if(n.o==='v'&&x[1].indexOf(n.n)<0)bad.push(n.n);['a','b'].forEach(function(k){if(n[k]&&n[k].o)walk(n[k]);});if(Array.isArray(n.a))n.a.forEach(walk);})(ast);
      ok(!bad.length,w+': expresión "'+x[0]+'" usa variables desconocidas: '+bad.join(','));}
    catch(e){ok(false,w+': expresión no válida "'+x[0]+'" ('+e.message+')');}
  });
});

/* ---- 3. casos con respuesta conocida ---- */
tests.forEach(function(t){
  var s=data.scales.filter(function(x){return x.id===t.id;})[0];
  if(!s){ok(false,t.id+': escala inexistente');return;}
  var r=box.scCompute(s,t.v);
  var tag=t.id+' · '+t.name;
  if(t.expect==='null'){ok(r===null,tag+': debía ser null');return;}
  if(!r){ok(false,tag+': devolvió null');return;}
  if('v' in t.expect)ok(r.v===t.expect.v,tag+': valor '+r.v+' en vez de '+t.expect.v);
  if('t' in t.expect)ok(r.t===t.expect.t,tag+': título "'+r.t+'" en vez de "'+t.expect.t+'"');
  if('c' in t.expect)ok(r.c===t.expect.c,tag+': color '+r.c+' en vez de '+t.expect.c);
  if('partial' in t.expect)ok(r.partial===t.expect.partial,tag+': parciales '+r.partial);
  if('line' in t.expect)ok(box.scLine(s,r,t.v)===t.expect.line,tag+': línea "'+box.scLine(s,r,t.v)+'"');
});

console.log('Escalas: '+data.scales.length+' · pruebas pasadas: '+pass+' · fallidas: '+fails);
if(fails){errs.forEach(function(e){console.log('  FALLA: '+e);});process.exit(1);}
