// Lo explorado de cada nivel (lsCarto, fase 175, ADR-104): anda por cada mapa con muchas semillas, tambien mas alla del borde, y compara con una cuenta propia de lo pisado.
//   node Herramientas/val/carto.js Lost_Signal_Extraction.json [semillas = 10] [mapa]
// Comprueba: descubierto = pisado; volver por un portal lo conserva; extraer, morir y abandonar lo guardan; un plano cambiado no enseña ni guarda nada; el panel solo dibuja lo explorado, no pausa ni cambia la partida, y se cierra cuando debe. Usa el montaje de azar.js: no es el motor.
if(require.main===module){ const cp=require('child_process'), path=require('path'), [,,P,n,mapa]=process.argv; let mal=0;
const D=JSON.parse(require('fs').readFileSync(P,'utf8')).variables.find(v=>v.name==='DatosGame').children, L=D.find(v=>v.name==='Cartografia').children.map(m=>m.name);
for(const m of mapa?[mapa]:L){ const r=cp.spawnSync(process.execPath,[path.join(__dirname,'azar.js'),P,'1'],{env:Object.assign({},process.env,{AZAR:'mapa',MAPA:m,PRUEBA:__filename,SEMILLAS:n||'10'}),encoding:'utf8',maxBuffer:1<<28}); process.stdout.write(r.stdout); if(r.status){ mal++; console.log(r.stderr.split('\n').slice(0,30).join('\n')); } }
console.log(mal?mal+' fallos':'OK carto'); process.exit(mal?1:0); }
module.exports=X=>{
const {nueva,lay,paso,G,assert,avisos,MAPA}=X, E=G('Expedicion'), PF=G('Perfil').getChild('Cartografia'), Se=G('ConfigGame').getChild('Debug').getChild('Semilla'), C0=lay().instances.find(q=>q.name==='Colisiones'), PL=JSON.parse(G('DatosGame').getChild('Cartografia').getChild(MAPA).getChild('Plano').getAsString());
const LADO=256, celdaDe=(x,y)=>[Math.floor((x-C0.x)/LADO),Math.floor((y-C0.y)/LADO)].map((v,i)=>{ const n=i?PL.Filas:PL.Columnas; return ((v%n)+n)%n; }).join(','), ord=s=>[...s].sort().join(' ');
const monta=(s,vuelve)=>{ if(!vuelve){ E.getChild('Estado').setString('Terminada'); Se.setNumber(s); } const sc=nueva('Mapa_'+MAPA); for(let i=0;i<8&&!(sc.lsNivelEstado&&sc.lsNivelEstado.listo);i++) paso(sc); assert(sc.lsCartoE,'el nivel no se monta'); return sc; };
let pasos=0, bordes=0, texto=0; const TIPOS=['Extraido','Muerto','Abandonado'];
for(let s=1;s<=Number(process.env.SEMILLAS);s++){ let S=s*7919; const rnd=()=>{ S=(S*1103515245+12345)%2147483648; return S/2147483648; }, w=MAPA+' semilla '+s; PF.fromJSObject(s%2?{}:PF.toJSObject());
  let sc=monta(s), pl=sc.getObjects('Player')[0], C=sc.game.lsCarto; assert.equal(sc.lsCartoE.vale,true,w+': el plano no coincide con el nivel'); const antes=C.permanente(MAPA), pisado=new Set();
  const anda=n=>{ let a=rnd()*6.28; for(let i=0;i<n;i++){ if(i%15===0) a=rnd()*6.28; const v=pl.x-C0.x; pl.setPosition(pl.x+Math.cos(a)*110,pl.y+Math.sin(a)*110); if(Math.floor(v/(PL.Columnas*LADO))!==Math.floor((pl.x-C0.x)/(PL.Columnas*LADO))) bordes++;
    sc.lsGracia=9; pl.vars.get('Vida').getChild('Actual').setNumber(100); paso(sc); pisado.add(celdaDe(pl.getCenterXInScene(),pl.getCenterYInScene())); pasos++; } };
  pisado.add(celdaDe(pl.getCenterXInScene(),pl.getCenterYInScene())); anda(120);
  assert.equal(ord(sc.lsCartoE.pisadas),ord(pisado),w+': descubierto y pisado no son lo mismo'); assert.equal(ord(sc.lsCartoE.vistas),ord(new Set([...antes,...pisado])),w+': vistas');
  // irse por un portal y volver
  sc.game.lsMapa.volcar(sc); E.getChild('Transito').setNumber(1); sc=monta(s,true); pl=sc.getObjects('Player')[0]; pisado.add(celdaDe(pl.getCenterXInScene(),pl.getCenterYInScene())); anda(20); assert.equal(ord(sc.lsCartoE.pisadas),ord(pisado),w+': al volver por un portal');
  const p0=PF.hasChild(MAPA)?PF.getChild(MAPA).getAsString():''; assert.equal(ord(C.permanente(MAPA)),ord(antes),w+': nada pasa al perfil antes de acabar');
  // un cierre de cada tipo
  const tipo=TIPOS[s%3], X0=sc.game.lsExtraccion, e0=X0.enlazar; if(tipo==='Extraido') X0.enlazar=()=>({nombre:'Prueba',falta:0,d:0,o:{}});
  if(tipo==='Muerto') sc.svars.get('EstadosGame').getChild('Muerte').setNumber(2); if(tipo==='Abandonado'){ G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').setString('Santuario'); sc.svars.get('UI').getChild('Transiciones').getChild('TransicionEstado').setNumber(1); }
  for(let i=0;i<5&&E.getChild('Estado').getAsString()==='EnCurso';i++) paso(sc); X0.enlazar=e0; G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').setString(''); pisado.add(celdaDe(pl.getCenterXInScene(),pl.getCenterYInScene()));
  assert.equal(E.getChild('Resultado').getChild('Tipo').getAsString(),tipo,w+': cierre'); assert.equal(ord(C.permanente(MAPA)),ord(new Set([...antes,...pisado])),w+': '+tipo+' no guarda lo explorado'); assert(s%2||PF.getChild(MAPA).getAsString().length>=p0.length); texto=Math.max(texto,PF.getChild(MAPA).getAsString().length);
}
assert.deepEqual(avisos,{},'avisos del juego');
{ // plano cambiado a proposito: ni enseña lo que habia ni guarda lo nuevo
  const F=G('DatosGame').getChild('Cartografia').getChild(MAPA).getChild('Firma'), f0=F.getAsString(), p0=PF.getChild(MAPA).getAsString(); F.setString('00000000'); const sc=monta(3), q=sc.lsCartoE, pl=sc.getObjects('Player')[0]; paso(sc);
  assert.equal(q.vale,false); assert.equal(ord(q.vistas),celdaDe(pl.getCenterXInScene(),pl.getCenterYInScene()),'un plano viejo enseña de mas'); assert.equal(Object.keys(avisos).filter(k=>/\[Carto\]/.test(k)).length,1,'avisa');
  sc.svars.get('EstadosGame').getChild('Muerte').setNumber(2); paso(sc); assert.equal(E.getChild('Estado').getAsString(),'Terminada'); assert.equal(PF.getChild(MAPA).getAsString(),p0,'un plano viejo toca lo guardado'); F.setString(f0); }
// ---------- El panel (lsMapaPanel, C3) ----------
const I=G('Input'), inp=(k,v)=>I.getChild(k).setNumber(v), suelta=()=>['Mapa','Atras','Interactuar','Inventario','Derecha','Rodar','Rueda','Disparo','MenuClick','MenuPulsado'].forEach(k=>inp(k,0));
const lista=s=>{ const sc=monta(s); sc.lsCineE=null; sc.game.lsCine.entrada=()=>{}; for(let i=0;i<3;i++){ suelta(); paso(sc); sc.lsCineE=null; } return sc; }, uia=sc=>sc.svars.get('EstadosGame').getChild('UIAbierta').getAsNumber();
{ const sc=lista(4), P=sc.game.lsMapaPanel, U=sc.lsMapaUI, pl=sc.getObjects('Player')[0], f=()=>P.paso(sc), K=G('DatosGame').getChild('Config').getChild('Mapa').toJSObject().Panel, abre=()=>{ suelta(); f(); f(); assert.equal(uia(sc),0); inp('Mapa',1); f(); assert(U.abierto,'no se abre'); suelta(); f(); };
  for(let i=0;i<60;i++){ pl.setPosition(pl.x+(i%9<5?200:0),pl.y+(i%9<5?0:200)); sc.game.lsCarto.paso(sc); }
  // solo dibuja celdas exploradas, dentro del panel, y no mira cajas, enemigos ni objetos
  const pedidos=new Set(), g0=sc.getObjects; sc.getObjects=n=>{ pedidos.add(n); return g0.call(sc,n); }; abre(); assert.equal(uia(sc),1); assert.equal(sc.svars.get('EstadosGame').getChild('Pausa').getAsNumber(),0,'no pausa');
  const cel=q=>q[0]+','+q[1], mala=[].concat(U.geo.suelo,U.geo.muro,U.geo.hueco,P.puertas(sc)).filter(q=>!sc.lsCartoE.vistas.has(cel(q))); assert.deepEqual(mala,[],'dibuja algo sin descubrir'); assert.equal(U.geo.suelo.length,sc.lsCartoE.vistas.size);
  let n=0; const D=U.dib, r0=D.drawRectangle, c0=D.drawCircle; D.drawRectangle=(a,b,x,y)=>{ n++; assert(x>a&&y>b&&a>=K.X-.01&&b>=K.Y-.01&&x<=K.X+K.Ancho+.01&&y<=K.Y+K.Alto+.01,'se sale del panel'); }; D.drawCircle=()=>{};
  for(let i=0;i<40;i++){ inp('MenuX',K.X+100+(i*97)%700); inp('MenuY',K.Y+80+(i*61)%380); inp('MenuClick',i%10===0?1:0); inp('MenuPulsado',i%10<8?1:0); inp('Rueda',i%7===0?1:i%5===0?-1:0); inp('Disparo',1); f(); assert.equal(I.getChild('Disparo').getAsNumber(),0,'dispara con el mapa abierto'); }
  assert(U.abierto&&(U.dx||U.dy)&&n>500); D.drawRectangle=r0; D.drawCircle=c0; sc.getObjects=g0; assert.deepEqual([...pedidos].filter(q=>q!=='Player'),[],'el mapa pregunta por objetos del mundo');
  suelta(); inp('Mapa',1); f(); assert(!U.abierto);
  // se cierra con todo lo que tiene que cerrarlo, y no deja textos
  const cierra=(t,pon)=>{ abre(); pon(); f(); assert(!U.abierto,'no se cierra: '+t); assert.equal(U.txt.length,0); suelta(); f(); assert.equal(uia(sc),0,t); }, dano=pl.vars.get('Dano').getChild('Pendiente'), vida=pl.vars.get('Vida').getChild('Actual'), est=sc.svars.get('EstadosGame');
  ['Mapa','Atras','Interactuar','Inventario'].forEach(k=>{ cierra(k,()=>inp(k,1)); abre(); inp(k,1); f(); assert.equal(I.getChild(k).getAsNumber(),0,k+' no hace nada mas'); suelta(); f(); }); cierra('andar',()=>inp('Derecha',1)); cierra('rodar',()=>inp('Rodar',1)); cierra('dano',()=>dano.setNumber(5)); dano.setNumber(0); vida.setNumber(90); cierra('vida',()=>vida.setNumber(80)); cierra('pausa',()=>est.getChild('Pausa').setNumber(1)); 
  assert.equal(est.getChild('Pausa').getAsNumber(),1); inp('Mapa',1); f(); assert(!U.abierto,'con pausa no se abre'); suelta(); P.pedir(sc); f(); assert(!U.abierto); est.getChild('Pausa').setNumber(0); f(); assert(U.abierto,'lo pedido desde la pausa se abre al salir'); f(); inp('MenuX',5); inp('MenuY',5); inp('MenuClick',1); inp('MenuPulsado',1); f(); assert(!U.abierto,'clic fuera'); inp('MenuClick',0); inp('Disparo',1); f(); assert.equal(I.getChild('Disparo').getAsNumber(),0,'el clic que cierra no dispara'); inp('MenuPulsado',0); f(); inp('Disparo',1); f(); assert.equal(I.getChild('Disparo').getAsNumber(),1); suelta(); }
{ // misma semilla, abriendo el mapa o no: todo acaba igual
  const mr=Math.random, corre=mapa=>{ let z=77; Math.random=()=>(z=(z*1103515245+12345)%2147483648)/2147483648; const sc=lista(6), so=sc.game.lsSonido, t0=so.tocar; so.tocar=()=>{}; /* el tono de cada sonido gasta un numero al azar */ z=5; for(let i=0;i<260;i++){ suelta(); if(mapa){ if(i===30||i===230) inp('Mapa',1); if(i===60) inp('Rueda',1); inp('MenuX',500+i); inp('MenuY',300); inp('MenuPulsado',i>80&&i<120?1:0); inp('MenuClick',i===81?1:0); } paso(sc); if(mapa&&i===100) assert(sc.lsMapaUI.abierto); }
    so.tocar=t0; if(mapa) assert(!sc.lsMapaUI.abierto); const e=E.toJSObject(); delete e.Id; delete e.Inicio; const en=Object.keys(G('DatosGame').getChild('Enemigos').toJSObject()).flatMap(n=>sc.getObjects(n).map(o=>[n,Math.round(o.x*100),Math.round(o.y*100),o.vars.get('Stats').getChild('VidaActual').getAsNumber()])); return JSON.stringify([e,en]).replace(/"[0-9a-f]{8}-[0-9a-f-]{27}"/g,'"uid"').replace(/"uid":"[^"]*"/g,'"uid":0').replace(/,"Llave":0/g,'') /* mirar una puerta con llave crea el campo a 0: no cambia nada */; };
  const a=corre(false), b=corre(false); assert.equal(a,b,'la prueba no es repetible'); assert.equal(corre(true),a,'abrir el mapa cambia la partida'); Math.random=mr; }
assert(Object.keys(avisos).every(k=>/\[Carto\]/.test(k)),'avisos: '+Object.keys(avisos));
console.log('CARTO '+MAPA+', '+process.env.SEMILLAS+' semillas: '+pasos+' pasos, '+bordes+' cruces del borde; lo guardado ocupa como mucho '+texto+' letras'); process.exit(0);
};
