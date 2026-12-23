// Lo explorado de cada nivel (lsCarto, fase 175, ADR-104): anda por cada mapa con muchas semillas, tambien mas alla del borde, y compara con una cuenta propia de lo pisado.
//   node Herramientas/val/carto.js Lost_Signal_Extraction.json [semillas = 10] [mapa]
// Comprueba: descubierto = pisado; volver por un portal lo conserva; extraer, morir y abandonar lo guardan; un plano cambiado no enseña ni guarda nada. Usa el montaje de azar.js: no es el motor.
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
console.log('CARTO '+MAPA+', '+process.env.SEMILLAS+' semillas: '+pasos+' pasos, '+bordes+' cruces del borde; lo guardado ocupa como mucho '+texto+' letras'); process.exit(0);
};
