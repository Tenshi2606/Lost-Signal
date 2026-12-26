// Simulacion sin motor: ejecuta los JS reales del proyecto con dobles minimos de gdjs.
const fs = require('fs'), assert = require('assert');
const proj = require(__dirname + '/junta.js')(JSON.parse(fs.readFileSync(process.argv[2], 'utf8')));
// obstaculos del Pathfinding: muros y cajas, como en el proyecto
const MANAGER={getManager:sc=>({getAllObstaclesAround(x,y,r,res){ res.length=0; ['Colisiones','Contenedor'].forEach(n=>sc.getObjects(n).forEach(o=>res.push({owner:o,isImpassable:()=>true}))); }})};
const gdjsStub={PathfindingObstaclesManager:MANAGER,evtTools:{storage:{elementExistsInJSONFile:()=>false,writeStringInJSONFile(){}},sound:altavoz(),runtimeScene:{resetTimer(sc,n){ (sc.timersReset||(sc.timersReset=[])).push(n); },getTimerElapsedTimeInSecondsOrNaN:(sc,n)=>sc.temporizador&&n in sc.temporizador?sc.temporizador[n]:NaN}}}; globalThis.gdjs=gdjsStub;
// Doble de gdjs.evtTools.sound: `toc` apunta cada sonido [recurso, volumen, tono]; canales = lo que suena en cada canal
function altavoz(toc=[]){ const c={}, T={ toc, canales:c, playSound:(s,f,l,v,t)=>{ toc.push([f,v,t]); }, preloadSound(){} };
  ['Sound','Music'].forEach(k=>{ T['play'+k+'OnChannel']=(s,f,ch,l,v,t)=>{ assert(Number.isInteger(ch)); toc.push([f,v,t]); c[k+ch]={f,l,v,on:true}; }; T['stop'+k+'OnChannel']=(s,ch)=>{ if(c[k+ch]) c[k+ch].on=false; }; T['set'+k+'OnChannelVolume']=(s,ch,v)=>{ if(c[k+ch]) c[k+ch].v=v; }; T['is'+k+'OnChannelPlaying']=(s,ch)=>!!(c[k+ch]&&c[k+ch].on); });
  T.suena=f=>Object.values(c).filter(x=>x.on&&x.f===f)[0]; return T; }
function toJS(v){ if(v.type==='structure'){const o={};for(const c of v.children||[])o[c.name]=toJS(c);return o}
  if(v.type==='array')return (v.children||[]).map(toJS); return v.value; }
class V{ constructor(p,k){this.p=p;this.k=k}
  get x(){return this.p[this.k]} set x(v){this.p[this.k]=v; V.cambios=(V.cambios||0)+1}
  getChild(n){ if(this.x===undefined||this.x===null||typeof this.x!=='object') this.x={}; if(this.x[n]===undefined)this.x[n]=0; return new V(this.x,n) }
  // como el motor: una hija sin declarar nace siendo el numero 0 (su texto es "0", no vacio)
  getChildrenCount(){const x=this.x;return Array.isArray(x)?x.length:(x&&typeof x==='object'?Object.keys(x).length:0)}
  hasChild(n){return this.x!==null&&typeof this.x==='object'&&this.x[n]!==undefined}
  getAsNumber(){return Number(this.x)||0} getAsString(){return typeof this.x==='object'?'':String(this.x)}
  setNumber(n){this.x=n} setString(s){this.x=s} add(n){this.x=this.getAsNumber()+n}
  toJSObject(){return JSON.parse(JSON.stringify(this.x===undefined?0:this.x))}
  fromJSObject(o){this.x=JSON.parse(JSON.stringify(o))}
  removeChild(n){ if(this.x&&typeof this.x==='object') { delete this.x[n]; V.cambios++; } }
  getAllChildren(){const o={}; if(this.x&&typeof this.x==='object') for(const k of Object.keys(this.x)) o[k]=new V(this.x,k); return o} }
const cont = obj => { const root={}; return { root, get:n=>new V(root,n) }; };
function container(vars){ const c=cont(); for(const v of vars) c.root[v.name]=toJS(v); c.has=n=>c.root[n]!==undefined; return c; }
const globals = container(proj.variables);
const objDefs = {}; for(const o of proj.objects) objDefs[o.name]=o;
for(const L of proj.layouts) for(const o of L.objects) objDefs[o.name]=objDefs[o.name]||o;
let created=[];
// Como el motor: un color es siempre "r;g;b" o "#rrggbb" (con null se corta el juego), y los dibujos se borran antes de cada fotograma
const esColor=(c,f)=>{ assert(typeof c==='string'&&/^(\d+;\d+;\d+|#[0-9a-fA-F]{6})$/.test(c),f+' recibe '+c); return c; };
const limpiaDibujos=sc=>Object.keys(sc.objs).forEach(n=>{ if((objDefs[n]||{}).clearBetweenFrames) sc.objs[n].forEach(o=>{ o.rects=0; }); });
class Obj{ constructor(name){ this.name=name; this.vars=container((objDefs[name]||{variables:[]}).variables||[]); this.x=0;this.y=0;this.s=1;this.hidden=false;this.text='';this.anim='';this.dead=false;this.rects=0; created.push(this); if(/ParticleEmitter/.test((objDefs[name]||{}).type)) Object.assign(this,{emite:true,setFlow(n){this.flujo=n},setTank(n){this.tanque=n},setMaxParticlesCount(){},setParticleColor1(c){this.c1=c},setParticleColor2(c){this.c2=c},isEmitting(){return this.emite},startEmission(){this.emite=true},stopEmission(){this.emite=false}}); }
  getVariables(){return this.vars} getRuntimeScene(){return this.sc} setLayer(l){this.layer=l} setZOrder(z){this.z=z} getZOrder(){return this.z||0}
  setPosition(x,y){this.x=x;this.y=y} getX(){return this.x} getY(){return this.y}
  getCenterXInScene(){return this.x} getCenterYInScene(){return this.y}
  setText(t){assert(typeof t==='string'||typeof t==='number','setText recibe '+t);this.text=t} setCharacterSize(n){this.tam=n} setWrapping(b){this.wrap=!!b} setWrappingWidth(w){this.ww=Math.max(1,w)} setTextAlignment(a){this.align=a} hide(b){this.hidden=!!b} isHidden(){return this.hidden} setOpacity(o){this.op=o}
  setAnimationName(a){ if(this.name==='UI_Inv_Icono'||this.name==='ItemRecolectable') assert(objDefs[this.name].animations.some(x=>x.name===a),'anim '+a); if(this.name==='Vendedor'&&!objDefs.Vendedor.animations.some(x=>x.name===a)) return; this.anim=a}
  setScale(s){this.s=s} lineasTxt(){ const n=Math.max(1,Math.floor((this.ww||1)/7)), out=[]; String(this.text).split('\n').forEach(par=>{ let l=''; par.split(' ').forEach(w=>{ if(l&&(l+' '+w).length>n){ out.push(l); l=w; } else l=l?l+' '+w:w; }); out.push(l); }); return out; }
  getWidth(){return this.muro?2e6:this.name==='UI_Inv_Texto'?(this.wrap?Math.max(...this.lineasTxt().map(l=>l.length))*7:this.text.length*7):(/^(Skorn|Vastago|Robot)/.test(this.name)?32:64)*this.s} getHeight(){return this.muro?2e6:this.name==='UI_Inv_Texto'?(this.wrap?this.lineasTxt().length*14:14):32*this.s}
  deleteFromScene(){ if(this.dead) return; this.dead=true; const a=this.sc&&this.sc.objs[this.name]; if(a){const i=a.indexOf(this); if(i>=0) a.splice(i,1);} } getName(){return this.name} setX(x){this.x=x} setY(y){this.y=y} getBehavior(n){ return n==='Pathfinding'?(this.pf=this.pf||{v:0,dest:null,n:0,setMaxSpeed(v){this.v=v},getCellWidth(){return 16},getCellHeight(){return 16},ox:0,oy:0,getGridOffsetX(){return this.ox},getGridOffsetY(){return this.oy},setGridOffsetX(x){this.ox=x},setGridOffsetY(y){this.oy=y},eb:0,getExtraBorder(){return this.eb},setExtraBorder(v){this.eb=v},allowDiagonals(){},getNodeCount(){return this.dest?2:0},getNodeX(){return this.dest[0]},getNodeY(){return this.dest[1]},getNextNodeIndex(){return 1},getNextNodeX(){return this.dest[0]},getNextNodeY(){return this.dest[1]},getMaxSpeed(){return this.v},moveTo(sc,x,y){this.dest=[x,y];this.n++},pathFound(){return !this.falla},getSpeed(){return this.sp||0},destinationReached(){return !this.dest},getMovementAngle(){return 0}}):null }
  flipX(b){this.flip=b} setAngle(a){this.ang=a} getAngle(){return this.ang||0} isFlippedX(){return !!this.flip} pauseAnimation(){} setAnimationFrame(n){this.fr=n} getAnimationFrameCount(){return objDefs[this.name].animations.find(a=>a.name===this.anim).directions[0].sprites.length} getAnimationName(){return this.anim} drawTorus(){this.torus=(this.torus||0)+1} drawLineV2(){} setColor(c){this.color=esColor(c,'setColor')} getDrawableX(){return this.muro?-1e6:this.x-16*this.s} getDrawableY(){return this.muro?-1e6:this.y-18*this.s} getHitBoxesAround(l,t,r,b){const m=this.muro; return m?(r>=m[0]&&l<=m[1]?[{vertices:[[m[0],-1e6],[m[1],-1e6],[m[1],1e6],[m[0],1e6]]}]:[]):this.getHitBoxes()} isCollidingWithPoint(x,y){return !!(this.muro&&x>=this.muro[0]&&x<=this.muro[1])}
  beginFillPath(){} drawPathLineTo(){} endFillPath(){} drawCircle(){} drawEllipse(){} setXOffset(v){assert(Number.isFinite(v));this.ox=v} setYOffset(v){assert(Number.isFinite(v));this.oy=v}
  setFillColor(c){esColor(c,'setFillColor')} setFillOpacity(){} setOutlineSize(){} setOutlineColor(c){esColor(c,'setOutlineColor')} setOutlineOpacity(){} drawRectangle(){this.rects++} clear(){} getLayer(){return this.layer||''}
  getOpacity(){return this.op===undefined?255:this.op} getPointX(){return this.x} getPointY(){return this.y} flipY(b){this.flipYv=!!b} setWidth(w){this.w=w} setHeight(h){this.h=h} getScale(){return this.s} getDrawableY(){return this.y-16*this.s} enableEffect(n,b){(this.fx=this.fx||{})[n]=!!b} isEffectEnabled(n){return !!(this.fx||{})[n]}
  getAABB(){return {min:[this.x-16*this.s,this.y-16*this.s],max:[this.x+16*this.s,this.y+16*this.s]}} getHitBoxes(){const b=this.getAABB();return [{vertices:[b.min,[b.max[0],b.min[1]],b.max,[b.min[0],b.max[1]]]}]} getAABBLeft(){return this.x-16} getAABBRight(){return this.x+16} getAABBTop(){return this.y-16} getAABBBottom(){return this.y+16} }
function mkScene(layout){
  const L = proj.layouts.find(l=>l.name===layout);
  const svars = container(L.variables);
  const objs = {};
  const tm = { scale:1, t:1000, setTimeScale(s){this.scale=s}, getTimeScale(){return this.scale}, getTimeFromStart(){return this.t}, getElapsedTime(){return 16*this.scale} };
  const mkCam = z => ({ z, x:640, y:360, ver:true, getCameraZoom(){return this.z}, setCameraZoom(z){this.z=z}, getCameraX(){return this.x}, getCameraY(){return this.y}, setCameraX(v){this.x=v}, setCameraY(v){this.y=v}, show(b){this.ver=b}, getCameraWidth(){return 1280}, getCameraHeight(){return 720}, isVisible(){return this.ver}, convertCoords(x,y,c,r){r[0]=x;r[1]=y;return r}, fx:{}, enableEffect(n,b){ (this.fx[n]=this.fx[n]||{}).on=b; }, setEffectDoubleParameter(n,p,v){ assert(typeof v==='number'&&!Number.isNaN(v),p); (this.fx[n]=this.fx[n]||{})[p]=v; } }), cam = mkCam(2.5), capas = { '': cam };
  const inputM = { cx:0, cy:0, down:false, getCursorX(){return this.cx}, getCursorY(){return this.cy}, isMouseButtonPressed(b){return b===0?this.down:!!this.right}, toques:{}, getAllTouchIdentifiers(){return Object.keys(this.toques).map(Number)}, hasTouchEnded(){return false}, getTouchX(i){return this.toques[i][0]}, getTouchY(i){return this.toques[i][1]}, wheel:0, getMouseWheelDelta(){return this.wheel} };
  const game = { getVariables:()=>globals, getInputManager:()=>inputM, getGameResolutionWidth:()=>1280, getGameResolutionHeight:()=>720 };
  const sc = { game, svars, objs, tm, cam, inputM,
    getGame:()=>game, hasLayer:n=>L.layers.some(l=>l.name===n), getVariables:()=>svars, getName:()=>layout, getTimeManager:()=>tm, getLayer:n=>capas[n]||(capas[n]=mkCam(1)),
    getObjects:n=>objs[n]||(objs[n]=[]), /* LISTA VIVA como el motor: deleteFromScene la modifica al momento (RuntimeInstanceContainer.markObjectForDeletion) */ getAllLayerNames:r=>{r.push(...L.layers.map(l=>l.name))},
    createObject:n=>{ const o=new Obj(n); o.sc=sc; (objs[n]=objs[n]||[]).push(o); return o; } };
  const TI=toJS(proj.variables.find(v=>v.name==='DatosGame')).Interaccion.Tipos;
  sc.lsInteraccion = { props:[], best:null, proponer(t,d,s){this.props.push(t+':'+s); const pr=TI[t].Prioridad; if(!this.best||pr>this.best.pr||(pr===this.best.pr&&d<this.best.d)) this.best={t,pr,d}; }, rango(t){return TI[t]&&TI[t].Rango||50} };
  const pl = sc.createObject('Player'); pl.setPosition(500,400); sc.createObject('Arma');
  baseComun(sc); return sc;
}
// Sis_Base, la primera de cada escena. Las pruebas cambian DatosGame sobre la marcha (el juego no): lsDatos olvida sus copias tras cada cambio. Y las da congeladas: quien escriba en una copia compartida, falla aqui
const congela=o=>{ if(o&&typeof o==='object'&&!Object.isFrozen(o)){ Object.freeze(o); Object.values(o).forEach(congela); } return o; };
function baseComun(sc){ new Function('runtimeScene',codeOf('Sis_Base',0))(sc); const D=sc.game.lsDatos, leer=D.leer; let n=V.cambios; D.leer=r=>{ if(V.cambios!==n){ n=V.cambios; D.limpiar(); } return congela(leer(r)); }; }
function codeOf(sheet, idx){ const e=proj.externalEvents.find(x=>x.name===sheet); const js=[]; (function w(evs){for(const x of evs){if(x.inlineCode)js.push(x.inlineCode.join('\n'));w(x.events||[])}})(e.events); return js[idx]; }
function codeIncl(t){ let r=null; (function w(evs){for(const x of evs){if(x.inlineCode&&x.inlineCode.join('\n').includes(t))r=x.inlineCode.join('\n');w(x.events||[])}})([].concat(...proj.externalEvents.map(e=>e.events))); assert(r,t); return r; }
function codeAll(n){ let r=[]; (function w(evs){for(const x of evs){if(x.inlineCode)r.push(x.inlineCode.join('\n'));w(x.events||[])}})(proj.externalEvents.find(e=>e.name===n).events); return r.join(';\n'); } // todos los bloques de un externo, en orden
function codeMarked(marca){ let r=null; const all=[...proj.layouts.map(l=>l.events),...proj.externalEvents.map(e=>e.events)];
  (function w(evs){for(const x of evs){if(x.inlineCode&&x.inlineCode[0].includes(marca))r=x.inlineCode.join('\n');w(x.events||[])}})([].concat(...all)); assert(r,marca); return r; }
// Integridad del robot + Estadisticas del jugador (lsStats): el segundo bloque calcula la velocidad que antes salia del primero
const SALSTA=()=>codeMarked('// Integridad del robot')+'\n'+codeMarked('// Estadisticas del jugador');
const run=(code,sc)=>assert(typeof code==='string','run sin bloque: ese indice no existe')||new Function('runtimeScene','"use strict";'+code)(sc); // estricto, como lo ejecuta GDevelop
function codeHas(t){ let r=null; const all=[...proj.layouts.map(l=>l.events),...proj.externalEvents.map(e=>e.events)];
  (function w(evs){for(const x of evs){if(x.inlineCode&&x.inlineCode.join('\n').includes(t))r=x.inlineCode.join('\n');w(x.events||[])}})([].concat(...all)); assert(r,t); return r; }
const mkMapa=n=>{ const sc=mkScene(n); run(codeHas('[MAPA-INICIO]'),sc); return sc; };
const CAM=[0,1,2].map(i=>codeOf('Sis_Camara',i)).join(';\n'), CINE=[0,1].map(i=>codeOf('Sis_Cinematicas',i)).join(';\n');
const LIB=codeOf('Sis_Objetos',0), UI=codeAll('Sis_Inventario')+';\n'+CAM, EXP=[0,1,2,3].map(i=>codeOf('Sis_Expedicion',i)).join('\n'), CONT=codeOf('Sis_Contenedores',1);
const G=n=>globals.get(n);
const BASE=G('DatosGame').getChild('Config').getChild('Jugador').getChild('Base').toJSObject(), VA=BASE.VelocidadAndar; // numeros del diseno: las pruebas comparan proporciones
const inp=(k,v)=>G('Input').getChild(k).setNumber(v);
const HUB=()=>codeMarked('// Sis_Comercio')+';\n'+CONT; // como en el Santuario: el comercio pone sus fuentes y el selector comun las usa
function frame(sc, ...codes){ for(const c of codes) run(c,sc); const I=sc.lsInteraccion; G('Interaccion').getChild('Tipo').setString(I.best?I.best.t:''); I.best=null; inp('Inventario',0); inp('Atras',0); inp('Interactuar',0); }
const mouse=(sc,x,y,down)=>{sc.inputM.cx=x;sc.inputM.cy=y;sc.inputM.down=down;};
const rapidoCon=(sc,...b)=>{ inp('Correr',1); sc.inputM.down=true; frame(sc,...b); inp('Correr',0); sc.inputM.down=false; frame(sc,...b); }; // mover rapido: clic con la tecla de correr, donde este el raton
const dcho=(sc,x,y,...b)=>{ mouse(sc,x,y,false); sc.inputM.right=true; frame(sc,...b); sc.inputM.right=false; frame(sc,...b); }; // clic derecho: opciones del objeto
const AZAR={}; ['RobotGuardia','RobotAsalto','RobotEscopeta'].forEach(n=>{ const v=G('DatosGame').getChild('Enemigos').getChild(n).getChild('Combate').getChild('Arma').getChild('Azar'); AZAR[n]=v.toJSObject(); v.fromJSObject([]); }); const CONJ={}; ['RobotGuardia','RobotAsalto','RobotEscopeta','UnidadPesada'].forEach(n=>{ const v=G('DatosGame').getChild('Enemigos').getChild(n).getChild('Conjuntos'); CONJ[n]=v.toJSObject(); v.fromJSObject([]); }); // en las pruebas llevan siempre la de su Equipo; el azar se prueba aparte (UnidadPesada)
const C=40, CELDA=G('DatosGame').getChild('Config').getChild('Inventario').getChild('Celda'), CELDA0=CELDA.getAsNumber(); CELDA.setNumber(C); // las coordenadas de las pruebas estan en casillas de 40; la medida real se prueba en la fase 118

// ---------- Santuario ----------
// El Nivel 1 se sale directo y sin permiso (ADR-132); el candado de un nivel (Requiere) sigue existiendo y se prueba aqui poniendoselo
{ const DG=G('DatosGame').toJSObject(); assert(!DG.Mapas.Nivel1.Requiere&&!DG.Misiones.Mis_Nivel1.Requiere&&DG.Config.Expediciones.Salidas.includes('Nivel1'));
['Mapas','Misiones'].forEach(k=>G('DatosGame').getChild(k).getChild(k==='Mapas'?'Nivel1':'Mis_Nivel1').getChild('Requiere').fromJSObject(['Mejora_AccesoNivel1'])); G('DatosGame').getChild('Config').getChild('Expediciones').getChild('Salidas').fromJSObject(DG.Config.Expediciones.Salidas.filter(k=>k!=='Nivel1')); }
let hub=mkScene('Santuario');
run(LIB,hub); const L=hub.game.lsInv||globals; // lsInv lives on game
const PROGB=codeMarked('// Progresion (Sis_Objetos)'), MISB=codeMarked('// Misiones (Sis_Objetos)'), MTICK=codeMarked('// Misiones (Sis_Expedicion)'), MHUD=codeMarked('// Misiones en el HUD'); run(PROGB,hub); run(MISB,hub); run(codeMarked('// Modulos del Santuario (Sis_Objetos'),hub); run(codeMarked('// Centro de expediciones (Sis_Objetos'),hub); assert.equal(typeof hub.getGame().lsProgreso.version,'number'); assert.equal(typeof hub.getGame().lsModulos.version,'number');
const Lib=hub.getGame().lsInv; assert(Lib && Lib.version===47);
// fase 64: las pruebas viejas de vendedores usan el camino directo (sin Dialogo); el dialogo se prueba al final con DLG0
const REC0=G('DatosGame').getChild('Config').getChild('Saqueo').getChild('Recogida').getChild('Max').getAsNumber(); G('DatosGame').getChild('Config').getChild('Saqueo').getChild('Recogida').getChild('Max').setNumber(0);
const DLG0={}; ['Armero','Chatarrero','Encargado','Ingeniero','Mecanico'].forEach(k=>{ const v=G('DatosGame').getChild('Vendedores').getChild(k); DLG0[k]=v.getChild('Dialogo').toJSObject(); v.removeChild('Dialogo'); });
run(codeMarked('// Perfil v3 por defecto'),hub);
G('Partida').getChild('Sistema').getChild('Aplicable').setNumber(0);
run(codeMarked('// Aplica Partida.Carga'),hub);
const P=()=>G('Perfil').toJSObject();
// fase 228 (ADR-126): el Encargado da lo que falte para salir, una vez por expedicion aunque mueras
const falta=()=>Lib.kitFalta(G('Perfil')).map(o=>o.ItemId+':'+o.Cantidad).sort();
assert(!P().Equipo.Arma1.ItemId && P().Mochila.length===0,'perfil nuevo sin kit'); assert.equal(Lib.kitCumple(G('Perfil')),''); assert.deepEqual(falta(),['Arma_Pistola:1','ChalecoLigero:1','Cinta:2','MochilaPequena:1','Municion_9mm:36']);
assert(Lib.kitEntregar(G('Perfil')),'kit: entregado'); assert.equal(P().Equipo.Arma1.ItemId,'Arma_Pistola','kit: pistola'); assert.equal(P().Equipo.Torso.ItemId,'ChalecoLigero'); assert.equal(P().Equipo.Mochila.ItemId,'MochilaPequena','kit: mochila'); assert.equal(P().Mochila.find(e=>e.ItemId==='Municion_9mm').Cantidad,36,'kit: municion'); assert.equal(P().Mochila.find(e=>e.ItemId==='Cinta').Cantidad,2,'kit: curacion');
{ const M=G('Perfil').getChild('Mochila'), m0=M.toJSObject(), e=Lib.nueva('Chatarra',99999), u=e.uid; M.fromJSObject([]); assert(Lib.meter(M,e,'Mochila')>0); assert(M.toJSObject().some(q=>q.uid===u)&&e.uid!==u,'lo que no cabe es otro objeto: uid nuevo'); M.fromJSObject(m0); }
assert.equal(P().Kit.Entregas,1); assert.equal(Lib.kitCumple(G('Perfil')),'Tiene','con todo no se repite');
{ const PF=G('Perfil'), arma=P().Equipo.Arma1, eq=PF.getChild('Equipo'), al=PF.getChild('Alijo'); eq.getChild('Arma1').fromJSObject(Lib.equipoDe({}).Arma1); al.fromJSObject([Object.assign({},arma,{X:0,Y:0,Seccion:'Armas'})]);
  assert.equal(Lib.kitCumple(PF),'Tiene','lo guardado en el alijo cuenta'); al.fromJSObject([Object.assign({},arma,{Estado:{Cargador:0,Durabilidad:0},X:0,Y:0})]); if(Lib.dur(al.toJSObject()[0])) assert.deepEqual(falta(),['Arma_Pistola:1'],'un arma inutilizada no cuenta'); al.fromJSObject([]);
  assert.equal(Lib.kitCumple(PF),'Espera','dos veces sin salir, no'); assert(!Lib.kitEntregar(PF)); assert.equal(P().Kit.Entregas,1);
  PF.getChild('Estadisticas').getChild('Expediciones').add(1); assert.equal(Lib.kitCumple(PF),'','salir y morir ya vale para pedir otra vez'); PF.getChild('Estadisticas').getChild('Expediciones').setNumber(0);
  const mo=PF.getChild('Mochila'); const m0=mo.toJSObject();
  al.fromJSObject([Object.assign(Lib.nueva('Arma_Rifle',1),{X:0,Y:0})]); { const f=Lib.kitFalta(PF), cal=G('DatosGame').toJSObject().Armas.Rifle.Calibre; assert.deepEqual(f.map(o=>o.ItemId),[Lib.municionDe(cal)],'arma propia: solo sus balas'); }
  mo.fromJSObject(m0.map(e=>e.ItemId==='Cinta'?Object.assign({},e,{Cantidad:1}):e)); al.fromJSObject([]); eq.getChild('Arma1').fromJSObject(Lib.nueva('Arma_Pistola',1)); assert.deepEqual(falta(),['Cinta:1'],'solo la que falta');
  // el resto de pruebas parte del kit antiguo (pistola + 36 balas, sin mochila equipada ni vendas)
  eq.getChild('Mochila').fromJSObject(Lib.equipoDe({}).Mochila); eq.getChild('Torso').fromJSObject(Lib.equipoDe({}).Torso); mo.fromJSObject(m0.filter(e=>e.ItemId==='Municion_9mm').map(e=>{ assert.equal(e.Estado.Kit,1,'marcada'); delete e.Estado.Kit; return e; })); eq.getChild('Arma1').fromJSObject(Lib.nueva('Arma_Pistola',1)); }
G('Partida').getChild('Sistema').getChild('CargaHecha').setNumber(1);
// abrir con Tab
inp('Inventario',1); frame(hub,UI);
const est=hub.svars.get('EstadosGame');
assert.equal(est.getChild('UIAbierta').getAsNumber(),1); assert.equal(est.getChild('Pausa').getAsNumber(),0,'el inventario no pausa (ADR-111)'); assert.equal(hub.tm.scale,1,'el tiempo sigue');
frame(hub,UI); assert(hub.cam.z>2.5,'zoom acercandose');
// mochilas: sin mochila 4x3; equipada da su tamano; no se quita si lo de dentro no cabe (luego base 8x6 para el resto)
{ const IM=G('DatosGame').getChild('Config').getChild('Inventario').getChild('Mochila'), PM=G('Perfil').getChild('Mochila'), slot=[80+10*C+2*(2*C+14)+5,70+1*(2*C+26)+5]; /* Mochila: Pos {Col 2, Fila 1} */
  assert.deepEqual(Lib.grid('Mochila'),{w:4,h:3},'sin mochila 4x3');
  Lib.meter(PM,Lib.nueva('MochilaMediana',1),'Mochila'); hub.lsInvUI.sucio=true; frame(hub,UI);
  const mm=P().Mochila.find(e=>e.ItemId==='MochilaMediana'); mouse(hub,40+mm.X*C+5,200+mm.Y*C+5,true); frame(hub,UI); mouse(hub,...slot,true); frame(hub,UI); mouse(hub,...slot,false); frame(hub,UI);
  assert.equal(P().Equipo.Mochila.ItemId,'MochilaMediana','mochila al hueco'); assert.deepEqual(Lib.grid('Mochila'),{w:6,h:5},'mochila equipada 6x5');
  const ch=Lib.nueva('Chatarra',1); ch.X=5; ch.Y=4; PM.fromJSObject(P().Mochila.concat([ch])); hub.lsInvUI.sucio=true;
  mouse(hub,...slot,true); frame(hub,UI); mouse(hub,600,650,false); frame(hub,UI);
  assert.equal(P().Equipo.Mochila.ItemId,'MochilaMediana','no se quita: no cabe'); assert(/Vacia la mochila/.test(hub.lsAviso.texto),'aviso mochila');
  PM.fromJSObject(P().Mochila.filter(e=>e.uid!==ch.uid)); hub.lsInvUI.sucio=true;
  mouse(hub,...slot,true); frame(hub,UI); assert.equal(P().Equipo.Mochila.ItemId,'','ahora si se levanta'); mouse(hub,600,650,false); frame(hub,UI);
  assert.equal(P().Equipo.Mochila.ItemId,'MochilaMediana','soltar fuera en el Santuario = vuelve');
  G('Perfil').getChild('Equipo').getChild('Mochila').fromJSObject(Lib.vacio()); IM.getChild('Ancho').setNumber(8); IM.getChild('Alto').setNumber(6); hub.lsAviso=null; hub.lsInvUI.sucio=true; frame(hub,UI); }
// arrastrar pistola del hueco Arma1 (40,70) al alijo celda (0,0): alijo x = 1280-40-400 = 840, y=70
mouse(hub,60,80,true); frame(hub,UI); assert.equal(P().Equipo.Arma1.ItemId,'','pistola levantada');
mouse(hub,840+10,70+10,true); frame(hub,UI); mouse(hub,850,80,false); frame(hub,UI);
assert.equal(P().Alijo.length,1); assert.deepEqual([P().Alijo[0].ItemId,P().Alijo[0].X,P().Alijo[0].Y],['Arma_Pistola',0,0]);
// soltar encima de la pistola un objeto que no cabe -> vuelve a su sitio (municion desde mochila: mochila y = 70+2C+50 = 200)
mouse(hub,45,205,true); frame(hub,UI); mouse(hub,845,75,true); frame(hub,UI); mouse(hub,845,75,false); frame(hub,UI);
assert.equal(P().Mochila.length,1,'municion devuelta'); assert.equal(P().Mochila[0].X,0);
// municion al alijo en celda libre (3,0) y luego otra pila encima = se apila
mouse(hub,45,205,true); frame(hub,UI); mouse(hub,840+3*C+5,75,true); frame(hub,UI); mouse(hub,840+3*C+5,75,false); frame(hub,UI);
assert.equal(P().Mochila.length,0); const am=P().Alijo.find(e=>e.ItemId==='Municion_9mm'); assert.deepEqual([am.X,am.Y,am.Cantidad],[3,0,36]);
Lib.meter(G('Perfil').getChild('Mochila'), Lib.nueva('Municion_9mm',30), 'Mochila'); hub.lsInvUI.sucio=true;
mouse(hub,45,205,true); frame(hub,UI); mouse(hub,840+3*C+5,75,true); frame(hub,UI); mouse(hub,840+3*C+5,75,false); frame(hub,UI);
assert.equal(P().Alijo.find(e=>e.ItemId==='Municion_9mm').Cantidad,60,'apilado hasta MaxPila'); assert.equal(P().Mochila[0].Cantidad,6,'resto vuelve');
// pistola de vuelta al hueco Arma2 (x = 52+5C = 252)
mouse(hub,845,75,true); frame(hub,UI); mouse(hub,260,80,true); frame(hub,UI); mouse(hub,260,80,false); frame(hub,UI);
assert.equal(P().Equipo.Arma2.ItemId,'Arma_Pistola'); 
// un no-arma al hueco de arma -> rechazado
mouse(hub,45,205,true); frame(hub,UI); mouse(hub,60,80,true); frame(hub,UI); mouse(hub,60,80,false); frame(hub,UI);
assert.equal(P().Equipo.Arma1.ItemId,''); assert.equal(P().Mochila.length,1);
// soltar fuera en el Santuario = cancelar
mouse(hub,45,205,true); frame(hub,UI); mouse(hub,600,650,false); frame(hub,UI); assert.equal(P().Mochila.length,1);
// (cerrar y abrir la caja de prueba del Santuario; el perfil se restaura despues para no alterar la prueba de expedicion)
const snap=G('Perfil').toJSObject();
inp('Atras',1); frame(hub,CONT,UI); frame(hub,CONT,UI);
const cp=hub.createObject('Contenedor'); cp.getVariables().get('Tipo').setString('Prueba'); cp.setPosition(520,400);
frame(hub,CONT,UI); assert(hub.lsInteraccion.props.some(x=>x.startsWith('Contenedor:')),'prompt caja');
inp('Interactuar',1); frame(hub,CONT,UI);
assert(hub.lsInvUI.abierto && hub.lsInvUI.otroTitulo==='Caja de prueba','abre la caja de prueba'); assert(!hub.lsInvUI.saqueo && hub.svars.get('EstadosGame').getChild('Pausa').getAsNumber()===0 && hub.tm.scale===1,'Santuario: panel normal, tampoco pausa');
const cajaV=G('Perfil').getChild('Contenedores').getChild('Prueba_520_400').getChild('Contenido'); assert.equal(G('Perfil').getChild('Contenedores').getChild('Prueba_520_400').getChild('Tipo').getAsString(),'Prueba','caja del Santuario en el perfil'); const n0=cajaV.toJSObject().length; assert(n0>0,'loot generado');
assert(!G('Perfil').getChild('Contenedores').getChild('Prueba_520_400').getChild('Contenido').toJSObject().some(e=>e.Busqueda),'Santuario: todo descubierto, sin busqueda');
// clic derecho sobre el primer objeto de la caja (panel derecho 8x8: x=1280-40-320=920) -> mochila
const primero=cajaV.toJSObject()[0]; const mochilaAntes=Lib.contar(G('Perfil').getChild('Mochila'),()=>true);
hub.inputM.cx=920+primero.X*C+5; hub.inputM.cy=70+primero.Y*C+5; rapidoCon(hub,CONT,UI);
assert(cajaV.toJSObject().length<n0 || Lib.armaId(primero),'sale de la caja'); 
// Esc cierra; UIAbierta se libera al fotograma siguiente; se pide guardado
inp('Atras',1); frame(hub,UI);
assert.equal(est.getChild('Pausa').getAsNumber(),0); assert.equal(hub.tm.scale,1); assert.equal(est.getChild('UIAbierta').getAsNumber(),1);
assert.equal(hub.svars.get('Guardado').getChild('Pedir').getAsNumber(),1);
frame(hub,UI); assert.equal(est.getChild('UIAbierta').getAsNumber(),0);
// guardar y volver a cargar: la caja del Santuario conserva su contenido y posiciones; un tipo borrado se descarta
{ const guardado=G('Perfil').toJSObject(); guardado.Contenedores.Viejo={Tipo:'NoExiste',Contenido:[]}; guardado.Alijo.push({uid:'v1',ItemId:'Venda',Cantidad:2,X:9,Y:11,Estado:{Cargador:0}}); guardado.Equipo.Torso=Lib.nueva('ChasisReforzado',1); guardado.Equipo.Cabeza=Lib.nueva('ServosCarga',1); delete guardado.Equipo.Piernas;
  const cajaAntes=JSON.stringify(cajaV.toJSObject());
  run(codeMarked('// Perfil v3 por defecto'),hub); assert.deepEqual(P().Contenedores,{},'defecto vacio');
  G('Partida').getChild('Carga').fromJSObject(guardado); G('Partida').getChild('Sistema').getChild('Aplicable').setNumber(1); G('Partida').getChild('Sistema').getChild('VersionLeida').setNumber(3);
  run(codeMarked('// Aplica Partida.Carga'),hub);
  assert.equal(JSON.stringify(P().Contenedores.Prueba_520_400.Contenido),cajaAntes,'caja recargada igual'); assert(!P().Contenedores.Viejo,'tipo borrado descartado');
  assert.equal(P().Alijo.find(e=>e.uid==='v1').ItemId,'Cinta','Venda guardada -> Cinta'); G('Perfil').getChild('Alijo').fromJSObject(P().Alijo.filter(e=>e.uid!=='v1')); guardado.Alijo.pop();
  assert(P().Alijo.some(e=>e.ItemId==='ServosCarga'),'pieza en hueco ajeno: no se pierde, va al alijo'); G('Perfil').getChild('Alijo').fromJSObject(P().Alijo.filter(e=>e.ItemId!=='ServosCarga')); assert.deepEqual(P().Alijo,guardado.Alijo,'alijo recargado igual'); assert.equal(P().Equipo.Torso.ItemId,'ChasisReforzado','pieza guardada'); assert.equal(P().Equipo.Cabeza.ItemId,'','pieza en hueco ajeno descartada'); assert.equal(P().Equipo.Piernas.ItemId,'','hueco nuevo en guardado viejo');
  assert.deepEqual([P().Equipo.Arma1,P().Equipo.Arma2],[guardado.Equipo.Arma1,guardado.Equipo.Arma2],'huecos de arma recargados igual'); G('Perfil').getChild('Equipo').getChild('Torso').fromJSObject(Lib.vacio()); assert.deepEqual(P().Mochila,guardado.Mochila,'mochila recargada igual');
  // reabrir la caja ya registrada no vuelve a tirar botin
  frame(hub,CONT,UI); inp('Interactuar',1); frame(hub,CONT,UI); assert.equal(JSON.stringify(G('Perfil').getChild('Contenedores').getChild('Prueba_520_400').getChild('Contenido').toJSObject()),cajaAntes,'sin re-tirar');
  inp('Atras',1); frame(hub,UI); frame(hub,UI); }
for(let i=0;i<60;i++) frame(hub,UI); assert.equal(hub.cam.z,2.5,'zoom restaurado');
assert(hub.getObjects('UI_Inv_Icono').length===0 && hub.getObjects('UI_Inv_Texto').length===0, 'UI limpia');
// ---------- Comercio (vendedores) ----------
{ const COM=HUB(); const cr=()=>G('Perfil').getChild('Creditos').getAsNumber();
  const VD=G('DatosGame').getChild('Vendedores').getChild('Mecanico').toJSObject();
  hub.getObjects('Contenedor').forEach(o=>o.deleteFromScene());
  G('Perfil').getChild('Mochila').fromJSObject([]); G('Perfil').getChild('Alijo').fromJSObject([]); G('Perfil').getChild('Creditos').setNumber(100);
  Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Chatarra',3),'Alijo'); Lib.meter(G('Perfil').getChild('Mochila'),Lib.nueva('DiscoDatos',1),'Mochila');
  const v=hub.createObject('Vendedor'); v.getVariables().get('Id').setString('Mecanico'); v.setPosition(530,400);
  hub.lsInteraccion.props=[]; frame(hub,COM,UI); assert.equal(v.color,undefined,'con dibujo propio no se tine'); assert(hub.lsInteraccion.props.some(x=>x.startsWith('Comerciar:')&&x.includes('Mecanico')),'prompt comerciar');
  inp('Interactuar',1); frame(hub,COM,UI); frame(hub,COM,UI);
  const U=hub.lsInvUI; assert(U.abierto && U.tienda==='Mecanico' && U.otroTipo.w===VD.Ancho,'abre la tienda');
  const stock=()=>hub.svars.get('Tienda').getChild('Stock').toJSObject(); assert(stock().length>0 && stock().length<VD.Vende.length,'abre solo la primera categoria');
  const TX=1280-40-VD.Ancho*C, at=id=>{const e=stock().find(e=>e.ItemId===id); return [TX+e.X*C+5,70+e.Y*C+5];};
  const der=(x,y)=>{ hub.inputM.cx=x; hub.inputM.cy=y; rapidoCon(hub,COM,UI); };
  // Trato (fases 83 y 87): casillas Comprar y Vender; clic derecho pone en ellas; no se paga ni se cobra hasta «Hacer trato»; categorias = pestañas
  const ZY=70+VD.Alto*C+60, ZH=Math.max(3,Math.min(6,Math.floor((720-ZY-110)/C))), ZC=[1280-40-6*C,ZY], ZV=[ZC[0]-8-6*C,ZY], BTN=[ZC[0]+6*C-150+5,ZY+ZH*C+16+5], LC=()=>U.trato.compra, LV=()=>U.trato.venta, L=()=>LC().concat(LV());
  const aviso=()=>hub.lsAviso&&hub.lsAviso.texto; const click=(x,y)=>{ hub.inputM.cx=x; hub.inputM.cy=y; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI); }; const hacerTrato=()=>click(...BTN);
  const enZ=f=>{ const e=L().find(f), z=e.Tienda?ZC:ZV; return [z[0]+e.X*C+5,z[1]+e.Y*C+5]; }, textos=()=>hub.getObjects('UI_Inv_Texto').map(t=>t.text);
  const tab=cat=>{ const k=U.pestT.find(k=>k.cat===cat); click(k.x+5,k.y+5); }, tipos=()=>stock().map(e=>Lib.def(e.ItemId).Tipo);
  assert(U.trato && L().length===0,'casilla vacia'); assert.deepEqual(U.cats.map(k=>k.cat),['Equipo','Reparacion','Materiales'],'categorias del Mecanico en orden'); assert.equal(U.catT,'Equipo','abre en la primera');
  assert(stock().length>0 && tipos().every(t=>['pieza','complemento','mochila'].includes(t)),'solo equipo'); assert.deepEqual(hub.getGame().lsComercio.categorias('Armero').map(k=>k.cat),['Armas','Municion','Accesorios']); { const X=hub.getGame().lsExpediciones, n=t=>VD.Vende.filter(o=>Lib.def(o.ItemId).Rareza<=t).length; assert.equal(X.tope(),2,'con el Nivel 0 las tiendas llegan al azul (ADR-099)'); assert(n(2)<VD.Vende.length); assert.equal(hub.getGame().lsComercio.stock('Mecanico').length,n(2),'sin categoria = todo lo que cabe en el tope');
    const PF=G('Perfil'); PF.getChild('Mapas').getChild('Nivel1').setNumber(2); PF.getChild('Progreso').getChild('Mejoras').getChild('Mejora_AccesoNivel1').setNumber(1); assert.equal(X.tope(),3,'con el Nivel 1 abierto, morado'); assert.equal(hub.getGame().lsComercio.stock('Mecanico').length,VD.Vende.length);
    PF.getChild('Progreso').getChild('Mejoras').removeChild('Mejora_AccesoNivel1'); PF.getChild('Mapas').removeChild('Nivel1'); G('DatosGame').getChild('Mapas').getChild('Nivel0').getChild('Ajustes').getChild('RarezaMax').setNumber(5); hub.getGame().lsDatos.limpiar(); } // el resto de la prueba, con todo a la venta
  tab('Reparacion'); assert.equal(U.catT,'Reparacion'); assert(stock().length>0 && tipos().every(t=>t==='reparacion'),'solo reparacion'); assert(stock().some(e=>e.ItemId==='KitReparacion'));
  der(...at('KitReparacion')); assert.equal(LC().length,1,'kit en la casilla Comprar'); assert.equal(LV().length,0); assert(L()[0].Tienda,'es una compra'); assert(textos().some(t=>/^-40/.test(t)),'se ve lo que pagas al momento: '+textos().join('|')); assert.equal(cr(),100,'sin pagar todavia'); assert.equal(Lib.contar(G('Perfil').getChild('Alijo'),e=>e.ItemId==='Chatarra'),3,'material intacto'); assert(!P().Mochila.some(e=>e.ItemId==='KitReparacion'));
  hacerTrato(); assert.equal(cr(),60,'paga 40'); assert.equal(Lib.contar(G('Perfil').getChild('Alijo'),e=>e.ItemId==='Chatarra'),0,'gasta 3 chatarra');
  assert(P().Mochila.some(e=>e.ItemId==='KitReparacion' && !e.Tienda),'kit en la mochila'); assert.equal(U.catT,'Reparacion','sigue en su pestaña'); assert(stock().some(e=>e.ItemId==='KitReparacion'),'el stock no cambia'); assert.equal(L().length,0,'casilla vacia tras el trato'); assert(/Trato hecho/.test(aviso()));
  // sin material no compra y no cambia nada; clic derecho sobre la casilla la quita
  tab('Equipo'); der(...at('PlacaTitanio')); hacerTrato(); assert.equal(cr(),60); assert(/falta/.test(aviso())); assert(!P().Mochila.some(e=>e.ItemId==='PlacaTitanio')); assert.equal(L().length,1,'sigue en la casilla');
  der(...enZ(()=>true)); assert.equal(L().length,0,'clic derecho la quita');
  // vender arrastrando a su panel: sale de la mochila a la casilla (protegido), el valor se ve al momento y se cobra al hacer el trato
  const enM=id=>{const e=P().Mochila.find(e=>e.ItemId===id); return [40+e.X*C+5,200+e.Y*C+5];};
  const arr=(a,b)=>{ mouse(hub,a[0],a[1],true); frame(hub,COM,UI); mouse(hub,b[0],b[1],true); frame(hub,COM,UI); mouse(hub,b[0],b[1],false); frame(hub,COM,UI); };
  const val=Math.floor(35*VD.FactorCompra);
  // lo comprado no se vende hasta extraerlo (fase 146)
  assert(Lib.comprado(P().Mochila.find(e=>e.ItemId==='KitReparacion'))); arr(enM('KitReparacion'),[1280-40-VD.Ancho*C+C*7+5,70+C*5+5]); assert.equal(L().length,0); assert(/Comprado/.test(aviso()),aviso()); assert(textos().includes('no $'),'se ve la marca'); { const M=G('Perfil').getChild('Mochila'), l=M.toJSObject(); l.forEach(Lib.limpiaMarca); M.fromJSObject(l); hub.lsInvUI.sucio=true; }
  arr(enM('KitReparacion'),[1280-40-VD.Ancho*C+C*7+5,70+C*5+5]); assert.equal(LV().length,1,'kit en la casilla Vender'); assert(textos().some(t=>/Cobras/.test(t)&&t.includes(String(val))),'el total sale en el mismo fotograma: '+textos().join('|')); assert.equal(LC().length,0); assert(!L()[0].Tienda,'es una venta'); assert(textos().includes('+'+val),'se ve lo que cobras al momento: '+textos().join('|')); assert(!P().Mochila.some(e=>e.ItemId==='KitReparacion'),'protegido: ya no esta en la mochila'); assert.equal(cr(),60,'no cobra aun');
  hacerTrato(); assert.equal(cr(),60+val,'vende el kit'); assert.equal(L().length,0);
  arr(enM('DiscoDatos'),[1280-40-VD.Ancho*C+5,70+5]); assert(/No compra/.test(aviso())); assert(P().Mochila.some(e=>e.ItemId==='DiscoDatos'),'no lo quiere: vuelve'); assert.equal(L().length,0);
  // lo de la tienda no se suelta en la mochila (el trato es el unico camino)
  tab('Reparacion'); arr(at('KitReparacion'),[40+6*C+5,200+3*C+5]); assert(!P().Mochila.some(e=>e.ItemId==='KitReparacion') && L().length===0,'sin compra directa');
  // compra y venta juntas en la misma casilla, y atomico: venta + compra imposible = no cambia nada
  Lib.meter(G('Perfil').getChild('Mochila'),Lib.nueva('KitReparacion',1),'Mochila'); const c1=cr(); der(...enM('KitReparacion')); assert.equal(L().length,1); tab('Equipo'); der(...at('PlacaTitanio')); assert.equal(L().length,2,'una venta y una compra a la vez'); assert(LC().length===1&&LV().length===1,'cada una en su casilla'); hacerTrato();
  assert.equal(cr(),c1,'creditos sin cambio'); assert.equal(L().length,2,'todo sigue en la casilla'); der(...enZ(e=>e.Tienda)); der(...enZ(e=>!e.Tienda)); assert.equal(L().length,0,'clic derecho: la compra se descarta y la venta vuelve'); assert(P().Mochila.some(e=>e.ItemId==='KitReparacion'));
  // cerrar sin trato devuelve lo puesto a vender
  der(...enM('KitReparacion')); assert.equal(L().length,1); assert(!P().Mochila.some(e=>e.ItemId==='KitReparacion'));
  inp('Atras',1); frame(hub,COM,UI); frame(hub,COM,UI); assert(!U.abierto,'cierra'); assert(P().Mochila.some(e=>e.ItemId==='KitReparacion'),'cerrar devuelve lo apartado'); assert.equal(cr(),c1);
  hub.lsInteraccion.props=[]; frame(hub,COM,UI); frame(hub,COM,UI); G('Interaccion').getChild('Tipo').setString('Comerciar'); inp('Interactuar',1); frame(hub,COM,UI); frame(hub,COM,UI); for(let i=0;i<3&&!U.abierto;i++) frame(hub,COM,UI); assert(U.abierto && U.tienda==='Mecanico','reabre'); assert.equal(U.catT,'Equipo');
  // sin sitio en la mochila: el trato se deshace entero (dinero, material y objetos). Aqui sin equipar solo: eso se prueba en la fase 246
  G('ConfigGame').getChild('Juego').getChild('EquiparSolo').setNumber(0);
  const mochilaLlena=()=>{ const m=G('Perfil').getChild('Mochila'); m.fromJSObject([]); for(let i=0;i<60;i++) if(Lib.meter(m,Lib.nueva('ServosCarga',1),'Mochila')>0) break; };
  Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Componentes',1),'Alijo'); const alijoSin=JSON.stringify(P().Alijo); Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Chatarra',5),'Alijo'); const c0=cr(); const alijo0=JSON.stringify(P().Alijo);
  mochilaLlena(); const mochila0=JSON.stringify(P().Mochila); der(...at('ServosCarga')); hacerTrato(); assert(/cabe/.test(aviso()),aviso()); assert.equal(cr(),c0,'sin cambio de creditos'); assert.equal(JSON.stringify(P().Alijo),alijo0,'alijo igual'); assert.equal(JSON.stringify(P().Mochila),mochila0,'mochila igual'); assert.equal(L().length,1,'sigue en la casilla'); der(...enZ(()=>true)); G('Perfil').getChild('Alijo').fromJSObject(JSON.parse(alijoSin));
  // comprar arrastrando a la casilla (creditos + materiales) y entrar a la mochila
  G('Perfil').getChild('Mochila').fromJSObject([]); Lib.meter(G('Perfil').getChild('Mochila'),Lib.nueva('Chatarra',5),'Mochila');
  arr(at('ServosCarga'),[ZC[0]+5,ZC[1]+5]); assert.equal(L().length,1); hacerTrato(); assert.equal(cr(),c0-30); const sv=P().Mochila.find(e=>e.ItemId==='ServosCarga'); assert(sv && !sv.Tienda,'servos comprados'); G('ConfigGame').getChild('Juego').getChild('EquiparSolo').setNumber(1);
  assert.equal(Lib.contar(G('Perfil').getChild('Mochila'),e=>e.ItemId==='Chatarra'),1,'chatarra de la mochila');
  assert.equal(new Set(P().Mochila.map(e=>e.uid)).size,P().Mochila.length,'uids unicos');
  // un trato vacio no hace nada
  hacerTrato(); assert(/nada/.test(aviso()),aviso());
  // comprar arma al hueco de equipo ocupado: no (sin intercambio)
  inp('Atras',1); frame(hub,COM,UI); frame(hub,COM,UI); assert(!U.abierto && !U.tienda,'cierra la tienda');
  v.deleteFromScene(); }
// ---------- Progresion (B5) -> Modulos (S4, ADR-032): el Ingeniero abre la lista de modulos; lsProgreso es la fachada ----------
{ const COM=HUB(); const cr=()=>G('Perfil').getChild('Creditos').getAsNumber(), M=()=>P().Progreso.Mejoras, MO=()=>P().Santuario.Modulos, LM=hub.getGame().lsModulos, PG=hub.getGame().lsProgreso, St=null;
  assert.deepEqual(M(),{}); assert.deepEqual(MO(),{}); assert.deepEqual(Lib.grid('Alijo'),{w:10,h:12});
  G('Perfil').getChild('Mochila').fromJSObject([]); G('Perfil').getChild('Alijo').fromJSObject([]); G('Perfil').getChild('Creditos').setNumber(1000);
  Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Componentes',5),'Alijo');
  const ing=hub.createObject('Vendedor'); ing.getVariables().get('Id').setString('Ingeniero'); ing.setPosition(530,400);
  hub.lsAviso=null; hub.lsInteraccion.props=[]; frame(hub,COM,UI); inp('Interactuar',1); frame(hub,COM,UI); frame(hub,COM,UI);
  const U=hub.lsInvUI; assert(U.abierto && U.menu && U.menu.tipo==='modulos' && !U.tienda,'el Ingeniero abre la lista de modulos');
  { const Q=G('DatosGame').getChild('Modulos').toJSObject(); assert.deepEqual(LM.ids(),Object.keys(Q).sort((a,b)=>Q[a].Orden-Q[b].Orden)); }
  const boton=id=>{ const q=()=>U.botones.find(b=>b.fila&&b.fila.id===id); for(let n=0;!q()&&n<4;n++){ U.pag=n; U.sucio=true; frame(hub,COM,UI); } return q(); }, click=id=>{ const b=boton(id); hub.inputM.cx=b.x+5; hub.inputM.cy=b.y+5; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI); };
  assert(boton('Almacen').ok && /Almacen central/.test(boton('Almacen').fila.titulo) && /0\/2/.test(boton('Almacen').fila.titulo));
  click('Almacen'); assert.equal(cr(),880,'paga 120'); assert.equal(MO().Almacen.Nivel,1); assert.equal(P().Mochila.length,0,'el modulo no va a la mochila');
  assert.deepEqual(Lib.grid('Alijo'),{w:10,h:14},'+2 filas'); assert(/Modulo instalado: Almacen central 1/.test(hub.lsAviso.texto),hub.lsAviso.texto);
  click('Almacen'); assert.equal(cr(),630); assert.equal(Lib.grid('Alijo').h,15,'tope +3 filas'); assert.equal(Lib.contar(G('Perfil').getChild('Alijo'),e=>e.ItemId==='Componentes'),2,'gasta 3 componentes');
  assert(!boton('Almacen').ok && boton('Almacen').fila.hacer===null,'nivel maximo: sin boton'); click('Almacen'); assert.equal(cr(),630); assert.equal(MO().Almacen.Nivel,2,'no pasa del maximo');
  G('Perfil').getChild('Creditos').setNumber(10); click('Comunicaciones'); assert(!MO().Comunicaciones && cr()===10,'sin dinero no compra'); G('Perfil').getChild('Creditos').setNumber(1000);
  // requisito de nivel (Modulo:Nivel) bloquea
  LM.est().Reactor.Niveles[0].Requiere=['Armeria:1']; U.sucio=true; frame(hub,COM,UI); assert(!boton('Reactor').ok && /Requiere Armeria 1/.test(boton('Reactor').fila.lineas[1]) && LM.comprar('Reactor')===false,'bloqueado por Armeria 1'); LM.est().Reactor.Niveles[0].Requiere=[]; U.sucio=true; frame(hub,COM,UI);
  const CO=hub.getGame().lsComercio, precio=(v,id)=>CO.stock(v).find(e=>e.ItemId===id).Tienda.Precio;
  assert.equal(precio('Armero','Arma_Pistola'),80); click('Comunicaciones'); assert.equal(precio('Armero','Arma_Pistola'),72,'-10%'); assert.equal(PG.tiene('Mejora_Descuento'),true,'fachada: la mejora antigua cuenta como puesta');
  const arm=()=>CO.stock('Armero').map(e=>e.ItemId); assert(!arm().includes('Arma_SB24'),'SB24 sin licencia'); click('Armeria'); assert(arm().includes('Arma_SB24'),'Armeria 1 = licencia -> SB24');
  G('Perfil').getChild('Creditos').setNumber(5000); Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Componentes',20),'Alijo'); Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Chatarra',5),'Alijo'); assert.deepEqual(Lib.gridAlijo('Armas'),{w:8,h:6},'Armeria 1: +5 celdas = +1 fila'); click('DepMunicion'); click('DepMunicion'); assert.deepEqual(Lib.gridAlijo('Municion'),{w:6,h:6},'+10 celdas = +2 filas'); assert.deepEqual(Lib.gridAlijo('General'),Lib.grid('Alijo'),'General = el alijo de siempre (+ filas de Almacen)');
  // Reactor: llega a lsStats (capa de modulos) y no cambia nada mas
  const R=G('Perfil'); assert.deepEqual(LM.stats(),{Suma:{},Mult:{}}); click('Reactor'); assert.deepEqual(LM.stats(),{Suma:{EnergiaMax:20,EnergiaRegen:4},Mult:{}}); assert.deepEqual(LM.stats(),LM.stats(),'proveedor puro (sin estado)');
  click('Comunicaciones'); click('Comunicaciones'); assert.equal(MO().Comunicaciones.Nivel,3); assert.equal(PG.extraccionRapida(),0.25); assert.equal(PG.tiene('Mejora_AccesoNivel1'),true,'Comunicaciones 3 abre el Nivel 1'); assert.equal(PG.tiene('Comunicaciones:3'),true); assert.equal(PG.tiene('Comunicaciones:4'),false);
  inp('Atras',1); frame(hub,COM,UI); frame(hub,COM,UI); assert(!U.abierto);
  // guardar/cargar: modulos y fila extra del alijo se conservan; una partida vieja (sin Santuario) no pierde el objeto de la fila extra
  G('Perfil').getChild('Alijo').fromJSObject([...P().Alijo,Object.assign(Lib.nueva('KitReparacion',1),{X:0,Y:14})]);
  const g0=G('Perfil').toJSObject(), carga=d=>{ G('Partida').getChild('Carga').fromJSObject(d); G('Partida').getChild('Sistema').getChild('Aplicable').setNumber(1); G('Partida').getChild('Sistema').getChild('VersionLeida').setNumber(3); run(codeMarked('// Aplica Partida.Carga'),hub); };
  const antes=JSON.stringify(MO()); G('Perfil').getChild('Santuario').getChild('Modulos').fromJSObject({}); carga(g0);
  assert.equal(JSON.stringify(MO()),antes,'modulos recargados'); assert(P().Alijo.some(e=>e.ItemId==='KitReparacion'&&e.Y===14),'fila extra: el objeto sigue en su sitio'); assert.equal(P().Excedente.length,0);
  const malo=JSON.parse(JSON.stringify(g0)); malo.Santuario.Modulos={Almacen:{Nivel:99},Fantasma:{Nivel:1},Reactor:{Nivel:'x'}}; carga(malo); assert.deepEqual(MO(),{Almacen:{Nivel:2}},'tolerante: tope, ids que ya no existen y basura');
  const viejo=JSON.parse(JSON.stringify(g0)); delete viejo.Progreso; delete viejo.Santuario; carga(viejo); assert.deepEqual(M(),{}); assert.deepEqual(MO(),{},'partida vieja: sin modulos');
  assert(P().Alijo.concat(P().Excedente).some(e=>e.ItemId==='KitReparacion'),'nada se pierde si el alijo vuelve a 12 filas'); assert(P().Alijo.every(e=>e.Y<12));
  // Equivalencia (D1, riesgo de doble conteo): un perfil con las 6 mejoras antiguas y sin modulos da los MISMOS efectos que antes
  const IT=G('DatosGame').getChild('Items'), viejoValor=(k,tope)=>Math.min(tope,['Mejora_AccesoNivel1','Mejora_Alijo1','Mejora_Alijo2','Mejora_Descuento','Mejora_Extractor','Mejora_LicenciaArmero'].reduce((s,id)=>s+((IT.getChild(id).toJSObject().Efecto||{})[k]||0),0));
  G('Perfil').getChild('Santuario').getChild('Modulos').fromJSObject({}); G('Perfil').getChild('Alijo').fromJSObject([]); G('Perfil').getChild('Excedente').fromJSObject([]);
  ['Mejora_AccesoNivel1','Mejora_Alijo1','Mejora_Alijo2','Mejora_Descuento','Mejora_Extractor','Mejora_LicenciaArmero'].forEach(id=>G('Perfil').getChild('Progreso').getChild('Mejoras').getChild(id).setNumber(1));
  assert.equal(PG.filasAlijo(),viejoValor('AlijoFilas',3)); assert(Math.abs(PG.descuento()-viejoValor('Descuento',0.5)-0.05)<1e-9,'el permiso viejo del Nivel 1 da ahora 5 % de descuento (ADR-132)'); assert.equal(PG.extraccionRapida(),viejoValor('ExtraccionRapida',0.5));
  assert.deepEqual(['Almacen','Armeria','Comunicaciones'].map(i=>LM.nivel(i)),[2,1,3],'cada mejora cuenta una sola vez');
  ['Mejora_AccesoNivel1','Mejora_Alijo1','Mejora_Alijo2','Mejora_Descuento','Mejora_Extractor','Mejora_LicenciaArmero'].forEach(id=>assert(PG.tiene(id),id)); assert.deepEqual(PG.faltan('Nivel1'),[]);
  assert.deepEqual(LM.stats(),{Suma:{},Mult:{}},'las mejoras antiguas no tocan los stats'); assert.deepEqual(MO(),{},'no se escribe nada: idempotente');
  G('Perfil').getChild('Alijo').fromJSObject([]); G('Perfil').getChild('Excedente').fromJSObject([]); G('Perfil').getChild('Progreso').getChild('Mejoras').fromJSObject({}); G('Perfil').getChild('Santuario').getChild('Modulos').fromJSObject({}); ing.deleteFromScene(); }
// ---------- Misiones (B6): el Encargado del Santuario ----------
G('DatosGame').getChild('Vendedores').getChild('Encargado').getChild('Misiones').fromJSObject(['Mis_Limpieza','Mis_Chatarra','Mis_Nivel1']); // las pruebas cuentan con estas tres; las demas se comprueban por datos (val/datos.py) y con Mis_T
{ const COM=HUB(), MI=hub.getGame().lsMisiones; assert.equal(typeof MI.version,'number');
  const Pm=()=>P().Misiones, cr=()=>G('Perfil').getChild('Creditos').getAsNumber(), av=()=>hub.lsAviso&&hub.lsAviso.texto;
  G('Perfil').getChild('Mochila').fromJSObject([]); G('Perfil').getChild('Alijo').fromJSObject([]); G('Perfil').getChild('Creditos').setNumber(0);
  assert.deepEqual(Pm(),{Activas:{},Hechas:{}}); assert.deepEqual(MI.libres('Encargado'),['Mis_Limpieza','Mis_Chatarra'],'Mis_Nivel1 pide el Permiso del Nivel 1');
  const npc=hub.createObject('Vendedor'); npc.getVariables().get('Id').setString('Encargado'); npc.setPosition(530,400);
  const hablar=()=>{ hub.lsAviso=null; MI.hablar(hub,'Encargado'); }; // atajo sin interfaz; la lista se prueba abajo
  hub.lsAviso=null; hub.lsInteraccion.props=[]; frame(hub,COM,UI); assert(hub.lsInteraccion.props.some(x=>x.startsWith('Comerciar:')&&x.includes('Hablar con')&&x.includes('Encargado')),'prompt hablar');
  hablar(); assert(/Encargo aceptado: Limpiar el Nivel 0/.test(av()),av()); assert.deepEqual(Object.keys(Pm().Activas),['Mis_Limpieza']);
  hablar(); assert.deepEqual(Object.keys(Pm().Activas).sort(),['Mis_Chatarra','Mis_Limpieza']);
  hablar(); assert(/Sigue con tus encargos/.test(av()),'nada nuevo que aceptar'); assert.equal(Object.keys(Pm().Activas).length,2);
  { // ADR-133: el vendedor saluda y mira al acercarte, y de lejos descansa y trabaja a ratos; sin dibujo propio, el robot tenido
    const sc=hub, pl=sc.getObjects('Player')[0], x0=pl.x, y0=pl.y; sc.lsVendedores=false; pl.setPosition(npc.x-40,npc.y); frame(sc,COM,UI); assert.equal(npc.getAnimationName(),'Encargado_Saluda'); assert(npc.isFlippedX(),'te mira');
    for(let i=0;i<120;i++) frame(sc,COM,UI); assert.equal(npc.getAnimationName(),'Encargado_Quieto','deja de saludar'); pl.setPosition(npc.x+900,npc.y); const v=new Set(); for(let i=0;i<500;i++){ frame(sc,COM,UI); v.add(npc.getAnimationName()); } assert.deepEqual([...v].sort(),['Encargado_Quieto','Encargado_Trabaja']); pl.setPosition(x0,y0);
    const an=objDefs.Vendedor.animations.map(a=>a.name); Object.keys(G('DatosGame').getChild('Vendedores').toJSObject()).filter(k=>k!=='Archivista').forEach(k=>['Quieto','Trabaja','Saluda'].forEach(q=>assert(an.includes(k+'_'+q),k+'_'+q)));
    const ar=sc.createObject('Vendedor'); ar.getVariables().get('Id').setString('Archivista'); sc.lsVendedores=false; frame(sc,COM,UI); assert.equal(ar.color,G('DatosGame').getChild('Vendedores').getChild('Archivista').getChild('Color').getAsString(),'sin dibujo propio, tenido'); ar.deleteFromScene(); }
  // la mision que da una ubicacion abre su mapa al aceptarla (fase 139)
  { const p0=G('Perfil').toJSObject(), X=hub.getGame().lsExpediciones, PM=G('Perfil').getChild('Mapas'); PM.fromJSObject({}); G('Perfil').getChild('Progreso').getChild('Mejoras').getChild('Mejora_AccesoNivel1').setNumber(1); G('Perfil').getChild('Misiones').getChild('Activas').fromJSObject({});
    const fi=()=>MI.filas('Encargado').find(q=>q.id==='Mis_Nivel1'); assert(/ubicación de Nivel 1/.test(fi().lineas[1]),fi().lineas[1]); assert.equal(X.estado('Nivel1'),''); fi().hacer(); assert.equal(X.estado('Nivel1'),'abierto'); assert.equal(PM.getChild('Nivel1').getAsNumber(),2); assert.equal(MI.ubicacion('Mis_Nivel1'),'','ya la tienes'); G('Perfil').fromJSObject(p0); }
  // tope de activas
  G('DatosGame').getChild('Config').getChild('Misiones').getChild('MaxActivas').setNumber(2); G('Perfil').getChild('Progreso').getChild('Mejoras').getChild('Mejora_AccesoNivel1').setNumber(1);
  hablar(); assert(/maximo de encargos/.test(av()),av()); assert(!Pm().Activas.Mis_Nivel1,'tope de 2'); G('DatosGame').getChild('Config').getChild('Misiones').getChild('MaxActivas').setNumber(3);
  // fuera de una expedicion los sucesos no cuentan
  MI.evento('Matar',{Enemigo:'Vastago',Mapa:'Nivel0'}); assert.equal(MI.cuanto('Mis_Limpieza',0),0);
  // Recoger: se entrega desde el alijo
  Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Chatarra',4),'Alijo'); assert.equal(MI.cuanto('Mis_Chatarra',0),4); assert(!MI.completa('Mis_Chatarra'));
  hablar(); assert(/Sigue con tus encargos/.test(av())||/Aceptada|aceptado/.test(av())); assert(!Pm().Hechas.Mis_Chatarra,'sin material no se entrega');
  Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('Chatarra',8),'Alijo'); assert(MI.completa('Mis_Chatarra'));
  hablar(); assert(/Encargo cumplido: Material para el taller \(\+120 cr\)/.test(av()),av()); assert.equal(cr(),120); assert.equal(Pm().Hechas.Mis_Chatarra,1); assert(!Pm().Activas.Mis_Chatarra);
  assert.equal(Lib.contar(G('Perfil').getChild('Alijo'),e=>e.ItemId==='Chatarra'),2,'quita 10 de 12'); assert.equal(Lib.contar(G('Perfil').getChild('Alijo'),e=>e.ItemId==='Cinta'),2,'recompensa en el alijo');
  assert(!MI.libres('Encargado').includes('Mis_Chatarra'),'no se repite');
  // HUD y lineas
  assert.deepEqual(MI.lineas(),['Limpiar el Nivel 0: Matar Vastago 0/3','Reconocer el Nivel 1: Llegar a la nave del fondo, Abrir la caja reforzada']);
  // guardar/cargar: activas con progreso y hechas; mision que ya no existe se descarta; partida vieja sin Misiones
  G('Perfil').getChild('Misiones').getChild('Activas').getChild('Mis_Limpieza').getChild('Progreso').getChild('0').setNumber(2);
  const g0=G('Perfil').toJSObject(), carga=d=>{ G('Partida').getChild('Carga').fromJSObject(d); G('Partida').getChild('Sistema').getChild('Aplicable').setNumber(1); G('Partida').getChild('Sistema').getChild('VersionLeida').setNumber(3); run(codeMarked('// Aplica Partida.Carga'),hub); };
  g0.Misiones.Activas.Mis_Fantasma={Progreso:{0:1}}; G('Perfil').getChild('Misiones').fromJSObject({Activas:{},Hechas:{}}); carga(g0);
  assert.deepEqual(Pm(),{Activas:{Mis_Limpieza:{Progreso:{0:2}},Mis_Nivel1:{Progreso:{}}},Hechas:{Mis_Chatarra:1}},'misiones recargadas (la que ya no existe se descarta)'); assert.equal(MI.cuanto('Mis_Limpieza',0),2);
  // mapas descubiertos (fase 139): se guardan; los de mapas que ya no existen o con basura se descartan; una partida vieja recupera los de sus misiones
  { const Mp=()=>G('Perfil').getChild('Mapas').toJSObject(), con=(mapas,mis)=>{ const d=JSON.parse(JSON.stringify(g0)); d.Mapas=mapas; if(!mis) delete d.Misiones; carga(d); return Mp(); };
    assert.deepEqual(con({Nivel1:1,Fantasma:2,Nivel0:'x'}),{Nivel1:1}); assert.deepEqual(con(undefined),{},'partida vieja sin misiones'); assert.deepEqual(con(undefined,true),{Nivel1:2},'partida vieja con el encargo aceptado'); }
  const viejo=JSON.parse(JSON.stringify(g0)); delete viejo.Misiones; carga(viejo); assert.deepEqual(Pm(),{Activas:{},Hechas:{}},'partida vieja: sin misiones');
  G('Perfil').getChild('Misiones').fromJSObject({Activas:{},Hechas:{}}); G('Perfil').getChild('Alijo').fromJSObject([]); G('Perfil').getChild('Progreso').getChild('Mejoras').fromJSObject({}); G('Perfil').getChild('Creditos').setNumber(100); npc.deleteFromScene(); }
// creditos: se guardan; partida vieja sin creditos = iniciales
{ const g0=G('Perfil').toJSObject(); g0.Creditos=77; G('Partida').getChild('Carga').fromJSObject(g0); G('Partida').getChild('Sistema').getChild('Aplicable').setNumber(1); G('Partida').getChild('Sistema').getChild('VersionLeida').setNumber(3);
  run(codeMarked('// Aplica Partida.Carga'),hub); assert.equal(G('Perfil').getChild('Creditos').getAsNumber(),77,'creditos cargados');
  delete g0.Creditos; G('Partida').getChild('Carga').fromJSObject(g0); run(codeMarked('// Aplica Partida.Carga'),hub);
  assert.equal(G('Perfil').getChild('Creditos').getAsNumber(),G('DatosGame').getChild('Economia').getChild('CreditosIniciales').getAsNumber(),'guardado viejo'); }

// ---------- Expedicion ----------
G('Perfil').fromJSObject(snap);
G('Partida').getChild('Sistema').getChild('CargaHecha').setNumber(1);
let map=mkMapa('Mapa_Nivel0'); assert.equal(G('Partida').getChild('MapaId').getAsString(),'Nivel0','id por escena');
frame(map,LIB,EXP,CONT,UI);
const E=()=>G('Expedicion').toJSObject();
assert.equal(E().Equipo.Arma2.ItemId,'Arma_Pistola'); assert.equal(P().Equipo.Arma2.ItemId,'','sale del perfil');
const slots=map.getObjects('Player')[0].getVariables().get('Armas').getChild('Slots');
assert.equal(slots.getChild('ArmaActual').getAsNumber(),2); assert.equal(slots.getChild('NombreActual').getAsString(),'Pistola');
assert.equal(E().ArmaActual.Cargador,12); assert.equal(E().ArmaActual.Reserva,6);
// disparar 5 y recargar 5 (Consumir)
G('Expedicion').getChild('ArmaActual').getChild('Cargador').setNumber(7); frame(map,EXP,CONT,UI);
assert.equal(E().Equipo.Arma2.Estado.Cargador,7,'cargador en la instancia');
G('Expedicion').getChild('ArmaActual').getChild('Cargador').setNumber(12); G('Expedicion').getChild('ArmaActual').getChild('Consumir').setNumber(5); frame(map,EXP,CONT,UI);
assert.equal(E().ArmaActual.Reserva,1);
// armado: accesorios en las ranuras del arma; los eventos leen Expedicion.ArmaActual.Stats
{ const st=()=>E().ArmaActual.Stats, moch=G('Expedicion').getChild('Mochila'), m0=moch.toJSObject();
  assert.equal(st().Dano,20); assert.equal(st().Ruido,85); assert.equal(st().CapacidadCargador,12);
  ['Silenciador','CargadorAmpliado','CulataTactica'].forEach(i=>Lib.meter(moch,Lib.nueva(i,1),'Mochila'));
  assert(!Lib.encajaPieza(Lib.def('CulataTactica'),'Pistola','Culata'),'la pistola no tiene culata'); assert(Lib.encajaPieza(Lib.def('CulataTactica'),'SK9','Culata'));
  const pos=id=>{const e=moch.toJSObject().find(e=>e.ItemId===id); return [40+e.X*C+5,200+e.Y*C+5];};
  const clic=(x,y,der)=>{ mouse(map,x,y,false); if(der){ rapidoCon(map,EXP,CONT,UI); return; } mouse(map,x,y,true); frame(map,EXP,CONT,UI); mouse(map,x,y,false); frame(map,EXP,CONT,UI); };
  inp('Inventario',1); frame(map,EXP,CONT,UI); assert(map.lsInvUI.abierto);
  dcho(map,260,80,EXP,CONT,UI); assert.equal(map.lsInvUI.ctx.ops.map(o=>o.k+':'+o.t).join(),'Mover:Quitar,SacarBalas:SacarBalas,Inspeccionar:Inspeccionar,Soltar:Soltar','clic derecho abre las opciones'); clic(900,650); assert(!map.lsInvUI.ctx&&!map.lsInvUI.armaSel,'fuera: se cierra y se quita la eleccion');
  clic(260,80); assert(!map.lsInvUI.ctx,'el izquierdo no abre opciones'); assert.equal(map.lsInvUI.armaSel,E().Equipo.Arma2.uid,'el izquierdo elige el arma y ensena sus ranuras'); assert.equal(E().Equipo.Arma2.ItemId,'Arma_Pistola','vuelve a su hueco');
  frame(map,EXP,CONT,UI); assert(map.getObjects('UI_Inv_Texto').some(t=>/ARMADO: Pistola/.test(t.text)),'panel de armado');
  clic(...pos('Silenciador'),true); assert.equal(E().Equipo.Arma2.Estado.Piezas.Bocacha.ItemId,'Silenciador','clic derecho = a su ranura');
  const [cx,cy]=pos('CargadorAmpliado'); mouse(map,cx,cy,true); frame(map,EXP,CONT,UI); mouse(map,40+2*92+10,516,true); frame(map,EXP,CONT,UI); mouse(map,40+2*92+10,516,false); frame(map,EXP,CONT,UI);
  assert.equal(E().Equipo.Arma2.Estado.Piezas.Cargador.ItemId,'CargadorAmpliado','arrastrar a la ranura');
  clic(...pos('CulataTactica'),true); assert(moch.toJSObject().some(e=>e.ItemId==='CulataTactica'),'sin ranura: no se mueve');
  { // caja fuerte (fase 154): clic derecho en la mochila la guarda; un arma no entra; desde la caja vuelve a la mochila
    const N=G('Perfil').getChild('Santuario').getChild('Modulos').getChild('CajaFuerte').getChild('Nivel'), CF=G('Perfil').getChild('CajaFuerte'), m1=moch.toJSObject(); N.setNumber(1); moch.fromJSObject([]); Lib.meter(moch,Lib.nueva('Componentes',1),'Mochila'); Lib.meter(moch,Lib.nueva('Mira',1)||Lib.nueva('Cinta',1),'Mochila');
    map.getGame().lsModulos=hub.getGame().lsModulos; map.lsInvUI.sucio=true; frame(map,EXP,CONT,UI); assert(map.getObjects('UI_Inv_Texto').some(t=>/^Caja fuerte/.test(t.text)),'se ve su panel'); clic(...pos('Componentes'),true); assert.deepEqual(CF.toJSObject().map(e=>e.ItemId),['Componentes']); assert.equal(moch.toJSObject().length,1);
    const cx=40+Lib.grid('Mochila').w*C+14+5; clic(cx,200+58+5,true); assert.equal(CF.toJSObject().length,0,'vuelve'); assert(moch.toJSObject().some(e=>e.ItemId==='Componentes'));
    moch.fromJSObject([]); Lib.meter(moch,Lib.nueva('Arma_Pistola',1),'Mochila'); frame(map,EXP,CONT,UI); const eq=G('Expedicion').getChild('Equipo').getChild('Arma1'), e1=eq.toJSObject(); eq.fromJSObject(Lib.nueva('Arma_Rifle',1)); clic(...pos('Arma_Pistola'),true); assert.equal(CF.toJSObject().length,0,'un arma no entra'); assert.equal(moch.toJSObject().length,1); eq.fromJSObject(e1);
    N.setNumber(0); moch.fromJSObject(m1); frame(map,EXP,CONT,UI); }
  assert(map.lsInvUI.armaSel,'armado abierto'); clic(900,650); assert(!map.lsInvUI.armaSel,'pulsar en vacio cierra el armado (fase 76)');
  mouse(map,260,80,false); frame(map,EXP,CONT,UI); assert(/Ruido 38\.25/.test(map.lsInvUI.tip.text)&&/Cargador 18/.test(map.lsInvUI.tip.text),'ficha con stats: '+map.lsInvUI.tip.text);
  inp('Inventario',1); frame(map,EXP,CONT,UI); frame(map,EXP,CONT,UI);
  assert.equal(st().Ruido,85*0.45); assert.equal(st().CapacidadCargador,18); assert.equal(st().DistanciaMax,315); assert.equal(E().ArmaActual.Cargador,12);
  G('Expedicion').getChild('ArmaActual').getChild('Cargador').setNumber(18); frame(map,EXP,CONT,UI);
  G('Expedicion').getChild('Equipo').getChild('Arma2').getChild('Estado').getChild('Piezas').getChild('Cargador').fromJSObject(Lib.vacio()); frame(map,EXP,CONT,UI);
  assert.equal(st().CapacidadCargador,12); assert.equal(E().ArmaActual.Cargador,12,'sin el cargador ampliado se recorta');
  G('Expedicion').getChild('Equipo').getChild('Arma2').getChild('Estado').getChild('Piezas').fromJSObject({}); moch.fromJSObject(m0); frame(map,EXP,CONT,UI);
  assert.equal(st().Ruido,85); }
// contenedor
const c=map.createObject('Contenedor'); c.setPosition(510,400);
frame(map,EXP,CONT,UI); assert(map.lsInteraccion.props.some(x=>x.startsWith('Contenedor:')&&/Buscar \(0\.6s\)/.test(x)),'fase 72: la lupa antigua, pero rapida (Caja 0,6 s)');
inp('Interactuar',1); frame(map,EXP,CONT,UI); assert(map.lsBusqueda && !map.lsInvUI.abierto,'lupa en el mundo, sin abrir');
for(let i=0;i<30;i++) frame(map,EXP,CONT,UI); assert(map.lsLupa && map.lsLupa.torus>0,'lupa dibujada'); assert(map.lsInteraccion.props.some(x=>x.startsWith('Buscando:')),'cuenta atras');
for(let i=0;i<20;i++) frame(map,EXP,CONT,UI); assert(map.lsInvUI.abierto && map.lsInvUI.saqueo,'al acabar la lupa abre el panel de saqueo (sin pausa)'); assert(!map.lsBusqueda,'busqueda terminada'); assert.equal(map.tm.scale,1);
assert(Object.keys(E().Mapas.Nivel0.Cajas).length===1,'caja guardada en el estado del mapa'); assert(map.lsInvUI.abierto,'registrar abre el inventario'); assert.equal(map.lsInvUI.otroTipo.w,6); assert.equal(map.lsInvUI.otroTitulo,'Caja');
const conten=c.getVariables().get('Contenido').toJSObject(); 
// arma al suelo: arrastrar la pistola (Arma2) fuera de paneles
mouse(map,260,80,true); frame(map,EXP,CONT,UI); mouse(map,640,650,true); frame(map,EXP,CONT,UI); mouse(map,640,650,false); frame(map,EXP,CONT,UI);
const suelo=map.getObjects('ItemRecolectable'); assert.equal(suelo.length,1); assert.equal(suelo[0].getVariables().get('Cargador').getAsNumber(),12);
assert.equal(E().Equipo.Arma2.ItemId,'');
inp('Inventario',1); frame(map,EXP,CONT,UI); assert(!map.lsInvUI.abierto); frame(map,EXP,CONT,UI);
run(codeMarked('// Armas en mano'),map); assert.equal(slots.getChild('NombreActual').getAsString(),'','sin arma'); assert(map.getObjects('Arma')[0].hidden,'arma oculta');
// recoger del suelo: conserva cargador
suelo[0].setPosition(505,400); c.setPosition(9999,9999);
frame(map,EXP,CONT,UI); inp('Interactuar',1); frame(map,EXP,CONT,UI);
assert(/Equipado/.test(map.lsAviso.texto),'avisa'); { const h=Object.keys(E().Equipo).find(k=>E().Equipo[k].ItemId==='Arma_Pistola'); assert(/^Arma/.test(h),'arma recogida a su hueco libre (fase 225)'); const V=G('Expedicion').getChild('Equipo').getChild(h); assert.equal(V.toJSObject().Estado.Cargador,12); Lib.meter(G('Expedicion').getChild('Mochila'),V.toJSObject(),'Mochila'); V.fromJSObject(Lib.vacio()); }
const pis=E().Mochila.find(e=>e.ItemId==='Arma_Pistola'); assert(pis && pis.Estado.Cargador===12,'pistola recogida con su cargador');
G('ConfigGame').getChild('Juego').getChild('EquiparSolo').setNumber(0); // con la opcion apagada, a la mochila como antes
// equipar solo y recolocar (fase 225): sin tocar nada fuera de esta prueba
{ const X=G('Expedicion'), foto=X.toJSObject(), J=G('ConfigGame').getChild('Juego').getChild('EquiparSolo'), M=X.getChild('Mochila'), D=G('DatosGame').getChild('Items').toJSObject(), eq=X.getChild('Equipo');
  Object.keys(Lib.huecos()).forEach(k=>eq.getChild(k).fromJSObject(Lib.vacio())); const skd=()=>Lib.nueva('Arma_SKD9',1); assert(!Lib.equiparLibre(X,skd()),'apagado no equipa'); J.setNumber(1);
  assert(Lib.equiparLibre(X,skd())&&Lib.equiparLibre(X,skd())&&!Lib.equiparLibre(X,skd()),'dos huecos de arma y ya'); const pz=Object.keys(D).find(k=>D[k].Tipo==='pieza'&&D[k].DurabilidadMax>0), rota=Lib.nueva(pz,1); rota.Estado.Durabilidad=0; assert(!Lib.equiparLibre(X,rota),'una pieza rota no se pone sola'); assert(Lib.equiparLibre(X,Lib.nueva(pz,1))); assert(!Lib.equiparLibre(X,Lib.nueva('Chatarra',1))); J.setNumber(0);
  // el sitio que queda esta partido: recoloca y entra; si de verdad no cabe, no toca nada
  const g=Lib.grid('Mochila'), uno=Object.keys(D).find(k=>D[k].Ancho===1&&D[k].Alto===1&&!D[k].Apilable), t=Lib.tam('Arma_SKD9'), l=[]; for(let y=0;y<g.h;y++) for(let x=0;x<g.w;x++) if((x+y)%2===0&&l.length<g.w*g.h-t.w*t.h){ const e=Lib.nueva(uno,1); e.X=x; e.Y=y; l.push(e); }
  if(t.w<=g.w&&t.h<=g.h){ M.fromJSObject(l); assert.equal(Lib.hueco(l,t.w,t.h,g),null); assert.equal(Lib.meter(M,skd(),'Mochila'),0,'cabe recolocando'); assert(Lib.reordenada); const r=M.toJSObject(); assert.equal(r.length,l.length+1); r.forEach((e,i)=>{ const q=Lib.tam(e.ItemId); assert(Lib.libre(r,q.w,q.h,e.X,e.Y,g,e),'sin pisarse'); }); const antes=JSON.stringify(r); while(Lib.meter(M,skd(),'Mochila')===0); const lleno=JSON.stringify(M.toJSObject()); assert.equal(Lib.meter(M,skd(),'Mochila'),1); assert.equal(JSON.stringify(M.toJSObject()),lleno,'si no cabe no se mueve nada'); } else throw Error('mochila de prueba pequeña');
  X.fromJSObject(foto); }
// mochila llena: lo que no cabe se queda en el suelo
const big=map.createObject('ItemRecolectable'); big.setPosition(505,400); big.getVariables().get('ItemId').setString('Arma_SKD9'); big.getVariables().get('Cantidad').setNumber(1);
for(let i=0;i<20;i++) Lib.meter(G('Expedicion').getChild('Mochila'), Lib.nueva('Bateria',1),'Mochila');
frame(map,EXP,CONT,UI); inp('Interactuar',1); frame(map,EXP,CONT,UI);
assert(!big.dead,'no cabe: sigue en el suelo');
// efectos (fase 109, lsFx): por datos, para cualquiera; cada tipo, jefe o explosion cambia lo suyo; se borran solos; tope, distancia y rastros
{ const FX=codeMarked('// Efectos y voces de enemigos'), VX=codeMarked('// Efectos visuales (Sis_Objetos'), SO=codeMarked('// Gestor de sonido (Sis_Sonido'), perfOld=globalThis.performance; let T0=1000; Object.defineProperty(globalThis,'performance',{value:{now:()=>T0},configurable:true,writable:true}); map.getObjects('Skorn').slice().forEach(o=>o.deleteFromScene()); run(SO,map); run(VX,map); const F=map.getGame().lsFx, pl=map.getObjects('Player')[0];
  const nS=()=>map.getObjects('SangreImpacto').length, pasa=s=>{ for(let i=0;i<s/0.016;i++){ map.tm.t+=16; T0+=16; run(VX,map); } }, toc=[], ps=gdjs.evtTools.sound.playSound; gdjs.evtTools.sound.playSound=(s,f,l,v,t)=>toc.push([f,v,t]);
  assert.equal(map.lsVfx.ambiente.length,G('Mapa').getChild('Ambiente').toJSObject().length,'ambiente del mapa'); map.lsVfx.ambiente.length=0;
  const d=map.createObject('Skorn'), dv=d.getVariables(), P=dv.get('Dano').getChild('Pendiente'); d.setPosition(pl.x+90,pl.y); P.setNumber(5); run(FX,map); assert.equal(nS(),1,'particula al recibir dano'); assert.equal(toc.length,1,'y su sonido'); const v1=toc[0][1];
  run(FX,map); assert.equal(toc.length,1,'dos golpes a la vez suenan una vez'); P.setNumber(0); pasa(0.6); assert.equal(nS(),0,'se borran solas');
  d.setPosition(pl.x+450,pl.y); P.setNumber(5); run(FX,map); assert.equal(toc.length,2); assert(toc[1][1]<v1&&toc[1][1]>0,'mas lejos suena menos'); d.setPosition(pl.x+3000,pl.y); pasa(0.6); run(FX,map); assert.equal(nS(),0,'lejos no se dibuja'); assert.equal(toc.length,2,'ni suena');
  assert.deepEqual([F.de(map,'Skorn').Impacto,F.de(map,'RobotGuardia').Impacto,F.de(map,'Skorn','SkornCapataz').Muerte,F.de(map,'').Pasos],['Sangre','ImpactoMetal','MuerteJefe','PolvoPasos'],'cada uno lo suyo, lo demas comun');
  d.setPosition(pl.x+90,pl.y); dv.get('Identificacion').getChild('Jefe').setString('SkornCapataz'); const T=pl.getVariables().get('Armas').getChild('Temblor'); T.setNumber(0); dv.get('Estado').getChild('Muriendo').setNumber(1); run(FX,map); assert.equal(T.getAsNumber(),0.4,'temblor al morir el jefe'); assert.equal(map.getObjects('SangreImpacto')[0].tanque,30,'mas particulas');
  T.setNumber(0); run(FX,map); assert.equal(T.getAsNumber(),0,'una sola vez'); d.deleteFromScene(); pasa(0.6);
  for(let i=0;i<200;i++) F.crear(map,'Chispas',pl.x,pl.y); assert.equal(nS(),map.lsVfx.cfg.Max,'tope de efectos vivos'); pasa(0.6); assert.equal(nS(),0); assert.equal(F.crear(map,'',1,1),null);
  const fo=F.crear(map,'Fogonazo',pl.x,pl.y,90); assert.equal(fo.ang,90); pasa(1); assert(!fo.dead,'Duracion 0: espera a su animacion'); fo.hasAnimationEnded=()=>true; pasa(0.02); assert(fo.dead);
  // rastro: uno por objeto mientras anda, por detras; se apaga y se borra al parar
  const PO=codeMarked('// Polvo del jugador'), mv=pl.getVariables().get('Movimiento').getChild('EstaMoviendose'), x0=pl.x, nP=()=>map.getObjects('Polvo_Caminar'); mv.setNumber(1);
  for(let i=0;i<30;i++){ pl.setX(pl.x+3); run(VX,map); run(PO,map); } assert.equal(nP().length,1,'un emisor'); assert.equal(Math.abs(nP()[0].ang),180,'sale por detras'); assert.equal(nP()[0].x,pl.x); assert(nP()[0].emite);
  mv.setNumber(0); for(let i=0;i<3;i++){ run(VX,map); run(PO,map); } assert(!nP()[0].emite,'parado no levanta polvo'); pasa(0.7); assert.equal(nP().length,0); pl.setPosition(x0,pl.y);
  { // pasos y voces (fase 179)
    const DZ=G('DatosGame').toJSObject(), SZ=DZ.Sonidos, PJ=DZ.Config.Jugador.Pasos, fam=n=>[SZ[n].Recurso].concat(SZ[n].Variantes||[]), son=n=>toc.filter(x=>fam(n).includes(x[0])), pv=pl.getVariables(), sp=pv.get('Sprint').getChild('Activo'), si=pv.get('Movimiento').getChild('Sigilo');
    const anda=(vel,seg)=>{ toc.length=0; for(let i=0;i<seg*60;i++){ T0+=16.6; pl.setX(pl.x+(i%240<120?1:-1)*vel/60); run(PO,map); } const l=son('Pasos'); return [l.length,l.length?Math.max(...l.map(x=>x[1])):0]; };
    mv.setNumber(1); const an=anda(130,4); si.setNumber(1); const sg=anda(65,4); si.setNumber(0); sp.setNumber(1); const co=anda(200,4); sp.setNumber(0); assert(sg[0]>3&&sg[0]<an[0]&&an[0]<co[0],'mas deprisa, mas pasos '+[sg,an,co]); assert(sg[1]<an[1]&&an[1]<co[1],'en sigilo se oye menos'); assert(Math.abs(co[1]-SZ.Pasos.Volumen*PJ.Correr.Volumen*(co[1]>1?100:1))<1e-6,'cada suelo con su volumen, no a tope: '+co[1]); toc.length=0; pl.setX(pl.x+5000); run(PO,map); assert.equal(son('Pasos').length,0,'cruzar el borde no es un paso'); mv.setNumber(0); run(PO,map); pl.setPosition(x0,pl.y);
    run(codeMarked('// Navegacion de enemigos'),map); const Vz=DZ.Config.Voces, EN=DZ.Enemigos, pf={destinationReached:()=>false,getSpeed:()=>70}; const oye=(tipo,f)=>{ const e=map.createObject(tipo), ev=e.getVariables(), gb=e.getBehavior; e.getBehavior=n=>n==='Pathfinding'?pf:gb?gb.call(e,n):null; e.setPosition(pl.x+60,pl.y); ev.get('IA').getChild('Estado').setString('guardia'); run(FX,map); toc.length=0; f(e,ev,n=>{ for(let i=0;i<n;i++){ map.tm.t+=16; T0+=16; run(FX,map); } }); const r=toc.slice(); e.deleteFromScene(); return r; };
    ['Skorn','SkornAcechador','SkornBruto','RobotGuardia','Explorador','UnidadPesada','Vastago'].forEach(t=>{ const Z=Vz[EN[t].Config.Voz];
      const p=oye(t,(e,v,tic)=>tic(180)); assert(p.length>2&&p.every(x=>fam(Z.Pasos).includes(x[0])),t+' pasos '+p.length); assert(p.every(x=>x[2]>=SZ[Z.Pasos].TonoMin*Z.Tono-1e-9&&x[2]<=SZ[Z.Pasos].TonoMax*Z.Tono+1e-9),t+' tono');
      const al=oye(t,(e,v,tic)=>{ e.getBehavior=()=>null; const E=v.get('IA').getChild('Estado'); E.setString('alerta'); tic(5); E.setString('persigue'); tic(5); E.setString('busca'); tic(5); E.setString('persigue'); tic(5); }); assert.deepEqual(al.map(x=>fam(Z.Duda).includes(x[0])?'duda':fam(Z.Alerta).includes(x[0])?'alerta':'?'),['duda','alerta'],t+' duda y avisa una vez'); assert.equal(oye(t,(e,v,tic)=>{ v.get('Estado').getChild('Muriendo').setNumber(1); tic(3); }).filter(x=>fam(Z.Muerte).includes(x[0])).length,1,t+' muere una vez'); });
    const firma=t=>{ const Z=Vz[EN[t].Config.Voz]; return Z.Pasos+Z.Tono; }; assert.equal(new Set(['Skorn','SkornAcechador','SkornBruto','RobotGuardia','Explorador','UnidadPesada','Vastago'].map(firma)).size,7,'cada familia se distingue por sus pasos'); pasa(1); }
  gdjs.evtTools.sound.playSound=ps; Object.defineProperty(globalThis,'performance',{value:perfOld,configurable:true,writable:true}); }
// enemigos: colocados a mano (config de su tipo) y spawn por zona (una vez, Cantidad enemigos)
{ run(codeMarked('// Sis_Enemigos'),map); const EL=map.getGame().lsEnemigos; assert(EL && EL.version===33 && EL.nombres().includes('Vastago'));
  { const d=map.createObject('Skorn'); const P=()=>d.getVariables().get('Dano').toJSObject(); // dano centralizado: se acumula, lo aplica Sis_Enemigos_DanoRecibido
    assert(EL.danar(d,10,'Fuego') && EL.danar(d,5)); assert.deepEqual([P().Pendiente,P().Tipo],[15,'Normal'],'suma y el ultimo tipo manda');
    assert(!EL.danar(d,0) && !EL.danar(null,5),'nada que danar'); d.getVariables().get('Estado').getChild('Muriendo').setNumber(1); assert(!EL.danar(d,5),'muriendo no recibe'); d.deleteFromScene(); }
  const gu=map.createObject('Vastago'); gu.setPosition(300,300); const COL=codeMarked('// Enemigos colocados a mano');
  run(COL,map); const GV=n=>gu.getVariables().get(n);
  assert.equal(GV('Stats').getChild('VidaActual').getAsNumber(),60,'vida del Vastago'); assert.equal(GV('Estado').getChild('SpawnAnimacion').getAsNumber(),0);
  assert.equal(GV('Ataque').getChild('Tipo').getAsString(),'melee'); assert.equal(GV('Ataque').getChild('Dano').getAsNumber(),G('DatosGame').getChild('Enemigos').getChild('Vastago').getChild('Combate').getChild('Dano').getAsNumber()); assert.equal(gu.pf.v,20,'velocidad al pathfinding');
  const id=GV('Identificacion').getChild('IDPropio').getAsNumber(); assert(id>0); run(COL,map); assert.equal(GV('Identificacion').getChild('IDPropio').getAsNumber(),id,'solo una vez');
  const z=map.createObject('ZonaTrigger'); z.setPosition(480,380); z.getVariables().get('IDZona').setNumber(1); z.getVariables().get('Cantidad').setNumber(3);
  const sp=map.createObject('EnemySpawner'); sp.setPosition(700,300); sp.getVariables().get('ZonaPertenece').setNumber(1);
  const sp2=map.createObject('EnemySpawner'); sp2.setPosition(9000,9000); sp2.getVariables().get('ZonaPertenece').setNumber(2);
  const SZ=codeMarked('// Spawn por zona'); const enem=()=>map.getGame().lsEnemigos.nombres().flatMap(n=>map.getObjects(n)).filter(o=>o!==gu);
  run(SZ,map); assert(z.hidden && sp.hidden,'marcadores ocultos'); assert.equal(enem().length,3,'la zona saca 3');
  assert(enem().every(o=>o.getVariables().get('Estado').getChild('SpawnAnimacion').getAsNumber()===1 && o.anim==='spawn' && Math.abs(o.x-700)<=12),'aparecen en su spawner con animacion');
  assert(enem().every(o=>{const a=o.getVariables().get('IA').toJSObject(); return a.Estado==='busca' && a.UltX===500 && a.UltY===400;}),'salen alerta hacia el jugador');
  run(SZ,map); assert.equal(enem().length,3,'no infinitos'); assert.equal(z.getVariables().get('Disparada').getAsNumber(),1);
  sp.getVariables().get('Tipo').setString('Skorn'); z.getVariables().get('Disparada').setNumber(0); run(SZ,map); assert.equal(enem().length,3,'los que ya estan aqui (los trajo un amigo) no se repiten'); map.lsSeguidos=[]; z.getVariables().get('Disparada').setNumber(0); run(SZ,map); assert.equal(map.getObjects('Skorn').length>=3,true,'tipo fijo del spawner');
  // encuentro por datos: la zona sin Cantidad toma la del encuentro y elige tipo por peso (solo tipos del encuentro)
  enem().forEach(o=>o.deleteFromScene()); sp.getVariables().get('Tipo').setString(''); z.getVariables().get('Cantidad').setNumber(0); z.getVariables().get('Encuentro').setString('Patrulla_Skorn'); z.getVariables().get('Disparada').setNumber(0);
  run(SZ,map); assert.equal(enem().length,3,'cantidad del encuentro'); assert(enem().every(o=>['Skorn','SkornAcechador'].includes(o.getName())),'solo tipos del encuentro');
  z.getVariables().get('Encuentro').setString(''); z.getVariables().get('Disparada').setNumber(0); run(SZ,map); assert.equal(enem().length,3,'sin encuentro ni Cantidad: nada');
  [gu,z,sp,sp2,...enem()].forEach(o=>o.deleteFromScene()); }
// IA (lsIA, fase 97): percepcion, estados, navegacion, patrulla, ruidos y torreta
{ const IA=codeMarked('// Navegacion de enemigos')+'\n'+codeMarked('// IA de enemigos')+'\n'+codeMarked('// Ataques de jefe'), COL=codeMarked('// Enemigos colocados a mano'), pl=map.getObjects('Player')[0], Niv=pl.getVariables().get('Ruido').getChild('Nivel'); Niv.setNumber(0);
  const cfg=G('DatosGame').getChild('Config').getChild('IA').toJSObject(), DG=G('DatosGame').getChild('Enemigos'), LI=()=>map.getGame().lsIA;
  const D=DG.getChild('Skorn').getChild('IA').getChild('Deteccion').toJSObject();
  const nace=(n,x,y,ini)=>{ const e=map.createObject(n); e.setPosition(x,y); Object.entries(ini||{}).forEach(([k,v])=>{e.getVariables().root.Colocacion[k]=v;}); run(COL,map); e.getVariables().get('Estado').getChild('Inicializado').setNumber(1); return e; };
  const iav=(e,k)=>e.getVariables().get('IA').getChild(k), ver=e=>e.getVariables().get('IA').toJSObject(), pon=(e,est)=>iav(e,'Estado').setString(est);
  let vivos=[]; const piensa=n=>{ for(let i=0;i<(n||1);i++){ vivos.forEach(e=>{ if(e.lsIA) e.lsIA.t=0; }); run(IA,map); } }; // un pensamiento por fotograma (16 ms), sin esperar al Tick
  const anda=seg=>{ for(let i=0;i<seg/0.016;i++){ vivos.forEach(e=>{ const p=e.pf; if(!p||!p.dest) return; const dx=p.dest[0]-e.x, dy=p.dest[1]-e.y, d=Math.hypot(dx,dy), a=p.v*0.016; if(d<=a){ e.setPosition(...p.dest); p.dest=null; p.sp=0; } else { e.setPosition(e.x+dx/d*a,e.y+dy/d*a); p.sp=p.v; } }); piensa(); } };
  const sk=nace('Skorn',1000,1000,{Mirada:180}); const A=()=>ver(sk), enc=()=>sk.getVariables().get('Estado').getChild('Encombate').getAsNumber();
  assert.deepEqual([A().CasaX,A().CasaY,A().MiradaBase,A().Estado],[1000,1000,180,'guardia'],'puesto y mirada del editor');
  pl.setPosition(5000,5000); vivos=[sk]; run(IA,map); assert(LI().version===34 && map.getGame().lsNav.version===7 && sk.lsIA,'memoria creada'); const DEF=map.lsIADefs.Enemigos.Skorn, CF=map.lsIADefs.IA; delete DEF.IA.Zigzag; // aqui se prueba ir recto; el zigzag, rodear y esquivar, en navegacion.js (con movimiento)
  // fase 248: la vista sale del arma; con mira ve y dispara de mas lejos, con subfusil ve menos; oido, cono y cerca, iguales
  { const LE=map.lsIADefs.Enemigos, W=map.getGame().lsInv, v=(n,arma)=>LI().conArma({lsEquipo:{Arma1:W.nueva('Arma_'+arma,1)}},LE[n]), UP=LE.UnidadPesada, RV=LE.RobotVeloz, f=v('UnidadPesada','SKD9'), s=v('RobotVeloz','Zumbador'), dt=q=>q.IA.Deteccion, igual=(a,b)=>['Oido','Angulo','Cerca','Reaccion','Olvido','Correa'].forEach(k=>assert.equal(dt(a)[k],dt(b)[k],k));
    assert(dt(f).Vision>=dt(UP).Vision*1.6&&dt(f).Perder>dt(f).Vision); assert(f.Combate.Distancia.Ataque>UP.Combate.Distancia.Ataque&&f.Combate.Distancia.Ataque<dt(f).Vision,'dispara a quien ya ve'); assert.equal(f.Combate.Distancia.Minima,UP.Combate.Distancia.Minima); igual(f,UP);
    assert(dt(s).Vision<dt(RV).Vision&&dt(s).Vision>s.Combate.Distancia.Ataque); assert.equal(dt(s).Perder,dt(RV).Perder,'una vez te ve, no te pierde antes'); assert.deepEqual(s.Combate.Distancia,RV.Combate.Distancia); igual(s,RV);
    assert.equal(v('RobotAsalto','Rifle'),LE.RobotAsalto,'con un fusil, como siempre'); assert.equal(LI().conArma({},LE.Skorn),LE.Skorn); const m=W.nueva('Arma_Rifle',1); m.Estado.Piezas={Mira:W.nueva('MiraLarga',1)}; assert(dt(LI().conArma({lsEquipo:{Arma1:m}},LE.RobotAsalto)).Vision>dt(LE.RobotAsalto).Vision,'usan la mira que lleve el arma'); }
  // alerta: duda Reaccion s antes de perseguir
  pl.setPosition(1000+D.Vision-20,1000); piensa(); sk.lsIA.espera=1e9; assert.equal(A().Estado,'guardia','a su espalda no te ve');
  pl.setPosition(1000-D.Vision+20,1000); piensa(); assert.equal(A().Estado,'alerta','te ve: duda'); assert.equal(enc(),0,'aun no es combate');
  piensa(Math.ceil(D.Reaccion/0.016)+1); assert.equal(A().Estado,'persigue','pasada la reaccion te persigue'); assert.equal(enc(),1); assert(sk.pf.dest,'va hacia ti'); assert.equal(sk.flip,false,'mira a la izquierda');
  assert.equal(A().Ataca,0,'lejos no ataca'); { const n0=sk.pf.n; piensa(20); assert.equal(sk.pf.n,n0,'objetivo quieto: no recalcula la ruta'); }
  // ataque: solo a su alcance y viendote
  sk.setPosition(pl.x+20,1000); piensa(); assert.equal(A().Ataca,1,'a su alcance');
  const muro=map.createObject('Colisiones'); muro.muro=[pl.x+9,pl.x+11]; CF.PasoVista=2; piensa(); assert.equal(A().Ataca,0,'con un muro en medio no ataca'); CF.PasoVista=cfg.PasoVista;
  // muro en medio: va al ultimo sitio, rastrea alli Olvido s y vuelve a su puesto
  sk.setPosition(1000,1000); pon(sk,'persigue'); muro.muro=[860,880]; pl.setPosition(700,1000); iav(sk,'UltX').setNumber(780); iav(sk,'UltY').setNumber(1000); piensa();
  assert.equal(A().Estado,'busca','tras el muro te busca'); assert.equal(enc(),1); piensa(cfg.Repath*1.3/0.016); assert(Math.abs(sk.pf.dest[0]-780)<=cfg.Umbral+12,'va a donde te vio: '+sk.pf.dest);
  sk.setPosition(780,1000); sk.pf.dest=null; muro.muro=[720,750]; piensa(); assert.equal(sk.lsIA.llego,true,'llega y rastrea'); assert.equal(A().Estado,'busca');
  sk.lsIA.espera=1e9; piensa(Math.ceil(D.Olvido/0.016)+2); assert.equal(A().Estado,'vuelve','se olvida'); assert.equal(enc(),0); piensa(cfg.Repath*1.3/0.016); assert(Math.hypot(sk.pf.dest[0]-1000,sk.pf.dest[1]-1000)<=12,'a su puesto');
  // cerca (360 grados) te nota aunque no mire; lejos (Perder) te pierde
  muro.deleteFromScene(); DEF.IA.Deteccion.Reaccion=0; sk.setPosition(1000,1000); pon(sk,'guardia');
  pl.setPosition(1000+D.Cerca-10,1000); piensa(); assert.equal(A().Estado,'persigue','cerca 360 y sin Reaccion: directo');
  pl.setPosition(1000+D.Perder+50,1000); piensa(); assert.notEqual(A().Estado,'persigue','demasiado lejos'); assert.equal(enc(),0);
  // navegacion: destino pegado a un muro retrocede hasta caber; sin hueco no se llama al motor y se espera
  { const otra=()=>{ pl.setPosition(5000,5000); sk.setPosition(1000,1000); pon(sk,'guardia'); piensa(); Object.assign(sk.lsIA,{id:0,espera:1e9}); map.getGame().lsNav.olvidar(sk.lsIA.nav); sk.pf.dest=null; sk.pf.n=0; pon(sk,'persigue'); };
    const m2=map.createObject('Colisiones'); m2.muro=[1166,1176]; otra(); pl.setPosition(1160,1000); piensa();
    assert.equal(A().Estado,'persigue'); assert(sk.pf.n===1 && sk.pf.dest[0]+16<=1170,'el destino cabe: '+sk.pf.dest); m2.deleteFromScene();
    const cj=map.createObject('Contenedor'); cj.setPosition(1130,1000); otra(); pl.setPosition(1130,1000); piensa(); assert.equal(sk.pf.n,1); assert(Math.max(Math.abs(sk.pf.dest[0]-1130),Math.abs(sk.pf.dest[1]-1000))>=24,'una caja tambien es obstaculo: '+sk.pf.dest); cj.deleteFromScene();
    const m3=map.createObject('Colisiones'); m3.muro=[1060,1300]; CF.PasoVista=1e9; otra(); pl.setPosition(1160,1000); piensa(); assert.equal(sk.lsIA.nav.fallos,1,'sin hueco a 3 celdas'); assert(!sk.pf.dest||sk.pf.dest[0]===1000,'no se pide ruta'); assert(Math.abs(sk.lsIA.nav.repath-cfg.Repath*cfg.RepathFallo)<0.02,'reintenta mas tarde');
    m3.deleteFromScene(); CF.PasoVista=cfg.PasoVista;
    // el motor no encuentra ruta: se para donde esta y, si no puede volver, su puesto pasa a ser este
    otra(); sk.pf.falla=true; pl.setPosition(5000,5000); pon(sk,'vuelve'); sk.setPosition(1100,1000); piensa(); assert.deepEqual(sk.pf.dest,[1100,1000],'quieto: no sigue la ruta vieja');
    piensa(cfg.Repath*cfg.RepathFallo*cfg.MaxFallos/0.016+5); assert.equal(A().Estado,'guardia'); assert.deepEqual([A().CasaX,sk.x],[1100,1100],'puesto nuevo, sin teletransporte'); sk.pf.falla=false; iav(sk,'CasaX').setNumber(1000); }
  // atascado: no avanza -> pide otra ruta
  sk.setPosition(1300,1000); pon(sk,'vuelve'); piensa(); { const n0=sk.pf.n; piensa(cfg.Atascado/0.016+5); assert.equal(sk.pf.n,n0+1,'atascado: una ruta nueva'); }
  // correa (fase 133): lejos de su puesto sigue mientras te tenga cerca; te suelta si te alejas de verdad, y volviendo te nota por la espalda y se gira
  { sk.pf.getMovementAngle=()=>180; const X0=1000+D.Correa+10, en=(x,d)=>{ sk.setPosition(x,1000); sk.lsIA.nav.px=null; pl.setPosition(x+d,1000); };
    pon(sk,'persigue'); en(X0,40); piensa(5); assert.equal(A().Estado,'persigue','pasada la correa no te da la espalda'); en(X0,D.Perder-20); piensa(5); assert.equal(A().Estado,'persigue','te sigue hasta Perder');
    en(X0,D.Perder+30); piensa(3); assert.equal(A().Estado,'vuelve','alejandote mucho te deja'); anda(0.1); assert.equal(sk.flip,false,'camino de su puesto, a la izquierda'); assert(cfg.Reengancha>D.Cerca && cfg.Reengancha<D.Vision && D.Vision<D.Perder,'las distancias no se pisan');
    en(X0,cfg.Reengancha+20); sk.pf.sp=0; anda(0.05); assert.equal(A().Estado,'vuelve','a su espalda, a mas de Reengancha'); en(X0,cfg.Reengancha-10); piensa(2); assert.equal(sk.flip,true,'se gira hacia ti'); assert(['alerta','persigue'].includes(A().Estado)); piensa(Math.ceil(D.Reaccion/0.016)+2); assert.equal(A().Estado,'persigue','y ataca');
    const mu=map.createObject('Colisiones'); mu.muro=[X0+D.Vision*0.5,X0+D.Vision*0.5+20]; en(X0,D.Vision+40); piensa(3); assert.equal(A().Estado,'vuelve','pasada la correa, sin verte y lejos: abandona'); mu.deleteFromScene();
    pl.setPosition(5000,5000); pon(sk,'vuelve'); sk.pf.getMovementAngle=()=>0; }
  pl.setPosition(5000,5000); sk.setPosition(1005,1000); piensa(); assert.equal(A().Estado,'guardia','llega a su puesto');
  // herido sin verte: te persigue; con el jugador muerto, vuelve
  pl.setPosition(1000+D.Vision-20,1000); iav(sk,'Mirada').setNumber(180); sk.getVariables().get('Stats').getChild('VidaActual').add(-5); piensa(); assert.equal(A().Estado,'persigue','al recibir dano');
  { const mu=map.svars.get('EstadosGame').getChild('Muerte'), m0=mu.getAsNumber(); mu.setNumber(1); sk.setPosition(1100,1000); piensa(); assert.equal(A().Estado,'vuelve','jugador muerto'); mu.setNumber(m0); }
  // patrulla de radio: en guardia pasea cerca de su puesto, mas despacio
  const Pt=DEF.IA.Patrulla; pl.setPosition(1600,1000); sk.setPosition(1000,1000); pon(sk,'guardia'); piensa(); sk.lsIA.espera=0; sk.pf.dest=null; piensa();
  assert(sk.lsIA.pat && Math.hypot(sk.lsIA.pat[0]-1000,sk.lsIA.pat[1]-1000)<=Pt.Radio+12,'punto dentro del radio'); assert(sk.pf.dest,'camina'); assert.equal(sk.pf.v,65*Pt.Velocidad,'velocidad de patrulla');
  anda(12); assert.equal(A().Estado,'guardia'); assert(Math.hypot(sk.x-1000,sk.y-1000)<=Pt.Radio+12,'no se aleja de su puesto');
  // lejos del jugador duerme: ni patrulla ni pide rutas
  pl.setPosition(1000+cfg.DistActiva+200,1000); sk.pf.n=0; sk.lsIA.pat=null; sk.lsIA.espera=0; piensa(20); assert.equal(sk.pf.n,0,'lejos no gasta rutas'); assert.equal(sk.lsIA.t,cfg.TickLejos);
  // ruido: un disparo cerca le hace investigar (sin combate); correr se oye de mas lejos que andar
  const calla=()=>{ sk.setPosition(1000,1000); sk.pf.dest=null; sk.pf.sp=0; pon(sk,'guardia'); iav(sk,'MiradaBase').setNumber(180); iav(sk,'Mirada').setNumber(180); sk.lsIA.antes='guardia'; sk.lsIA.espera=1e9; };
  const RZ=G('DatosGame').getChild('Config').getChild('Ruido').toJSObject();
  pl.setPosition(1300,1000); calla(); Niv.setNumber(100); piensa(); assert.equal(A().Estado,'investiga','oye el disparo'); assert.equal(enc(),0,'oir no es combate'); assert.deepEqual([A().UltX,A().UltY],[1300,1000]);
  const dPrueba=D.Oido*(RZ.Andar+RZ.Correr)/200; pl.setPosition(1000+dPrueba,1000); calla(); Niv.setNumber(RZ.Andar); piensa(); assert.equal(A().Estado,'guardia','andando no te oye');
  Niv.setNumber(RZ.Sigilo); piensa(); assert.equal(A().Estado,'guardia','sigilo tampoco');
  Niv.setNumber(RZ.Correr); piensa(); assert.equal(A().Estado,'investiga','corriendo si'); Niv.setNumber(0);
  // ruido suelto (explosion): va al ruido, una sola vez, y caduca; tambien despierta a los lejanos
  pl.setPosition(5000,5000); calla(); map.lsRuidos=[]; LI().ruido(map,1200,1000,100); piensa(); assert.equal(A().Estado,'investiga'); assert.deepEqual([A().UltX,A().UltY],[1200,1000]);
  calla(); piensa(); assert.equal(A().Estado,'guardia','el mismo ruido no cuenta dos veces'); for(let i=0;i<60;i++) run(IA,map); assert.equal(map.lsRuidos.length,0,'caduca');
  // aviso: el acechador que te ve llama a los que tiene cerca
  { const ac=nace('SkornAcechador',1100,1300,{Mirada:180}), AC=map.lsIADefs.Enemigos.SkornAcechador.IA.Deteccion; vivos=[sk,ac]; AC.Reaccion=0; AC.Avisa=400; calla(); pl.setPosition(900,1300); piensa(); piensa();
    assert.equal(ver(ac).Estado,'persigue'); assert.equal(ac.lsIA.motivo,'vista'); assert.equal(A().Estado,'guardia','la llamada tarda'); assert(ac.lsIA.tAviso>0);
    map.getGame().lsEnemigos.aturdir(ac,0.3); for(let i=0;i<200;i++) run(IA,map); assert.equal(A().Estado,'guardia','aturdirlo la corta'); assert.equal(ac.lsIA.tAviso,0);
    ac.vars.get('IA').getChild('Estado').setString('guardia'); let t=0; while(A().Estado==='guardia'&&t++<200) piensa(); assert(ac.lsIA.motivo==='vista'&&t>3,'tarda '+t); assert.equal(A().Estado,'investiga','avisado'); assert.equal(sk.lsIA.motivo,'aviso','sabe que se lo han dicho'); assert.deepEqual([A().UltX,A().UltY],[900,1300],'va hacia el jugador'); ac.deleteFromScene(); }
  sk.deleteFromScene(); map.lsRuidos=[];
  // patrulla por puntos: Ruta en el enemigo, PuntoPatrulla en el mapa, en orden y en bucle
  { pl.setPosition(1500,2000); const pt=[[1000,2000,1],[1096,2000,2],[1096,2096,3]].map(q=>{ const o=map.createObject('PuntoPatrulla'); o.setPosition(q[0],q[1]); o.getVariables().get('Ruta').setString('R1'); o.getVariables().get('Orden').setNumber(q[2]); return o; });
    map.lsIADefs=null; const g=nace('Skorn',1090,2010,{Ruta:'R1',Mirada:180}); vivos=[g]; piensa(); assert(pt.every(o=>o.hidden),'marcadores ocultos'); map.lsIADefs.Enemigos.Skorn.IA.Patrulla.Espera=0.1; map.lsIADefs.Enemigos.Skorn.IA.Deteccion.Vision=0;
    const vis=[]; for(let i=0;i<80&&vis.length<4;i++){ anda(0.3); const k=pt.findIndex(o=>Math.hypot(o.x-g.x,o.y-g.y)<14); if(k>=0&&vis[vis.length-1]!==k) vis.push(k); }
    assert.deepEqual(vis,[1,2,0,1],'entra por el mas cercano y sigue el orden: '+vis); const c=ver(g); assert(pt.some(o=>Math.hypot(o.x-c.CasaX,o.y-c.CasaY)<14),'su puesto avanza con la ruta'); [g,...pt].forEach(o=>o.deleteFromScene()); }
  // rango: guarda distancia y dentro de su franja se queda. fijo (torreta): apunta y ataca sin moverse
  { map.lsIADefs=null; const B=DG.getChild('RobotGuardia').getChild('Combate').getChild('Distancia').toJSObject(), t=nace('RobotGuardia',1000,3000,{Mirada:0}); vivos=[t]; pl.setPosition(1000+B.Minima-40,3000); piensa(); pon(t,'persigue'); piensa(60); assert(t.pf.dest&&Math.hypot(t.pf.dest[0]-pl.x,t.pf.dest[1]-pl.y)>=B.Minima*0.9,'demasiado cerca: se aparta '+t.pf.dest);
    pl.setPosition(1000+B.Preferida,3000); t.pf.dest=null; piensa(2); t.pf.dest=null; t.pf.n=0; t.lsIA.def.IA.Tactica.Exposicion=0; piensa(30); assert.equal(t.pf.n,0,'a buena distancia no se mueve'); assert.equal(ver(t).Ataca,1);
    // una caja no tapa la vista pero si la bala: no dispara y busca otro sitio con tiro limpio
    const cj=map.createObject('Contenedor'); cj.setPosition(1000+B.Preferida/2,3000); piensa(60); assert.equal(ver(t).Ataca,0,'no dispara a la caja'); assert.equal(ver(t).Estado,'persigue'); assert(t.pf.dest&&map.getGame().lsNav.recta(map,t.pf.dest[0],t.pf.dest[1],pl.x,pl.y,4)>1,'va a un sitio con tiro'); cj.deleteFromScene();
    // recargando, el prudente se cubre: sitio donde la caja para la bala; al acabar vuelve
    t.setPosition(1000,3000); t.pf.dest=null; pon(t,'guardia'); piensa(); pon(t,'persigue'); const cb=map.createObject('Contenedor'); cb.setPosition(960,3060); t.lsIA.def.IA.Tactica.Agresividad=0; t.lsIA.tac=null; t.lsArmado={recarga:true}; piensa(3);
    assert.equal(t.lsIA.tac.fase,'cubierto','a cubierto'); const cp=t.lsIA.tac.p; assert(map.getGame().lsNav.recta(map,cp[0],cp[1],pl.x,pl.y,4)<=1,'la caja le tapa'); t.lsArmado.recarga=false; t.setPosition(cp[0],cp[1]); t.pf.dest=null; piensa(t.lsIA.def.IA.Tactica.Recuperacion/0.016+5); assert.equal(t.lsIA.tac.fase,'','se recupera y sale'); 
    // malherido se cubre aunque sea agresivo; si el jugador recarga, no: sale y se acerca
    { delete t.lsIA.def.IA.Cura; const caso=(vida,rec)=>{ t.setPosition(1000,3000); t.pf.dest=null; Object.assign(t.lsIA,{tac:null,flanco:null}); t.lsIA.def.IA.Tactica.Agresividad=1; t.lsArmado.recarga=vida<1; const V=t.getVariables().get('Stats').getChild('VidaActual'); V.setNumber(t.getVariables().get('Stats').getChild('VidaMaxima').getAsNumber()*vida); t.lsIA.vVidaVista.setNumber(V.getAsNumber()); pl.getVariables().get('Armas').getChild('Recarga').getChild('Recargando').setNumber(rec); piensa(40); return t.lsIA.tac.fase; };
      assert.equal(caso(0.2,0),'cubierto','malherido: a cubierto'); t.lsIA.def.IA.Tactica.Agresividad=0; pl.setPosition(1000+B.Preferida*1.1,3000); caso(1,1); assert(t.pf.dest && t.pf.dest[0]>1000,'recargas: se acerca '+t.pf.dest); pl.getVariables().get('Armas').getChild('Recarga').getChild('Recargando').setNumber(0); }
    cb.deleteFromScene(); t.deleteFromScene();
    map.lsIADefs=null; const f=nace('Skorn',1000,3000,{Mirada:0}); vivos=[f]; LI().defs(map).Enemigos.Skorn.IA.Movimiento='fijo'; pl.setPosition(1020,3000); piensa(30); assert.equal(ver(f).Ataca,1); const p0=[f.x,f.y]; pl.setPosition(1200,3000); piensa(400); assert.deepEqual(f.pf.dest||p0,p0,'fijo: nunca va a otro sitio'); f.deleteFromScene(); }
  // perfil: un jefe cambia un estado sin tocar el resto
  { map.lsIADefs=null; let n=0; LI().PERFILES.Prueba={persigue:()=>{n++;}}; LI().defs(map).Jefes.SkornCapataz.Perfil='Prueba'; const j=nace('Skorn',1000,3000,{Mirada:0}); j.getVariables().get('Identificacion').getChild('Jefe').setString('SkornCapataz'); vivos=[j]; pl.setPosition(1040,3000); pon(j,'persigue'); run(IA,map); n=0; piensa(2); assert.equal(n,2,'usa su estado'); delete LI().PERFILES.Prueba; j.deleteFromScene(); }
  // reciclado: el motor reutiliza instancias borradas; preparar olvida la memoria anterior
  { const e=nace('Skorn',1000,3000); e.lsIA={viejo:1}; e.lsArmado={}; map.getGame().lsEnemigos.preparar(map,e,'Skorn',false); assert(!e.lsIA && !e.lsArmado); e.deleteFromScene(); }
  // cupo: muchos a la vez reparten sus rutas entre fotogramas
  { map.lsIADefs=null; const mu=[]; for(let i=0;i<12;i++) mu.push(nace('Skorn',1000+i*40,3000)); mu.forEach(e=>{ iav(e,'UltX').setNumber(1600); iav(e,'UltY').setNumber(3000); pon(e,'investiga'); }); pl.setPosition(1250,3600); vivos=mu; run(IA,map); mu.forEach(e=>{ e.pf.n=0; e.lsIA.nav.px=null; }); const nr=()=>mu.filter(e=>e.pf.n>0).length; piensa(); assert.equal(nr(),cfg.MaxRutasFrame,'cupo por fotograma'); piensa(4); assert.equal(nr(),12,'todos la acaban teniendo'); mu.forEach(e=>e.deleteFromScene()); }
  map.lsIADefs=null; map.lsRuidos=[];
  // ruido.js: nivel segun lo que haces y baja con el tiempo
  { const RU=codeHas('// Ruido del jugador'), mv=pl.getVariables().get('Movimiento'), spv=pl.getVariables().get('Sprint');
    mv.getChild('EstaMoviendose').setNumber(1); run(RU,map); assert.equal(Niv.getAsNumber(),RZ.Andar,'andar');
    spv.getChild('Activo').setNumber(1); run(RU,map); assert.equal(Niv.getAsNumber(),RZ.Correr,'correr'); spv.getChild('Activo').setNumber(0);
    G('Mapa').getChild('Combate').getChild('Ruido').setNumber(1); G('Expedicion').getChild('ArmaActual').getChild('Stats').getChild('Ruido').setNumber(85); run(RU,map);
    assert.equal(Niv.getAsNumber(),85,'disparo con el ruido del arma'); assert.equal(G('Mapa').getChild('Combate').getChild('Ruido').getAsNumber(),0,'disparo consumido');
    mv.getChild('Sigilo').setNumber(1); for(let i=0;i<200;i++) run(RU,map); assert.equal(Niv.getAsNumber(),RZ.Sigilo,'baja hasta sigilo');
    const RA=pl.getVariables().get('Rodar').getChild('Activo'); RA.setNumber(1); run(RU,map); assert.equal(Niv.getAsNumber(),G('DatosGame').getChild('Config').getChild('Ruido').getChild('Rodar').getAsNumber(),'rodar agachado suena (fase 68)'); RA.setNumber(0); for(let i=0;i<200;i++) run(RU,map);
    mv.getChild('EstaMoviendose').setNumber(0); mv.getChild('Sigilo').setNumber(0); for(let i=0;i<50;i++) run(RU,map); assert.equal(Niv.getAsNumber(),0,'quieto = silencio');
    assert(map.lsRuidoDib && map.lsRuidoTxt.text==='RUIDO','medidor'); }
  pl.setPosition(500,400); }
// lo explorado de cada nivel (fase 175, C2): el texto que se guarda, su tamano y lo que hace la carga. Andar por los mapas: val/carto.js
{ const g=hub.getGame(), x0=run(codeMarked('// Cartografia (Sis_Nivel'),hub); const C=g.lsCarto, h=(id,n,y)=>({Id:id,Celdas:Array.from({length:n},(_,i)=>i+','+y)}), pl=C.prepara({Habitaciones:[h('H1',1,0),h('H40',6,1),h('H7',4,2)]});
  const t=C.escribir(pl,new Set(['0,0','0,1','5,1','0,2','1,2','2,2','3,2'])); assert.equal(t,'1 14.12 7'); assert.deepEqual([...C.leer(pl,t)].sort(),['0,0','0,1','0,2','1,2','2,2','3,2','5,1']);
  ['','x','1.','zz','<b>','1a.zz','7.'].forEach(q=>assert.equal(C.leer(pl,q).size,0,q)); assert.deepEqual([...C.leer(pl,'99 40 14.0001 7.1ffff')],['0,2'],'un Id que no existe o cifras de mas no enseñan nada');
  const gr=C.prepara({Habitaciones:Array.from({length:400},(_,i)=>h('H'+(i+1),i%5?1:4,i))}), medio=new Set(); gr.Habitaciones.forEach(q=>q.Celdas.forEach((c,i)=>{ if(q.Celdas.length===1||i<3) medio.add(c); })); assert(C.escribir(gr,medio).length*30<100000,'30 niveles de 400 salas: '+C.escribir(gr,medio).length*30);
  const PF=G('Perfil'), m0=PF.getChild('Marcadores').toJSObject(); C.marcar('Nivel0',3,4,0,1); C.marcar('Nivel1',9,9,0,1); C.marcar('Nivel1',7,8,0,1); assert.deepEqual([C.marcas('Nivel0'),C.marcas('Nivel1')],[[{X:3,Y:4}],[{X:7,Y:8}]],'cada nivel tiene su marca'); C.marcar('Nivel0',3,4,1,1); assert.deepEqual([C.marcas('Nivel0').length,C.marcas('Nivel1').length],[0,1]); PF.getChild('Marcadores').fromJSObject(m0); }
// dificultad por nivel (fase 173, P2.4)
{ const sc=mkScene('Mapa_Nivel1'), E=G('Expedicion'), a0=[E.getChild('Estado').getAsString(),E.getChild('MapaActual').getAsString()], Mp=G('DatosGame').getChild('Mapas').getChild('Nivel1'), S=G('DatosGame').getChild('Enemigos').getChild('Skorn').toJSObject(), aj=toJS(proj.variables.find(v=>v.name==='DatosGame')).Mapas.Nivel1.Ajustes; run(codeMarked('// Sis_Enemigos: libreria'),sc); sc.game.lsInv=Lib;
  const limpia=()=>{ sc.game.lsDatos.limpiar(); hub.getGame().lsDatos.limpiar(); }; Mp.getChild('Ajustes').fromJSObject(aj); limpia(); const mide=(est,m)=>{ E.getChild('Estado').setString(est); E.getChild('MapaActual').setString(m); const e=sc.createObject('Skorn'); sc.game.lsEnemigos.preparar(sc,e,'Skorn'); return [e.vars.get('Stats').getChild('VidaActual').getAsNumber(),e.vars.get('Stats').getChild('VidaMaxima').getAsNumber(),e.vars.get('Ataque').getChild('Dano').getAsNumber()]; };
  assert.deepEqual(mide('EnCurso','Nivel0'),[S.Stats.Vida,S.Stats.Vida,S.Combate.Dano]); const v=Math.round(S.Stats.Vida*aj.Vida); assert(v>S.Stats.Vida); assert.deepEqual(mide('EnCurso','Nivel1'),[v,v,S.Combate.Dano*aj.Dano],'mas duro en el Nivel 1'); assert.deepEqual(mide('Terminada','Nivel1'),[S.Stats.Vida,S.Stats.Vida,S.Combate.Dano],'fuera de una expedicion, nada');
  E.getChild('Estado').setString(a0[0]); E.getChild('MapaActual').setString(a0[1]); Mp.removeChild('Ajustes'); limpia(); }
// final de curacion y vida baja (fase 171, P1.6)
{ // por que te busca cada enemigo (P4.1)
  const sc=mkScene('Mapa_Nivel1'), MA=codeMarked('// Marcas de combate'), pl=sc.getObjects('Player')[0], g=sc.game, C=G('DatosGame').getChild('Config').toJSObject(), c=C.Marcas.Enemigo, E0=g.lsEnemigos, op=G('ConfigGame').getChild('Juego').getChild('MarcasCombate'), op0=op.getAsNumber(); op.setNumber(1); sc.lsExpedicion={};
  const e=sc.createObject('Skorn'), v=e.getVariables(); pl.setPosition(500,500); e.setPosition(560,500); sc.getLayer('').getCameraX=()=>500; sc.getLayer('').getCameraY=()=>500; let ve=true; g.lsEnemigos={nombres:()=>['Skorn'],despejado:()=>ve};
  const q=e.lsIA={ objetivo:pl, vEstado:v.get('IA').getChild('Estado'), vMuriendo:v.get('Estado').getChild('Muriendo'), def:G('DatosGame').getChild('Enemigos').getChild('Skorn').toJSObject(), motivo:'ruido', tAviso:0, tAlarma:0, tE:0, tL:0, llego:false, ve:true };
  const ll=[]; run(MA,sc); const mo=g.lsMarcas.motivo; g.lsMarcas.motivo=function(D,c,cual,x,y,r,color,lleno,k){ ll.push({cual,color,lleno,k}); mo.apply(this,arguments); }; const f=(est,n=1)=>{ q.vEstado.setString(est); for(let i=0;i<n;i++){ ll.length=0; run(MA,sc); } return ll[0]; };
  assert.equal(f('guardia'),undefined); assert.equal(f('investiga').cual,'ruido'); assert.equal(ll[0].color,c.Sospecha); q.motivo='vista'; q.tE=q.def.IA.Deteccion.Reaccion/2; assert(Math.abs(f('alerta').lleno-.5)<1e-9); q.llego=true; q.tL=q.def.IA.Deteccion.Olvido*.75; assert(Math.abs(f('busca').lleno-.25)<1e-9,'cuanto le queda por buscarte');
  q.vEstado.setString('guardia'); run(MA,sc); assert.equal(f('persigue').color,c.Visto); assert.equal(f('persigue',Math.ceil(c.Dura/0.016)+20),undefined,'se quita solo'); q.tAviso=C.IA.AvisoTarda/3; assert(Math.abs(f('persigue').lleno-2/3)<1e-9,'llama a otros'); assert.equal(ll[0].cual,'aviso'); q.tAviso=0; q.motivo='aviso'; f('guardia'); f('investiga'); q.motivo='golpe'; f('persigue');
  ve=false; assert.equal(f('investiga',30),undefined,'detras de un muro no sale'); ve=true; assert(f('investiga',30)); op.setNumber(0); assert.equal(f('investiga'),undefined,'se apaga en Opciones'); op.setNumber(1); e.setPosition(5000,500); assert.equal(f('investiga',30),undefined,'fuera de la pantalla no'); e.setPosition(560,500); q.objetivo={}; assert.equal(f('investiga',30),undefined,'si pelea con otro, no');
  op.setNumber(op0); g.lsEnemigos=E0; g.lsMarcas.motivo=mo; }
{ const sc=mkScene('Mapa_Nivel1'), MA=codeMarked('// Marcas de combate'), pl=sc.getObjects('Player')[0], V=pl.getVariables().get('Vida'), C=G('DatosGame').getChild('Config').getChild('Marcas').toJSObject(), P=sc.getVariables().get('EstadosGame').getChild('Pausa');
  sc.lsExpedicion=sc.lsExpedicion||{}; run(MA,sc); const M=sc.lsMarcasE, vida=f=>{ V.getChild('Maxima').setNumber(100); V.getChild('Actual').setNumber(100*f); }, op=[], tira=()=>{ op.length=0; run(MA,sc); return op.length?Math.max(...op):0; };
  vida(1); tira(); assert(!M.borde,'sano: sin borde'); vida(C.VidaBaja.Desde*0.9); tira(); assert(M.borde&&M.borde.layer==='Interfaz'); const D=M.borde, so=D.setFillOpacity; D.setFillOpacity=function(a){ op.push(a); return so.call(this,a); };
  const late=f=>{ vida(f); let m=0; for(let i=0;i<120;i++) m=Math.max(m,tira()); return m; }, a=late(C.VidaBaja.Desde*0.9), b=late(0.02); assert(a>0&&b>a&&b<=C.VidaBaja.Opacidad&&b<255,'late mas fuerte con menos integridad');
  vida(0); assert.equal(tira(),0,'muerto: nada'); vida(0.1); P.setNumber(1); assert.equal(tira(),0,'en pausa: nada'); P.setNumber(0); vida(1); assert.equal(tira(),0,'curado: se va');
  const aros=[]; sc.game.lsMarcas.cura(sc); run(MA,sc); assert(M.dib); M.dib.drawCircle=(x,y,r)=>aros.push(r); run(MA,sc); run(MA,sc); assert(aros.length===2&&aros[1]>aros[0]&&aros[0]>=C.Cura.Radio,'el aro se abre'); for(let i=0;i<80;i++) run(MA,sc); aros.length=0; run(MA,sc); assert.equal(aros.length,0,'y se apaga'); }
// marcas de combate (fase 138, lsMarcas): de que lado llega el dano, acierto y muerte
{ const sc=mkScene('Mapa_Nivel1'), MA=codeMarked('// Marcas de combate'), g0=G('Expedicion').toJSObject(), son=[], S0=map.getGame().lsSonido, pl=sc.getObjects('Player')[0], pv=pl.getVariables(), C=G('DatosGame').getChild('Config').getChild('Marcas').toJSObject(), Ki=G('Expedicion').getChild('Stats').getChild('Kills');
  run(codeMarked('// Sis_Enemigos: libreria'),sc); sc.game.lsSonido={tocar:(s,n)=>son.push(n),pide:n=>son.push(n)}; run(MA,sc); const M=()=>sc.lsMarcasE, L=sc.game.lsMarcas; assert.equal(typeof L.version,'number'); assert(!M().dib,'sin nada que ensenar no crea nada');
  const pega=(x,y,fuente)=>{ pl.lsGolpeDe=x===null?null:[x,y]; pv.get('Dano').getChild('Fuente').setString(fuente||''); L.dano(sc,pl); return M().golpes.map(q=>Math.round(q.a)); };
  assert.deepEqual(pega(pl.x+100,pl.y),[0],'por la derecha'); assert.deepEqual(pega(pl.x+100,pl.y+20),[11],'casi del mismo lado: el mismo arco'); assert.deepEqual(pega(pl.x,pl.y-50),[11,-90],'otro lado: otro arco');
  const e=sc.createObject('SkornBruto'); e.setPosition(pl.x-60,pl.y); assert.deepEqual(pega(null,0,'SkornBruto'),[11,-90,180],'cuerpo a cuerpo: el que te ha pegado'); assert.equal(pega(null,0,'SangradoLeve').length,3,'un estado no tiene lado'); assert.equal(pega(pl.x,pl.y,'Explosion').length,3,'a tus pies tampoco');
  const pts=[]; run(MA,sc); const D=M().dib; assert.equal(D.layer,'Interfaz'); D.drawPathLineTo=(x,y)=>pts.push([x,y]); M().golpes=M().golpes.slice(0,1); M().golpes[0].a=0; sc.cam.x=pl.x-40; sc.cam.y=pl.y; run(MA,sc);
  assert(pts.every(q=>q[0]>640+40*2.5) && Math.abs(Math.max(...pts.map(q=>q[0]))-(740+C.Dano.Radio+C.Dano.Grosor+C.Dano.Punta))<1,'alrededor del jugador, tambien con la camara adelantada'); for(let i=0;i<C.Dano.Dura/0.016+2;i++) run(MA,sc); assert.equal(M().golpes.length,0,'se apaga');
  // acierto: al danar a un enemigo; la muerte sale al subir la cuenta y tapa al acierto
  const E=sc.game.lsEnemigos; assert(E.danar(e,5)); assert.equal(M().tiro.cual,'Acierto'); assert(!E.danar(e,0)); assert.deepEqual(son,[C.Acierto.Sonido]); const li=[]; D.drawLineV2=(...q)=>li.push(q); run(MA,sc); assert.equal(li.length,8,'cuatro rayas con borde');
  Ki.setNumber(Ki.getAsNumber()+1); run(MA,sc); assert.equal(M().tiro.cual,'Muerte'); E.danar(e,5); assert.equal(M().tiro.cual,'Muerte','no la pisa un acierto'); assert.deepEqual(son,[C.Acierto.Sonido,C.Muerte.Sonido]);
  for(let i=0;i<C.Muerte.Dura/0.016+2;i++) run(MA,sc); assert.equal(M().tiro,null); [C.Acierto.Sonido,C.Muerte.Sonido].forEach(n=>assert(G('DatosGame').getChild('Sonidos').hasChild(n),n)); G('Expedicion').fromJSObject(g0); }
// balas (fase 107): se mira el tramo recorrido. Rapidas a pocos FPS no se saltan a nadie; muro, caja, penetracion, jugador y arma metida en el muro
{ const EL=map.getGame().lsEnemigos, pl=map.getObjects('Player')[0], PD=pl.getVariables().get('Dano'), X0=6000, Y=2600, px=pl.x, py=pl.y; run(codeMarked('// Navegacion de enemigos'),map); run(codeMarked('// Armas en mano'),map); run(codeMarked('// Explosivos (Sis_Armas'),map);
  const W=map.getGame().lsArmas, BA=codeMarked('// Balas en vuelo'), arma=map.createObject('Arma'); arma.lsDueno={}; const st={ObjetoProyectil:'Bala',AnimProyectil:'',VelocidadProyectil:1000,DistanciaMax:600};
  const en=x=>{ const e=map.createObject('Skorn'); e.setPosition(x,Y); EL.preparar(map,e,'Skorn',false); e.getVariables().get('Estado').getChild('Inicializado').setNumber(1); return e; }, dp=e=>e.getVariables().get('Dano').getChild('Pendiente').getAsNumber();
  const tira=(o,x)=>{ arma.setPosition(x===undefined?X0:x,Y); arma.setAngle(0); W.disparar(map,arma,st,Object.assign({id:'Pistola',dano:10,enemigo:'',desde:[X0,Y]},o)); return map.getObjects('Bala').slice(-1)[0]; };
  const vuela=(b,paso)=>{ for(let i=0;i<20&&!b.dead;i++){ b.setX(b.x+paso); run(BA,map); } };
  pl.setPosition(0,0); const a=en(X0+130), b=en(X0+260); let q=tira({}); vuela(q,90); assert.equal(dp(a),10,'90 px por fotograma y no se lo salta'); assert(q.dead); assert(Math.abs(q.x-(X0+114))<=3,'se queda en el punto de impacto: '+q.x); assert.equal(dp(b),0,'sin penetracion para en el primero');
  q=tira({penetracion:1}); vuela(q,30); assert.deepEqual([dp(a),dp(b)],[20,10],'atraviesa uno: cada cuerpo una sola vez'); q=tira({penetracion:5}); vuela(q,500); assert.deepEqual([dp(a),dp(b)],[30,20],'dos en el mismo tramo');
  const cj=map.createObject('Contenedor'); cj.setPosition(X0+60,Y); q=tira({}); vuela(q,90); assert(q.dead); assert.equal(dp(a),30,'la caja para la bala'); cj.deleteFromScene();
  const mu=map.createObject('Colisiones'); mu.muro=[X0+30,X0+40]; q=tira({},X0+50); vuela(q,20); assert(q.dead&&q.x<=X0+30,'la boca del arma al otro lado del muro: no pasa'); assert.equal(dp(a),30); mu.deleteFromScene();
  pl.setPosition(X0+400,Y); PD.getChild('Pendiente').setNumber(0); q=tira({enemigo:'RobotGuardia'}); vuela(q,90); assert.equal(PD.getChild('Pendiente').getAsNumber(),10,'la del robot hiere al jugador'); assert.equal(PD.getChild('Fuente').getAsString(),'RobotGuardia'); assert.equal(dp(a),30,'y no a otros enemigos');
  // pelea de bandos (fase 160): hiere al otro bando, nunca al suyo; no es un acierto tuyo; si estas delante, a ti
  { const MK=map.getGame().lsMarcas; let ac=0; map.getGame().lsMarcas={acierto(){ ac++; }}; a.lsBando='A'; b.lsBando='B'; q=tira({enemigo:'RobotGuardia',bando:'A'}); vuela(q,90); assert.deepEqual([dp(a),dp(b)],[30,30],'pasa al suyo y da al otro'); assert.equal(ac,0); assert.equal(b.getVariables().get('Dano').getChild('Tipo').getAsString(),'Rival'); assert.equal(PD.getChild('Pendiente').getAsNumber(),10);
    pl.setPosition(X0+60,Y); q=tira({enemigo:'RobotGuardia',bando:'A'}); vuela(q,500); assert.deepEqual([dp(b),PD.getChild('Pendiente').getAsNumber()],[30,20],'el jugador estaba antes'); a.lsBando=b.lsBando=''; map.getGame().lsMarcas=MK; }
  { const d0=[dp(a),dp(b)]; q=tira({vista:1,dano:99}); vuela(q,90); assert(q.dead&&Math.abs(q.x-(X0+114))<=3,'la bala de un amigo se ve chocar'); assert.deepEqual([dp(a),dp(b)],d0,'y no hiere (EST-91)'); const n=map.getObjects('Bala').length; W.amigo(map,arma,'Rifle'); W.amigo(map,arma,'Lanzamisiles'); const v=map.getObjects('Bala').slice(n); assert(v.length>=2&&v.every(z=>z.lsTramo.vista&&!z.vars.get('ExplosionPropia').getAsString()&&z.vars.get('DanoPropio').getAsNumber()===0)); v.slice().forEach(z=>z.deleteFromScene()); }
  PD.getChild('Pendiente').setNumber(0); PD.getChild('Fuente').setString(''); a.deleteFromScene(); b.deleteFromScene(); arma.deleteFromScene(); pl.getVariables().get('Armas').getChild('Impacto').setNumber(0); map.getObjects('Effect_Arma').slice().forEach(o=>o.deleteFromScene()); pl.setPosition(px,py); }
// integridad, dano estructural, estados, armadura y tratamientos
{ const SUP=codeMarked('// Supervivencia en expedicion'), SAL=SALSTA(); const pl=map.getObjects('Player')[0]; const pv=pl.getVariables();
  const Cu=()=>pv.get('Curacion').toJSObject(), RBv=G('Expedicion').getChild('Robot'), RB=()=>RBv.toJSObject(); const moch=G('Expedicion').getChild('Mochila');
  const R=()=>{ run(SAL,map); run(SUP,map); run(SAL,map); }; const vida=()=>pv.get('Vida').toJSObject(); const vel=()=>pv.get('Movimiento').getChild('VelocidadActual').getAsNumber();
  const SV=G('DatosGame').getChild('Supervivencia').toJSObject(), ES=G('DatosGame').getChild('Estados').toJSObject(), EB=G('DatosGame').getChild('Enemigos').getChild('SkornBruto').getChild('Combate').getChild('Efectos').toJSObject();
  const sinRep=()=>Lib.quitar(moch,e=>['reparacion','pieza','armadura'].includes(Lib.def(e.ItemId).Tipo),99);
  const cuantas=id=>Lib.contar(moch,e=>e.ItemId===id), uso=()=>(moch.toJSObject().find(e=>e.uid===Cu().Uid)||{}).ItemId;
  assert.deepEqual(RB(),{Actual:-1,Estructural:0,Estados:{}},'la expedicion empieza con el robot entero');
  sinRep(); R(); assert.deepEqual([vida().Actual,vida().Maxima],[SV.IntegridadBase,SV.IntegridadBase],'sano = IntegridadBase'); assert.equal(RB().Actual,SV.IntegridadBase);
  const ranura=(i,id)=>Lib.rapidoAsignar(i,id), RP=()=>G('Expedicion').getChild('Rapido').getChild('Sel').getAsNumber(); G('Expedicion').getChild('Rapido').fromJSObject({Sel:0});
  inp('Curar',1); R(); inp('Curar',0); assert(/Ranura 1 vacia/.test(map.lsAviso.texto),'ranura vacia: no hace nada'); ranura(0,'Cinta'); inp('Curar',1); R(); inp('Curar',0); assert(/Sin existencias/.test(map.lsAviso.texto),'sin existencias'); Lib.meter(moch,Lib.nueva('Cinta',1),'Mochila'); inp('Curar',1); R(); inp('Curar',0); assert(/No hace nada/.test(map.lsAviso.texto),'integridad llena: no sirve'); assert.equal(Cu().Usando,0); assert.equal(cuantas('Cinta'),1,'no se gasta nada'); sinRep();
  const old=Math.random;
  const golpe=(d,fuente,r)=>{ Math.random=()=>r===undefined?0.99:r; pv.get('Dano').getChild('Pendiente').setNumber(d); pv.get('Dano').getChild('Fuente').setString(fuente||''); R(); Math.random=old; run(SAL,map); };
  { const GM=map.getGame(), m0=GM.lsMarcas, de=[]; GM.lsMarcas={dano:(s,p)=>de.push(p.lsGolpeDe)}; pl.lsGolpeDe=[1,2]; golpe(20); assert.deepEqual(de,[[1,2]],'el golpe que entra avisa de su lado'); assert.equal(pl.lsGolpeDe,null,'y se olvida'); GM.lsMarcas=m0; }
  { const a0=vida().Actual, dt=map.getTimeManager().getElapsedTime()/1000, G0=pl.lsGolpes, tick=s=>{ for(let t=0;t<s;t+=dt) R(); }; pl.lsPeligro='Toxico'; tick(3.1); assert(RB().Estados.Toxico,'zona peligrosa: su estado'); assert.equal(vida().Actual,a0-3*ES.Toxico.DanoTick); assert.equal(RB().Estados.Toxico.Pilas,1); assert.equal(pl.lsGolpes,G0,'no cuenta como golpe: no cierra la caja'); pl.lsPeligro=''; tick(ES.Toxico.Duracion+0.1); assert.deepEqual(RB().Estados,{},'fuera se va solo'); RBv.getChild('Actual').setNumber(a0); pv.get('Dano').getChild('Fuente').setString(''); R(); }
  assert.equal(vida().Actual,80,'golpe sin efectos'); assert.equal(RB().Estructural,0); assert.deepEqual(RB().Estados,{}); assert.equal(pv.get('Dano').getChild('Pendiente').getAsNumber(),0);
  golpe(EB.DanoMin-1,'SkornBruto',0); assert.equal(RB().Estructural,0,'golpe flojo: sin efectos (DanoMin)'); assert.equal(vida().Actual,80-EB.DanoMin+1);
  assert.equal(pv.get('Dano').getChild('Fuente').getAsString(),'SkornBruto','fase 91: la Fuente queda para el aviso de golpe (lo borra el evento)');
  { const ri=G('DatosGame').getChild('Config').getChild('Jugador').getChild('Rodar').getChild('Inmune'), ra=pv.get('Rodar').getChild('Activo'), v0=vida().Actual; ri.setNumber(1); ra.setNumber(1); golpe(20,'SkornBruto',0); assert.equal(vida().Actual,v0,'rodar inmune: sin dano'); assert.equal(pv.get('Dano').getChild('Fuente').getAsString(),'','rodar inmune: sin aviso'); ri.setNumber(0); ra.setNumber(0); }
  RBv.getChild('Actual').setNumber(80); golpe(20,'SkornBruto',0);
  assert.equal(RB().Estructural,EB.Estructural.Min,'dano estructural del bruto'); assert.equal(vida().Maxima,SV.IntegridadBase-EB.Estructural.Min,'baja la maxima'); assert.equal(vida().Actual,60);
  assert.equal(RB().Estados.SangradoGrave.Pilas,1,'fuga grave'); assert(/Fuga grave/.test(map.lsAviso.texto),'aviso');
  golpe(20,'SkornBruto',0); golpe(20,'SkornBruto',0); assert.equal(RB().Estados.SangradoGrave.Pilas,ES.SangradoGrave.MaxApilado,'acumula con tope');
  RBv.getChild('Estructural').setNumber(SV.EstructuralMax-1); RBv.getChild('Actual').setNumber(50); golpe(20,'SkornBruto',0);
  assert.equal(RB().Estructural,SV.EstructuralMax,'tope EstructuralMax'); assert.equal(vida().Maxima,Math.max(SV.IntegridadMinima,SV.IntegridadBase-SV.EstructuralMax),'nunca bajo IntegridadMinima');
  RBv.fromJSObject({Actual:60,Estructural:0,Estados:{SangradoGrave:{Pilas:2,Resto:0,Tick:1}}}); run(SAL,map);
  for(let i=0;i<63;i++) R(); assert.equal(vida().Actual,60-ES.SangradoGrave.DanoTick*2,'tick de fuga x pilas'); assert.equal(pv.get('Dano').getChild('Fuente').getAsString(),'SangradoGrave','fase 91: cada tick avisa con el id del estado');
  golpe(999); assert.equal(vida().Actual,0,'integridad a 0 = caido (no hay muerte por cabeza)');
  // tratamientos: Q elige quitar estados > integridad > estructural; cortar no gasta
  RBv.fromJSObject({Actual:50,Estructural:20,Estados:{SangradoLeve:{Pilas:1,Resto:40,Tick:1}}}); run(SAL,map);
  ranura(0,''); inp('Curar',1); R(); inp('Curar',0); assert.equal(Cu().Usando,0); assert(/vacia/.test(map.lsAviso.texto),'sin ranura: nada');
  Lib.meter(moch,Lib.nueva('KitReparacion',1),'Mochila'); Lib.meter(moch,Lib.nueva('Cinta',2),'Mochila'); Lib.meter(moch,Lib.nueva('PlacaBlindaje',1),'Mochila'); Lib.meter(moch,Lib.nueva('ChasisReforzado',1),'Mochila'); Lib.meter(moch,Lib.nueva('ChalecoEstandar',1),'Mochila');
  inp('Curar',1); R(); inp('Curar',0); assert.equal(Cu().Usando,0,'E con ranura vacia: no elige solo');
  ranura(0,'KitReparacion'); ranura(1,'Cinta'); ranura(2,'PlacaBlindaje'); assert.deepEqual(Lib.rapidoSlots(),['KitReparacion','Cinta','PlacaBlindaje']); assert(!Lib.rapidoAsignar(0,'Arma_Pistola')&&!Lib.rapidoAsignar(5,'Cinta'),'incompatible o fuera de rango');
  inp('Rapido',1); R(); inp('Rapido',0); assert.equal(RP(),1,'Q: 1 -> 2'); inp('Rapido',1); R(); inp('Rapido',0); inp('Rapido',1); R(); inp('Rapido',0); assert.equal(RP(),0,'Q: vuelve a la 1'); assert.equal(Cu().Usando,0,'Q no usa nada'); assert.equal(cuantas('Cinta'),2);
  inp('Rapido',1); R(); inp('Rapido',0); inp('Curar',1); R(); inp('Curar',0); assert.equal(Cu().Usando,1); assert.equal(uso(),'Cinta','E usa solo la ranura elegida');
  run(SAL,map); assert.equal(vel(),VA*SV.FactorMovTratando,'tratando: mas lento');
  pv.get('Sprint').getChild('Activo').setNumber(1); R(); assert.equal(Cu().Usando,0,'correr corta'); pv.get('Sprint').getChild('Activo').setNumber(0); run(SAL,map); assert.equal(vel(),VA);
  inp('Curar',1); R(); inp('Curar',0); golpe(1); assert.equal(Cu().Usando,0,'un golpe corta'); assert(/no se gasta/.test(map.lsAviso.texto)); assert.equal(cuantas('Cinta'),2,'el objeto no se gasta');
  inp('Curar',1); R(); inp('Curar',0); map.lsInteraccion.props=[]; R(); assert(map.lsInteraccion.props.some(x=>x.startsWith('Curar:')&&x.includes('Sellador')),'progreso en pantalla');
  { const a=vida().Actual; for(let i=0;i<70;i++) R(); assert.equal(Cu().Usando,0); assert(!RB().Estados.SangradoLeve,'fuga sellada'); assert.equal(cuantas('Cinta'),1,'gasta una'); assert(vida().Actual>a+3,'y repara 5'); }
  inp('Curar',1); R(); inp('Curar',0); assert.equal(uso(),'Cinta','sin estados: Cinta repara 5');
  RBv.getChild('Actual').setNumber(vida().Maxima); run(SAL,map); R(); assert.equal(Cu().Usando,0,'ya no sirve: se corta');
  inp('Rapido',1); R(); inp('Rapido',0); assert.equal(RP(),2); inp('Curar',1); R(); inp('Curar',0); assert.equal(uso(),'PlacaBlindaje','integridad llena: dano estructural');
  for(let i=0;i<400;i++) R(); assert.equal(RB().Estructural,5,'kit estructural: -15'); assert.equal(vida().Maxima,SV.IntegridadBase-5);
  // inventario: piezas, armadura y tratamiento soltando sobre el robot
  RBv.fromJSObject({Actual:40,Estructural:0,Estados:{}}); run(SAL,map);
  inp('Inventario',1); frame(map,EXP,CONT,UI); assert(map.lsInvUI.abierto);
  const EQ=G('DatosGame').getChild('Jugador').getChild('Equipo').toJSObject();
  const xP=80+10*C, fila=i=>70+i*(2*C+26), rob=[xP+20,fila(4)+20+9], sl=k=>[xP+EQ[k].Pos.Col*(2*C+14)+10,fila(EQ[k].Pos.Fila)+10];
  const pos=id=>{ const e=moch.toJSObject().find(e=>e.ItemId===id); return [40+e.X*C+5,200+e.Y*C+5,e.uid]; };
  const arrastra=(a,b)=>{ mouse(map,a[0],a[1],true); frame(map,EXP,CONT,UI); mouse(map,b[0],b[1],true); frame(map,EXP,CONT,UI); mouse(map,b[0],b[1],false); frame(map,EXP,CONT,UI); };
  let [cx,cy]=pos('ChasisReforzado'); arrastra([cx,cy],sl('Cabeza')); assert.equal(E().Equipo.Cabeza.ItemId,'','el chasis no va en la cabeza');
  arrastra([cx,cy],sl('Torso')); assert.equal(E().Equipo.Torso.ItemId,'ChasisReforzado','chasis en el torso');
  run(SAL,map); assert.equal(vida().Maxima,SV.IntegridadBase+25,'la pieza sube la maxima');
  [cx,cy]=pos('ChalecoEstandar'); assert(!E().Equipo.Armadura,'ya no hay hueco Armadura'); arrastra([cx,cy],sl('Torso')); assert.equal(E().Equipo.Torso.ItemId,'ChalecoEstandar','chaleco = pieza de torso (cambia por el chasis)'); assert(moch.toJSObject().some(e=>e.ItemId==='ChasisReforzado'),'el chasis vuelve a la mochila'); run(SAL,map); assert.equal(vida().Maxima,SV.IntegridadBase,'sin chasis: maxima base');
  run(SAL,map); assert.equal(vel(),VA*0.95,'armadura estandar: algo mas lenta');
  frame(map,EXP,CONT,UI); const txts=()=>map.getObjects('UI_Inv_Texto').map(t=>t.text);
  assert(txts().some(t=>/INTEGRIDAD\s+40\/100/.test(t)),'integridad en el inventario'); assert(txts().some(t=>/Chaleco estandar\s+100\/100/.test(t)),'durabilidad');
  let [kx,ky,kuid]=pos('KitReparacion'); arrastra([kx,ky],rob); assert.deepEqual([Cu().Usando,Cu().Uid],[1,kuid],'tratamiento preparado'); assert(moch.toJSObject().some(e=>e.uid===kuid),'vuelve a la mochila');
  assert(txts().some(t=>/Reparando|REPARANDO/i.test(t)),'se ve que repara'); R(); assert(Cu().Progreso>0,'sin pausa: empieza al momento');
  inp('Inventario',1); frame(map,EXP,CONT,UI); assert(!map.lsInvUI.abierto); frame(map,EXP,CONT,UI);
  for(let i=0;i<200;i++) R(); assert.equal(vida().Actual,80,'kit basico +40'); assert(!moch.toJSObject().some(e=>e.uid===kuid),'gastado');
  // armadura: absorbe y se desgasta (Proteccion * dur/max + piezas)
  golpe(20); assert.equal(vida().Actual,66,'20 * (1 - 0.3)'); assert.equal(E().Equipo.Torso.Estado.Durabilidad,97,'desgaste = absorbido * 0.5');
  { // rodar protege (fase 141); Inmune = 0 lo quita; con Inmune = 1 el dano pendiente se descarta mientras rueda (ADR-035)
    const snapX=G('Expedicion').toJSObject(), snapV=pv.get('Vida').toJSObject(), RR=pv.get('Rodar').getChild('Activo'), IN=G('DatosGame').getChild('Config').getChild('Jugador').getChild('Rodar').getChild('Inmune'), v0=vida().Actual; IN.setNumber(0);
    RR.setNumber(1); golpe(10); assert(vida().Actual<v0,'rodando sin Inmune: te hacen dano'); const v1=vida().Actual;
    IN.setNumber(1); golpe(10); assert.equal(vida().Actual,v1,'rodando con Inmune: sin dano'); RR.setNumber(0); golpe(10); assert(vida().Actual<v1,'sin rodar: dano normal');
    G('Expedicion').fromJSObject(snapX); pv.get('Vida').fromJSObject(snapV); pv.get('Dano').getChild('Pendiente').setNumber(0);
  }
  // Santuario: el robot esta entero pero el chaleco ya NO se repara solo (servicio de pago del Taller, fase 50)
  const arm=E().Equipo.Torso; G('Perfil').getChild('Equipo').getChild('Torso').fromJSObject(arm); run(SAL,hub);
  assert.equal(G('Perfil').getChild('Equipo').getChild('Torso').getChild('Estado').getChild('Durabilidad').getAsNumber(),97,'sigue danada: no se repara gratis');
  G('Perfil').getChild('Equipo').getChild('Torso').fromJSObject(Lib.vacio());
  G('Expedicion').getChild('Equipo').getChild('Torso').fromJSObject(Lib.vacio());
  RBv.fromJSObject({Actual:-1,Estructural:0,Estados:{}}); sinRep(); run(SAL,map); }
// recoger lo que señalas con clic derecho / toque (fase 147); el izquierdo solo dispara. Contorno = lo elegido
{ const pl=map.getObjects('Player')[0], mk=(dx,id)=>{ const it=map.createObject('ItemRecolectable'); it.setPosition(pl.x+dx,pl.y); it.getVariables().get('ItemId').setString(id||'Chatarra'); it.getVariables().get('Cantidad').setNumber(1); it.getVariables().get('Recogido').setNumber(0); return it; };
  map.getObjects('ItemRecolectable').slice().forEach(o=>o.deleteFromScene()); map.lsSaqueo=null; const it=mk(20), cu=()=>Lib.contar(G('Expedicion').getChild('Mochila'),e=>e.ItemId==='Chatarra'), I=G('Input');
  assert(objDefs.ItemRecolectable.effects.some(e=>e.name==='Contorno'&&e.effectType==='Outline'&&e.disabled),'efecto Contorno');
  const ch0=cu(), en=(o,x)=>{ inp('ApuntarX',o.x+(x||2)); inp('ApuntarY',o.y+2); }, pulso=()=>{ inp('Tocar',1); inp('Apuntar',1); frame(map,EXP,CONT); inp('Tocar',0); };
  en(it); inp('Disparo',1); frame(map,EXP,CONT); assert(it.isEffectEnabled('Contorno')); assert.equal(I.getChild('Disparo').getAsNumber(),1,'señalar algo no impide disparar'); assert(!it.dead); inp('Disparo',0);
  pulso(); assert(it.dead,'clic derecho = recogido'); assert.equal(cu(),ch0+1); assert.equal(I.getChild('Apuntar').getAsNumber(),0,'ese clic no apunta'); inp('Apuntar',1); frame(map,EXP,CONT); assert.equal(I.getChild('Apuntar').getAsNumber(),0,'ni mientras lo mantienes'); inp('Apuntar',0); frame(map,EXP,CONT); inp('Apuntar',1); frame(map,EXP,CONT); assert.equal(I.getChild('Apuntar').getAsNumber(),1,'el siguiente si'); inp('Apuntar',0);
  const R=map.lsInteraccion.rango('Recoger'), medio=mk(R+8), lejos=mk(400); en(pl,-200); frame(map,EXP,CONT); assert(!medio.isEffectEnabled('Contorno'),'fuera del alcance normal'); en(lejos); pulso(); assert(!lejos.dead,'muy lejos no'); inp('Apuntar',0); en(medio); pulso(); inp('Apuntar',0); assert(medio.dead,'señalado llega un poco mas lejos');
  // toque: solo el fotograma en que tocas
  const tc=G('ConfigGame').getChild('Input').getChild('Tactil'), t0=tc.getAsNumber(); tc.setNumber(1); const b=mk(10); inp('TocarX',b.x); inp('TocarY',b.y); inp('Tocar',1); frame(map,EXP,CONT); inp('Tocar',0); assert(b.dead,'toque'); tc.setNumber(t0); lejos.deleteFromScene();
  // a traves de un muro no; encima de un mueble si. Mantener F recoge todo lo cercano; andar no corta; los clics se ponen en cola
  { const g=map.getGame(), E0=g.lsEnemigos, w=mk(40), F=()=>{ map.lsInteraccion.props=[]; frame(map,CONT); }; let corta=true; const N0=g.lsNivel; g.lsNivel={alMano:()=>!corta}; F(); assert(!map.lsSaqueo.sel,'tapado por un muro'); corta=false; F(); assert.equal(map.lsSaqueo.sel,w); g.lsNivel=N0;
    const RM=G('DatosGame').getChild('Config').getChild('Saqueo').getChild('Recogida').getChild('Max'); RM.setNumber(REC0); const n0=cu(), x=mk(5), y=mk(-20), mv=pl.getVariables().get('Movimiento').getChild('EstaMoviendose'); mv.setNumber(1);
    G('Interaccion').getChild('Tipo').setString('Recoger'); inp('Interactuar',1); inp('InteractuarMantener',1); F(); inp('Interactuar',0); for(let i=0;i<200;i++) F(); assert.equal(cu(),n0+3,'todo lo de alrededor, andando'); assert(w.dead&&x.dead&&y.dead); inp('InteractuarMantener',0); F();
    const p=mk(5), q=mk(-20); en(p); inp('Tocar',1); F(); en(q); F(); inp('Tocar',0); en(pl,300); for(let i=0;i<120;i++) F(); assert(p.dead&&q.dead,'en cola'); mv.setNumber(0); RM.setNumber(0); }
  run(codeMarked('// Controles en pantalla'),map); const TAC=codeMarked('// Apuntado + controles tactiles'); map.inputM.right=false; run(TAC,map); map.inputM.right=true; map.inputM.cx=700; map.inputM.cy=300; run(TAC,map);
  assert.deepEqual([G('Input').getChild('Tocar').getAsNumber(),G('Input').getChild('TocarX').getAsNumber()],[1,700],'pulsar el derecho = Tocar'); run(TAC,map); assert.equal(G('Input').getChild('Tocar').getAsNumber(),0,'solo el primer fotograma'); map.inputM.right=false; run(TAC,map); }
// apuntado con raton y controles tactiles
{ run(codeMarked('// Controles en pantalla'),map); const TAC=codeMarked('// Apuntado + controles tactiles'); const pl=map.getObjects('Player')[0], exp0=map.lsExpedicion; map.lsExpedicion=true; const I=()=>G('Input').toJSObject();
  const limpia=()=>['Arriba','Abajo','Izquierda','Derecha','Disparo','DisparoSoltar','Correr','CorrerSoltar','Inventario','Interactuar','InteractuarMantener','Arma1','Arma2','Atras','Curar','Recargar'].forEach(k=>inp(k,0));
  map.inputM.cx=900; map.inputM.cy=100; run(TAC,map); assert.deepEqual([I().ApuntarX,I().ApuntarY],[900,100],'raton apunta');
  { // fase 90: en movil (agente de usuario) el tactil se enciende solo, una vez por arranque; en escritorio no
    const TQ=G('ConfigGame').getChild('Input').getChild('Tactil'), gm=map.getGame(), nav=Object.getOwnPropertyDescriptor(globalThis,'navigator'); TQ.setNumber(0);
    gm.lsTactilAuto=false; run(TAC,map); assert.equal(TQ.getAsNumber(),0,'escritorio: sigue apagado');
    Object.defineProperty(globalThis,'navigator',{value:{userAgent:'Mozilla/5.0 (Linux; Android 14) Mobile'},configurable:true}); gm.lsTactilAuto=false; run(TAC,map); assert.equal(TQ.getAsNumber(),1,'Android: se enciende solo');
    TQ.setNumber(0); run(TAC,map); assert.equal(TQ.getAsNumber(),0,'una vez por arranque: Opciones lo puede apagar');
    if (nav) Object.defineProperty(globalThis,'navigator',nav); else delete globalThis.navigator; TQ.setNumber(0); map.lsTactil=null; }
  G('ConfigGame').getChild('Input').getChild('Tactil').setNumber(1); const B=G('DatosGame').getChild('Config').getChild('Tactil').getChild('Botones').toJSObject();
  limpia(); map.inputM.toques={2:[200,400]}; run(TAC,map); map.inputM.toques={2:[280,330]}; inp('Disparo',1); run(TAC,map);
  assert.deepEqual([I().Derecha,I().Arriba,I().Izquierda],[1,1,0],'joystick arriba-derecha'); assert.equal(I().Disparo,0,'tocar el joystick no dispara');
  assert(Math.abs(I().ApuntarX-pl.x-100*80/Math.hypot(80,70))<1,'sin enemigos apunta hacia donde mueves');
  limpia(); map.inputM.toques={2:[280,330],3:[B.Disparo.X,B.Disparo.Y]}; run(TAC,map); assert.equal(I().Disparo,1,'boton fuego');
  limpia(); map.inputM.toques={2:[280,330]}; run(TAC,map); assert.equal(I().DisparoSoltar,1,'soltar fuego');
  limpia(); map.inputM.toques={4:[B.Usar.X,B.Usar.Y]}; run(TAC,map); assert.deepEqual([I().Interactuar,I().InteractuarMantener],[1,1]);
  limpia(); run(TAC,map); assert.deepEqual([I().Interactuar,I().InteractuarMantener],[0,1],'solo al tocar / mientras pulsas');
  limpia(); map.inputM.toques={5:[B.Arma.X,B.Arma.Y]}; run(TAC,map); assert.equal(I().Arma1+I().Arma2,1,'cambiar arma');
  const sk=map.createObject('Skorn'); sk.setPosition(pl.x+150,pl.y); limpia(); map.inputM.toques={}; run(TAC,map); assert.deepEqual([I().ApuntarX,I().ApuntarY],[pl.x+150,pl.y],'auto-apuntado'); sk.deleteFromScene();
  assert(map.getObjects('UI_Inv_Texto').some(t=>t.text==='FUEGO'),'botones visibles');
  // apuntar con los dedos (fase 134): arrastrar FUEGO apunta a mano y con precision, aunque el dedo se salga; al soltar dispara hacia alli. MIRA se queda puesta hasta volver a tocarla. No apunta a lo que no se ve
  { const F=B.Disparo, D=G('DatosGame').getChild('Config').getChild('Tactil').getChild('Arrastre').getAsNumber(), hacia=()=>[Math.round(I().ApuntarX-pl.x),Math.round(I().ApuntarY-pl.y)]; const da=t=>{ limpia(); inp('Apuntar',0); map.inputM.toques=t; run(TAC,map); };
    da({}); da({7:[F.X,F.Y]}); assert.deepEqual([I().Disparo,I().Apuntar],[1,0],'tocar sin arrastrar: de cadera'); da({7:[F.X,F.Y-F.R-D-40]}); assert.deepEqual([I().Disparo,I().Apuntar],[1,1],'fuera del boton sigue disparando y apunta'); assert.deepEqual(hacia(),[0,-160],'hacia donde arrastra');
    da({}); assert.equal(I().DisparoSoltar,1); assert.deepEqual(hacia(),[0,-160],'al soltar dispara a ese sitio'); da({}); assert.notDeepEqual(hacia(),[0,-160],'y vuelve al apuntado solo');
    da({8:[B.Apuntar.X,B.Apuntar.Y]}); assert.equal(I().Apuntar,1); da({}); assert.equal(I().Apuntar,1,'MIRA se queda'); da({8:[B.Apuntar.X,B.Apuntar.Y]}); da({}); assert.equal(I().Apuntar,0,'otra vez: fuera');
    const L=Object.values(B); L.forEach((a,i)=>L.slice(i+1).forEach(b=>assert(a.EnPausa!==b.EnPausa||Math.hypot(a.X-b.X,a.Y-b.Y)>=a.R+b.R,'los botones no se pisan: '+a.Texto+' '+b.Texto)));
    const k2=map.createObject('Skorn'), mu=map.createObject('Colisiones'); k2.setPosition(pl.x+150,pl.y); mu.muro=[pl.x+60,pl.x+90]; da({}); assert.notDeepEqual(hacia(),[150,0],'tras un muro no'); mu.deleteFromScene(); da({}); assert.deepEqual(hacia(),[150,0]); k2.deleteFromScene(); }
  // fase 165: correr con el joystick, fijar enemigo con un toque, casillas de uso rapido y sitio de los botones
  { const J=G('DatosGame').getChild('Config').getChild('Tactil').getChild('Joystick').toJSObject(), da=t=>{ limpia(); map.inputM.toques=t; run(TAC,map); }, a=()=>[I().ApuntarX,I().ApuntarY];
    da({}); da({2:[200,400]}); da({2:[200+J.Radio,400]}); assert.equal(I().Correr,0,'hasta el borde anda'); da({2:[200+J.Correr+5,400]}); assert.deepEqual([I().Correr,I().Derecha],[1,1],'mas alla corre'); da({2:[200+J.Correr-5,400]}); assert.equal(I().Correr,1,'en el borde no va y viene'); da({}); assert.deepEqual([I().Correr,I().CorrerSoltar],[0,1],'al soltar deja de correr'); da({}); assert.equal(I().CorrerSoltar,0);
    const cam0=[map.cam.x,map.cam.y,map.cam.z]; Object.assign(map.cam,{x:pl.x,y:pl.y,z:2.5});
    const e1=map.createObject('Skorn'), e2=map.createObject('Skorn'), P1=[pl.x+60,pl.y], P2=[pl.x+200,pl.y]; e1.setPosition(...P1); e2.setPosition(...P2); const toca=p=>{ da({9:p}); da({}); };
    da({}); assert.deepEqual(a(),P1,'solo: el mas cercano'); da({9:P2}); assert.deepEqual(a(),P1,'se fija al levantar el dedo'); da({}); assert.deepEqual(a(),P2,'tocado: fijado'); toca(P1); assert.deepEqual(a(),P1); toca(P2); assert.deepEqual(a(),P2,'cambia de uno a otro');
    toca([pl.x+130,pl.y+90]); assert.deepEqual(a(),P2,'tocar el suelo no lo suelta'); toca(P2); assert.deepEqual(a(),P1,'tocar el mismo lo suelta');
    da({9:P2}); da({9:[P2[0]+60,P2[1]]}); da({}); assert.deepEqual(a(),P1,'arrastrar no fija'); da({9:P2}); map.lsTactil.toque.t-=1000; da({}); assert.deepEqual(a(),P1,'dejar el dedo puesto tampoco');
    toca(P2); const mu=map.createObject('Colisiones'); mu.muro=[pl.x+100,pl.x+120]; da({}); assert.deepEqual(a(),P1,'tapado: el que se ve'); mu.deleteFromScene(); da({}); assert.deepEqual(a(),P2,'vuelve al fijado'); map.objs.Colisiones.push(mu); map.lsTactil.fijoVisto-=5000; da({}); mu.dead=false; mu.deleteFromScene(); da({}); assert.deepEqual(a(),P1,'mucho sin verlo: suelto');
    toca(P2); e2.getVariables().get('Estado').getChild('Muriendo').setNumber(1); da({}); assert.deepEqual(a(),P1,'muerto: el siguiente'); e2.getVariables().get('Estado').getChild('Muriendo').setNumber(0);
    e1.setPosition(pl.x+60,pl.y); da({}); e2.setPosition(pl.x+45,pl.y); da({}); assert.deepEqual(a(),P1,'por poco no cambia solo'); e2.setPosition(pl.x+10,pl.y); da({}); assert.deepEqual(a(),[pl.x+10,pl.y]);
    e1.setPosition(pl.x,pl.y-300); e2.setPosition(pl.x,pl.y-310); da({}); assert.notDeepEqual(a(),[e1.x,e1.y],'fuera de la pantalla no apunta'); e1.deleteFromScene(); e2.deleteFromScene(); Object.assign(map.cam,{x:cam0[0],y:cam0[1],z:cam0[2]});
    const L=map.getGame().lsInv, U=G('DatosGame').getChild('Config').getChild('UsoRapido').toJSObject(), S0=G('Expedicion').getChild('Rapido').toJSObject(); da({9:[U.Tactil.X+2*(U.Lado+U.Separacion)+20,U.Tactil.Y+20]}); assert.equal(L.rapidoElegida(),2,'tocar una casilla la elige'); assert.equal(I().Tocar,0); da({}); G('Expedicion').getChild('Rapido').fromJSObject(S0);
    // nada se pisa: botones, casillas, bloques del HUD y sensor; y todo dentro de la pantalla
    const C=G('DatosGame').getChild('Config').toJSObject(), R=[...C.HUD.Paneles.map(p=>[p.Tactil.X,p.Tactil.Y,p.Ancho,p.Alto]),[C.HUD.Arma.Tactil.X,C.HUD.Arma.Tactil.Y,C.HUD.Arma.Ancho,C.HUD.Arma.Alto],[U.Tactil.X,U.Tactil.Y,U.Huecos*(U.Lado+U.Separacion)-U.Separacion,U.Lado],[C.Sensores.X-C.Sensores.Radio,C.Sensores.Y-C.Sensores.Radio,2*C.Sensores.Radio,2*C.Sensores.Radio+22]];
    Object.values(B).forEach(b=>{ assert(b.X-b.R>=0&&b.X+b.R<=1280&&b.Y-b.R>=0&&b.Y+b.R<=720,b.Texto+' en pantalla'); if(b.EnPausa!==1) R.forEach(q=>assert(Math.hypot(b.X-Math.max(q[0],Math.min(b.X,q[0]+q[2])),b.Y-Math.max(q[1],Math.min(b.Y,q[1]+q[3])))>=b.R,b.Texto+' tapa el HUD '+q)); });
    R.forEach((p,i)=>R.slice(i+1).forEach(q=>assert(p[0]+p[2]<=q[0]||q[0]+q[2]<=p[0]||p[1]+p[3]<=q[1]||q[1]+q[3]<=p[1],'bloques del HUD: '+p+' / '+q)));
    map.lsExpedicion=false; da({}); da({3:[B.Disparo.X,B.Disparo.Y]}); assert.equal(I().Disparo,0,'en el Santuario no hay FUEGO'); da({}); map.lsExpedicion=true; }
  map.lsInvUI.abierto=true; limpia(); map.inputM.toques={6:[B.Cerrar.X,B.Cerrar.Y]}; run(TAC,map); assert.equal(I().Inventario,1,'X cierra el inventario'); assert(!map.getObjects('UI_Inv_Texto').some(t=>t.text==='FUEGO'),'solo botones EnPausa');
  { const da=t=>{ limpia(); inp('Rodar',0); map.inputM.toques=t; run(TAC,map); return I(); }, R=[B.Rodar.X,B.Rodar.Y], Pa=map.svars.get('EstadosGame').getChild('Pausa'); map.lsInvUI.abierto=false; assert.equal(da({6:R}).Rodar,0,'el dedo que cerro el panel no pulsa lo que queda debajo'); da({}); assert.equal(da({6:R}).Rodar,1,'al levantar y tocar otra vez, si'); da({});
    da({7:[B.Usar.X,B.Usar.Y]}); assert.equal(da({7:[B.Arma.X,B.Arma.Y]}).InteractuarMantener,1,'si resbala, sigue siendo del suyo'); assert.equal(I().Arma1+I().Arma2,0,'y no pulsa otro'); da({}); Pa.setNumber(1); da({8:R}); Pa.setNumber(0); assert.equal(da({8:R}).Rodar,0,'el que toco un menu no rueda al volver'); da({}); map.lsInvUI.abierto=true; }
  map.lsInvUI.abierto=false; G('ConfigGame').getChild('Input').getChild('Tactil').setNumber(0); map.inputM.toques={}; limpia(); run(TAC,map); assert(!map.getObjects('UI_Inv_Texto').some(t=>['FUEGO','INV'].includes(t.text)),'apagado: sin botones'); map.lsExpedicion=exp0; }
// ---------- Cuerpos: el enemigo muerto deja un Cuerpo que se busca y conserva su botin ----------
{ const LOOT=codeHas('// Cuerpos: cada enemigo'); const pl=map.getObjects('Player')[0];
  const vg=map.createObject('Vastago'); vg.setPosition(pl.x+10,pl.y); vg.flip=true; vg.getVariables().get('Estado').getChild('Muriendo').setNumber(1);
  run(LOOT,map); run(LOOT,map); const cs=map.getObjects('Cuerpo'); assert.equal(cs.length,1,'un cuerpo, una vez');
  const cv=cs[0].getVariables(); assert.equal(cs[0].anim,'Vastago'); assert(cs[0].flip,'mira igual'); assert.equal(cv.get('TablaLoot').getAsString(),'Enemigo_Fuerte'); assert(/Restos de Vastago/.test(cv.get('Nombre').getAsString()));
  assert.equal(E().Mapas.Nivel0.Cuerpos.length,1,'cuerpo apuntado en el mapa'); vg.deleteFromScene(); map.lsAviso=null;
  map.getObjects('Contenedor').forEach(o=>o.setPosition(9999,9999)); map.getObjects('ItemRecolectable').forEach(o=>o.setPosition(9999,9999));
  frame(map,EXP,CONT,UI); assert(map.lsInteraccion.props.some(x=>x.startsWith('Contenedor:')&&x.includes('Restos de Vastago')&&/Buscar \(0\.5s\)/.test(x)),'cuerpo: lupa de 0,5 s');
  frame(map,EXP,CONT,UI); inp('Interactuar',1); frame(map,EXP,CONT,UI); for(let i=0;i<40;i++) frame(map,EXP,CONT,UI);
  assert(map.lsInvUI.abierto && map.lsInvUI.saqueo && map.lsInvUI.otroTitulo.includes('Restos'),'abre el cuerpo (mismo panel de saqueo)'); const cid=cv.get('Id').getAsString(); assert.equal(E().Mapas.Nivel0.Cajas[cid].Buscado,1);
  inp('Atras',1); frame(map,UI); frame(map,UI); cs[0].setPosition(9999,9999); }
// Restos de un robot (fase 112): sus huecos como los del jugador, a la vista; lo que llevaba encima se busca; Tomar todo y doble clic los vacian
{ const LI=map.getGame().lsInv, X0=G('Expedicion').toJSObject(), pl=map.getObjects('Player')[0], U=()=>map.lsInvUI, textos=()=>map.getObjects('UI_Inv_Texto').map(t=>t.text), cj=()=>Object.values(E().Mapas.Nivel0.Cajas).slice(-1)[0];
  const LOOT=codeHas('// Cuerpos: cada enemigo'), mr=Math.random; run(codeMarked('// Sis_Enemigos: libreria'),map); run(SALSTA(),map);
  const mata=al=>{ const ro=map.createObject('RobotGuardia'); ro.setPosition(pl.x+10,pl.y); map.getGame().lsEnemigos.preparar(map,ro,'RobotGuardia',false); ro.getVariables().get('Estado').getChild('Muriendo').setNumber(1); Math.random=()=>al; run(LOOT,map); Math.random=mr; ro.deleteFromScene(); return map.getObjects('Cuerpo').slice(-1)[0]; };
  const abre=()=>{ map.lsSaqueo=null; frame(map,EXP,CONT,UI); frame(map,EXP,CONT,UI); inp('Interactuar',1); for(let i=0;i<42;i++) frame(map,EXP,CONT,UI); assert(U().abierto&&U().equipo,'panel con huecos'); { const a=map.getObjects('UI_Inv_Icono').filter(o=>!o.dead).map(o=>o.anim); assert(a.filter(n=>n==='Robot_Cabeza').length===1&&a.filter(n=>n==='Hueco_Cabeza').length<=1,'casco en el robot, tele en el jugador'); } }, cierra=()=>{ inp('Atras',1); frame(map,UI); frame(map,UI); };
  const EQ=G('Expedicion').getChild('Equipo'); Object.keys(EQ.toJSObject()).forEach(k=>EQ.getChild(k).fromJSObject(LI.vacio())); EQ.getChild('Torso').fromJSObject(LI.nueva('ChalecoLigero',1)); G('Expedicion').getChild('Mochila').fromJSObject([]);
  const c1=mata(0); abre(); assert.deepEqual([cj().Equipo.Arma1.ItemId,cj().Equipo.Torso.ItemId,'Arma2' in cj().Equipo,'Acc3' in cj().Equipo],['Arma_Pistola','ChalecoLigero',false,true]); assert(textos().some(t=>/LLEVABA/.test(t)),'lo que llevaba encima, aparte'); assert(cj().Contenido.length&&cj().Contenido.every(e=>e.Busqueda),'eso si se busca');
  const b=U().botInv.find(b=>b.k==='TomarTodo'); mouse(map,b.x+5,b.y+5,true); run(UI,map); mouse(map,b.x+5,b.y+5,false); run(UI,map);
  assert.deepEqual([E().Equipo.Arma1.ItemId,E().Mochila.map(e=>e.ItemId).join()],['Arma_Pistola','ChalecoLigero'],'el arma a su hueco libre; el chaleco, ocupado, a la mochila'); assert(Object.values(cj().Equipo).every(e=>!e.ItemId),'restos vacios');
  cierra(); c1.deleteFromScene(); const lo=G('DatosGame').getChild('Enemigos').getChild('RobotGuardia').getChild('Loot'); assert.deepEqual([lo.getChild('Arma').getAsNumber(),lo.getChild('Piezas').getAsNumber()],[1,1],'un robot suelta todo lo que lleva'); lo.getChild('Arma').setNumber(0.5); lo.getChild('Piezas').setNumber(0.5); const c2=mata(0.999); lo.getChild('Arma').setNumber(1); lo.getChild('Piezas').setNumber(1); abre(); assert(textos().some(t=>/DESTRUIDO/.test(t)),'lo que no sobrevivio se ve destruido'); assert(!cj().Equipo.Arma1.ItemId);
  // soltar la pistola del jugador en el hueco del robot la guarda alli (intercambio a mano)
  const P=(x,y,d)=>{ mouse(map,x,y,d); run(UI,map); }; P(60,90,true); P(800,90,true); P(800,90,false); assert.equal(cj().Equipo.Arma1.ItemId,'Arma_Pistola','se puede dejar algo en su hueco'); assert(!E().Equipo.Arma1.ItemId);
  // «Tomar» del menu (fase 246): se pone si su hueco esta libre; con la opcion apagada, a la mochila
  { const J=G('ConfigGame').getChild('Juego').getChild('EquiparSolo'), j0=J.getAsNumber(), toma=()=>{ dcho(map,800,90,EXP,CONT,UI); const o=U().ctx.ops.find(z=>z.k==='Mover'); assert.equal(o.t,'Tomar'); P(o.x+5,o.y+5,true); P(o.x+5,o.y+5,false); }; J.setNumber(0); G('Expedicion').getChild('Mochila').fromJSObject([]); toma(); assert.deepEqual([E().Equipo.Arma1.ItemId||'',E().Mochila.map(e=>e.ItemId).join()],['','Arma_Pistola']);
    cj(); Object.values(G('Expedicion').getChild('Mapas').getChild('Nivel0').getChild('Cajas').getAllChildren()).slice(-1)[0].getChild('Equipo').getChild('Arma1').fromJSObject(LI.nueva('Arma_Rifle',1)); J.setNumber(1); run(UI,map); toma(); assert.equal(E().Equipo.Arma1.ItemId,'Arma_Rifle'); J.setNumber(j0); }
  cierra(); c2.deleteFromScene(); G('Expedicion').fromJSObject(X0); map.lsAviso=null; }
// Medida real de las casillas (fase 118): con la mochila y el alijo mas grandes, ningun panel se pisa ni se sale; la ficha de comparar dibuja los dos objetos
{ const PF=G('Perfil'), X0=PF.toJSObject(), sc=mkScene('Santuario'); Object.assign(sc.game,{lsInv:Lib,lsRobot:hub.game.lsRobot,lsStats:hub.game.lsStats,lsProgreso:hub.game.lsProgreso,lsModulos:hub.game.lsModulos,lsComercio:hub.game.lsComercio}); CELDA.setNumber(CELDA0); const c=CELDA0;
  PF.getChild('Santuario').getChild('Modulos').fromJSObject({Almacen:{Nivel:2},Armeria:{Nivel:2}}); const E1=PF.getChild('Equipo'); E1.fromJSObject(Lib.equipoDe({})); E1.getChild('Mochila').fromJSObject(Lib.nueva('MochilaGrande',1)); E1.getChild('Torso').fromJSObject(Lib.nueva('ChalecoLigero',1));
  PF.getChild('Mochila').fromJSObject([Object.assign(Lib.nueva('ChalecoPesado',1),{X:0,Y:0})]); const rs=[], cr=sc.createObject; sc.createObject=n=>{ const o=cr(n); if(n==='UI_Inv_Dibujo') o.drawRectangle=(x,y,x2,y2)=>rs.push([x,y,x2,y2]); return o; };
  sc.svars.get('EstadosGame').getChild('Pausa').setNumber(0); inp('Inventario',1); frame(sc,UI); mouse(sc,45,120+2*c+5,false); rs.length=0; frame(sc,UI); assert(sc.lsInvUI.abierto);
  rs.forEach(r=>assert(r[0]>=-1&&r[1]>=-1&&r[2]<=1281&&r[3]<=721,'fuera de la pantalla '+r)); const gA=Lib.gridAlijo('General'), gM=Lib.grid('Mochila'), marco=rs.filter(r=>Math.abs(r[2]-r[0]-gA.w*c-12)<1&&Math.abs(r[3]-r[1]-gA.h*c-12)<1); assert.equal(marco.length,1,'marco del alijo');
  const mo=[40,120+2*c,40+gM.w*c,120+2*c+gM.h*c], pz=440-6; assert(mo[2]<pz+40&&mo[2]<=80+10*c-6,'la mochila no llega a las piezas'); assert(mo[3]+66+c<720-130-28,'las ranuras de armado caben sobre el uso rapido'); assert(marco[0][0]>80+10*c+3*(2*c+14),'el alijo no pisa las piezas');
  const tx=sc.getObjects('UI_Inv_Texto').filter(t=>!t.hidden); ['EQUIPADO','NUEVO'].forEach(q=>assert(tx.some(t=>t.text===q||t.text==='EQUIPPED'||t.text==='NEW'),q)); const mas=tx.find(t=>t.text==='+30%'); assert(mas,'proteccion +30%'); assert.equal(mas.color,G('DatosGame').getChild('Config').getChild('UI').getChild('Comparar').getChild('Mejor').getAsString(),'subir proteccion en verde');
  assert.equal(tx.find(t=>t.text==='+6 kg').color,G('DatosGame').getChild('Config').getChild('UI').getChild('Comparar').getChild('Peor').getAsString(),'mas peso en rojo'); mouse(sc,700,300,false); frame(sc,UI); assert(!sc.getObjects('UI_Inv_Texto').some(t=>t.text==='+30%'),'al salir del objeto se va la comparacion');
  CELDA.setNumber(C); PF.fromJSObject(X0); }
// Jugador y arma creados por codigo (fase 116): escena sin Player ni Arma -> uno de cada en el primer PuntoAparicion, y solo una vez
{ const sc=mkMapa('Mapa_Nivel1'), CR=codeMarked('// Jugador creado por codigo'), AR=codeMarked('// Armas en mano'); ['Player','Arma'].forEach(n=>sc.getObjects(n).slice().forEach(o=>o.deleteFromScene())); run(AR,sc); assert.equal(sc.getObjects('Arma').length,0,'sin jugador no hay arma');
  const q=sc.createObject('PuntoAparicion'); q.setPosition(123,456); run(CR,sc); run(AR,sc); run(CR,sc); run(AR,sc); const p=sc.getObjects('Player');
  assert.deepEqual([p.length,p[0].x,p[0].y,q.hidden,sc.getObjects('Arma').length],[1,123,456,true,1]); sc.game.lsArmas.crear(sc,sc.createObject('RobotGuardia')); run(AR,sc); assert.equal(sc.getObjects('Arma').length,2,'el arma de un robot no cuenta como la del jugador');
  proj.layouts.filter(l=>l.name!=='Menu_Principal').forEach(l=>assert(!l.instances.some(i=>i.name==='Player'||i.name==='Arma')&&l.instances.some(i=>i.name==='PuntoAparicion'),l.name)); }
// Entrada desde el selector (fase 114): punto al azar en el primer mapa de una expedicion nueva; sin puntos, donde esta el Player
{ const X0=G('Expedicion').toJSObject(), P0=G('Perfil').toJSObject(), entra=(r,puntos)=>{ G('Expedicion').getChild('Estado').setString('Terminada'); const sc=mkMapa('Mapa_Nivel1'), Se=G('ConfigGame').getChild('Debug').getChild('Semilla'); puntos.forEach(([x,y,a])=>{ const o=sc.createObject('PuntoAparicion'); o.setPosition(x,y); o.ang=a; }); Se.setNumber(r); frame(sc,LIB,EXP); Se.setNumber(0); assert.equal(G('Expedicion').getChild('Semilla').getAsNumber(),r,'la semilla de ConfigGame.Debug manda'); const p=sc.getObjects('Player')[0]; return [p.x,p.y,sc.lsEntrada.angulo].join(); };
  const l=[[100,200,90],[700,800,180]], sale=[...Array(12)].map((_,n)=>entra(n+1,l)); assert.deepEqual([...new Set(sale)].sort(),['100,200,90','700,800,180'],'segun la semilla'); assert.equal(entra(3,l),sale[2],'misma semilla, misma entrada'); assert.equal(entra(5,[]),'500,400,'); G('Expedicion').fromJSObject(X0); G('Perfil').fromJSObject(P0); run(codeHas('[MAPA-INICIO]'),map); }
// ---------- Camara y cinematicas (fase 115): seguir, limites, focos, capas; entrada al mapa andando, saltar y zonas ----------
{ const X0=G('Expedicion').toJSObject(), P0=G('Perfil').toJSObject(), I0=G('Input').toJSObject(), CC=G('DatosGame').getChild('Config').getChild('Camara'), C0=CC.toJSObject(), DC=G('DatosGame').getChild('Cinematicas'), D0=DC.toJSObject(), TV=G('Temporal').getChild('Cinematica');
  const cerca=(a,b,m)=>assert(Math.abs(a-b)<1,m+': '+a+' / '+b), pasos=(sc,n,...c)=>{ for(let i=0;i<n;i++) run(c.join(';\n'),sc); };
  const nueva=()=>{ G('Expedicion').getChild('Estado').setString('Terminada'); G('Input').getChild('ApuntarX').setNumber(0); G('Input').getChild('ApuntarY').setNumber(0); const sc=mkMapa('Mapa_Nivel1'); return sc; };
  // seguir: suave al andar, de golpe si lo recolocan; adelanto con tope; limites del mapa
  CC.getChild('Adelanto').setNumber(0); let sc=mkMapa('Mapa_Nivel1'), pl=sc.getObjects('Player')[0]; pasos(sc,1,CAM); assert.deepEqual([sc.cam.x,sc.cam.y,sc.cam.z],[500,400,2.5]);
  pl.x=540; pasos(sc,1,CAM); assert(sc.cam.x>500&&sc.cam.x<540,'se acerca suave'); pasos(sc,60,CAM); cerca(sc.cam.x,540,'llega');
  pl.x=1500; pasos(sc,1,CAM); assert.equal(sc.cam.x,1500,'recolocado: corte');
  const su=sc.createObject('Suelos'); su.x=su.y=0; su.getWidth=()=>1600; su.getHeight=()=>192; pasos(sc,90,CAM); cerca(sc.cam.x,1600-256,'borde derecho'); assert.equal(sc.cam.y,400,'eje que no llena la pantalla: libre');
  CC.fromJSObject({...C0,Adelanto:0.5,AdelantoMax:40,Capas:{Interfaz:{Sigue:0.5,Zoom:0}}}); sc=mkMapa('Mapa_Nivel1'); pl=sc.getObjects('Player')[0]; G('Input').getChild('ApuntarX').setNumber(5000); G('Input').getChild('ApuntarY').setNumber(400); pasos(sc,90,CAM); cerca(sc.cam.x,540,'adelanto con tope');
  cerca(sc.getLayer('Interfaz').x,640+(540-640)*0.5,'capa que acompana a medias'); assert.equal(sc.getLayer('Interfaz').z,1);
  // focos: manda el ultimo, ida y vuelta con mezcla, muerte
  const LC=sc.getGame().lsCamara, a={X:900,Y:900,ZoomX:2,Duracion:0.2}, b={Zoom:4,Duracion:0}; LC.foco(sc,'a',a); pasos(sc,3,CAM); assert(sc.cam.x>540&&sc.cam.x<900,'de camino'); pasos(sc,20,CAM); assert.deepEqual([sc.cam.x,sc.cam.y,sc.cam.z],[900,900,5]);
  LC.foco(sc,'b',b); pasos(sc,1,CAM); assert.deepEqual([sc.cam.x,sc.cam.z],[500,4],'corte al jugador'); LC.foco(sc,'b',null); pasos(sc,1,CAM); LC.foco(sc,'a',null); pasos(sc,30,CAM); assert.equal(sc.cam.z,2.5,'vuelve');
  sc.svars.get('EstadosGame').getChild('Muerte').setNumber(1); pasos(sc,70,CAM); assert.equal(sc.cam.z,10,'zoom de muerte'); sc.svars.get('EstadosGame').getChild('Muerte').setNumber(0); pasos(sc,70,CAM); assert.equal(sc.cam.z,2.5,'revivir lo quita'); CC.fromJSObject(C0);
  // entrada al mapa: anda hacia dentro sin control ni dano, HUD fuera, y lo devuelve todo
  const ENT=codeMarked('// Cinematica en curso'), anda=sc=>{ const p=sc.getObjects('Player')[0], v=n=>G('Input').getChild(n).getAsNumber(); p.x+=(v('Derecha')-v('Izquierda'))*3; p.y+=(v('Abajo')-v('Arriba'))*3; }, fr=sc=>{ run(ENT,sc); anda(sc); run(CAM+';\n'+CINE,sc); };
  const entra=(tr,punto)=>{ const s=nueva(); if(punto!==false){ const o=s.createObject('PuntoAparicion'); o.setPosition(300,300); o.ang=90; } frame(s,LIB,EXP); if(tr){ s.lsTransicion=true; s.tm.scale=0; } run(CAM+';\n'+CINE,s); return s; };
  sc=entra(true); pl=sc.getObjects('Player')[0]; for(let i=0;i<50;i++) fr(sc); assert.equal(pl.y,300,'espera a la transicion'); assert.equal(sc.cam.z,3.75,'plano de entrada'); assert(!sc.getLayer('Interfaz').ver&&TV.getChild('Activa').getAsNumber()===1,'HUD fuera');
  sc.lsTransicion=false; sc.tm.scale=1; pl.vars.get('Dano').getChild('Pendiente').setNumber(9); inp('Disparo',1); inp('Izquierda',1); fr(sc); inp('Izquierda',1); fr(sc); assert.equal(pl.x,300,'sin control'); assert.equal(G('Input').getChild('Disparo').getAsNumber(),0); assert.equal(pl.vars.get('Dano').getChild('Pendiente').getAsNumber(),0,'sin dano');
  for(let i=0;i<60;i++) fr(sc); assert(Math.abs(pl.y-388)<8,'anda hasta su sitio: '+pl.y); assert(sc.getObjects('UI_Cine_Texto').some(o=>o.text==='Nivel 1'&&!o.hidden),'nombre del mapa'); assert(sc.getObjects('UI_Cine_Barras')[0].rects>0);
  for(let i=0;i<100;i++) fr(sc); assert(!sc.lsCineE&&sc.getLayer('Interfaz').ver&&TV.getChild('Activa').getAsNumber()===0&&sc.cam.z===2.5,'devuelve HUD, control y camara'); assert(sc.getObjects('UI_Cine_Barras')[0].hidden&&sc.getObjects('UI_Cine_Texto').every(o=>o.hidden));
  const y1=pl.y; inp('Abajo',1); fr(sc); assert.equal(pl.y,y1+3,'control devuelto'); inp('Abajo',0);
  // saltar con F; sin punto de aparicion no anda; por portal no hay cinematica
  sc=entra(false); const MA=()=>{ inp('InteractuarMantener',1); inp('Interactuar',1); fr(sc); }; fr(sc); MA(); inp('Atras',1); fr(sc); assert(sc.lsCineE,'un toque no la corta'); fr(sc); for(let i=0;i<30;i++) MA(); inp('InteractuarMantener',0); fr(sc); assert.equal(sc.lsCineE.salta,0,'al soltar se empieza de nuevo'); assert(sc.lsGracia>0&&!sc.getGame().lsJugador.vivo(sc,sc.getObjects('Player')[0]),'intocable y nadie va a por ti');
  for(let i=0;i<70&&sc.lsCineE;i++) MA(); assert(!sc.lsCineE,'manteniendo, si'); assert.equal(G('Input').getChild('Interactuar').getAsNumber(),0,'la tecla no hace otra cosa'); assert(sc.lsGracia>0.9,'protegido al recuperar el control'); inp('InteractuarMantener',0);
  sc=entra(false,false); pl=sc.getObjects('Player')[0]; for(let i=0;i<30;i++) fr(sc); assert.deepEqual([pl.x,pl.y],[500,400]); sc=mkMapa('Mapa_Nivel1'); frame(sc,LIB); run(CAM+';\n'+CINE,sc); assert(!sc.lsCineE,'por portal no');
  // a peticion (eventos y zonas), una vez por expedicion, y se corta si el jugador cae
  DC.fromJSObject({Z:{Bloquea:0,Saltable:0,UnaVez:1,Barras:0,Oculta:[],Pasos:[{Tipo:'Sonido',Nombre:'Recarga'},{Tipo:'Camara',Objeto:'Portal',Id:'P2',Duracion:0},{Tipo:'Espera',Duracion:9}]}}); sc.lsExpedicion=true;
  [['P1',50],['P2',800]].forEach(([id,x])=>{ const o=sc.createObject('Portal'); o.getVariables().get('Id').setString(id); o.setPosition(x,700); }); const z=sc.createObject('ZonaTrigger'); z.setPosition(480,380); z.getVariables().get('Cinematica').setString('Z');
  sc.getGame().lsEnemigos=map.getGame().lsEnemigos; run(codeMarked('// Spawn por zona'),sc); assert.equal(TV.getChild('Pedir').getAsString(),'Z','la zona la pide'); pasos(sc,2,CAM,CINE); assert.deepEqual([sc.cam.x,sc.cam.y],[800,700],'mira el portal pedido');
  sc.svars.get('EstadosGame').getChild('Muerte').setNumber(1); pasos(sc,1,CINE); assert(!sc.lsCineE,'cortada al caer'); sc.svars.get('EstadosGame').getChild('Muerte').setNumber(0); assert.equal(sc.getGame().lsCine.jugar(sc,'Z'),false,'una por expedicion');
  DC.fromJSObject(D0); G('Expedicion').fromJSObject(X0); G('Perfil').fromJSObject(P0); G('Input').fromJSObject(I0); run(codeHas('[MAPA-INICIO]'),map); }
// ---------- Bloque A (fase 70, ADR-037): busqueda objeto a objeto en un panel de saqueo que no pausa el mundo ----------
{ const LI=map.getGame().lsInv, pl=map.getObjects('Player')[0], pv=pl.getVariables(), est=map.svars.get('EstadosGame'), Cc=G('DatosGame').getChild('Config'), C=Cc.getChild('Inventario').getChild('Celda').getAsNumber();
  const BQ=G('DatosGame').getChild('Contenedores').getChild('Caja').getChild('Busqueda'), bq0=BQ.getAsNumber(); BQ.setNumber(0); const mochV=G('Expedicion').getChild('Mochila'), mochila0=mochV.toJSObject(), plPos=[pl.x,pl.y]; mochV.fromJSObject([]);
  const ord=(a,b)=>a.Y-b.Y||a.X-b.X, cj=()=>E().Mapas.Nivel0.Cajas.CajaA.Contenido, reveladas=()=>cj().filter(e=>!e.Busqueda).length;
  // formula de tiempos: configurable y compartida con la recogida (que no cambia)
  const R=Cc.getChild('Saqueo').getChild('Revelar').toJSObject(); assert.deepEqual(Object.keys(R).sort(),['Base','Categoria','Max','Min','PorCelda','PorRareza','PorValor']);
  assert(Math.abs(LI.tiempoBusqueda('Municion_9mm')-0.804)<1e-9,'9mm: 0,8 + valor'); assert(Math.abs(LI.tiempoBusqueda('Arma_Pistola')-1.5625)<1e-9,'pistola: (0,8 + 1 celda x 0,25 + valor 0,2) x 1,25 armas'); assert.equal(LI.tiempoBusqueda('Arma_SKD9'),R.Max,'tope Max');
  assert(LI.tiempoBusqueda('Municion_9mm')<LI.tiempoBusqueda('Arma_Pistola') && LI.tiempoBusqueda('Arma_Pistola')<LI.tiempoBusqueda('Arma_SKD9'),'lo pequeno y comun rapido; lo grande y valioso, mas');
  { const RM=Cc.getChild('Saqueo').getChild('Recogida').getChild('Max'); RM.setNumber(REC0); assert.equal(LI.tiempoRecogida('Municion_9mm'),0.25); assert(Math.abs(LI.tiempoRecogida('Arma_Pistola')-0.31)<1e-9,'la recogida del suelo no cambia'); RM.setNumber(0); }
  const IT=G('DatosGame').getChild('Items'); IT.getChild('Chatarra').getChild('TiempoBusqueda').setNumber(2.5); assert.equal(LI.tiempoBusqueda('Chatarra'),2.5,'Items.<Id>.TiempoBusqueda manda'); IT.getChild('Chatarra').removeChild('TiempoBusqueda');
  // meter no apila sobre un objeto sin descubrir
  { const v=G('Temporal').getChild('PruebaA'); v.fromJSObject([Object.assign(LI.nueva('Municion_9mm',10),{X:0,Y:0,Busqueda:{Resto:1,Total:1}})]); LI.meter(v,LI.nueva('Municion_9mm',5),{w:6,h:4}); const l=v.toJSObject(); assert.equal(l.length,2,'no se apila sobre lo oculto'); assert.equal(l[0].Cantidad,10); v.fromJSObject([]); }
  // botin determinista: 9mm (0,0), pistola (1,0), chatarra (3,0)
  const tirar0=LI.tirar; LI.tirar=()=>[LI.nueva('Municion_9mm',10),LI.nueva('Arma_Pistola',1),LI.nueva('Chatarra',3)];
  const mkCaja=()=>{ const o=map.createObject('Contenedor'); o.getVariables().get('Tipo').setString('Caja'); o.getVariables().get('Id').setString('CajaA'); o.setPosition(plPos[0]+10,plPos[1]); return o; };
  map.getObjects('Contenedor').forEach(o=>o.setPosition(9999,9999)); let cb=mkCaja();
  const abre=()=>{ inp('Interactuar',1); frame(map,EXP,CONT,UI); };
  frame(map,EXP,CONT,UI); const zb0=(map.lsInvUI||{}).zoomBase; abre(); LI.tirar=tirar0; const U1=map.lsInvUI;
  // 1) abre al momento, sin pausar
  assert(U1.abierto&&U1.saqueo,'panel de saqueo'); assert.equal(est.getChild('Pausa').getAsNumber(),0,'el mundo no se pausa'); assert.equal(map.tm.scale,1,'escala de tiempo intacta'); assert.equal(est.getChild('UIAbierta').getAsNumber(),1,'Esc no abre el menu de pausa'); assert.equal(U1.zoomBase,zb0,'abrir no toca la camara');
  assert.equal(E().Mapas.Nivel0.Cajas.CajaA.Buscado,1,'cuenta para el resumen');
  assert.equal(cj().length,3); assert(cj().every(e=>e.Busqueda&&e.Busqueda.Resto===e.Busqueda.Total&&e.Busqueda.Total>0),'todo sin descubrir, cada uno con su tiempo');
  const [a0,a1,a2]=cj().slice().sort(ord); assert.deepEqual([a0.ItemId,a1.ItemId,a2.ItemId],['Municion_9mm','Arma_Pistola','Chatarra'],'orden de cuadricula'); const T0=a0.Busqueda.Total,T1=a1.Busqueda.Total,T2=a2.Busqueda.Total;
  assert(Math.abs(T0-LI.tiempoBusqueda('Municion_9mm'))<1e-9&&Math.abs(T1-LI.tiempoBusqueda('Arma_Pistola'))<1e-9,'tiempo por objeto');
  const qs=()=>map.getObjects('UI_Inv_Texto').filter(o=>o.text==='?').length; assert.equal(qs(),3,'tres casillas con ?');
  // 2) un objeto a la vez, en orden; el mundo (reloj real) es el que avanza
  for(let i=0;i<20;i++) frame(map,EXP,CONT,UI); let c1=cj().slice().sort(ord);
  assert(Math.abs(c1[0].Busqueda.Resto-(T0-0.32))<1e-6,'avanza el primero: '+c1[0].Busqueda.Resto); assert.equal(c1[1].Busqueda.Resto,T1,'el segundo espera'); assert.equal(c1[2].Busqueda.Resto,T2,'el tercero espera'); assert.equal(map.lsBuscando,true,'cuenta como Buscar para el ruido');
  assert(map.getObjects('UI_Inv_Texto').some(o=>/^\d+s$/.test(o.text)),'segundos que faltan en la casilla activa');
  for(let i=0;i<31;i++) frame(map,EXP,CONT,UI); c1=cj().slice().sort(ord);
  assert(!c1[0].Busqueda,'el primero se descubre'); assert.equal(c1[1].Busqueda.Resto,T1,'y el siguiente empieza solo'); frame(map,EXP,CONT,UI); assert(Math.abs(cj().slice().sort(ord)[1].Busqueda.Resto-(T1-0.016))<1e-6,'el segundo ya avanza'); assert.equal(qs(),2);
  // 3) un objeto sin descubrir no se arrastra, no se mueve, no se apila y no tiene ficha
  const bx=1280-40-6*C, celda=e=>[bx+e.X*C+5,70+e.Y*C+5], oc=cj().slice().sort(ord)[2], [hx,hy]=celda(oc);
  mouse(map,hx,hy,true); frame(map,EXP,CONT,UI); assert(!U1.drag,'no se arrastra'); mouse(map,hx,hy,false); frame(map,EXP,CONT,UI); assert(U1.tip.hidden,'sin ficha');
  map.inputM.right=true; frame(map,EXP,CONT,UI); map.inputM.right=false; frame(map,EXP,CONT,UI); assert(cj().some(e=>e.uid===oc.uid&&e.Busqueda)&&!mochV.toJSObject().some(e=>e.uid===oc.uid),'clic derecho no lo mueve');
  // 4) cerrar con Tab: se para y el progreso se conserva; reabrir = mismo contenido
  inp('Inventario',1); frame(map,EXP,CONT,UI); assert(!U1.abierto&&!U1.saqueo,'Tab cierra'); assert.equal(est.getChild('Pausa').getAsNumber(),0); assert.equal(map.tm.scale,1);
  const antes=JSON.stringify(cj()); for(let i=0;i<10;i++) frame(map,EXP,CONT,UI); assert.equal(JSON.stringify(cj()),antes,'cerrado no avanza ni cambia'); assert.equal(est.getChild('UIAbierta').getAsNumber(),0,'control normal');
  abre(); assert(U1.abierto&&U1.saqueo); assert.equal(JSON.stringify(cj()),antes,'reabrir: sin duplicados y con el progreso'); frame(map,EXP,CONT,UI);
  { const r=cj().slice().sort(ord)[1].Busqueda.Resto; const r0=JSON.parse(antes).find(e=>e.uid===cj().slice().sort(ord)[1].uid).Busqueda.Resto; assert(r<r0&&r0-r<0.05,'sigue por el mismo objeto'); }
  // 5) sin combate con el panel abierto
  const FOCO=codeMarked('// Una interfaz no dispara');
  ['Disparo','DisparoSoltar','Recargar','Arma1','Arma2'].forEach(k=>{ inp(k,1); frame(map,FOCO,EXP,CONT,UI); assert.equal(G('Input').getChild(k).getAsNumber(),0,'apagado: '+k); }); assert(U1.abierto,'no se cierra por pulsar disparo');
  { const Z=G('Input'), sel=LI.rapidoElegida(), pide=()=>{ Z.getChild('Curar').setNumber(0); Z.getChild('Uso2').setNumber(1); run(FOCO,map); Z.getChild('Uso2').setNumber(0); const r=Z.getChild('Curar').getAsNumber(); Z.getChild('Curar').setNumber(0); return r; }; // fase 225: 4 usa su ranura sin elegirla antes, y con el inventario abierto solo enlaza
    assert.equal(pide(),0); assert.equal(map.lsTeclasInv.Ranura,2); assert.equal(LI.rapidoElegida(),sel); const ua=est.getChild('UIAbierta').getAsNumber(); U1.abierto=false; est.getChild('UIAbierta').setNumber(0); assert.equal(pide(),1); assert.equal(LI.rapidoElegida(),1); LI.rapidoElegir(sel); U1.abierto=true; est.getChild('UIAbierta').setNumber(ua); run(FOCO,map); }
  // 6) inventario lleno: lo descubierto se queda en la caja (nada se pierde ni duplica)
  const [gw,gh]=(g=>[g.w,g.h])(LI.grid('Mochila')), llena=[]; for(let y=0;y<gh;y++) for(let x=0;x<gw;x++) llena.push(Object.assign(LI.nueva('Compensador',1),{X:x,Y:y})); mochV.fromJSObject(llena);
  const n9=cj().find(e=>e.ItemId==='Municion_9mm'); map.inputM.cx=celda(n9)[0]; map.inputM.cy=celda(n9)[1]; rapidoCon(map,EXP,CONT,UI);
  assert(cj().some(e=>e.uid===n9.uid&&e.Cantidad===10)&&mochV.toJSObject().length===gw*gh,'mochila llena: se queda en la caja');
  // 7) recoger lo descubierto: sale de la caja
  mochV.fromJSObject([]); rapidoCon(map,EXP,CONT,UI);
  assert(!cj().some(e=>e.uid===n9.uid),'recogido: sale del contenido'); assert.equal(LI.contar(mochV,e=>e.ItemId==='Municion_9mm'),10,'y entra en la mochila'); assert.equal(cj().length,2); assert(cj().every(e=>e.Busqueda),'los demas siguen sin descubrir');
  // 8) cierre automatico por causa; sin falsos cierres
  const cierra=(nombre,prep,deshaz)=>{ if(!U1.abierto){ frame(map,EXP,CONT,UI); abre(); } frame(map,EXP,CONT,UI); const a=JSON.stringify(cj()); prep(); frame(map,EXP,CONT,UI); assert(!U1.abierto&&!U1.saqueo,'cierra: '+nombre); assert.equal(JSON.stringify(cj()),a,nombre+': conserva contenido y progreso'); assert.equal(est.getChild('Pausa').getAsNumber(),0); assert.equal(map.tm.scale,1); if(deshaz) deshaz(); frame(map,EXP,CONT,UI); assert.equal(est.getChild('UIAbierta').getAsNumber(),0,nombre+': recupera el control'); };
  cierra('movimiento',()=>inp('Derecha',1),()=>inp('Derecha',0));
  cierra('rodar (tecla)',()=>inp('Rodar',1),()=>inp('Rodar',0));
  cierra('rodando',()=>pv.get('Rodar').getChild('Activo').setNumber(1),()=>pv.get('Rodar').getChild('Activo').setNumber(0));
  cierra('dano de un golpe',()=>pv.get('Dano').getChild('Pendiente').setNumber(5),()=>pv.get('Dano').getChild('Pendiente').setNumber(0));
  pv.get('Vida').getChild('Actual').setNumber(100); pv.get('Vida').getChild('Maxima').setNumber(100);
  cierra('un golpe ya aplicado',()=>{ pl.lsGolpes=(pl.lsGolpes||0)+1; });
  abre(); frame(map,EXP,CONT,UI); pv.get('Vida').getChild('Actual').setNumber(97); frame(map,EXP,CONT,UI); assert(U1.abierto&&U1.saqueo,'una fuga quita vida pero no cierra el panel'); pv.get('Vida').getChild('Actual').setNumber(100);
  cierra('alejarte',()=>pl.setPosition(plPos[0]+200,plPos[1]),()=>pl.setPosition(plPos[0],plPos[1]));
  { frame(map,EXP,CONT,UI); abre(); const a=JSON.stringify(cj()); est.getChild('Muerte').setNumber(1); frame(map,CONT,UI); est.getChild('Muerte').setNumber(0); assert(!U1.abierto&&!U1.saqueo,'cierra: muerte (sin Sis_Expedicion, que cerraria la run)'); assert.equal(JSON.stringify(cj()),a); }
  cierra('F',()=>inp('Interactuar',1));
  cierra('objetivo destruido',()=>cb.deleteFromScene(),()=>{ cb=mkCaja(); });
  // sin falsos cierres: empuje (EstaMoviendose sin tecla), pequeno desplazamiento, cambio de pieza (baja la maxima y la vida) y vida que sube
  frame(map,EXP,CONT,UI); abre(); frame(map,EXP,CONT,UI); assert(U1.abierto,'tras abrir'); pv.get('Movimiento').getChild('EstaMoviendose').setNumber(1); frame(map,EXP,CONT,UI); assert(U1.abierto,'empuje sin tecla'); pl.setPosition(plPos[0]+12,plPos[1]); frame(map,EXP,CONT,UI); assert(U1.abierto,'12 px'); pv.get('Vida').getChild('Maxima').setNumber(80); pv.get('Vida').getChild('Actual').setNumber(80); frame(map,EXP,CONT,UI); assert(U1.abierto,'cambio de maxima'); frame(map,EXP,CONT,UI);
  pv.get('Vida').getChild('Actual').setNumber(90); frame(map,EXP,CONT,UI); assert(U1.abierto,'curacion'); pv.get('Movimiento').getChild('EstaMoviendose').setNumber(0); pl.setPosition(plPos[0],plPos[1]);
  // 9) otra escena / portal: el contenido y el progreso viven en Expedicion y la caja no se vuelve a tirar
  inp('Inventario',1); frame(map,EXP,CONT,UI); const snapCaja=JSON.stringify(cj()); cb.deleteFromScene(); cb=mkCaja(); frame(map,EXP,CONT,UI); LI.tirar=()=>{ throw new Error('no debe volver a tirar'); }; abre(); LI.tirar=tirar0;
  assert(U1.abierto&&U1.saqueo); assert.equal(JSON.stringify(cj()),snapCaja,'misma caja, mismo contenido y progreso'); inp('Inventario',1); frame(map,EXP,CONT,UI);
  // 10) cajas antiguas (sin Busqueda) = reveladas; lo que mete el jugador tambien
  G('Expedicion').getChild('Mapas').getChild('Nivel0').getChild('Cajas').getChild('Vieja').fromJSObject({Tipo:'Caja',Buscado:1,Progreso:2,Contenido:[Object.assign(LI.nueva('Cinta',1),{X:0,Y:0})]});
  const cv=map.createObject('Contenedor'); cv.getVariables().get('Tipo').setString('Caja'); cv.getVariables().get('Id').setString('Vieja'); cv.setPosition(plPos[0]+5,plPos[1]); cb.setPosition(9999,9999); frame(map,EXP,CONT,UI); frame(map,EXP,CONT,UI); abre();
  assert(U1.abierto&&U1.saqueo&&U1.otroTitulo==='Caja'); map.lsBuscando=true; frame(map,EXP,CONT,UI); assert.equal(map.lsBuscando,false,'nada que buscar'); assert.equal(qs(),0); assert(!E().Mapas.Nivel0.Cajas.Vieja.Contenido[0].Busqueda); inp('Inventario',1); frame(map,EXP,CONT,UI); cv.deleteFromScene();
  // un robot que saquea paso antes (ADR-148): esa caja tiene una tirada menos
  { const cw=map.createObject('Contenedor'), M=G('Expedicion').getChild('Mapas').getChild('Nivel0').getChild('Cajas'); let n=0; cw.getVariables().get('Tipo').setString('Cajonera'); cw.getVariables().get('Id').setString('Robada'); cw.setPosition(plPos[0]+5,plPos[1]); M.getChild('Robada').fromJSObject({Saqueada:1,Buscado:1}); LI.tirar=()=>{n++;return [LI.nueva('Cinta',1)];}; frame(map,EXP,CONT,UI); frame(map,EXP,CONT,UI); abre(); LI.tirar=tirar0; assert.equal(n,LI.contenedor('Cajonera').Tiradas-1,'una tirada menos'); inp('Inventario',1); frame(map,EXP,CONT,UI); cw.deleteFromScene(); }
  // 11) tiempo 0 = descubierto al tirar
  IT.getChild('Chatarra').getChild('TiempoBusqueda').setNumber(0); { const v=G('Temporal').getChild('PruebaA'); v.fromJSObject([Object.assign(LI.nueva('Chatarra',1),{X:0,Y:0}),Object.assign(LI.nueva('Cinta',1),{X:1,Y:0})]); LI.preparaBusqueda(v); const l=v.toJSObject(); assert(!l[0].Busqueda&&l[1].Busqueda,'TiempoBusqueda 0: ya descubierto'); v.fromJSObject([]); } IT.getChild('Chatarra').removeChild('TiempoBusqueda');
  // 12) Tab: el inventario de siempre, sin pausa
  inp('Inventario',1); frame(map,EXP,CONT,UI); assert(U1.abierto&&!U1.saqueo,'Tab: inventario normal'); assert.equal(est.getChild('Pausa').getAsNumber(),0,'Tab no pausa'); assert.equal(map.tm.scale,1); inp('Inventario',1); frame(map,EXP,CONT,UI); assert(!U1.abierto); assert.equal(est.getChild('Pausa').getAsNumber(),0); assert.equal(map.tm.scale,1);
  // fase 207 (ADR-110): lo que se pulsa con una interfaz por medio no dispara, ni al cerrarla, hasta soltar
  { frame(map,EXP,CONT,UI); const I=k=>G('Input').getChild(k).getAsNumber(), pon=(o)=>{ for(const k of ['Disparo','DisparoSoltar','Click','Apuntar','MenuPulsado','Derecha','Interactuar','Recargar']) inp(k,o[k]||0); run(FOCO,map); }, UIAx=est.getChild('UIAbierta'), clic={Disparo:1,Click:1,MenuPulsado:1};
    pon({}); pon({}); pon(clic); assert.equal(I('Disparo'),1,'jugando, dispara'); pon({DisparoSoltar:1}); assert.equal(I('DisparoSoltar'),1);
    for(const abre2 of [()=>UIAx.setNumber(1),()=>est.getChild('Pausa').setNumber(1),()=>{ map.lsTransicion=true; }]){ abre2(); pon(clic); assert.deepEqual([I('Disparo'),I('Click')],[0,0]); UIAx.setNumber(0); est.getChild('Pausa').setNumber(0); map.lsTransicion=false;
      pon(clic); assert.equal(I('Disparo'),0,'cerrada con el boton aun apretado'); pon({DisparoSoltar:1}); assert.equal(I('DisparoSoltar'),0,'soltarlo tampoco dispara'); pon(clic); assert.equal(I('Disparo'),1,'el siguiente clic ya es del mundo'); pon({}); }
    UIAx.setNumber(1); pon({Derecha:1,Interactuar:1,Recargar:1}); assert.deepEqual([I('Derecha'),I('Interactuar'),I('Recargar')],[1,1,0],'un panel cualquiera se queda con sus teclas'); UIAx.setNumber(0); pon({});
    inp('Inventario',1); frame(map,EXP,CONT,UI); assert(U1.abierto); pon({Derecha:1,Interactuar:1}); assert.deepEqual([I('Derecha'),I('Interactuar')],[0,0],'con el inventario abierto te quedas quieto');
    // el mundo sigue (fase 208): lo que llevas con el raton no se pierde si algo cierra el inventario
    mochV.fromJSObject([Object.assign(LI.nueva('Chatarra',1),{X:0,Y:0})]); U1.sucio=true; mouse(map,40+5,200+5,true); frame(map,EXP,CONT,UI); mouse(map,60,220,true); frame(map,EXP,CONT,UI); assert(U1.drag&&!mochV.toJSObject().length,'cogido'); map.lsCineE={}; frame(map,UI); map.lsCineE=null;
    assert(!U1.abierto,'una cinematica lo cierra'); assert.equal(mochV.toJSObject().length,1,'y el objeto vuelve'); mouse(map,0,0,false); for(const k of ['Derecha','Interactuar']) inp(k,0); frame(map,EXP,CONT,UI); frame(map,EXP,CONT,UI); pon({}); }
  frame(map,EXP,CONT,UI); cb.deleteFromScene(); delete E; mochV.fromJSObject(mochila0); BQ.setNumber(bq0); pl.setPosition(plPos[0],plPos[1]); delete G('Expedicion').getChild('Mapas').getChild('Nivel0').getChild('Cajas').x; }
// ---------- Bloque B (fase 73): peso y carga (el peso solo penaliza; nunca inmoviliza) ----------
{ const STA=SALSTA(), MOV=codeMarked('// Movimiento (Sis_Jugador_Control'), PM=G('Perfil').getChild('Mochila'), PE=G('Perfil').getChild('Equipo'), m0=PM.toJSObject(), e0=PE.toJSObject(), XM=G('Expedicion').getChild('Mochila'), XE=G('Expedicion').getChild('Equipo'), xm0=XM.toJSObject(), xe0=XE.toJSObject(), CB=G('DatosGame').getChild('Config').getChild('Combate');
  const pl=hub.getObjects('Player')[0], pv=pl.getVariables(), M=pv.get('Movimiento'), SP=pv.get('Sprint'), near=(a,b,m)=>assert(Math.abs(a-b)<1e-9,(m||'')+' '+a+' != '+b);
  Object.keys(e0).forEach(k=>PE.getChild(k).fromJSObject(Lib.vacio())); PM.fromJSObject([]); run(STA,hub); const St=hub.getGame().lsStats;
  // peso por objeto: Peso > 0 manda; si no, el de su tipo; x cantidad; + accesorios montados
  near(Lib.pesoDe(Lib.nueva('Municion_9mm',60)),1.2,'municion x60'); near(Lib.pesoDe(Lib.nueva('ChalecoPesado',1)),9,'Peso propio'); near(Lib.pesoDe(Lib.nueva('Arma_SKD9',1)),3,'por tipo (arma)'); near(Lib.pesoDe(Lib.nueva('NucleoLigero',1)),0.5,'Peso 0 = el de su tipo'); near(Lib.pesoDe(Lib.nueva('Chatarra',20)),3);
  near(Lib.pesoDe({ItemId:'Arma_Pistola',Cantidad:1,Estado:{Piezas:{Mira:{ItemId:'MiraHolo',Cantidad:1},Vacia:{ItemId:''}}}}),1.3,'arma + accesorio'); assert.equal(Lib.pesoDe(Lib.vacio()),0);
  // peso total = mochila + equipo (con la propia mochila); el alijo no pesa
  PM.fromJSObject([Object.assign(Lib.nueva('Municion_9mm',60),{X:0,Y:0}),Object.assign(Lib.nueva('ChalecoPesado',1),{X:1,Y:0})]); PE.getChild('Mochila').fromJSObject(Lib.nueva('MochilaGrande',1)); const AL=G('Perfil').getChild('Alijo'), a0=AL.toJSObject(); AL.fromJSObject([Object.assign(Lib.nueva('ChalecoPesado',1),{X:0,Y:0,Seccion:'General'})]);
  near(Lib.peso(G('Perfil')),11.2,'1,2 + 9 + mochila 1'); AL.fromJSObject(a0);
  // CargaMax = 30 base + Mod.CargaMax de la mochila (+10) y de las piezas (ServosCarga +10)
  let K=St.carga(G('Perfil')); near(K.max,40,'30 + mochila grande'); near(K.mult,1); PE.getChild('Torso').fromJSObject(Lib.nueva('ServosCarga',1)); K=St.carga(G('Perfil')); near(K.max,50,'+ ServosCarga'); PE.getChild('Torso').fromJSObject(Lib.vacio());
  assert(Rb0=hub.getGame().lsRobot.resumen(Lib.def('MochilaGrande')).some(l=>/Carga max\. \+10 kg/.test(l)),'la ficha dice la carga');
  // curva: x1 hasta 75 %, 0,85 al 100 %, 0,6 al 150 %, minimo 0,5 al 200 % o mas; nunca inmoviliza
  const peso0=Lib.peso, pct=(x,max)=>{ Lib.peso=()=>x*40; const r=St.carga(G('Perfil')); return r; };
  [[0,1],[0.5,1],[0.75,1],[0.875,0.925],[1,0.85],[1.25,0.725],[1.5,0.6],[2,0.5],[5,0.5],[1e9,0.5]].forEach(([c,mu])=>near(pct(c).mult,mu,'curva '+c));
  // efecto una sola vez: velocidad x mult; correr (en combate) gasta 1/mult; rodar en combate cuesta 1/mult
  Lib.peso=()=>60; run(STA,hub); near(M.getChild('VelocidadActual').getAsNumber(),VA*0.6,'150 %: velocidad x0,6'); assert(M.getChild('VelocidadActual').getAsNumber()>0);
  hub.lsExpedicion=true; const CBa=G('Expedicion').getChild('Combate').getChild('Activo'), cba0=CBa.getAsNumber(); CBa.setNumber(1); G('Expedicion').getChild('Mochila').fromJSObject([]); Object.keys(e0).forEach(k=>G('Expedicion').getChild('Equipo').getChild(k).fromJSObject(Lib.vacio())); G('Expedicion').getChild('Equipo').getChild('Mochila').fromJSObject(Lib.nueva('MochilaGrande',1)); Lib.peso=()=>60; run(STA,hub);
  near(SP.getChild('StaminaDrenaje').getAsNumber(),CB.getChild('CosteCorrer').getAsNumber()/0.6,'drenaje x 1/mult'); run(MOV,hub); const LM=hub.getGame().lsMovimiento; near(LM.coste(hub,LM.cfg()),30/0.6,'rodar en partida / mult');
  CBa.setNumber(0); near(LM.coste(hub,LM.cfg()),30/0.6,'fuera de combate cuesta igual (fase 131)'); CBa.setNumber(cba0); hub.lsExpedicion=false;
  Lib.peso=peso0; XM.fromJSObject(xm0); XE.fromJSObject(xe0); PM.fromJSObject(m0); Object.keys(e0).forEach(k=>PE.getChild(k).fromJSObject(e0[k])); run(STA,hub); near(M.getChild('VelocidadActual').getAsNumber()>0?1:0,1);
  // inventario: barra + "Carga x / y kg" bajo la mochila y peso en la ficha
  inp('Inventario',1); frame(map,EXP,CONT,UI); assert(map.lsInvUI.abierto,'abre el inventario'); frame(map,UI); assert(map.getObjects('UI_Inv_Texto').some(o=>/^Carga [\d.]+ \/ \d+ kg$/.test(o.text)),'texto de carga'); inp('Inventario',1); frame(map,EXP,CONT,UI); assert(!map.lsInvUI.abierto); }
// ---------- Fase 74: color del texto de carga y menu de objeto (tocar / mantener: Inspeccionar, Soltar) ----------
{ const XM=G('Expedicion').getChild('Mochila'), xm0=XM.toJSObject(), peso0=Lib.peso, tirar=()=>map.getObjects('ItemRecolectable').length, cerrar=()=>{ if(map.lsInvUI.abierto){ inp('Inventario',1); frame(map,EXP,CONT,UI); } };
  const clic=(x,y)=>{ if(map.lsInvUI) map.lsInvUI.ultToque=null; mouse(map,x,y,true); frame(map,EXP,CONT,UI); mouse(map,x,y,false); frame(map,EXP,CONT,UI); }, textoCarga=()=>map.getObjects('UI_Inv_Texto').find(o=>/^Carga /.test(o.text));
  map.getObjects('ItemRecolectable').forEach(o=>o.setPosition(9999,9999)); const s0=tirar();
  // colores: verde < 75 %, amarillo cerca del limite (75-100 %), rojo por encima del maximo
  Lib.peso=peso0;
  { const mx=map.getGame().lsStats; const k0=mx.carga; [[0.5,'90;200;110'],[0.8,'240;200;60'],[1,'240;200;60'],[1.01,'235;70;60']].forEach(([c,col])=>{ mx.carga=()=>({peso:c*30,max:30,pct:c,mult:1}); cerrar(); inp('Inventario',1); frame(map,EXP,CONT,UI); frame(map,UI); assert.equal(textoCarga().color,col,'color de carga '+c); cerrar(); }); mx.carga=k0; }
  // tocar un objeto de la mochila: menu; Soltar lo tira al suelo (expedicion)
  XM.fromJSObject([Object.assign(Lib.nueva('Cinta',2),{X:0,Y:0}),Object.assign(Lib.nueva('Chatarra',3),{X:2,Y:0})]); inp('Inventario',1); frame(map,EXP,CONT,UI); frame(map,UI); const U2=map.lsInvUI;
  const der=(x,y)=>dcho(map,x,y,EXP,CONT,UI); clic(40+5,200+5); assert(!U2.ctx&&U2.sel.ItemId==='Cinta','el izquierdo solo elige'); der(40+5,200+5); assert.equal(U2.ctx.ops.map(o=>o.k).join(),'Usar,Dividir,Inspeccionar,Soltar'); frame(map,UI); assert(map.getObjects('UI_Inv_Texto').some(o=>o.text==='Soltar'&&o.zo>=1011||o.text==='Soltar'),'texto del menu');
  clic(600,600); assert(!U2.ctx&&!U2.fijo,'clic fuera cierra el menu');
  der(40+5,200+5); { const o=U2.ctx.ops.find(z=>z.k==='Soltar'); clic(o.x+5,o.y+5); } assert(!U2.ctx); assert.equal(tirar(),s0+1,'Soltar crea el objeto en el suelo'); { const s=map.getObjects('ItemRecolectable').slice(-1)[0].getVariables(); assert.equal(s.get('ItemId').getAsString(),'Cinta'); assert.equal(s.get('Cantidad').getAsNumber(),2,'toda la pila'); } assert(!XM.toJSObject().some(e=>e.ItemId==='Cinta')&&XM.toJSObject().some(e=>e.ItemId==='Chatarra'),'sale de la mochila y el resto sigue');
  // doble toque sigue moviendo rapido (no abre el menu a la segunda)
  // mantener pulsado ~0,45 s abre el menu sin arrastrar
  { const perfOld=globalThis.performance, TA=G('ConfigGame').getChild('Input').getChild('Tactil'), ta0=TA.getAsNumber(); let T=1000; Object.defineProperty(globalThis,'performance',{value:{now:()=>T},configurable:true,writable:true}); TA.setNumber(1);
    const e=XM.toJSObject().find(z=>z.ItemId==='Chatarra'); mouse(map,40+e.X*C+5,200+e.Y*C+5,true); frame(map,EXP,CONT,UI); assert(U2.drag&&!U2.ctx,'al pulsar empieza el arrastre'); T+=300; frame(map,EXP,CONT,UI); assert(U2.drag&&!U2.ctx,'todavia no'); T+=300; frame(map,EXP,CONT,UI);
    assert(!U2.drag&&U2.ctx&&U2.ctx.uid===e.uid,'mantener abre el menu'); assert(XM.toJSObject().some(z=>z.uid===e.uid),'el objeto vuelve a su sitio'); mouse(map,40+e.X*C+5,200+e.Y*C+5,false); frame(map,EXP,CONT,UI); assert(U2.ctx&&XM.toJSObject().filter(z=>z.uid===e.uid).length===1,'al soltar el boton no se duplica ni se cierra el menu'); clic(900,650);
    TA.setNumber(0); mouse(map,40+e.X*C+5,200+e.Y*C+5,true); frame(map,EXP,CONT,UI); T+=900; frame(map,EXP,CONT,UI); assert(U2.drag&&!U2.ctx,'con raton, mantener no abre nada'); mouse(map,40+e.X*C+5,200+e.Y*C+5,false); frame(map,EXP,CONT,UI); TA.setNumber(ta0);
    Object.defineProperty(globalThis,'performance',{value:perfOld,configurable:true,writable:true}); }
  clic(900,650); assert(!U2.ctx,'clic fuera cierra el menu');
  // mantener sin soltar el menu de un arma: Inspeccionar abre el armado; Soltar tira el arma y sus accesorios
  cerrar(); XM.fromJSObject(xm0); Lib.peso=peso0; map.getObjects('ItemRecolectable').slice(s0).forEach(o=>o.setPosition(9999,9999));
  // fase 215 (EST-08): el arma cae con sus accesorios puestos, el mapa los guarda y se recoge igual
  { map.getObjects('ItemRecolectable').slice().forEach(o=>o.deleteFromScene()); const a=Object.assign(Lib.nueva('Arma_Pistola',1),{X:0,Y:0}), D=G('DatosGame').toJSObject(), r=D.Armas.Pistola.Ranuras[0], ac=Object.keys(D.Items).find(id=>Lib.encajaPieza(D.Items[id],'Pistola',r)); assert(ac,'hay un accesorio para la pistola');
    a.Estado.Cargador=5; a.Estado.Piezas={[r]:Lib.nueva(ac,1)}; XM.fromJSObject([a]); inp('Inventario',1); frame(map,EXP,CONT,UI); frame(map,UI); der(40+5,200+5); { const o=map.lsInvUI.ctx.ops.find(z=>z.k==='Soltar'); clic(o.x+5,o.y+5); } cerrar(); assert.equal(tirar(),1,'un solo objeto en el suelo');
    map.getGame().lsMapa.volcar(map); const S=Object.values(E().Mapas).map(m=>m.Suelo||[]).flat().find(s=>s.Piezas&&s.Piezas[r]); assert.equal(S.Piezas[r].ItemId,ac,'el mapa guarda los accesorios'); map.getObjects('ItemRecolectable').slice().forEach(o=>o.deleteFromScene());
    Lib.soltar(map,S,505,400); frame(map,EXP,CONT,UI); for(let k=0;k<200&&!XM.toJSObject().length;k++){ inp('Interactuar',k%2?0:1); frame(map,EXP,CONT,UI); }
    const v=XM.toJSObject()[0]; assert(v&&v.ItemId==='Arma_Pistola','recogida'); assert.equal(v.Estado.Cargador,5); assert.equal(v.Estado.Piezas[r].ItemId,ac,'vuelve con su accesorio'); inp('Interactuar',0); XM.fromJSObject(xm0); map.getObjects('ItemRecolectable').slice().forEach(o=>o.deleteFromScene()); }
  // Santuario: no sale Soltar (el suelo no se guarda)
  { const PM=G('Perfil').getChild('Mochila'), pm0=PM.toJSObject(); PM.fromJSObject([Object.assign(Lib.nueva('Cinta',1),{X:0,Y:0})]); inp('Inventario',1); frame(hub,UI); frame(hub,UI); const UH=hub.lsInvUI; dcho(hub,40+5,200+5,UI); assert(UH.ctx&&!UH.ctx.ops.some(o=>o.k==='Soltar')); inp('Inventario',1); frame(hub,UI); PM.fromJSObject(pm0); hub.lsAviso=null; }
}
// ---------- Fase 169: elegir, encender lo que va con ello, opciones y accesorios en un arma guardada ----------
{ const XM=G('Expedicion').getChild('Mochila'), EQ=G('Expedicion').getChild('Equipo'), snap=[XM,EQ,G('Perfil').getChild('Rapido')].map(v=>[v,v.toJSObject()]), U=()=>map.lsInvUI, fr=()=>frame(map,EXP,CONT,UI), en=(id,x,y,n)=>Object.assign(Lib.nueva(id,n||1),{X:x,Y:y}), xy=(x,y)=>[40+x*C+5,200+y*C+5];
  const clic=(x,y)=>{ U().ultToque=null; mouse(map,x,y,true); fr(); mouse(map,x,y,false); fr(); }, der=(x,y)=>dcho(map,x,y,EXP,CONT,UI), op=k=>{ const o=U().ctx.ops.find(z=>z.k===k); assert(o,'opcion '+k+' en '+U().ctx.ops.map(z=>z.k)); clic(o.x+5,o.y+5); };
  const arrastra=(a,b)=>{ mouse(map,...a,true); fr(); mouse(map,...b,true); fr(); mouse(map,...b,false); fr(); }, m=()=>XM.toJSObject(), arma=()=>m().find(e=>e.ItemId==='Arma_Pistola'), ENC=G('DatosGame').getChild('Config').getChild('UI').getChild('Casilla').getChild('Encaja').getAsString();
  const verdes=()=>{ const P=Obj.prototype, sc=P.setFillColor, dr=P.drawRectangle, l=[]; let c=''; P.setFillColor=function(x){ c=x; return sc.call(this,x); }; P.drawRectangle=function(a,b,x,y){ if(c===ENC) l.push([Math.floor((a-40)/C),Math.floor((b-200)/C)].join()); return dr.apply(this,arguments); }; try{ fr(); } finally { P.setFillColor=sc; P.drawRectangle=dr; } return l.sort().join(' '); };
  assert(Lib.vaCon('Arma_Pistola','Municion_9mm')&&Lib.vaCon('Silenciador','Arma_Pistola')&&!Lib.vaCon('Arma_Pistola','Municion_762')&&!Lib.vaCon('Arma_Pistola','CulataTactica')&&!Lib.vaCon('Cinta','Municion_9mm')&&!Lib.vaCon('NoExiste','Cinta'));
  EQ.getChild('Arma1').fromJSObject(Lib.vacio()); EQ.getChild('Arma2').fromJSObject(Lib.vacio());
  XM.fromJSObject([en('Arma_Pistola',0,0),en('Municion_9mm',3,0,40),en('Municion_762',4,0,10),en('Silenciador',5,0)]); inp('Inventario',1); fr(); assert(U().abierto);
  assert.equal(verdes(),''); clic(...xy(0,0)); assert.equal(U().sel.ItemId,'Arma_Pistola'); mouse(map,900,650,false); assert.equal(verdes(),'3,0 5,0','el arma enciende sus balas y su accesorio'); clic(...xy(3,0)); mouse(map,900,650,false); assert.equal(verdes(),'0,0','las balas encienden su arma'); assert(U().armaSel,'las ranuras siguen a la vista');
  clic(...xy(4,0)); mouse(map,900,650,false); assert.equal(verdes(),''); assert(/Usa: Municion 9mm \(llevas 40\)/.test((mouse(map,...xy(0,0),false),fr(),U().tip.text)),U().tip.text);
  // accesorio de la mochila a un arma de la mochila: con el armado abierto se perdia (la variable del arma ya era otra)
  clic(...xy(0,0)); mouse(map,...xy(5,0),false); rapidoCon(map,EXP,CONT,UI); assert.equal(arma().Estado.Piezas.Bocacha.ItemId,'Silenciador','llega al arma'); assert.equal(m().length,3);
  der(...xy(0,0)); op('QuitarAccesorios'); assert.equal(arma().Estado.Piezas.Bocacha.ItemId,''); assert.equal(m().filter(e=>e.ItemId==='Silenciador').length,1);
  { const s1=m().find(e=>e.ItemId==='Silenciador'); arrastra(xy(s1.X,s1.Y),xy(0,0)); assert.equal(arma().Estado.Piezas.Bocacha.uid,s1.uid,'arrastrado encima del arma, sin armado'); assert.equal(m().length,3);
    const s2=en('Silenciador',5,3); XM.fromJSObject(m().concat([s2])); fr(); arrastra(xy(5,3),xy(0,0)); assert.equal(arma().Estado.Piezas.Bocacha.uid,s2.uid,'se cambian'); assert.deepEqual(m().filter(e=>e.ItemId==='Silenciador').map(e=>e.uid),[s1.uid],'el de antes vuelve a la mochila'); }
  { const x0=m(); XM.fromJSObject([en('Silenciador',0,0)]); EQ.getChild('Arma1').fromJSObject(Lib.nueva('Arma_Pistola',1)); fr(); der(...xy(0,0)); op('Montar'); assert.equal(EQ.getChild('Arma1').toJSObject().Estado.Piezas.Bocacha.ItemId,'Silenciador','clic derecho: montar en el arma puesta'); assert.equal(m().length,0); EQ.getChild('Arma1').fromJSObject(Lib.vacio()); XM.fromJSObject(x0); fr(); } // fase 240
  // dividir: la suma no cambia y no se pisan; sin sitio, avisa
  der(...xy(3,0)); op('Dividir'); { const b=m().filter(e=>e.ItemId==='Municion_9mm'); assert.deepEqual(b.map(e=>e.Cantidad),[20,20]); assert(b[0].uid!==b[1].uid&&(b[0].X!==b[1].X||b[0].Y!==b[1].Y)); }
  { const m0=m(), g0=Lib.grid('Mochila'), l=[]; for(let y=0;y<g0.h;y++) for(let x=0;x<g0.w;x++) l.push(en('Municion_9mm',x,y,3)); XM.fromJSObject(l); fr(); der(...xy(0,0)); map.lsAviso=null; op('Dividir'); assert(/dividir/.test(map.lsAviso.texto)); assert.equal(m().length,l.length); XM.fromJSObject(m0); fr(); }
  // equipar: al hueco libre; con los dos ocupados, se cambia por el primero
  der(...xy(0,0)); op('Equipar'); assert.equal(EQ.toJSObject().Arma1.ItemId,'Arma_Pistola'); assert(!arma()); EQ.getChild('Arma2').fromJSObject(Lib.nueva('Arma_Pistola',1)); XM.fromJSObject([en('Arma_Rifle',0,0)]); fr(); der(...xy(0,0)); op('Equipar'); assert.equal(EQ.toJSObject().Arma1.ItemId,'Arma_Rifle'); assert.equal(m().map(e=>e.ItemId).join(),'Arma_Pistola','el de antes, a la mochila');
  // uso rapido desde las opciones; al cerrar se olvida la eleccion
  G('Perfil').getChild('Rapido').fromJSObject(['Cinta','','']); XM.fromJSObject([en('Granada',0,0)]); fr(); der(...xy(0,0)); op('UsoRapido'); assert.deepEqual(Lib.rapidoSlots(),['Cinta','Granada','']); der(...xy(0,0)); assert(!U().ctx.ops.some(o=>o.k==='UsoRapido')); clic(900,650); clic(...xy(0,0)); inp('Inventario',1); fr(); assert(!U().abierto&&!U().sel&&!U().armaSel);
  snap.forEach(([v,x])=>v.fromJSObject(x)); fr(); fr(); }
// ---------- Fase 77: objetos del suelo con su sprite ----------
{ const IR=objDefs.ItemRecolectable.animations.map(a=>a.name); assert(IR.includes('Idle')); objDefs.UI_Inv_Icono.animations.filter(a=>!/^(Maquina|Hueco|Robot)_/.test(a.name)).forEach(a=>assert(IR.includes(a.name),'ItemRecolectable tiene '+a.name));
  const a=Lib.soltar(map,{ItemId:'Arma_Pistola',Cantidad:1,Cargador:7,Durabilidad:-1},100,120), b=Lib.soltar(map,{ItemId:'Cinta',Cantidad:3},50,60);
  assert.equal(a.anim,'Pistola','arma: su icono'); assert.equal(b.anim,'Cinta','su propio icono'); assert.equal(a.getVariables().get('Cargador').getAsNumber(),7); assert.equal(b.getVariables().get('Cargador').getAsNumber(),-1); assert.equal(b.getVariables().get('Cantidad').getAsNumber(),3);
  assert(a.s<=28/64+1e-9,'icono grande se reduce a Config.Suelo.Tam'); assert.equal(a.x,100); a.deleteFromScene(); b.deleteFromScene(); }
// ---------- Fase 154: una maquina por modulo; su dibujo sale del nivel guardado, F la abre y su nivel da lo que dice ----------
{ const sc=mkScene('Santuario'), g=sc.getGame(), MOD=hub.getGame().lsModulos, D0=G('DatosGame').toJSObject(), MS=G('Perfil').getChild('Santuario').getChild('Modulos'), ms0=MS.toJSObject(), fx=[], ids=Object.keys(D0.Modulos), F=MOD.fuente(sc); g.lsModulos=MOD; g.lsInv=Lib;
  hub.getGame().lsFx=Object.assign({},hub.getGame().lsFx,{crear:(s,n)=>fx.push(n)}); const fx0=hub.getGame().lsFx;
  const os=ids.map((id,i)=>{ const o=sc.createObject('Instalacion'); o.vars.get('Modulo').setString(id); o.setPosition(i*100,0); return o; }), de=id=>os[ids.indexOf(id)];
  MS.fromJSObject({}); MOD.sincroniza(sc); assert(os.every(o=>o.anim==='Base'),'sin construir: solo la base'); assert.equal(fx.length,0,'al entrar no hay efecto');
  assert.equal(F.info(de('Reactor')).accion,'Construir'); F.info(de('Reactor')).usar(); assert.deepEqual([sc.lsInvUI.pedir.menu.tipo,sc.lsInvUI.pedir.menu.sel],['modulos','Reactor']);
  MS.fromJSObject({Reactor:{Nivel:2}}); MOD.sincroniza(sc); assert.equal(de('Reactor').anim,'Reactor2'); assert.equal(de('Almacen').anim,'Base'); MOD.sincroniza(sc); assert(/Nivel 2\/3/.test(F.info(de('Reactor')).nombre)); assert.equal(F.info(de('Reactor')).accion,'Mejorar');
  assert.equal(sc.getObjects('Instalacion').length,ids.length,'nunca crea ni borra');
  ids.forEach(id=>{ const f=MOD.ficha(id); assert.equal(f.lineas.length,D0.Modulos[id].Niveles.length); f.lineas.forEach(l=>assert(!/undefined|\{|: $/.test(l),id+': '+l)); });
  MS.fromJSObject({SoporteVital:{Nivel:2}}); assert.equal(MOD.valor('Integridad'),20);
  // caja fuerte: tamano por nivel, tipos que no entran, llaves de dentro valen
  assert.deepEqual(Lib.grid('CajaFuerte'),{w:0,h:0}); MS.fromJSObject({CajaFuerte:{Nivel:1}}); assert.deepEqual(Lib.grid('CajaFuerte'),D0.Config.CajaFuerte.Tamanos[0]); MS.fromJSObject({CajaFuerte:{Nivel:2}}); assert.deepEqual(Lib.grid('CajaFuerte'),D0.Config.CajaFuerte.Tamanos[1]);
  assert(!Lib.cajaAcepta('Arma_Pistola')&&Lib.cajaAcepta('LlaveArchivo')); const CF=G('Perfil').getChild('CajaFuerte'), mo0=G('Expedicion').getChild('Mochila').toJSObject(), cf0=CF.toJSObject(); G('Expedicion').getChild('Mochila').fromJSObject([]); CF.fromJSObject([]); Lib.meter(CF,Lib.nueva('Chatarra',3),'CajaFuerte'); Lib.meter(G('Expedicion').getChild('Mochila'),Lib.nueva('Chatarra',2),'Mochila');
  assert.equal(Lib.llevas('Chatarra'),5); Lib.gasta('Chatarra',4); assert.equal(Lib.llevas('Chatarra'),1); assert.equal(G('Expedicion').getChild('Mochila').toJSObject().length,0,'primero la mochila');
  G('Expedicion').getChild('Mochila').fromJSObject(mo0||[]); CF.fromJSObject(cf0||[]); MS.fromJSObject(ms0); }
// ---------- Fase 81: maquina de estados de animacion (lsAnim): el estado del jugador elige la animacion; Rodar cae a Correr hasta tener la suya ----------
{ const ANI=codeMarked('// Animaciones (Sis_Jugador_Control'), pl=map.getObjects('Player')[0], v=pl.getVariables(), set=(a,b,x)=>v.get(a).getChild(b).setNumber(x), des=()=>v.get('Estado').getChild('AnimacionDeseada').getAsString(), AN=G('DatosGame').getChild('Animaciones');
  const e0=v.get('Estado').getChild('Actual').getAsNumber(); set('Estado','Actual',0); set('Rodar','Activo',0); set('Sprint','Activo',0); set('Movimiento','EstaMoviendose',0); set('Movimiento','Sigilo',0);
  run(ANI,map); const A=map.getGame().lsAnim; assert.equal(typeof A.version,'number'); assert.equal(des(),'idle');
  set('Movimiento','EstaMoviendose',1); run(ANI,map); assert.equal(des(),'walk'); set('Movimiento','Sigilo',1); run(ANI,map); assert.equal(des(),'sigilo'); set('Movimiento','EstaMoviendose',0); run(ANI,map); assert.equal(des(),'sigilo_quieto'); v.get('Curacion').getChild('Anim').setString(''); set('Curacion','Usando',1); run(ANI,map); assert.equal(des(),'curar'); v.get('Curacion').getChild('Anim').setString('Sellar'); set('Movimiento','EstaMoviendose',1); run(ANI,map); assert.equal(des(),'sellar_anda'); set('Curacion','Usando',0); run(ANI,map); assert.equal(des(),'sigilo','se corta con el objeto'); v.get('Curacion').getChild('Anim').setString('');
  Object.values(G('DatosGame').getChild('Items').toJSObject()).filter(i=>i.Anim).forEach(i=>assert(AN.getChild('Player').getChild('Estados').hasChild(i.Anim),i.Nombre)); ['Player','JugadorRemoto'].forEach(o=>Object.values(AN.getChild('Player').getChild('Estados').toJSObject()).forEach(q=>assert(objDefs[o].animations.some(z=>z.name===q.Anim),o+' sin '+q.Anim)));
  set('Sprint','Activo',1); run(ANI,map); assert.equal(des(),'run'); set('Rodar','Activo',1); run(ANI,map); assert.equal(des(),'roll','rodar tiene su animacion (provisional, fase 141)');
  assert.equal(A.resolver('Skorn','Atacar'),'attack','enemigos: Animaciones.Enemigo'); assert.equal(A.resolver('Skorn','Herido'),'','Herido sin dibujar: no cambia la animacion'); assert.equal(A.resolver('Player','Inventado'),'');
  const o=map.createObject('Skorn'); assert.equal(A.aplicar(o,'Skorn','Muerte'),'death'); assert.equal(o.anim,'death'); o.deleteFromScene();
  set('Estado','Actual',1); v.get('Estado').getChild('AnimacionDeseada').setString('x'); run(ANI,map); assert.equal(des(),'x','con Estado.Actual != 0 no toca'); set('Estado','Actual',e0);
  set('Rodar','Activo',0); set('Sprint','Activo',0); set('Movimiento','EstaMoviendose',0); set('Movimiento','Sigilo',0);
  // Fase 84: enemigos (bloque «Animacion de enemigos»): estado -> animacion por datos, Estado.AnimAnterior = codigo del estado
  const EN=codeMarked('// Animacion de enemigos'), sk=map.createObject('Skorn'), Es=sk.getVariables().get('Estado'), En=(k,x)=>Es.getChild(k).setNumber(x), At=(k,x)=>sk.getVariables().get('Ataque').getChild(k).setNumber(x), an=()=>sk.anim, cod=()=>Es.getChild('AnimAnterior').getAsNumber(), pf=sk.getBehavior('Pathfinding');
  En('Inicializado',1); En('Muriendo',0); En('SpawnAnimacion',0); At('Fase',0); sk.getVariables().get('Stats').getChild('VidaActual').setNumber(50); pf.getSpeed=()=>0;
  run(EN,map); assert.equal(an(),'idle'); assert.equal(cod(),0); pf.getSpeed=()=>40; pf.destinationReached=()=>false; run(EN,map); assert.equal(an(),'walk'); assert.equal(cod(),1);
  At('Fase',1); run(EN,map); assert.equal(an(),'attack'); assert.equal(cod(),2); At('Fase',0); En('SpawnAnimacion',1); run(EN,map); assert.equal(an(),'spawn','aparecer'); assert.equal(cod(),3); En('SpawnAnimacion',0); run(EN,map); assert.equal(an(),'walk','tras aparecer vuelve a su estado');
  sk.getVariables().get('Stats').getChild('VidaActual').setNumber(20); run(EN,map); assert.equal(an(),'walk','Herido sin animacion dibujada: no cambia nada');
  AN.getChild('Enemigo').getChild('Estados').getChild('Herido').getChild('Anim').setString('attack'); map.getGame().lsAnim=null; run(ANI,map); sk.lsAnimVida=50; sk.getVariables().get('Stats').getChild('VidaActual').setNumber(30); run(EN,map); assert.equal(an(),'attack','Herido con animacion propia'); assert.equal(cod(),5); AN.getChild('Enemigo').getChild('Estados').getChild('Herido').getChild('Anim').setString(''); map.getGame().lsAnim=null; run(ANI,map); sk.lsHerido=0;
  En('Muriendo',1); run(EN,map); assert.equal(an(),'death'); assert.equal(cod(),4,'Muerte = 4 (lo espera Sis_Enemigos_Muerte)'); pf.getSpeed=()=>0; run(EN,map); assert.equal(an(),'death','no sale de la muerte'); sk.deleteFromScene(); }
// ---------- Jefes: tirada por % al entrar al mapa, fases por vida, botin propio, no reaparece muerto ----------
{ const JEF=codeHas('// Jefes (Sis_Expedicion)'), LOOT=codeHas('// Cuerpos: cada enemigo'); const M=()=>E().Mapas.Nivel0;
  G('DatosGame').getChild('Mapas').getChild('Nivel0').getChild('Jefes').fromJSObject([{Jefe:'SkornCapataz',Chance:0.3,X:1440,Y:576}]);
  const LD=map.getGame().lsDatos, r0=LD.azar; LD.limpiar(); G('Expedicion').getChild('Mapas').getChild('Nivel0').removeChild('Jefe'); if(!map.getGame().lsMisiones) run(codeMarked('// Misiones (Sis_Objetos)'),map); LD.azar=()=>0; map.lsJefes=null; map.lsAviso=null; run(JEF,map); LD.azar=r0;
  assert.equal(M().Jefe,'Jefe_Nivel0_0','el hueco es suyo');
  const jf=map.getObjects('Skorn').find(o=>o.getVariables().get('Identificacion').getChild('Jefe').getAsString()==='SkornCapataz'); assert(jf,'jefe creado');
  const S=jf.getVariables().get('Stats'); assert.equal(S.getChild('VidaMaxima').getAsNumber(),75); assert.equal(jf.s,1.3); assert.equal(jf.color,'255;210;120'); assert(/grande/.test(map.lsAviso.texto));
  assert.equal(jf.getVariables().get('Identificacion').getChild('IdMapa').getAsString(),'Jefe_Nivel0_0');
  const v0=S.getChild('VelocidadActual').getAsNumber(); S.getChild('VidaActual').setNumber(20); run(JEF,map);
  assert.equal(map.lsJefes[0].fase,2,'dos fases'); assert(Math.abs(S.getChild('VelocidadActual').getAsNumber()-v0*1.2*1.25)<1e-9); assert(/Capataz Skorn se enfurece/.test(map.lsAviso.texto));
  // Barra del jefe (P4.4): solo despierto y cerca; con su nombre
  { const ia=jf.getVariables().get('IA').getChild('Estado'), pl=map.getObjects('Player')[0], px=pl.getX(), py=pl.getY(); pl.setPosition(jf.getX()+100,jf.getY()); ia.setString('guardia'); map.lsBarraJefe=null; run(JEF,map); assert(!map.lsBarraJefe.dib,'dormido no ensena su vida');
    ia.setString('persigue'); run(JEF,map); assert.equal(map.lsBarraJefe.txt.text,'Capataz Skorn'); assert(!map.lsBarraJefe.txt.isHidden()); pl.setPosition(jf.getX()+2000,jf.getY()); run(JEF,map); assert(map.lsBarraJefe.txt.isHidden(),'lejos se quita'); map.lsBarraJefe.dib.deleteFromScene(); map.lsBarraJefe.txt.deleteFromScene(); pl.setPosition(px,py); }
  jf.getVariables().get('Estado').getChild('Muriendo').setNumber(1); run(LOOT,map); frame(map,EXP);
  const cu=map.getObjects('Cuerpo').slice(-1)[0]; assert.equal(cu.getVariables().get('TablaLoot').getAsString(),'Jefe_Capataz'); assert(/Restos de Capataz Skorn/.test(cu.getVariables().get('Nombre').getAsString()));
  assert.equal(M().Muertos.Jefe_Nivel0_0,1,'muerte del jefe registrada');
  jf.deleteFromScene(); map.lsJefes=null; LD.azar=()=>0; run(JEF,map); LD.azar=r0; assert(!map.getObjects('Skorn').some(o=>o.getVariables().get('Identificacion').getChild('Jefe').getAsString()),'muerto no reaparece');
  cu.deleteFromScene(); G('Expedicion').getChild('Mapas').getChild('Nivel0').getChild('Cuerpos').fromJSObject(M().Cuerpos.slice(0,-1)); map.lsAviso=null; }
// ---------- Un jefe por mapa (P4.5): mision, lista del mapa y eventos comparten un solo hueco, igual con la misma semilla ----------
{ const MI=map.getGame().lsMisiones, LM=map.getGame().lsMapa, LD=map.getGame().lsDatos, est0=LM.estado, X=G('Expedicion'), sem=X.getChild('Semilla'), s0=sem.getAsNumber(), PM=G('Perfil').getChild('Misiones'), pm0=PM.toJSObject(), DB=G('ConfigGame').getChild('Debug').getChild('Evento'), db0=DB.getAsString(); let ev=null; LM.estado=()=>ev;
  LD.limpiar(); const Ev=LD.leer('Eventos'), jefes=l=>l.filter(q=>Ev[q.Evento].Acciones.some(a=>a.Jefe)).length, nuevo=()=>{ X.removeChild('_Prueba'); ev=X.getChild('_Prueba'); };
  const tira=(mapa,semilla)=>{ sem.setNumber(semilla); nuevo(); const l=MI.sorteo(mapa,0), j=MI.jefe(mapa); return {l,j,n:jefes(l)}; };
  PM.fromJSObject({Activas:{},Hechas:{}}); DB.setString(''); const quien={lista:0,evento:0,nadie:0};
  for(let k=1;k<=400;k++){ const a=tira('Nivel1',k), b=tira('Nivel1',k); assert.deepEqual(a,b,'la semilla lo repite'); assert(a.n+(/^Jefe_/.test(a.j)?1:0)<=1,'nunca dos jefes'); assert.equal(a.n===1,/^Mision_Evento/.test(a.j)); if(a.n){ const i=a.l.findIndex(q=>Ev[q.Evento].Acciones.some(x=>x.Jefe)); assert.equal(a.j,'Mision_Evento'+i+'_0_0'); } quien[a.n?'evento':a.j?'lista':'nadie']++; }
  assert(quien.lista>120&&quien.lista<200&&quien.evento>20&&quien.nadie>100,JSON.stringify(quien));
  PM.fromJSObject({Activas:{Mis_Capataz:{Progreso:{}}},Hechas:{}}); for(let k=1;k<=60;k++){ const a=tira('Nivel0',k); assert.equal(a.j,'Mision_Mis_Capataz_0_0','el de la mision ocupa el hueco'); assert.equal(a.n,0); } assert(!/^Mision_Mis/.test(tira('Nivel1',3).j),'solo en su mapa');
  PM.fromJSObject({Activas:{Mis_Capataz:{Progreso:{0:1}}},Hechas:{}}); assert(!/^Mision_Mis/.test(tira('Nivel0',3).j),'ya cazado: hueco libre'); DB.setString('Jefe_Alfa'); { const a=tira('Nivel1',3); assert.deepEqual([a.l.map(q=>q.Evento),a.j],[['Jefe_Alfa'],'Mision_Evento0_0_0'],'el forzado manda'); }
  LM.estado=est0; X.removeChild('_Prueba'); sem.setNumber(s0); PM.fromJSObject(pm0); DB.setString(db0); LD.limpiar(); }
// ---------- Portales: ir a el Nivel 1 y volver sin perder la expedicion ni el estado del mapa ----------
{ const pl=map.getObjects('Player')[0]; const moch0=JSON.stringify(E().Mochila); const runId=E().Id;
  const cajaId=Object.keys(E().Mapas.Nivel0.Cajas)[0], cajaAntes=JSON.stringify(E().Mapas.Nivel0.Cajas[cajaId]);
  const LMs=map.getGame().lsMapa; assert.equal(typeof LMs.version,'number');
  const sk=map.createObject('Skorn'); sk.setPosition(800,800); LMs.seguir(map,sk,'Skorn_800_800');
  sk.getVariables().get('Estado').getChild('Muriendo').setNumber(1); frame(map,EXP); assert.equal(E().Mapas.Nivel0.Muertos.Skorn_800_800,1,'muerte registrada');
  const sk3=map.createObject('Skorn'); sk3.setPosition(850,850); LMs.seguir(map,sk3,'Skorn_850_850'); sk3.deleteFromScene(); frame(map,EXP); assert.equal(E().Mapas.Nivel0.Muertos.Skorn_850_850,1,'desaparecer = muerto (borrado sin pasar por Muriendo)');
  const vivo0=map.createObject('Skorn'); vivo0.setPosition(950,920); LMs.seguir(map,vivo0,'Skorn_900_900'); vivo0.getVariables().get('Stats').getChild('VidaActual').setNumber(10);
  const it=map.createObject('ItemRecolectable'); it.setPosition(600,600); it.getVariables().get('ItemId').setString('Chatarra'); it.getVariables().get('Cantidad').setNumber(4); it.getVariables().get('Recogido').setNumber(0);
  const zt=map.createObject('ZonaTrigger'); zt.setPosition(9000,9000); zt.getVariables().get('IDZona').setNumber(7); zt.getVariables().get('Disparada').setNumber(1);
  const po=map.createObject('Portal'); po.setPosition(500,400); ['Id','Destino','Llegada'].forEach((k,i)=>po.getVariables().get(k).setString(['Nivel0_Bajada','Nivel1','Nivel1_Subida'][i]));
  map.lsAviso=null; map.lsInteraccion.props=[]; frame(map,EXP,CONT,UI); assert(map.lsInteraccion.props.some(x=>x.startsWith('Viajar:')&&x.includes('Nivel 1')),'prompt viajar');
  run(PROGB,map); map.lsInteraccion.props=[]; frame(map,EXP,CONT,UI); assert(map.lsInteraccion.props.some(x=>x.startsWith('Viajar:')&&x.includes('Cerrado')&&x.includes('Permiso del Nivel 1')),'mapa cerrado sin la mejora');
  inp('Interactuar',1); frame(map,EXP,CONT,UI); assert.equal(E().Transito,0,'cerrado: no viaja');
  G('Perfil').getChild('Progreso').getChild('Mejoras').getChild('Mejora_AccesoNivel1').setNumber(1); map.lsInteraccion.props=[]; frame(map,EXP,CONT,UI); assert(!map.lsInteraccion.props.some(x=>x.includes('Cerrado')),'con la mejora: abierto');
  inp('Interactuar',1); frame(map,EXP,CONT,UI);
  assert.equal(E().Transito,1); assert.equal(G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').getAsString(),'Mapa_Nivel1'); assert(map.svars.get('UI').getChild('Transiciones').getChild('TransicionEstado').getAsNumber()>=1);
  frame(map,EXP,CONT,UI); assert.equal(E().Estado,'EnCurso','el portal no es abandono'); assert.equal(E().Mapas.Nivel0.Suelo.find(s=>s.ItemId==='Chatarra').Cantidad,4,'suelo guardado'); assert.equal(E().Mapas.Nivel0.Zonas['7'],1);
  // escena Nivel1
  const mina=mkMapa('Mapa_Nivel1'); const pm=mina.createObject('Portal'); pm.setPosition(64,384); ['Id','Destino','Llegada'].forEach((k,i)=>pm.getVariables().get(k).setString(['Nivel1_Subida','Nivel0','Nivel0_Bajada'][i])); pm.getVariables().get('SalidaX').setNumber(40); const paM=mina.createObject('PuntoAparicion'); paM.setPosition(9,9);
  frame(mina,LIB,EXP,CONT,UI);
  assert.deepEqual([E().Estado,E().Id,E().MapaActual,E().Transito],['EnCurso',runId,'Nivel1',0],'misma expedicion en el Nivel 1'); assert.equal(JSON.stringify(E().Mochila),moch0,'mochila intacta');
  const plm=mina.getObjects('Player')[0]; assert.deepEqual([plm.x,plm.y],[104,384],'aparece junto al portal de llegada'); assert(!mina.lsEntrada,'entre mapas no hay punto al azar'); 
  const cm=mina.createObject('Contenedor'); cm.getVariables().get('Id').setString('Nivel1_Caja1'); cm.setPosition(plm.x+5,plm.y); frame(mina,EXP,CONT,UI); inp('Interactuar',1); frame(mina,EXP,CONT,UI);
  frame(mina,EXP,CONT,UI); assert(E().Mapas.Nivel1.Cajas.Nivel1_Caja1,'caja de el Nivel 1 en su mapa'); mina.lsBusqueda=null; inp('Atras',1); frame(mina,UI); frame(mina,UI); cm.deleteFromScene();
  pm.setPosition(plm.x,plm.y); frame(mina,EXP,CONT,UI); inp('Interactuar',1); frame(mina,EXP,CONT,UI); assert.equal(G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').getAsString(),'Mapa_Nivel0');
  // vuelta al Nivel 0: el muerto no vuelve, el suelo y la zona se restauran, la caja conserva su contenido
  const gas=mkMapa('Mapa_Nivel0');
  const sk2=gas.createObject('Skorn'); sk2.setPosition(800,800); const vivo=gas.createObject('Skorn'); vivo.setPosition(900,900); const sv3=gas.createObject('Skorn'); sv3.setPosition(850,850);
  vivo.getVariables().get('Identificacion').getChild('IDPropio').setNumber(5); vivo.getVariables().get('Stats').getChild('VidaMaxima').setNumber(25); vivo.getVariables().get('Stats').getChild('VidaActual').setNumber(25);
  const ed=gas.createObject('ItemRecolectable'); ed.getVariables().get('ItemId').setString('Cinta'); ed.getVariables().get('Cantidad').setNumber(1);
  const zt2=gas.createObject('ZonaTrigger'); zt2.getVariables().get('IDZona').setNumber(7);
  const pg=gas.createObject('Portal'); pg.setPosition(1472,864); pg.getVariables().get('Id').setString('Nivel0_Bajada'); pg.getVariables().get('SalidaY').setNumber(-40); pg.getVariables().get('SalidaX').setNumber(40);
  frame(gas,LIB,EXP,CONT,UI);
  assert(sk2.dead && !vivo.dead,'el muerto no reaparece'); assert.equal(vivo.getVariables().get('Identificacion').getChild('IdMapa').getAsString(),'Skorn_900_900'); assert(sv3.dead,'borrado sin Muriendo tampoco vuelve');
  assert.deepEqual([vivo.x,vivo.y],[950,920],'el vivo vuelve donde lo dejaste'); frame(gas,EXP); assert.equal(vivo.getVariables().get('Stats').getChild('VidaActual').getAsNumber(),10,'y con su vida');
  assert.equal(gas.getObjects('Cuerpo').length,1,'el cuerpo sigue al volver'); assert(ed.dead,'objetos del editor sustituidos'); assert.equal(gas.getObjects('ItemRecolectable').filter(o=>o.getVariables().get('ItemId').getAsString()==='Chatarra').length,1,'suelo restaurado');
  assert.equal(zt2.getVariables().get('Disparada').getAsNumber(),1,'zona ya disparada'); assert.equal(JSON.stringify(E().Mapas.Nivel0.Cajas[cajaId]),cajaAntes,'caja igual');
  const plg=gas.getObjects('Player')[0]; assert.deepEqual([plg.x,plg.y],[1512,824],'llega al portal de el Nivel 1');
  // fase 26 (regresion): al volver, borrar muertos NO debe saltarse a su vecino (la lista de getObjects es VIVA en el motor: deleteFromScene la modifica al momento)
  { const Mp=G('Expedicion').getChild('Mapas').getChild('Nivel0'); const ids=[100,140,180,220,260,300,340,380].map(x=>'Skorn_'+x+'_'+x); const muertosIds=[0,1,2,4,5];
    Mp.getChild('Muertos').fromJSObject(Object.fromEntries(muertosIds.map(i=>[ids[i],1]))); Mp.getChild('Visitado').setNumber(1); Mp.getChild('Vivos').fromJSObject({}); Mp.getChild('Suelo').fromJSObject([]); Mp.getChild('Cuerpos').fromJSObject([]);
    G('Expedicion').getChild('Estado').setString('EnCurso'); G('Expedicion').getChild('Transito').setNumber(1);
    const g3=mkMapa('Mapa_Nivel0'); const sks=ids.map(id=>{const x=+id.split('_')[1]; const o=g3.createObject('Skorn'); o.setPosition(x,x); return o;});
    const ground=[1,2,3,4].map(i=>{ const o=g3.createObject('ItemRecolectable'); o.setPosition(10*i,10*i); return o; });
    frame(g3,LIB,EXP);
    sks.forEach((o,i)=>assert.equal(!!o.dead,muertosIds.includes(i),'enemigo '+ids[i]+(muertosIds.includes(i)?' muerto debe borrarse':' vivo debe seguir')));
    sks.forEach((o,i)=>{ if(!muertosIds.includes(i)) assert.equal(o.getVariables().get('Identificacion').getChild('IdMapa').getAsString(),ids[i],'vivo seguido: '+ids[i]); });
    assert(ground.every(o=>o.dead),'objetos del suelo del editor: todos sustituidos (ninguno se salta)');
    // si ahora muere uno de los vivos queda registrado, y una segunda vuelta no lo trae de vuelta
    sks[3].getVariables().get('Estado').getChild('Muriendo').setNumber(1); frame(g3,EXP); assert.equal(Mp.getChild('Muertos').toJSObject()[ids[3]],1);
    G('Expedicion').getChild('Transito').setNumber(1);
    const g4=mkMapa('Mapa_Nivel0'); const sks4=ids.map(id=>{const x=+id.split('_')[1]; const o=g4.createObject('Skorn'); o.setPosition(x,x); return o;}); frame(g4,LIB,EXP);
    assert.deepEqual(sks4.map(o=>!!o.dead),[true,true,true,true,true,true,false,false],'segunda vuelta: los 6 muertos fuera, los 2 vivos dentro (sin duplicar ni revivir)');
    G('Expedicion').getChild('Mapas').getChild('Nivel0').getChild('Muertos').fromJSObject({}); }
  // fase 29: enemigos de zona vivos se conservan (Id estable, vida) y los muertos no vuelven; la zona no se repite
  { const Mp=G('Expedicion').getChild('Mapas').getChild('Nivel0'); ['Muertos','Vivos','Zonas'].forEach(k=>Mp.getChild(k).fromJSObject({})); Mp.getChild('Suelo').fromJSObject([]); Mp.getChild('Cuerpos').fromJSObject([]); Mp.getChild('Visitado').setNumber(0);
    G('Expedicion').getChild('Estado').setString('EnCurso'); G('Expedicion').getChild('Transito').setNumber(1);
    const SEN=codeMarked('// Sis_Enemigos'), SZ=codeMarked('// Spawn por zona'), g5=mkMapa('Mapa_Nivel0'); run(SEN,g5);
    const z5=g5.createObject('ZonaTrigger'); z5.setPosition(480,380); z5.getVariables().get('IDZona').setNumber(3); z5.getVariables().get('Cantidad').setNumber(2);
    const s5=g5.createObject('EnemySpawner'); s5.setPosition(700,300); s5.getVariables().get('ZonaPertenece').setNumber(3); s5.getVariables().get('Tipo').setString('Skorn');
    frame(g5,LIB,EXP); run(SZ,g5); const en5=g5.getObjects('Skorn').filter(o=>o.getVariables().get('Identificacion').getChild('IdMapa').getAsString().startsWith('Zona3_'));
    assert.deepEqual(en5.map(o=>o.getVariables().get('Identificacion').getChild('IdMapa').getAsString()).sort(),['Zona3_0','Zona3_1'],'ids estables de zona');
    en5.find(o=>o.getVariables().get('Identificacion').getChild('IdMapa').getAsString()==='Zona3_0').getVariables().get('Stats').getChild('VidaActual').setNumber(7); en5.find(o=>o.getVariables().get('Identificacion').getChild('IdMapa').getAsString()==='Zona3_0').setPosition(777,555);
    en5.find(o=>o.getVariables().get('Identificacion').getChild('IdMapa').getAsString()==='Zona3_1').getVariables().get('Estado').getChild('Muriendo').setNumber(1); frame(g5,EXP);
    const ult=g5.createObject('Skorn'); ult.setPosition(333,333); g5.getGame().lsMapa.seguir(g5,ult,'Skorn_333_333'); ult.getVariables().get('Estado').getChild('Muriendo').setNumber(1); // muere en el fotograma del portal
    g5.getGame().lsMapa.volcar(g5); assert.equal(Mp.getChild('Muertos').toJSObject().Skorn_333_333,1,'muerto en el mismo fotograma que el portal: registrado'); assert.equal(Mp.getChild('Muertos').toJSObject().Zona3_1,1,'el muerto de zona queda muerto'); assert.deepEqual(Mp.getChild('Vivos').toJSObject().Zona3_0,{X:777,Y:555,Vida:7,Tipo:'Skorn',Ruta:'',Arma:'',Conjunto:'',Jefe:''},'el vivo se guarda con su vida y tipo');
    G('Expedicion').getChild('Transito').setNumber(1);
    const g6=mkMapa('Mapa_Nivel0'); run(SEN,g6); const z6=g6.createObject('ZonaTrigger'); z6.setPosition(480,380); z6.getVariables().get('IDZona').setNumber(3); z6.getVariables().get('Cantidad').setNumber(2); const s6=g6.createObject('EnemySpawner'); s6.setPosition(700,300); s6.getVariables().get('ZonaPertenece').setNumber(3); s6.getVariables().get('Tipo').setString('Skorn');
    frame(g6,LIB,EXP); frame(g6,EXP); run(SZ,g6); frame(g6,EXP);
    const v6=g6.getObjects('Skorn').filter(o=>o.getVariables().get('Identificacion').getChild('IdMapa').getAsString().startsWith('Zona3_'));
    assert.deepEqual(v6.map(o=>o.getVariables().get('Identificacion').getChild('IdMapa').getAsString()),['Zona3_0'],'vuelve solo el vivo; el muerto no; la zona no se repite'); assert.deepEqual([v6[0].x,v6[0].y],[777,555],'en su sitio'); assert.equal(v6[0].getVariables().get('Stats').getChild('VidaActual').getAsNumber(),7,'con su vida (herido)');
    Mp.getChild('Muertos').fromJSObject({}); Mp.getChild('Vivos').fromJSObject({}); Mp.getChild('Zonas').fromJSObject({}); }
  // una expedicion nueva empieza con los mapas vacios
  const Esnap=G('Expedicion').toJSObject(); G('Expedicion').getChild('Estado').setString('Terminada'); const nuevo=mkMapa('Mapa_Nivel1'); frame(nuevo,LIB,EXP);
  assert.deepEqual(Object.keys(E().Mapas),['Nivel1'],'expedicion nueva = mapas nuevos: '+JSON.stringify(E().Mapas).slice(0,200)); assert.notEqual(E().Id,runId);
  G('Expedicion').fromJSObject(Esnap); G('Perfil').getChild('Equipo').fromJSObject(Lib.equipoDe({})); G('Perfil').getChild('Mochila').fromJSObject([]);
  plg.setPosition(500,400); map=gas; G('Perfil').getChild('Progreso').getChild('Mejoras').fromJSObject({}); }
// misiones en la expedicion: Matar (muerte registrada), Interactuar (caja abierta), Explorar (zona), HUD; se asegura solo al extraer
{ run(MISB,map); const MI=map.getGame().lsMisiones, DM=G('DatosGame').getChild('Misiones'), mp=G('Perfil').getChild('Misiones');
  DM.getChild('Mis_Test').fromJSObject({Nombre:'Prueba',Texto:'',Requiere:[],Objetivos:[{Tipo:'Matar',Enemigo:'Vastago',Mapa:'Nivel0',Cantidad:2},{Tipo:'Interactuar',Mapa:'Nivel0',Id:'Nivel0_CajaT',Nombre:'la caja',Cantidad:1},{Tipo:'Explorar',Mapa:'Nivel0',Zona:9,Nombre:'el patio',Cantidad:1}],Recompensa:{Creditos:1,Items:[]}});
  mp.getChild('Activas').getChild('Mis_Test').getChild('Progreso').fromJSObject({}); G('Expedicion').getChild('Misiones').fromJSObject({}); const X=()=>E().Misiones.Mis_Test||{};
  const LMm=map.getGame().lsMapa; const v1=map.createObject('Vastago'); v1.setPosition(900,900); LMm.seguir(map,v1,'Vastago_900_900'); v1.getVariables().get('Estado').getChild('Muriendo').setNumber(1); frame(map,EXP); assert.equal(X()[0],1,'muerte de un Vastago cuenta');
  const sk=map.createObject('Skorn'); sk.setPosition(910,900); LMm.seguir(map,sk,'Skorn_910_900'); sk.getVariables().get('Estado').getChild('Muriendo').setNumber(1); frame(map,EXP); assert.equal(X()[0],1,'otro enemigo no cuenta'); frame(map,EXP); assert.equal(X()[0],1,'una muerte cuenta una vez');
  const cT=map.createObject('Contenedor'); cT.setPosition(map.getObjects('Player')[0].x+10,map.getObjects('Player')[0].y); cT.getVariables().get('Id').setString('Nivel0_CajaT'); cT.getVariables().get('Tipo').setString('Prueba');
  map.lsInteraccion.props=[]; frame(map,EXP,CONT,UI); inp('Interactuar',1); frame(map,EXP,CONT,UI); assert.equal(X()[1],1,'abrir la caja cuenta'); inp('Atras',1); frame(map,UI); frame(map,UI); cT.deleteFromScene();
  const zT=map.createObject('ZonaTrigger'); zT.setPosition(9000,9000); zT.getVariables().get('IDZona').setNumber(9); run(MTICK,map); assert.equal(X()[2],undefined,'fuera de la zona'); const plm=map.getObjects('Player')[0], p0=[plm.x,plm.y]; zT.setPosition(plm.x-20,plm.y-20); run(MTICK,map); assert.equal(X()[2],1,'dentro de la zona'); zT.deleteFromScene(); plm.setPosition(...p0);
  assert.equal(MI.cuanto('Mis_Test',0),1); assert.equal((mp.toJSObject().Activas.Mis_Test.Progreso[0]||0),0,'sin asegurar: el Perfil no cambia');
  run(MHUD,map); for(let i=0;i<21;i++) run(MHUD,map); assert(map.getObjects('UI_Inv_Texto').some(t=>/Prueba: Matar Vastago 1\/2/.test(t.text)),'linea en el HUD'); }
// extraer
map.lsInteraccion.props=[]; big.setPosition(9999,9999); const pe=map.createObject('PuntoExtraccion'); pe.setPosition(500,400);
G('Mapa').getChild('Extraccion').getChild('Tiempo').setNumber(0.01);
pe.getVariables().get('Nombre').setString('Azotea'); pe.getVariables().get('Tiempo').setNumber(100);
frame(map,EXP,CONT,UI); assert.equal(E().Estado,'EnCurso','tiempo del punto manda'); assert(map.lsInteraccion.props.some(x=>x.includes('(Azotea)')),'nombre del punto');
{ const num=()=>parseFloat(map.lsInteraccion.props.find(x=>x.startsWith('Extraccion:')).match(/(\d+\.\d)s/)[1]); assert(num()>99,'sin mejora: '+num());
  run(PROGB,map); G('Perfil').getChild('Progreso').getChild('Mejoras').getChild('Mejora_Extractor').setNumber(1); map.lsInteraccion.props=[]; frame(map,EXP,CONT,UI);
  assert(num()>74 && num()<75.1,'Extractor: -25% del tiempo ('+num()+')'); G('Perfil').getChild('Progreso').getChild('Mejoras').fromJSObject({}); }
pe.getVariables().get('Tiempo').setNumber(0); map.lsInteraccion.props=[];
// fragmentos de orbe (fase 88): Tipo moneda, se ven en la mochila de la run y al extraer pasan solos a creditos
const CR0=G('Perfil').getChild('Creditos').getAsNumber(); assert.equal(Lib.meter(G('Expedicion').getChild('Mochila'),Lib.nueva('FragmentoOrbe',7),'Mochila'),0,'caben los fragmentos'); const FV=Lib.def('FragmentoOrbe').Valor;
frame(map,EXP,CONT,UI);
assert.equal(E().Estado,'Terminada'); assert.equal(E().Resultado.Tipo,'Extraido');
assert(map.lsGracia>=2,'ya extraido, nada le hiere durante el cierre'); map.lsGracia=0; if(map.lsCineE) map.getGame().lsCine.terminar(map); // esta escena se sigue usando
assert.equal(G('Perfil').getChild('Creditos').getAsNumber(),CR0+7*FV,'fragmentos cobrados'); assert(!P().Mochila.some(e=>e.ItemId==='FragmentoOrbe'),'ya no quedan en la mochila'); assert.equal(E().Resultado.Fragmentos,7*FV);
assert(P().Mochila.some(e=>e.ItemId==='Arma_Pistola'),'mochila vuelve al perfil');
{ const pr=P().Misiones.Activas.Mis_Test.Progreso; assert.deepEqual(pr,{0:1,1:1,2:1},'extraer asegura el progreso de misiones'); assert.deepEqual(E().Misiones,{},'progreso de la expedicion limpio');
  // morir descarta lo no asegurado: el progreso nuevo no llega al Perfil
  G('Expedicion').getChild('Estado').setString('EnCurso'); G('Expedicion').getChild('Misiones').getChild('Mis_Test').getChild('0').setNumber(1); map.svars.get('EstadosGame').getChild('Muerte').setNumber(2); frame(map,EXP,CONT,UI);
  assert.equal(E().Resultado.Tipo,'Muerto'); assert.deepEqual(P().Misiones.Activas.Mis_Test.Progreso,{0:1,1:1,2:1},'morir descarta'); map.svars.get('EstadosGame').getChild('Muerte').setNumber(0);
  G('DatosGame').getChild('Misiones').fromJSObject(Object.fromEntries(Object.entries(G('DatosGame').getChild('Misiones').toJSObject()).filter(([k])=>k!=='Mis_Test'))); G('Perfil').getChild('Misiones').fromJSObject({Activas:{},Hechas:{}}); }
// fase 61 (B6): botin de la expedicion = lo que entra durante la run (no lo que llevabas), sin precios inventados, se reinicia al empezar
{ const sc=mkScene('Mapa_Nivel1'); sc.game.lsInv=Lib; const PFv=G('Perfil'), snapP=PFv.toJSObject(), CH=G('Partida').getChild('Sistema').getChild('CargaHecha'), ch0=CH.getAsNumber(), EG=G('Expedicion');
  CH.setNumber(1); PFv.getChild('Mochila').fromJSObject([]); Lib.meter(PFv.getChild('Mochila'),Lib.nueva('Municion_9mm',30),'Mochila'); Lib.meter(PFv.getChild('Mochila'),Lib.nueva('ChalecoLigero',1),'Mochila');
  EG.getChild('Estado').setString(''); EG.getChild('Botin').fromJSObject({Objetos:9,Valor:9,SinValor:9}); run(EXP,sc);
  const B=()=>EG.getChild('Botin').toJSObject(), EM=EG.getChild('Mochila'), tick=()=>{ sc.lsBotinT=0; run(EXP,sc); }, val=id=>Lib.def(id).Valor;
  assert.deepEqual(B(),{Objetos:0,Valor:0,SinValor:0},'B6: al salir el contador empieza en 0 y lo que llevas no cuenta');
  const own=EM.toJSObject().find(e=>e.ItemId==='ChalecoLigero'); Lib.quitar(EM,e=>e.uid===own.uid,1); tick(); assert.equal(B().Objetos,0,'soltar lo tuyo no cuenta');
  EM.fromJSObject(EM.toJSObject().concat([own])); tick(); assert.equal(B().Objetos,0,'recuperar lo tuyo (mismo uid) no es botin');
  Lib.quitar(EM,Lib.esMunicion(Lib.def('Municion_9mm').Calibre),10); tick(); assert.equal(B().Objetos,0,'gastar municion no cuenta');
  Lib.meter(EM,Lib.nueva('Municion_9mm',15),'Mochila'); tick(); assert.equal(B().Objetos,15,'recoger 15 tras gastar 10 = 15 de botin');
  Lib.meter(EM,Lib.nueva('ChalecoLigero',1),'Mochila'); tick(); assert.equal(B().Objetos,16,'un chaleco recogido');
  const vEsp=15*(val('Municion_9mm')||0)+(val('ChalecoLigero')||0); assert.equal(B().Valor,vEsp,'valor = Items.Valor x cantidad'); assert.equal(B().SinValor,[['Municion_9mm',15],['ChalecoLigero',1]].reduce((s,[id,n])=>s+(val(id)>0?0:n),0),'sin precio aparte');
  Lib.quitar(EM,e=>e.ItemId==='Municion_9mm',5); tick(); assert.equal(B().Objetos,11,'tirar parte del botin lo descuenta');
  sc.svars.get('EstadosGame').getChild('Muerte').setNumber(2); run(EXP,sc); const R=EG.getChild('Resultado').toJSObject(); assert.equal(R.Tipo,'Muerto'); assert.deepEqual([R.Botin,R.BotinValor],[11,B().Valor],'el resultado refleja el botin (perdido al morir)'); sc.svars.get('EstadosGame').getChild('Muerte').setNumber(0);
  assert.equal(PFv.getChild('Mochila').toJSObject().length,0,'morir: el botin no vuelve al perfil');
  // el inventario lo muestra (en la expedicion) y el Santuario el de la ultima
  const U=hub.lsInvUI; inp('Inventario',1); frame(hub,UI); inp('Inventario',0); assert(!U.objs.some(o=>/perdiste|ltima exped/.test(o.text)),'el resultado solo sale en su pantalla'); inp('Inventario',1); frame(hub,UI); inp('Inventario',0); frame(hub,UI);
  CH.setNumber(ch0); PFv.fromJSObject(snapP); }
// tablas de loot: todo cabe o se descarta, ids validos
for(const t of Object.keys(G('DatosGame').getChild('TablasLoot').toJSObject())) for(let i=0;i<500;i++){ const v=new V({a:[]},'a'); Lib.tirar(t).forEach(e=>Lib.meter(v,e,{w:6,h:4})); const l=v.toJSObject(); 
  for(const a of l) for(const b of l) if(a!==b){ const ta=Lib.tam(a.ItemId),tb=Lib.tam(b.ItemId); assert(a.X+ta.w<=b.X||b.X+tb.w<=a.X||a.Y+ta.h<=b.Y||b.Y+tb.h<=a.Y,'solape'); } }
// todos los iconos existen como animacion
const items=G('DatosGame').getChild('Items').toJSObject();
for(const [id,d] of Object.entries(items)){ if(d.Icono) assert(objDefs.UI_Inv_Icono.animations.some(a=>a.name===d.Icono),id); if(d.Tipo==='arma') assert(G('DatosGame').getChild('Armas').hasChild(d.ArmaId)); }
// transiciones por datos: entrada al llegar, salida por tipo, tiempo y teclas congelados
{ const TR=codeMarked('// Transiciones entre escenas'), INP=codeMarked('// Transicion en curso'); let T0=1000;
  const perfOld=globalThis.performance; Object.defineProperty(globalThis,'performance',{value:{now:()=>T0},configurable:true,writable:true});
  const sc=mkScene('Mapa_Nivel1'), CT=G('ConfigGame').getChild('Transicion'); const paso=ms=>{ T0+=ms; run(INP,sc); run(TR,sc); };
  CT.getChild('TransicionDestino').setString('Mapa_Nivel1'); CT.getChild('Tipo').setString('Glitch');
  paso(0); assert(sc.lsTransicion && sc.tm.scale===0,'entrada: escena congelada'); assert.equal(CT.getChild('TransicionDestino').getAsString(),'');
  const c=sc.getObjects('Transition_Cortina')[0]; assert(c && !c.hidden && c.layer==='Transicion'&&proj.layouts.every(l=>l.layers.slice(-1)[0].name==='Transicion'),'cortina en la capa mas alta de cada escena');
  inp('Disparo',1); G('Input').getChild('ApuntarX').setNumber(77); paso(16); assert.equal(G('Input').getChild('Disparo').getAsNumber(),0,'teclas congeladas'); assert.equal(G('Input').getChild('ApuntarX').getAsNumber(),77,'apuntado intacto');
  for(let i=0;i<40;i++) paso(16); assert(!sc.lsTransicion && sc.tm.scale===1 && c.hidden,'entrada terminada'); assert.equal(CT.getChild('Tipo').getAsString(),'','tipo limpiado');
  for (const tipo of ['BarrasTV','Fundido','Cortina','Glitch','Senal','NoExiste']) {
    CT.getChild('Tipo').setString(tipo); CT.getChild('Espera').setNumber(0.2);
    const s2=mkScene('Mapa_Nivel1'), U2=s2.svars.get('UI').getChild('Transiciones'); const p2=ms=>{ T0+=ms; run(TR,s2); };
    p2(0); assert(!s2.lsTransicion,'sin destino no hay entrada'); U2.getChild('TransicionEstado').setNumber(1); p2(16); assert(s2.lsTransicion && s2.tm.scale===0,'salida congela '+tipo);
    for(let i=0;i<29;i++) p2(16); assert.notEqual(U2.getChild('TransicionEstado').getAsNumber(),9,'aun tapando '+tipo);
    for(let i=0;i<40;i++) p2(16); assert.equal(U2.getChild('TransicionEstado').getAsNumber(),9,'pantalla tapada '+tipo); assert(s2.getObjects('Transition_Cortina')[0].rects>0,'dibuja '+tipo);
  }
  // tele: al volver al menu por PorDestino, tambien al entrar; estatica que lo tapa todo y se desvanece, con su sonido; con la opcion apagada, fundido
  CT.getChild('Tipo').setString(''); const SO=codeMarked('// Gestor de sonido (Sis_Sonido'), av=altavoz(), sold=gdjs.evtTools.sound; gdjs.evtTools.sound=av; const RS=n=>G('DatosGame').getChild('Sonidos').getChild(n).getChild('Recurso').getAsString(), SEN=G('DatosGame').getChild('Transiciones').getChild('Senal').toJSObject();
  const nuevaE=n=>{ const s=mkScene(n); if(nuevaE.lib) s.game.lsSonido=nuevaE.lib; return s; }, tic=(s,ms)=>{ T0+=ms; run(SO,s); nuevaE.lib=s.game.lsSonido; run(TR,s); }, fxE=s=>s.getLayer('Transicion').fx.Estatica||{};
  let h=nuevaE('Santuario'); tic(h,16); tic(h,16); assert(!h.lsTransicion); assert(av.suena(RS('AmbienteSantuario')),'fondo del Santuario');
  CT.getChild('TransicionDestino').setString('Menu_Principal'); h.svars.get('UI').getChild('Transiciones').getChild('TransicionEstado').setNumber(1); for(let i=0;i<60;i++) tic(h,16); assert.equal(h.lsTr.d.Estilo,'tele','PorDestino'); assert(av.suena(RS('TeleEstatica'))); assert.equal(fxE(h).on,true); assert.equal(fxE(h).noise,SEN.Ruido); assert.equal(fxE(h).animationFrequency,Infinity);
  h=nuevaE('Menu_Principal'); tic(h,16); assert(h.lsTransicion&&h.lsTr.fase==='entrada'&&fxE(h).noise===SEN.Ruido,'se entra sin ver nada'); assert(av.suena(RS('TeleEstatica')),'la estatica sigue al cambiar de escena');
  for(let i=0;i<SEN.Tapada/0.016-2;i++) tic(h,16); assert.equal(h.lsTr.k,1,'tapada un momento'); let ant=9; for(let i=0;h.lsTransicion&&i<400;i++){ tic(h,16); if(h.lsTransicion){ assert(fxE(h).noise<=ant); ant=fxE(h).noise; } } assert(!h.lsTransicion&&fxE(h).on===false&&ant<0.05,'se desvanece poco a poco y se apaga'); for(let i=0;i<60;i++) tic(h,16); assert(!av.suena(RS('TeleEstatica'))); assert(!av.suena(RS('AmbienteSantuario'))); assert(av.suena(RS('MusicaMenu')),'musica del menu');
  h.svars.get('UI').getChild('Transiciones').getChild('Entrar').setString('Senal'); tic(h,16); assert(h.lsTransicion&&h.lsTr.k===1,'entrada pedida sin cambiar de escena (fin del logo)'); assert.equal(h.svars.get('UI').getChild('Transiciones').getChild('Entrar').getAsString(),'');
  G('ConfigGame').getChild('Video').getChild('EfectoTele').setNumber(0); tic(h,16); assert.equal(fxE(h).on,false,'opcion apagada: sin estatica'); G('ConfigGame').getChild('Video').getChild('EfectoTele').setNumber(1); gdjs.evtTools.sound=sold;
  CT.getChild('Tipo').setString(''); CT.getChild('Espera').setNumber(1); Object.defineProperty(globalThis,'performance',{value:perfOld,configurable:true,writable:true}); }
// sensacion de disparo por arma: sonido con su tono, retroceso, temblor y pausa de impacto
{ const AR=codeMarked('// Armas en mano'), DIS=codeMarked('// Disparo del jugador'); let T0=5000; const perfOld=globalThis.performance;
  Object.defineProperty(globalThis,'performance',{value:{now:()=>T0},configurable:true,writable:true});
  const sonidos=[]; globalThis.gdjs={PathfindingObstaclesManager:MANAGER,evtTools:{sound:altavoz(sonidos),runtimeScene:gdjsStub.evtTools.runtimeScene}};
  const sc=mkScene('Mapa_Nivel1'); sc.lsExpedicion={}; sc.game.lsInv=Lib; run(codeMarked('// Gestor de sonido (Sis_Sonido'),sc); run(codeMarked('// Efectos visuales (Sis_Objetos'),sc); const pl=sc.getObjects('Player')[0], pv=pl.getVariables(), PA=pv.get('Armas'), ar=sc.getObjects('Arma')[0], IN=G('Input');
  const n0=PA.getChild('Slots').getChild('NombreActual'), stE=G('Expedicion').getChild('ArmaActual').getChild('Stats'), st0=stE.toJSObject(), esc=Lib.nueva('Arma_Escopeta',1); esc.Estado.Piezas={};
  n0.setString(''); run(AR,sc); assert(ar.hidden,'sin arma no se ve'); n0.setString('Escopeta'); stE.fromJSObject(Lib.statsArma(esc)); const F=sc.game.lsArmas.cfg('Escopeta'), ST=stE.toJSObject();
  IN.getChild('ApuntarX').setNumber(pl.x-100); IN.getChild('ApuntarY').setNumber(pl.y); pv.get('Movimiento').getChild('EstaMoviendose').setNumber(1); run(AR,sc);
  assert(!ar.hidden&&ar.anim==='Escopeta'&&ar.flipYv,'arma puesta y volteada al apuntar a la izquierda'); assert.equal(Math.abs(ar.ang),180); assert.deepEqual([ar.x,ar.y],[pl.x,pl.y],'andando no flota');
  IN.getChild('ApuntarX').setNumber(pl.x+100); run(AR,sc); assert(ar.ang===0&&!ar.flipYv,'el jugador apunta al momento'); assert.equal(sonidos.length,0);
  const azar=Math.random; Math.random=()=>0.5; run(DIS,sc); Math.random=azar; const bs=sc.getObjects('Bala'); assert.equal(bs.length,ST.Proyectiles,'todos los perdigones en el mismo fotograma'); assert.deepEqual(bs.map(b=>b.ang),[-ST.Spread,0,ST.Spread],'abanico'); assert(bs.every(b=>b.vars.get('Enemigo').getAsString()===''&&b.vars.get('Nueva').getAsNumber()===1&&b.vars.get('DanoPropio').getAsNumber()===ST.Dano&&b.vars.get('DistanciaMax').getAsNumber()===ST.DistanciaMax));
  assert.equal(sonidos.length,1); { const S=G('DatosGame').getChild('Sonidos').getChild(F.Sonido).toJSObject(); assert.equal(F.Sonido,'Disparo_Escopeta'); assert([S.Recurso].concat(S.Variantes||[]).includes(sonidos[0][0]),'cada arma suena con lo suyo'); assert(sonidos[0][2]>=S.TonoMin&&sonidos[0][2]<=S.TonoMax,'tono de la escopeta'); }; assert.equal(ar.x,pl.x-F.Retroceso,'retroceso'); assert.equal(PA.getChild('Temblor').getAsNumber(),F.Temblor); assert.equal(G('Mapa').getChild('Combate').getChild('Ruido').getAsNumber(),1);
  for(let i=0;i<F.RetrocesoVuelve/0.016+1;i++) run(AR,sc); assert.equal(ar.x,pl.x,'vuelve a su sitio'); pv.get('Movimiento').getChild('EstaMoviendose').setNumber(0); run(AR,sc); assert(Math.abs(ar.y-pl.y)<=F.FlotaPx,'flota en reposo');
  pv.get('Stats').getChild('ProbabilidadCritico').setNumber(1); run(DIS,sc); assert.equal(sc.getObjects('Bala').slice(-1)[0].vars.get('EfectoPropio').getAsString(),'Critico'); pv.get('Stats').getChild('ProbabilidadCritico').setNumber(0);
  { const RC=PA.getChild('Recarga').getChild('Recargando'), tr=stE.getChild('TiempoRecarga').getAsNumber(), barra=()=>sc.lsBarraRecarga&&sc.lsBarraRecarga.dib; sc.temporizador={TiempoRecarga:0}; pv.get('Movimiento').getChild('EstaMoviendose').setNumber(1); const CG=G('Expedicion').getChild('ArmaActual').getChild('Cargador'), son=k=>G('DatosGame').getChild('Sonidos').getChild(F[k]).getChild('Recurso').getAsString(); CG.setNumber(1); run(AR,sc); assert(!barra(),'sin recargar no hay barra'); RC.setNumber(1); sc.temporizador.TiempoRecarga=tr*0.5; sonidos.length=0; run(AR,sc); run(AR,sc);
    assert.equal(F.SonidoRecarga,'Recarga_Pesada'); assert.deepEqual(sonidos.map(q=>q[0]),[son('SonidoRecarga')],'suena una vez al empezar, con lo de su familia');
    assert(Math.abs(ar.ang-F.Recarga.Giro)<1e-9&&ar.y===pl.y+F.Recarga.Baja,'el arma baja mientras recarga'); const B=barra(), re=[]; B.drawRectangle=(a,b,c,d)=>re.push([a,b,c,d]); run(AR,sc); assert(Math.abs((re[1][2]-re[1][0])-F.Recarga.Ancho/2)<1e-9,'media barra'); assert(re[1][3]<pl.getDrawableY(),'encima del jugador');
    IN.getChild('ApuntarX').setNumber(pl.x-100); run(AR,sc); assert(Math.abs(ar.ang-(180-F.Recarga.Giro))<1e-9,'mirando a la izquierda tambien baja hacia el suelo'); IN.getChild('ApuntarX').setNumber(pl.x+100); sc.temporizador.TiempoRecarga=tr*0.98; run(AR,sc); RC.setNumber(0); CG.add(2); re.length=0; sonidos.length=0; run(AR,sc); assert.equal(re.length,2,'destello al terminar'); assert.deepEqual(sonidos.map(q=>q[0]),[son('SonidoRecargaFin')],'otro sonido al terminar'); run(AR,sc); assert.equal(sonidos.length,1); assert.equal(ar.ang,0); T0+=F.Recarga.Destello*1000+20; re.length=0; run(AR,sc); assert.equal(re.length,0);
    RC.setNumber(1); sc.temporizador.TiempoRecarga=tr*0.95; run(AR,sc); RC.setNumber(0); re.length=0; sonidos.length=0; run(AR,sc); assert.equal(re.length+sonidos.length,0,'cortada, aunque sea al final: ni destello ni sonido');
    RC.setNumber(1); run(AR,sc); RC.setNumber(0); n0.setString('Pistola'); CG.add(5); sonidos.length=0; run(AR,sc); assert.equal(sonidos.length,0,'cambiar a un arma llena no es terminar'); n0.setString('Escopeta'); run(AR,sc); }
  PA.getChild('Impacto').setNumber(1); run(AR,sc); assert.equal(sc.tm.scale,0.05,'pausa de impacto'); T0+=F.PausaImpacto*1000+1; run(AR,sc); assert.equal(sc.tm.scale,1,'vuelve el tiempo');
  { const tope=sc.game.lsArmas.cfg('').PausaTope; let par=0; const t0=T0, imp=()=>{ PA.getChild('Impacto').setNumber(1); run(AR,sc); }; imp(); assert.equal(sc.tm.scale,1,'dos golpes seguidos: una sola pausa'); PA.getChild('Impacto').setNumber(0);
    for(const id of ['Vibora','Escopeta']){ n0.setString(id); sc.lsPausaImpacto=null; par=0; for(let i=0;i<600;i++){ T0+=16.7; if(i%3===0) imp(); else run(AR,sc); if(sc.tm.scale!==1) par++; } assert(par>0&&par/600<=tope+0.01,id+': en pausa '+(par/6).toFixed(1)+' %'); }
    T0+=1000; run(AR,sc); assert.equal(sc.tm.scale,1); n0.setString('Escopeta'); }
  sc.svars.get('EstadosGame').getChild('Muerte').setNumber(1); run(AR,sc); assert(ar.op<255,'muerto: el arma se desvanece'); sc.svars.get('EstadosGame').getChild('Muerte').setNumber(0); ar.op=255;
  // ---------- puntería (fase 134): sin apuntar se abre, manteniendo se cierra; se ve en la mira ----------
  { const PC=G('DatosGame').getChild('Config').getChild('Punteria').toJSObject(), ap=v=>IN.getChild('Apuntar').setNumber(v), mv=pv.get('Movimiento').getChild('EstaMoviendose'), k=()=>PA.getChild('Apuntando').getAsNumber(), P=sc.lsPunteria, vueltas=s=>{ for(let i=0;i<Math.ceil(s/0.016);i++) run(AR,sc); };
    n0.setString('Rifle'); const rf=Lib.nueva('Arma_Rifle',1); rf.Estado.Piezas={}; stE.fromJSObject(Lib.statsArma(rf)); const S0=stE.toJSObject().Spread; assert(S0>0,'el rifle se abre sin apuntar'); mv.setNumber(0); ap(0); vueltas(1);
    assert.equal(k(),0); assert(Math.abs(P.grados-S0)<1e-9,'quieto, de cadera: '+P.grados); mv.setNumber(1); vueltas(0.02); assert(Math.abs(P.grados-S0*PC.Moverse)<1e-9,'moviendose, peor'); mv.setNumber(0);
    ap(1); vueltas(PC.Tiempo/2); assert(k()>0.4&&k()<0.6,'se afina poco a poco'); vueltas(PC.Tiempo); assert.equal(k(),1); assert(Math.abs(P.grados-S0*PC.Apuntado)<1e-9,'apuntando, casi recto');
    const abre=()=>{ let m=0; for(let i=0;i<200;i++){ P.calor=0; run(AR,sc); const n=sc.getObjects('Bala').length; run(DIS,sc); m=Math.max(m,Math.abs(sc.getObjects('Bala')[n].ang)); } return m; }; const fino=abre(); ap(0); vueltas(1); const cadera=abre(); assert(fino<=S0*PC.Apuntado+1e-9&&cadera>S0*0.8&&cadera<=S0+1e-9,'las balas siguen la mira: '+[fino,cadera]);
    P.calor=0; run(DIS,sc); run(DIS,sc); assert(Math.abs(P.calor-2*PC.Calor)<1e-9,'cada disparo abre'); vueltas(1); assert.equal(P.calor,0,'y se pasa'); for(let i=0;i<40;i++) run(DIS,sc); assert.equal(P.calor,PC.CalorMax);
    rf.Estado.Piezas={Mira:Lib.nueva('MiraHolo',1)}; assert.equal(Lib.statsArma(rf).Spread,S0-2,'la mira baja la dispersion de cadera'); const esc2=Lib.nueva('Arma_Escopeta',1); esc2.Estado.Piezas={}; n0.setString('Escopeta'); stE.fromJSObject(Lib.statsArma(esc2)); ap(1); vueltas(1); P.grados=0; const n1=sc.getObjects('Bala').length; run(DIS,sc); assert(Math.abs(sc.getObjects('Bala')[n1].ang+ST.Spread*PC.Agrupa)<1e-9,'escopeta: apuntando agrupa');
    // apuntar frena y no deja correr; con un panel abierto o en el Santuario no apunta
    const STAT=codeMarked('// Estadisticas del jugador'), MO=codeMarked('// Movimiento (Sis_Jugador_Control'), LM=()=>sc.game.lsMovimiento, UIA=sc.svars.get('EstadosGame').getChild('UIAbierta'); run(codeMarked('// Integridad del robot'),sc); run(STAT,sc); const v1=pv.get('Movimiento').getChild('VelocidadActual').getAsNumber(); PA.getChild('Apuntando').setNumber(0); run(STAT,sc); assert(Math.abs(v1/pv.get('Movimiento').getChild('VelocidadActual').getAsNumber()-PC.Velocidad)<1e-9,'apuntando anda mas despacio');
    run(MO,sc); ap(1); IN.getChild('Correr').setNumber(1); LM().entrada(sc); assert.deepEqual([IN.getChild('Apuntar').getAsNumber(),IN.getChild('Correr').getAsNumber()],[1,0],'apuntar gana a correr'); UIA.setNumber(1); run(codeMarked('// Una interfaz no dispara'),sc); assert.equal(IN.getChild('Apuntar').getAsNumber(),0,'panel abierto'); UIA.setNumber(0); run(codeMarked('// Una interfaz no dispara'),sc); ap(1); const ex=sc.lsExpedicion; sc.lsExpedicion=null; LM().entrada(sc); assert.equal(IN.getChild('Apuntar').getAsNumber(),0,'Santuario'); sc.lsExpedicion=ex;
    ap(1); PA.getChild('Recarga').getChild('Recargando').setNumber(1); LM().entrada(sc); assert.equal(IN.getChild('Apuntar').getAsNumber(),0,'recargando no apunta'); PA.getChild('Recarga').getChild('Recargando').setNumber(0); ap(0); mv.setNumber(1); IN.getChild('CorrerSoltar').setNumber(0); for(const b of sc.getObjects('Bala').slice()) b.deleteFromScene(); vueltas(1); }
  // ---------- mira telescopica y raton (fase 137, ADR-074) ----------
  { const T=G('DatosGame').getChild('Armas').getChild('SKD9').getChild('Telescopica').toJSObject(), PC=G('DatosGame').getChild('Config').getChild('Punteria').toJSObject(), ap=v=>IN.getChild('Apuntar').setNumber(v), P=sc.lsPunteria, D=P.dib, vueltas=s=>{ for(let i=0;i<Math.ceil(s/0.016);i++) run(AR,sc); };
    const cir=[], lin=[]; let co=''; D.drawCircle=(x,y,r)=>cir.push([x,y,r,co]); D.setOutlineColor=c=>{ co=esColor(c,'setOutlineColor'); }; D.drawLineV2=(...a)=>lin.push(co); const ve=()=>{ cir.length=lin.length=0; run(AR,sc); };
    assert.equal(D.layer,'Interfaz','la mira va en pantalla: el zoom y la oscuridad no la tocan'); IN.getChild('MenuX').setNumber(700); IN.getChild('MenuY').setNumber(300); const A0=stE.toJSObject(), id0=n0.getAsString();
    n0.setString('Rifle'); ap(1); vueltas(1); ve(); assert.equal(cir.length,0,'un rifle normal no lleva mira telescopica'); assert.deepEqual([...new Set(lin)],[PC.ColorFino],'la cruz sale con el color de los datos (drawLineV2 usa el del contorno)');
    n0.setString('SKD9'); const sk=Lib.nueva('Arma_SKD9',1); sk.Estado.Piezas={}; stE.fromJSObject(Lib.statsArma(sk)); pl.lsMira=Lib.statsArma(sk).Telescopica; ap(0); vueltas(1); ve(); assert.equal(cir.length,0,'sin apuntar no se pone'); const cad=P.grados; assert(cad>0);
    ap(1); vueltas(1); ve(); assert.equal(cir[0][0],700); assert.equal(cir[0][1],300); assert(Math.abs(cir[0][2]-1500-T.Radio)<1e-6,'el hueco mide Radio: '+cir[0]); assert(Math.abs(P.grados-cad*T.Apuntado)<1e-9,'mas precisa que apuntar con otra arma');
    // la camara mira mas lejos solo con el franco y apuntando, aunque este apagado que siga al raton
    const VI=G('ConfigGame').getChild('Video').getChild('SigueRaton'), v0=VI.getAsNumber(), ax=IN.getChild('ApuntarX').getAsNumber(), lejos=()=>{ for(let i=0;i<200;i++) run(CAM,sc); return sc.cam.x-pl.x; }; VI.setNumber(0); IN.getChild('ApuntarX').setNumber(pl.x+5000); const con=lejos(); n0.setString('Rifle'); pl.lsMira=undefined; const sin=lejos(); assert(Math.abs(con-T.AdelantoMax)<2&&con>sin+50,'franco: ve mas lejos '+[con,sin]);
    // fase 249: la mira larga da vista de francotirador a cualquier arma; la holografica solo mejora; un franco se queda con la mas larga
    { const D=G('DatosGame').toJSObject(), q=(a,m)=>{ const e=Lib.nueva('Arma_'+a,1); e.Estado.Piezas=m?{Mira:Lib.nueva(m,1)}:{}; return Lib.statsArma(e); }, ml=D.Items.MiraLarga.Telescopica; assert.deepEqual(q('Rifle','MiraLarga').Telescopica,ml); assert.equal(q('Rifle','MiraHolo').Telescopica,undefined); assert.deepEqual(q('SKD9','MiraLarga').Telescopica,D.Armas.SKD9.Telescopica); assert.deepEqual(q('SK9','MiraHolo').Telescopica,D.Armas.SK9.Telescopica); assert.deepEqual(q('SK9','MiraLarga').Telescopica,ml);
      pl.lsMira=ml; const c2=lejos(); assert(Math.abs(c2-ml.AdelantoMax)<2&&c2<con,'variacion: menos que un franco '+[c2,con]); pl.lsMira=undefined; }
    VI.setNumber(v0); IN.getChild('ApuntarX').setNumber(ax); n0.setString(id0); stE.fromJSObject(A0); ap(0); vueltas(1);
    // raton: escondido jugando, con su punto; a la vista en pausa, con un panel abierto y con los controles tactiles
    const RA=codeMarked('// Raton (Sis_UI_HUD'), E=sc.svars.get('EstadosGame'), ti=G('ConfigGame').getChild('Input').getChild('Tactil'), t0=ti.getAsNumber(); let cur=''; gdjs.evtTools.input={showCursor:()=>{ cur='si'; },hideCursor:()=>{ cur='no'; }}; const pun=[], mira=()=>{ pun.length=0; run(RA,sc); if(sc.lsPuntero) sc.lsPuntero.drawCircle=(x,y)=>pun.push([x,y]); return cur; };
    ti.setNumber(0); mira(); assert.equal(mira(),'no'); assert.deepEqual(pun,[[700,300]],'jugando, solo el punto'); for(const [v,x] of [[E.getChild('Pausa'),1],[E.getChild('UIAbierta'),1],[ti,1]]){ v.setNumber(x); assert.equal(mira(),'si','sale el cursor'); assert.equal(pun.length,0,'y se va el punto'); v.setNumber(0); assert.equal(mira(),'no'); }
    ti.setNumber(t0); }
  // ---------- enemigos equipados ----------
  const EN=codeMarked('// Sis_Enemigos: libreria'), IAB=codeMarked('// Navegacion de enemigos')+'\n'+codeMarked('// IA de enemigos')+'\n'+codeMarked('// Ataques de jefe'), EQ=codeMarked('// Enemigos equipados'), AB=codeMarked('// Equipo de los enemigos'), CU=codeMarked('// Cuerpos: cada enemigo'), INT=SALSTA();
  G('Expedicion').getChild('Robot').fromJSObject({Actual:-1,Estructural:0,Estados:{}}); run(INT,sc); run(EN,sc); const Eg=sc.game.lsEnemigos, R=sc.game.lsRobot, def=G('DatosGame').getChild('Enemigos').getChild('RobotAsalto').toJSObject();
  const AS=G('DatosGame').getChild('Enemigos').getChild('RobotAsalto').getChild('Equipo'); assert(!AS.hasChild('Arma2'),'un arma por robot'); AS.getChild('Arma2').setString('Arma_Pistola'); // el codigo admite una segunda
  const ro=sc.createObject('RobotAsalto'); ro.setPosition(pl.x+200,pl.y); Eg.preparar(sc,ro,'RobotAsalto',false); const rv=ro.vars, S=rv.get('Stats'); rv.get('Estado').getChild('Inicializado').setNumber(1);
  assert.equal(S.getChild('VidaMaxima').getAsNumber(),def.Stats.Vida+20,'casco y brazos dan integridad'); assert(S.getChild('VelocidadActual').getAsNumber()<def.Stats.Velocidad,'el chaleco frena'); assert.equal(ro.lsEquipo.Arma1.ItemId,'Arma_Rifle');
  const otro=sc.createObject('RobotGuardia'); otro.setPosition(9000,9000); otro.vars.get('Colocacion').getChild('Arma').setString('Arma_SB24'); Eg.preparar(sc,otro,'RobotGuardia',false); assert.equal(otro.lsEquipo.Arma1.ItemId,'Arma_SB24','variable de instancia Colocacion.Arma');
  IN.getChild('ApuntarX').setNumber(pl.x-100); run(IAB,sc); run(EQ,sc); assert.equal(sc.getObjects('Arma').length,3,'un arma por robot'); assert.equal(sc.game.lsArmas.delJugador(sc),ar,'la del jugador sigue siendo la suya'); for(let i=0;i<8;i++) run(AR,sc); assert.equal(ar.x,pl.x);
  { // barra de vida de cualquier enemigo: alerta o herido, a la vista, y nunca en un jefe que ya tiene la suya en el HUD
    const sk=sc.createObject('Skorn'); sk.setPosition(pl.x+60,pl.y); Eg.preparar(sc,sk,'Skorn',false); const v=sk.vars, V=v.get('Stats').getChild('VidaActual'), es=v.get('IA').getChild('Estado'), c0=sc.game.lsNav.cuerpo, B=G('DatosGame').getChild('Config').getChild('BarraEnemigo').toJSObject(), R0=R.barra; v.get('Estado').getChild('Inicializado').setNumber(1); es.setString('guardia');
    let l=[]; R.barra=(d,x,y,q,c)=>l.push([x,y,q.Actual/q.Maxima,q.Armadura]); const ve=()=>{ l=[]; run(EQ,sc); const b=c0(sk); return l.filter(q=>Math.abs(q[0]-((b.min[0]+b.max[0]-B.Ancho)/2))<1e-6&&Math.abs(q[1]-(b.min[1]-B.Sube))<1e-6); };
    assert.equal(ve().length,0,'sano y en guardia, sin barra'); es.setString('alerta'); assert.deepEqual(ve().map(q=>[q[2],q[3]]),[[1,0]],'alerta, sin chaleco'); es.setString('guardia'); V.setNumber(V.getAsNumber()/2); assert.deepEqual(ve().map(q=>q[2]),[0.5],'herido');
    sk.lsTapado={t:1,si:true}; assert.equal(ve().length,0,'tapado por un muro'); sk.lsTapado=null; const ia=sk.lsIA; sk.lsIA={jefe:{}}; assert.equal(ve().length,0,'jefe con barra propia'); sk.lsIA=ia; v.get('Estado').getChild('Muriendo').setNumber(1); assert.equal(ve().length,0,'muerto'); R.barra=R0; sk.deleteFromScene(); }
  const M=ro.lsArmado, tira=()=>{ rv.get('IA').getChild('Ataca').setNumber(1); rv.get('IA').getChild('Estado').setString('persigue'); rv.get('IA').getChild('SinVer').setNumber(0); run(EQ,sc); }; const nB=()=>sc.getObjects('Bala').filter(b=>b.vars.get('Enemigo').getAsString()==='RobotAsalto');
  const AVI=M.a.Aviso; assert(AVI>0&&AVI<def.Combate.Cadencia); M.a.Aviso=0; const GR=M.gr; M.gr=null; assert.equal(M.arma.anim,'Rifle'); assert.deepEqual([M.arma.x],[ro.x]); M.arma.lsMano.ang=90; tira(); assert.equal(nB().length,0,'aun girando no dispara'); assert(M.arma.ang>90&&M.arma.ang<180,'gira suave'); assert.equal(M.txt,undefined,'sin nombre encima');
  M.arma.lsMano.ang=180; tira(); assert.equal(nB().length,1,'dispara'); const b0=nB()[0].vars; assert(Math.abs(b0.get('DanoPropio').getAsNumber()-M.armas[0].st.Dano*def.Combate.Dano)<1e-9,'dano del arma x Combate.Dano'); assert(b0.get('VelocidadMax').getAsNumber()<M.armas[0].st.VelocidadProyectil); assert.equal(M.armas[0].inst.Estado.Cargador,M.armas[0].st.CapacidadCargador-1);
  { const w=M.armas[M.i], c0=w.inst.Estado.Cargador, ia0=ro.lsIA, raf0=M.raf, cd0=M.cd; w.inst.Estado.Cargador=2; ro.lsIA={tiro:true,tac:null}; const da=q=>{ rv.get('IA').getChild('Ataca').setNumber(0); rv.get('IA').getChild('SinVer').setNumber(q); run(EQ,sc); return w.rec>0; }; // recarga a tiempo, no solo a cero (fase 229)
    assert(!da(3),'a tiro no para a recargar'); ro.lsIA.tiro=false; assert(!da(0),'recien perdido, tampoco'); assert(da(3),'ya no te ve: recarga'); assert(M.recarga); for(let i=0;i<w.st.TiempoRecarga*M.a.Recarga/0.016+3;i++) run(EQ,sc); assert(w.inst.Estado.Cargador===w.st.CapacidadCargador&&!M.recarga,'cargador lleno'); w.inst.Estado.Cargador=c0; ro.lsIA=ia0; M.raf=raf0; M.cd=cd0; M.arma.lsMano.ang=180; }
  const espera=s=>{ let t=0; const n=nB().length; while(nB().length===n&&t<s){ tira(); t+=0.016; } return t; }; assert(Math.abs(espera(1)-M.armas[0].st.Cadencia)<0.04,'rafaga a la cadencia del arma'); espera(1); assert(Math.abs(espera(3)-def.Combate.Cadencia)<0.04,'pausa entre rafagas');
  { // apunta antes de cada rafaga, con la linea a la vista: retrasa el primer tiro, no la pausa entre rafagas; perderte de vista lo reinicia
    M.a.Aviso=AVI; M.cd=0; M.raf=M.a.Rafaga; M.frio=9; sonidos.length=0; const lin=[], d0=sc.lsArmados.dib.drawLineV2; sc.lsArmados.dib.drawLineV2=(...q)=>lin.push(q); const PR=G('DatosGame').toJSObject(), pre=PR.Sonidos[PR.Config.Voces[def.Config.Voz].Prepara].Recurso, sue=()=>sonidos.filter(s=>s[0]===pre).length;
    assert(Math.abs(espera(3)-AVI)<0.04,'primer tiro'); assert(lin.length>5&&lin.every(q=>q.every(Number.isFinite)),'se ve apuntar'); assert.equal(sue(),1,'y se oye'); while(M.raf!==M.a.Rafaga) espera(1); assert(Math.abs(espera(3)-def.Combate.Cadencia)<0.04,'la pausa es la de siempre'); assert.equal(sue(),1,'no en cada rafaga');
    while(M.raf!==M.a.Rafaga) espera(1); M.cd=0; const n=nB().length; for(let i=0;i<Math.floor(AVI/0.016)-3;i++) tira(); rv.get('IA').getChild('Ataca').setNumber(0); run(EQ,sc); assert.equal(M.apunta,0); assert.equal(nB().length,n); assert(Math.abs(espera(3)-AVI)<0.04,'empieza de nuevo'); sc.lsArmados.dib.drawLineV2=d0; M.cd=0; M.raf=M.a.Rafaga; M.armas.forEach(w=>{ w.a.Aviso=0; w.inst.Estado.Cargador=w.st.CapacidadCargador; w.rec=0; }); }
  // Arma2: al vaciar la principal saca la otra mientras aquella se recarga; con las dos vacias recarga con su sonido y avisa a la IA
  const [w0,w1]=M.armas, REC=G('DatosGame').getChild('Sonidos').getChild('Recarga').getChild('Recurso').getAsString(); assert.equal(w1.id,'Pistola'); w0.inst.Estado.Cargador=1; M.cd=0; tira(); assert.equal(M.i,1,'saca la pistola'); assert(w0.rec>0); assert.equal(M.recarga,false); tira(); assert.equal(M.arma.anim,'Pistola');
  w1.inst.Estado.Cargador=1; M.cd=0; sonidos.length=0; tira(); tira(); assert(w1.rec>0&&M.recarga,'recarga'); assert(sonidos.some(s=>s[0]===REC&&s[1]>0),'suena la recarga');
  w1.rec=99; assert(Math.abs(espera(9)-w0.st.TiempoRecarga)<0.7,'vuelve la principal'); assert.equal(M.i,0); assert.equal(w0.inst.Estado.Cargador,w0.st.CapacidadCargador-1); sc.tm.t+=1000;
  // granadas (fase 133): solo si llevas Oculto s a cubierto, al sitio donde te vio; hiere al jugador y no a los suyos; una por grupo cada GranadaGrupo s; con un muro en medio no la gasta
  { const EXP2=codeMarked('// Explosivos (Sis_Armas'), C=def.Combate.Granada, IAC=G('DatosGame').getChild('Config').getChild('IA').toJSObject(), ia=rv.get('IA'), sigue=(s,t)=>{ for(let i=0;i<Math.ceil(s/0.016);i++){ ro.lsIA.tiro=t; ia.getChild('Ataca').setNumber(0); ia.getChild('Estado').setString('persigue'); run(EQ,sc); if(t!==null) run(EXP2,sc); } }, vuelan=()=>(sc.lsArrojados||[]).length, DP=pv.get('Dano').getChild('Pendiente'), PEN=rv.get('Dano').getChild('Pendiente');
    sc.lsExpedicion={}; run(EXP2,sc); M.gr=GR; assert.equal(GR.n,C.Cantidad); ia.getChild('SinVer').setNumber(0); ia.getChild('UltX').setNumber(pl.x); ia.getChild('UltY').setNumber(pl.y); sigue(C.Oculto+1,true); assert.equal(vuelan(),0,'a tiro no la tira');
    const mu=sc.createObject('Colisiones'); mu.muro=[pl.x+60,pl.x+140]; sigue(C.Oculto+1,false); assert.equal(vuelan(),0,'sin camino no la gasta'); assert.equal(GR.n,C.Cantidad); mu.deleteFromScene();
    GR.cd=0; GR.oculto=0; sigue(C.Oculto-0.2,false); assert.equal(vuelan(),0,'espera a que te acomodes'); sigue(0.3,false); assert.equal(vuelan(),1,'la lanza'); assert.deepEqual([sc.lsArrojados[0].de,sc.lsArrojados[0].id],['RobotAsalto',C.Explosion]); assert(sc.lsAvisoGranada,'se ve donde va a explotar');
    DP.setNumber(0); PEN.setNumber(0); ro.setPosition(pl.x+C.Min-20,pl.y); sigue(2,false); assert.equal(vuelan(),0); { const X=G('DatosGame').getChild('Explosiones').getChild(C.Explosion).toJSObject(); assert(DP.getAsNumber()>=X.DanoMin&&DP.getAsNumber()<=X.Dano,'le explota al jugador: '+DP.getAsNumber()); }; assert.equal(PEN.getAsNumber(),0,'no hiere a los suyos'); assert.equal(pv.get('Dano').getChild('Fuente').getAsString(),'RobotAsalto');
    ro.setPosition(pl.x+200,pl.y); GR.cd=0; sigue(C.Oculto+0.5,false); assert(IAC.GranadaGrupo>4.5&&vuelan()===0,'no seguidas'); assert.equal(GR.n,C.Cantidad-1); DP.setNumber(0); M.gr=null; M.cd=0; ro.lsIA.tiro=true; sc.lsRuidos=[]; for(const o of sc.getObjects('Arrojadizo').slice()) o.deleteFromScene(); }
  { // francotirador (Armas.<X>.Tirador): te sigue con la linea fina, elige adonde vas a estar y la bala va por la linea gruesa; se esquiva cambiando de rumbo cuando engorda
    const fr=sc.createObject('RobotTirador'), v=fr.vars, x0=pl.x, y0=pl.y, A0=v.get('Colocacion').getChild('Arma'), lin=[], d0=sc.lsArmados.dib.drawLineV2; A0.setString('Arma_SKD9'); fr.setPosition(x0+300,y0); Eg.preparar(sc,fr,'RobotTirador',false); v.get('Estado').getChild('Inicializado').setNumber(1); rv.get('IA').getChild('Ataca').setNumber(0);
    sc.lsArmados.dib.drawLineV2=(...q)=>lin.push(q); let dx0=0, dy0=-40; const RD=Math.PI/180, dist=(l,x,y)=>Math.abs((x-l[0])*(l[3]-l[1])-(y-l[1])*(l[2]-l[0]))/Math.hypot(l[2]-l[0],l[3]-l[1]), peor={bala:0,mueve:0,sigue:0};
    const boca=F=>{ const a=F.arma; if(a.conBoca) return; a.conBoca=true; const P=(u,v)=>{ if(a.flipYv) v=-v; const g=a.getAngle()*RD; return [a.x-0.1+u*Math.cos(g)-v*Math.sin(g),a.y+2.2+u*Math.sin(g)+v*Math.cos(g)]; }; a.getPointX=n=>n==='Disparo'?P(16.4,-2.2)[0]:a.x; a.getPointY=n=>n==='Disparo'?P(16.4,-2.2)[1]:a.y; }; // la boca de verdad del SKD9: ni en el centro ni en su eje
    const tiro=rumbo=>{ const F=fr.lsArmado; pl.setPosition(x0+dx0,y0+dy0); if(F){ boca(F); F.cd=0; F.raf=1; F.frio=9; F.vel=null; F.fijo=null; F.apunta=0; F.armas[0].inst.Estado.Cargador=5; F.armas[0].rec=0; } lin.length=0; sc.getObjects('Bala').slice().forEach(b=>b.deleteFromScene()); let bala=null, toca=false, t=0, l1=null;
      while(t<3){ t+=0.016; const F=fr.lsArmado, fijo=!!F&&!!F.fijo, w=rumbo(fijo||!!bala); pl.setPosition(pl.x+w[0]*0.016,pl.y+w[1]*0.016); if(!bala){ v.get('IA').getChild('Ataca').setNumber(t>0.4?1:0); v.get('IA').getChild('Estado').setString('persigue'); v.get('IA').getChild('SinVer').setNumber(0); const nl=lin.length; run(EQ,sc); if(F&&!F.arma.conBoca) boca(F); const l=lin.length>nl&&lin[lin.length-1], pj=[pl.getCenterXInScene(),pl.getCenterYInScene()], b=sc.getObjects('Bala').find(z=>z.vars.get('Enemigo').getAsString()==='RobotTirador');
        if(l&&F.fijo&&F.arma.conBoca){ if(!l1) l1=[...F.fijo]; else peor.mueve=Math.max(peor.mueve,dist(l,...l1)); /* el primer fotograma aun gira hacia alli */ } if(l&&F&&!F.fijo&&F.apunta>0.5) peor.sigue=Math.max(peor.sigue,dist(l,...pj));
        if(b){ peor.bala=Math.max(peor.bala,dist(l,b.getX(),b.getY()),dist(l,b.getX()+400*Math.cos(b.getAngle()*RD),b.getY()+400*Math.sin(b.getAngle()*RD))); const g=b.getAngle()*Math.PI/180, V=b.vars.get('VelocidadMax').getAsNumber()*0.016; bala={x:b.getX(),y:b.getY(),u:Math.cos(g)*V,w:Math.sin(g)*V}; } } else { const X=pl.getCenterXInScene(), Y=pl.getCenterYInScene(); toca=toca||sc.game.lsNav.toca(bala.x,bala.y,bala.x+bala.u,bala.y+bala.w,X-6.5,Y-15,X+6.5,Y+15)<=1; bala.x+=bala.u; bala.y+=bala.w; } /* cuerpo del jugador (9 x 26) mas el grosor de la bala */ }
      assert(bala,'no dispara'); return toca; };
    const dado=(rumbo,n=20)=>{ let q=0; for(let i=0;i<n;i++) if(tiro(rumbo)) q++; return q/n; };
    const quieto=dado(()=>[0,0]), anda=dado(()=>[0,130]), corre=dado(()=>[0,200]), esquiva=dado(l=>[0,l?-130:130]), frena=dado(l=>[0,l?0:200]); dx0=300; dy0=400; const alto=dado(()=>[0,0]), cruza=dado(()=>[130,0]), cruzaEsq=dado(l=>[l?-130:130,0]); dx0=0; dy0=-40; // tambien de arriba abajo, donde eres mas estrecho, y a 400 px
    if(process.env.VER) console.log('francotirador',{quieto,anda,corre,alto,cruza,esquiva,frena,cruzaEsq,peor}); assert(Math.min(quieto,anda,corre,alto,cruza)>=0.7,'recto te da: '+[quieto,anda,corre,alto,cruza]); assert(Math.max(esquiva,frena,cruzaEsq)<=0.1,'cambiar de rumbo lo esquiva: '+[esquiva,frena,cruzaEsq]);
    assert(peor.bala<=2,'la bala va por la linea: '+peor.bala); assert(peor.mueve<=2,'la linea fijada no se mueve: '+peor.mueve); assert(peor.sigue<=40,'antes de fijarse la linea va a ti: '+peor.sigue);
    { const F=fr.lsArmado, at=v.get('IA').getChild('Ataca'), pasa=(s,a)=>{ for(let i=0;i<Math.round(s/0.016);i++){ at.setNumber(a); run(EQ,sc); } }; const nuevo=()=>{ pl.setPosition(x0,y0); F.cd=0; F.raf=1; F.fijo=null; F.apunta=0; F.armas[0].inst.Estado.Cargador=5; F.armas[0].rec=0; pasa(F.a.Aviso-F.a.Fija+0.05,1); assert(F.fijo,'fijado'); };
      nuevo(); const p=[...F.fijo], n0=lin.length; pasa(0.1,0); assert(F.apunta>0&&lin.length>n0,'un parpadeo no lo reinicia'); assert.deepEqual(F.fijo,p); pasa(0.3,0); assert.equal(F.apunta,0,'taparte si lo corta'); assert.equal(F.fijo,null);
      nuevo(); const q=[...F.fijo]; fr.setPosition(fr.x,fr.y+9); lin.length=0; pasa(0.05,1); assert(dist(lin[lin.length-1],...q)<=1,'si lo empujan sigue apuntando al mismo punto'); fr.setPosition(x0+300,y0);
      nuevo(); { const Li=sc.game.lsIA, i0=Li.ir, p0=Li.parar, n=x=>({getAsNumber:()=>x}); let quieto=0, va=0; Li.parar=()=>quieto++; Li.ir=()=>{va++;return false;}; Li.tirador(sc,{e:fr,def:G('DatosGame').getChild('Enemigos').getChild('RobotTirador').toJSObject(),dt:0.1,tiro:true,vVida:n(100),vMax:n(100),nav:{fallos:0},tac:{fase:'cubierto',p:[0,0],prox:0,prisa:0,mira:0,t:0,expuesto:0,raf:0,quieto:0}}); Li.ir=i0; Li.parar=p0; assert.deepEqual([quieto,va],[1,0],'con el tiro elegido se queda quieto'); }
      const L0=sc.game.lsNav.recta; sc.game.lsNav.recta=(s,a,b,c,d,g)=>Math.hypot(c-a,d-b)<30?2:0.25; nuevo(); const z=lin[lin.length-1]; assert(Math.abs(Math.hypot(z[2]-z[0],z[3]-z[1])-F.armas[0].st.DistanciaMax/4)<1,'acaba en el muro'); sc.game.lsNav.recta=L0; F.apunta=0; F.fijo=null; F.cd=0; }
    tiro(()=>[0,0]); assert(lin.length&&lin[lin.length-1][4]>2*lin[Math.floor(lin.length/2)][4],'la linea engorda al fijarse');
    { const F=fr.lsArmado; F.vel={x:200,y:0,px:pl.getCenterXInScene(),py:pl.getCenterYInScene()}; pl.setPosition(pl.x+3000,pl.y); run(EQ,sc); assert.equal(F.vel.x,200,'un salto no cuenta como velocidad'); }
    { const F=fr.lsArmado, ia=fr.lsIA; pl.setPosition(x0,y0); F.apunta=0; F.fijo=null; F.vel=null; F.cd=0; v.get('IA').getChild('Mirada').setNumber(90); fr.lsIA=Object.assign({},ia,{objetivo:pl}); fr.lsEspejo={v:0,a:90,apunta:true,tiros:F.tiros,arma:0}; for(let i=0;i<60;i++){ pl.setPosition(pl.x,pl.y+130*0.016); run(EQ,sc); } // espejo: te apunta a ti en tu pantalla, no adonde mira en la del dueño
      const real=Math.atan2(pl.getCenterYInScene()-fr.getPointY('Center'),pl.getCenterXInScene()-fr.getPointX('Center'))*180/Math.PI; assert(F.fijo&&dist(lin[lin.length-1],...F.fijo)<=1,'apunta al sitio fijado'); assert(Math.abs(((real-F.arma.getAngle())%360+540)%360-180)<20,'y es hacia ti'); fr.lsEspejo.tiros++; F.cd=0; run(EQ,sc); assert.equal(F.apunta,0,'tras el tiro del dueño, la linea se apaga'); fr.lsEspejo=null; fr.lsIA=ia; }
    sc.lsArmados.dib.drawLineV2=d0; pl.setPosition(x0,y0); fr.lsArmado.arma.deleteFromScene(); fr.lsArmado=null; fr.deleteFromScene(); sc.getObjects('Bala').slice().forEach(b=>b.deleteFromScene()); }
  // Robot elite (EST-80): saca el arma que mejor va a esa distancia, sin ir de una a otra; su distancia de combate es la de la que lleva; sin cargadores, la guarda y sigue con la otra
  { const el=sc.createObject('RobotElite'), v=el.vars, x0=pl.x, y0=pl.y; v.get('Colocacion').getChild('Arma').setString('Arma_Lince'); el.setPosition(x0+100,y0); Eg.preparar(sc,el,'RobotElite',false); v.get('Estado').getChild('Inicializado').setNumber(1); el.lsEquipo.Arma2=Lib.nueva('Arma_EscopetaAuto',1); const IA0=sc.getGame().lsIA, dl=IA0.defs(sc).Enemigos.RobotElite; el.lsIA={objetivo:pl,def:dl}; const pasa=s=>{ for(let i=0;i<Math.round(s/0.016);i++) run(EQ,sc); }; pasa(0.05); const F=el.lsArmado, mano=()=>F.armas[F.i].id, ataque=()=>el.lsIA.def.Combate.Distancia.Ataque;
    pasa(4); assert.equal(mano(),'EscopetaAuto','de cerca, la escopeta'); const cerca=ataque(); assert(cerca<dl.Combate.Distancia.PorArma.Tope); el.setPosition(x0+330,y0); let n=0, a=F.i; for(let i=0;i<12;i++){ pasa(1); if(F.i!==a){ n++; a=F.i; } } assert.equal(mano(),'Lince','de lejos, la larga'); assert.equal(n,1,'un solo cambio'); assert(ataque()>cerca,'pelea mas lejos'); assert.equal(dl.Combate.Distancia.Ataque,300,'sin tocar los datos');
    { let c=0; a=F.i; for(let i=0;i<20;i++){ el.setPosition(x0+(i%2?205:225),y0); pasa(1); if(F.i!==a){ c++; a=F.i; } } assert(c<=1,'en el limite no va de una a otra: '+c); }
    el.setPosition(x0+330,y0); pasa(4); const l=F.armas[F.i]; l.quedan=0; l.inst.Estado.Cargador=1; F.cd=0; F.apunta=9; F.raf=1; v.get('IA').getChild('Estado').setString('persigue'); v.get('IA').getChild('SinVer').setNumber(0); v.get('IA').getChild('Ataca').setNumber(1); pasa(2); assert.equal(l.rec,Infinity,'sin cargadores'); assert.notEqual(F.armas[F.i],l,'usa la otra'); const u=F.armas[F.i]; u.quedan=0; u.inst.Estado.Cargador=1; F.cd=0; pasa(1.5); assert(u.rec<Infinity,'la ultima no se acaba');
    F.arma.deleteFromScene(); el.lsArmado=null; el.deleteFromScene(); sc.getObjects('Bala').slice().forEach(b=>b.deleteFromScene()); }
  // su equipo absorbe con la misma cuenta que el del jugador y se gasta
  rv.get('Dano').getChild('Pendiente').setNumber(20); run(AB,sc); assert.equal(rv.get('Dano').getChild('Pendiente').getAsNumber(),13,'20 x (1 - 0,05 - 0,3)'); assert.equal(ro.lsEquipo.Torso.Estado.Durabilidad,97); rv.get('Dano').getChild('Pendiente').setNumber(0);
  // al morir: arma y texto fuera; su cuerpo guarda lo que llevaba y sale al buscarlo
  const X0=G('Expedicion').toJSObject(); G('Expedicion').getChild('MapaActual').setString('SalaDePrueba'); G('Expedicion').getChild('Estado').setString('EnCurso'); run(codeMarked('// Estado de cada mapa'),sc); rv.get('Estado').getChild('Muriendo').setNumber(1); { const mr=Math.random; Math.random=()=>0; run(CU,sc); Math.random=mr; } run(EQ,sc); assert.equal(sc.getObjects('Arma').length,2,'arma retirada');
  const cuerpo=sc.game.lsMapa.estado().getChild('Cuerpos').toJSObject().slice(-1)[0]; assert.deepEqual(cuerpo.Lleva.map(e=>e.ItemId).sort(),['KitReparacion','Municion_556','Municion_9mm'],'municion de sus armas y el curativo que no gasto'); const Qc=cuerpo.Equipo; assert.deepEqual([Qc.Arma1,Qc.Arma2,Qc.Cabeza,Qc.Torso,Qc.Acc1].map(e=>e.ItemId),['Arma_Rifle','Arma_Pistola','CascoSellado','ChalecoEstandar',''],'cada cosa en su hueco'); { const dg=def.Loot.Desgaste, m=Lib.def('ChalecoEstandar').DurabilidadMax; assert(Qc.Torso.Estado.Durabilidad<=97&&Qc.Torso.Estado.Durabilidad>=Math.floor(m*dg[0])&&Qc.Torso.Estado.Durabilidad<=Math.ceil(m*dg[1]),'gastado, nunca mejor de lo que estaba'); } assert.equal(Qc.Arma1.Estado.Cargador,0,'descargada'); assert.equal(sc.getObjects('Cuerpo').slice(-1)[0].color,def.Config.Color);
  assert(!/Robot/.test(sc.getObjects('Cuerpo').slice(-1)[0].vars.get('Nombre').getAsString()),'sin nombre de robot'); { const mr=Math.random; Math.random=()=>0.999; const b9=Eg.botin(ro,'RobotAsalto'); ro.lsCarga=[Lib.nueva('Cinta',2)]; assert.deepEqual(Eg.botin(ro,'RobotAsalto').Lleva.map(i=>i.ItemId),['Cinta'],'lo que ha saqueado sale en su cuerpo'); ro.lsCarga=null; Math.random=mr; { const a=b9.Equipo.Arma1, u=Lib.dur(a); assert.deepEqual([b9.Lleva,a.ItemId,a.Destruido||''],[[],'Arma_Rifle',''],'hasta con mala suerte suelta el arma'); assert(u.dur/u.max>=0.07&&u.dur/u.max<=0.26,'muy gastada: '+u.dur+'/'+u.max); } AS.removeChild('Arma2'); }
  // espejo de un enemigo que lleva el juego de un amigo (fase 218): anda, apunta, dispara y muere cuando lo dice el dueño, y aqui no piensa
  { const g=sc.game, R0=g.lsRed, X1=g.lsExplosivos; run(codeMarked('// Enemigos compartidos'),sc); g.lsRed={yo:1}; const ES=g.lsEspejos, ex0=sc.lsExpedicion; sc.lsExpedicion={}; run(codeMarked('// Estado de cada mapa'),sc); run(IAB,sc); sc.lsSeguidos=[];
    const k=['Zona7_0','RobotAsalto',pl.x+200,pl.y,180,40,3,1,4,0,5,0,0,0,1,'Arma_Rifle','-','',0,0,0,0], pasa=(c,n)=>{ let st=ES.revisa({o:1,k:[Object.assign(k.slice(),c)],f:c.f||[]}); if(c.f) st.k=[]; else assert.equal(st.k.length,1); st=Object.assign(st,{x:pl.x,y:pl.y}); for(let i=0;i<(n||1);i++){ ES.paso(sc,pl,1,{0:st}); run(EQ,sc); run(IAB,sc); } return (sc.lsSeguidos.find(q=>q.id==='Zona7_0')||{}).o; }, nb=()=>sc.getObjects('Bala').length;
    const e=pasa({}), A=e.lsArmado; assert(e.lsEspejo&&A&&A.arma,'armado'); e.vars.get('Estado').getChild('Inicializado').setNumber(1); const b0=nb(); pasa({},60); assert.equal(nb(),b0,'no dispara por su cuenta, y lo ya disparado no cuenta'); assert.equal(g.lsNav.velocidad(e),0);
    pasa({8:5},10); assert(A.apunta>0,'se ve que apunta'); pasa({10:7},60); assert.equal(nb(),b0+2,'dos tiros del dueño, dos balas'); assert.equal(sc.getObjects('Bala').slice(-1)[0].vars.get('Enemigo').getAsString(),'RobotAsalto','hieren al jugador de esta pantalla');
    pasa({10:7,2:pl.x+260},6); assert(g.lsNav.velocidad(e)>0,'anda'); assert(e.lsIA.objetivo===pl); pasa({10:7,2:pl.x+260},60); assert(Math.abs(e.x-pl.x-260)<1); assert.equal(e.lsIA.nav.px,null,'sin buscar ruta');
    const V=e.vars.get('Stats').getChild('VidaActual'); assert.equal(V.getAsNumber(),40); e.vars.get('Dano').getChild('Pendiente').setNumber(999); pasa({10:7}); assert.equal(e.vars.get('Dano').getChild('Pendiente').getAsNumber(),39,'el golpe de gracia lo confirma el dueño'); e.vars.get('Dano').getChild('Pendiente').setNumber(0);
    pasa({f:['Zona7_0']}); assert.equal(V.getAsNumber(),0,'muere como cualquiera');
    // formas raras: nada pasa
    [[0,''],[1,'constructor'],[2,'1'],[5,null],[15,'NoExiste'],[17,'SkornCapataz'],[0,'__proto__']].forEach(([i,v])=>{ const q=k.slice(); q[i]=v; assert.equal(ES.revisa({k:[q]}).k.length,0,'fila '+i+' '+v); }); assert.equal(ES.revisa({k:'x',h:{},f:[1,null],b:[[1]]}).f.length,0);
    sc.lsEspejosE=null; g.lsRed=R0; sc.lsExpedicion=ex0; sc.lsSeguidos=[]; }
  Object.values(sc.objs).forEach(l=>l.slice().forEach(o=>o.deleteFromScene())); G('Expedicion').fromJSObject(X0); stE.fromJSObject(st0); n0.setString('');
  globalThis.gdjs=gdjsStub; Object.defineProperty(globalThis,'performance',{value:perfOld,configurable:true,writable:true}); }
// silueta del HUD, sonidos por datos, diagnostico de mapa
{ const HUD=codeMarked('// Barra de integridad en el HUD'), SAL=SALSTA(), SON=codeMarked('// Gestor de sonido (Sis_Sonido'), DBG=codeMarked('// Diagnostico del mapa'); let T0=9000; const perfOld=globalThis.performance;
  Object.defineProperty(globalThis,'performance',{value:{now:()=>T0},configurable:true,writable:true});
  const toc=[]; globalThis.gdjs={evtTools:{sound:altavoz(toc)}};
  const sc=mkScene('Mapa_Nivel1'); sc.hasLayer=()=>true; sc.game.lsInv=Lib; sc.lsExpedicion={}; const tx=sc.createObject('Texto_Vida');
  G('Expedicion').getChild('Robot').fromJSObject({Actual:-1,Estructural:0,Estados:{}}); run(SAL,sc); run(HUD,sc);
  const D=sc.lsHudVida.dib, cols=[]; D.setFillColor=c=>cols.push(esColor(c,'setFillColor')); const HV=G('DatosGame').getChild('Config').getChild('HUDVida').toJSObject();
  run(HUD,sc); assert.equal(tx.text,'100/100','texto actual/maxima'); assert(cols.includes(HV.Colores[0].Color),'sano = verde');
  G('Expedicion').getChild('Robot').fromJSObject({Actual:20,Estructural:30,Estados:{SangradoLeve:{Pilas:2,Resto:5,Tick:1}}}); run(SAL,sc); cols.length=0; run(HUD,sc);
  assert(cols.includes('255;255;255'),'destello al golpe'); assert(cols.includes(HV.Perdida),'zona gris = maxima perdida'); assert.equal(tx.text,'20/70   FUGA x2','estados en el texto');
  T0+=HV.Destello*1000+10; cols.length=0; run(HUD,sc); assert(cols.includes(HV.Colores[1].Color),'20 de 70 = amarillo');
  tx.setOpacity(0); const r0=D.rects; run(HUD,sc); assert.equal(D.rects,r0,'sin HUD no hay barra'); tx.setOpacity(255);
  { const EN=codeMarked('// Barra de energia en el HUD'), c=G('DatosGame').getChild('Config').getChild('HUDEnergia').toJSObject(), sp=sc.getObjects('Player')[0].vars.get('Sprint'), sound=[], pon=v=>sp.getChild('StaminaActual').setNumber(v); sc.game.lsSonido={tocar:(s,n)=>sound.push(n)};
    run(EN,sc); const B=sc.lsHudEnergia.dib, col=[]; let ops=[]; B.setFillColor=x=>col.push(esColor(x,'setFillColor')); B.setFillOpacity=o=>ops.push(o); for(let i=0;i<120;i++){ T0+=16; run(EN,sc); } ops=[]; col.length=0; run(EN,sc); assert(col.includes(c.Color)&&Math.abs(Math.max(...ops)-255*c.Reposo)<3,'llena: atenuada'); assert(Math.abs(ops[1]-255*c.Reposo)<3);
    pon(60); T0+=16; col.length=0; run(EN,sc); assert(sc.lsHudEnergia.sigue>0.6,'lo gastado baja despues'); assert(col.includes(c.Gasto)); pon(20); T0+=16; col.length=0; run(EN,sc); assert(col.includes(c.ColorBajo),'poca energia'); assert.deepEqual(sound,[]);
    pon(0); sp.getChild('Agotado').setNumber(1); for(let i=0;i<5;i++){ T0+=16; col.length=0; run(EN,sc); } assert.deepEqual(sound,['EnergiaAgotada'],'avisa una vez'); assert(col.includes(c.ColorAgotado)); sp.getChild('Agotado').setNumber(0); pon(100); for(let i=0;i<200;i++){ T0+=16; run(EN,sc); } assert.equal(sc.lsHudEnergia.sigue,1);
    tx.setOpacity(0); col.length=0; run(EN,sc); assert.equal(col.length,0,'se oculta con el HUD'); tx.setOpacity(255); delete sc.game.lsSonido; }
  G('Expedicion').getChild('Robot').fromJSObject({Actual:-1,Estructural:0,Estados:{}});
  run(SON,sc); sc.game.lsSonido.tocar(sc,'Viajar'); assert.equal(toc.length,1,'suena'); assert.equal(toc[0][0],G('DatosGame').getChild('Sonidos').getChild('Viajar').getChild('Recurso').getAsString());
  sc.game.lsSonido.tocar(sc,'NoExiste'); assert.equal(toc.length,1,'sin datos no suena');
  { const av=gdjs.evtTools.sound, L=sc.game.lsSonido, RS=n=>G('DatosGame').getChild('Sonidos').getChild(n).getChild('Recurso').getAsString(), Q=G('Temporal').getChild('Sonido'), AU=G('ConfigGame').getChild('Audio'), tic=(s,n)=>{ for(let i=0;i<(n||1);i++){ T0+=16; run(SON,s); } }; assert.equal(typeof L.version,'number');
    // logo: suena, se salta y se corta al momento; mientras, el fondo del menu espera
    const m=mkScene('Menu_Principal'); m.game.lsSonido=L; tic(m); Q.getChild('Callado').setNumber(1); Q.getChild('Tocar').fromJSObject(['IntroEstudio']); tic(m,30); assert(av.suena(RS('IntroEstudio'))); assert.equal(Q.getChild('Tocar').getChildrenCount(),0,'cola vacia'); assert(!av.suena(RS('MusicaMenu')),'el logo va sin musica');
    Q.getChild('Parar').fromJSObject(['IntroEstudio']); Q.getChild('Callado').setNumber(0); tic(m,20); assert(!av.suena(RS('IntroEstudio')),'saltar el logo corta su sonido'); assert(!L.suena('IntroEstudio')); tic(m,120);
    const mu=av.suena(RS('MusicaMenu')), sm=G('DatosGame').getChild('Sonidos').getChild('MusicaMenu').getChild('Volumen').getAsNumber(); assert(mu&&mu.l,'en bucle'); assert(Math.abs(mu.v-AU.getChild('VolumenMusica').getAsNumber()*sm)<1e-6,'entra poco a poco hasta su volumen'); const va=AU.getChild('VolumenMusica').getAsNumber(); AU.getChild('VolumenMusica').setNumber(0); tic(m); assert.equal(mu.v,0,'la opcion de musica manda sobre lo que ya suena'); AU.getChild('VolumenMusica').setNumber(va);
    const h=mkScene('Santuario'); h.game.lsSonido=L; tic(h,2); assert(av.suena(RS('MusicaMenu')),'se funde, no se corta'); tic(h,120); assert(!av.suena(RS('MusicaMenu'))&&av.suena(RS('AmbienteSantuario')),'cada escena, su fondo'); const n0=toc.length, h2=mkScene('Santuario'); h2.game.lsSonido=L; tic(h2,120); assert.equal(toc.length,n0,'mismo fondo: sigue sin reiniciarse');
    L.tocar(h2,'IntroEstudio'); L.tocar(h2,'IntroEstudio'); assert.equal(Object.values(av.canales).filter(c=>c.on&&c.f===RS('IntroEstudio')).length,1,'Unico: uno a la vez'); L.parar(h2,'IntroEstudio',0); L.parar(h2,'IntroEstudio',0);
    { // versiones (fase 178): salen todas y nunca la misma dos veces seguidas; prioridad; tension
      const Dz=G('DatosGame').getChild('Sonidos').toJSObject(), J=G('DatosGame').getChild('Config').getChild('Sonido').toJSObject(), rs=()=>toc.map(x=>x[0]); toc.length=0; for(let i=0;i<120;i++){ T0+=300; L.tocar(h2,'Disparo_Rifle'); } const q=rs(); assert.equal(q.length,120); assert.deepEqual([...new Set(q)].sort(),[Dz.Disparo_Rifle.Recurso].concat(Dz.Disparo_Rifle.Variantes).sort()); assert(q.every((x,i)=>!i||x!==q[i-1]),'repite la misma version');
      const uno=['Robot_Paso','ImpactoMuro','Skorn_Paso','Pesada_Paso','Pasos','ImpactoMetal','ImpactoCarne','Recoger','CajaAbrir','Explosion','Fabricar','Curar']; T0+=1000; toc.length=0; uno.forEach(n=>L.tocar(h2,n)); assert.equal(toc.length,J.Juntos.Maximo,'tope de sonidos a la vez'); L.tocar(h2,'DanoJugador'); assert.equal(toc.length,J.Juntos.Maximo+1,'un aviso suena siempre');
      T0+=1000; toc.length=0; ['Recoger','CajaAbrir','Curar','Fabricar','Robot_Paso'].forEach(n=>L.tocar(h2,n)); assert(!toc.some(x=>/robot_paso/.test(x[0])),'los detalles ceden antes');
      T0+=1000; toc.length=0; L.tocar(h2,'Skorn_Paso',undefined,undefined,{Tono:2}); assert(toc[0][2]>=Dz.Skorn_Paso.TonoMin*2-1e-9&&toc[0][2]<=Dz.Skorn_Paso.TonoMax*2+1e-9,'tono de la voz '+toc[0]);
      const E=G('Expedicion'), e0=E.toJSObject(), mp=mkScene('Mapa_Nivel1'), Te=J.Tension; mp.game.lsSonido=L; mp.lsExpedicion=true; E.getChild('Estado').setString('EnCurso'); E.getChild('Combate').getChild('Activo').setNumber(0); E.getChild('Extraccion').getChild('Progreso').setNumber(0); tic(mp,150); assert(av.suena(RS(J.Escenas.Mapa_Nivel1.Ambiente))); assert.notEqual(J.Escenas.Mapa_Nivel1.Ambiente,J.Escenas.Mapa_Nivel0.Ambiente); assert(!L.suena(Te.Combate));
      E.getChild('Combate').getChild('Activo').setNumber(1); tic(mp,2); assert(av.suena(RS(Te.Combate)).v<AU.getChild('VolumenAmbiente').getAsNumber()*Dz[Te.Combate].Volumen*.1,'entra poco a poco'); tic(mp,100); assert(L.suena(Te.Combate)); E.getChild('Extraccion').getChild('Progreso').setNumber(1); tic(mp,300); assert(L.suena(Te.Extraccion)&&!av.suena(RS(Te.Combate)),'extraer gana al combate');
      E.getChild('Estado').setString('Terminada'); tic(mp,300); assert(!av.suena(RS(Te.Extraccion))&&!av.suena(RS(Te.Combate)),'se calla al acabar'); E.fromJSObject(e0); }

    const usados=JSON.stringify([proj.externalEvents,proj.layouts.map(l=>l.events)]); assert(!/"value":"(PlaySound|PlayMusic)/.test(usados),'ningun evento suena por su cuenta'); proj.externalEvents.forEach(e=>{ if(e.name!=='Sis_Sonido') assert(!/tools\.sound|sound\.play|playSound/i.test(JSON.stringify(e)),e.name+' usa el sonido sin el gestor'); });
    const D9=G('DatosGame').getChild('Sonidos'); [...usados.matchAll(/"Temporal\.Sonido\.(?:Tocar|Parar)","\\"(\w+)\\""/g)].forEach(x=>assert(D9.hasChild(x[1]),'sonido '+x[1])); [...usados.matchAll(/lsSonido\.tocar\([^,]+, \\"(\w+)/g)].forEach(x=>assert(D9.hasChild(x[1]),'sonido '+x[1])); }
  G('ConfigGame').getChild('Debug').getChild('Mapa').setNumber(1); const log0=console.log, logs=[]; console.log=(...a)=>logs.push(a);
  sc.tm.t=0; run(DBG,sc); assert.equal(logs.length,0,'espera al primer fotograma'); sc.tm.t=16; run(DBG,sc); run(DBG,sc); console.log=log0; assert.equal(logs.length,1,'un log por mapa'); assert(/\[Mapa\]/.test(logs[0][0]));
  G('ConfigGame').getChild('Debug').getChild('Mapa').setNumber(0);
  globalThis.gdjs=gdjsStub; Object.defineProperty(globalThis,'performance',{value:perfOld,configurable:true,writable:true}); }
// fase 27: equipo (4 piezas + 3 complementos + mochila): huecos, modificadores, estados, armas, inventario y carga segura
{ const SAL=SALSTA(), SUP=codeMarked('// Supervivencia en expedicion'), CAR=codeMarked('// Aplica Partida.Carga'); run(SAL,map); const Rb=map.getGame().lsRobot;
  const near=(a,b,m)=>assert(Math.abs(a-b)<1e-9,(m||'')+' '+a+' != '+b);
  assert.equal(typeof Rb.version,'number'); const H=Lib.huecos(), d=id=>Lib.def(id);
  assert.deepEqual(Object.keys(H).filter(k=>H[k].Acepta==='pieza'),['Cabeza','Piernas','Torso','Brazos'].sort((a,b)=>Object.keys(H).indexOf(a)-Object.keys(H).indexOf(b)),'4 piezas');
  assert.deepEqual(Object.keys(H).filter(k=>H[k].Acepta==='complemento'),['Acc1','Acc2','Acc3'],'3 complementos'); assert(H.Mochila&&H.Mochila.Acepta==='mochila','mochila aparte');
  assert(Lib.encaja(d('BrazosReforzados'),'Brazos')&&!Lib.encaja(d('BrazosReforzados'),'Torso'),'brazos solo en Brazos');
  assert(Lib.encaja(d('FiltroSellante'),'Acc3')&&!Lib.encaja(d('FiltroSellante'),'Brazos')&&!Lib.encaja(d('FiltroSellante'),'Mochila'),'complemento solo en Acc');
  assert(!Lib.encaja(d('ChasisReforzado'),'Acc1')&&!Lib.encaja(d('MochilaPequena'),'Acc2')&&!Lib.encaja(d('ChalecoLigero'),'Acc1'),'incompatibles');
  Object.keys(H).forEach(k=>{ if(H[k].Acepta!=='arma') assert(H[k].Pos&&H[k].Etiqueta,'hueco con Pos y Etiqueta: '+k); });
  const pos=Object.keys(H).filter(k=>H[k].Pos).map(k=>H[k].Pos.Col+','+H[k].Pos.Fila); assert.equal(new Set(pos).size,pos.length,'ningun hueco comparte celda');
  // modificadores
  const Ex=G('Expedicion'), eqv=Ex.getChild('Equipo'), snapE=eqv.toJSObject(), snapR=Ex.getChild('Robot').toJSObject(), pl=map.getObjects('Player')[0], pv=pl.getVariables();
  const vaciar=()=>Object.keys(H).forEach(k=>{ if(H[k].Acepta!=='arma') eqv.getChild(k).fromJSObject(Lib.vacio()); }); const poner=(k,id)=>eqv.getChild(k).fromJSObject(Lib.nueva(id,1));
  vaciar(); let m=Rb.modulos(Ex); assert.deepEqual([m.bonus,m.prot,m.vel],[0,0,1],'sin piezas'); assert.deepEqual(m.resist,{});
  poner('Brazos','BrazosReforzados'); poner('Acc1','DisipadorImpacto'); poner('Acc2','NucleoLigero'); poner('Acc3','FiltroSellante'); m=Rb.modulos(Ex);
  assert.equal(m.bonus,25,'integridad +15 +10'); near(m.prot,0.1,'proteccion'); near(m.vel,1.05,'velocidad'); near(m.resist.SangradoLeve,0.5); near(m.resist.SangradoGrave,0.25);
  poner('Torso','FiltroSellante'); assert.deepEqual(Rb.modulos(Ex),m,'un complemento en un hueco de pieza no cuenta'); vaciar(); poner('Brazos','BrazosReforzados'); poner('Acc1','DisipadorImpacto'); poner('Acc2','NucleoLigero'); poner('Acc3','FiltroSellante');
  poner('Torso','ChasisReforzado'); assert.equal(Rb.modulos(Ex).bonus,50,'piezas viejas (BonusMaxima) siguen sumando'); eqv.getChild('Torso').fromJSObject(Lib.vacio());
  const SV=G('DatosGame').getChild('Supervivencia').toJSObject(); assert.equal(Rb.maxima(Ex,0),SV.IntegridadBase+25,'maxima = base + piezas y complementos');
  Ex.getChild('Robot').fromJSObject({Actual:-1,Estructural:0,Estados:{}}); run(SAL,map);
  assert.equal(pv.get('Vida').getChild('Maxima').getAsNumber(),SV.IntegridadBase+25); near(pv.get('Movimiento').getChild('VelocidadActual').getAsNumber(),pv.get('Movimiento').getChild('VelocidadBase').getAsNumber()*1.05,'velocidad del jugador');
  // resistencia a estados: sin filtro el golpe (azar 0.15 < 0.2) pone fuga leve; con filtro (0.2*0.5 = 0.1) no
  const old=Math.random, golpe=(r)=>{ Math.random=()=>r; pv.get('Dano').getChild('Pendiente').setNumber(20); pv.get('Dano').getChild('Fuente').setString(''); run(SAL,map); run(SUP,map); Math.random=old; run(SAL,map); };
  golpe(0.15); assert(!Ex.getChild('Robot').getChild('Estados').hasChild('SangradoLeve'),'con filtro: resiste');
  eqv.getChild('Acc3').fromJSObject(Lib.vacio()); golpe(0.15); assert(Ex.getChild('Robot').getChild('Estados').hasChild('SangradoLeve'),'sin filtro: fuga');
  // stats de arma con las piezas del robot
  poner('Brazos','ActuadoresPrecision'); m=Rb.modulos(Ex); const pist=Lib.nueva('Arma_Pistola',1), base=Lib.statsArma(pist), con=Lib.statsArma(pist,m.arma);
  near(con.TiempoRecarga,base.TiempoRecarga*0.9,'recarga'); assert(con.Spread>=0&&con.Dano===base.Dano,'solo lo indicado cambia'); assert.deepEqual(Lib.statsArma(pist,null),base);
  { assert.equal(base.ObjetoProyectil,'Bala'); assert.equal(base.VelocidadProyectil,1000); assert.equal(base.EscalaProyectil,1); assert.equal(base.AnimProyectil,'Bala'); // proyectiles por datos
    const A=G('DatosGame').getChild('Armas').getChild('Pistola').getChild('TipoProyectil'); A.setString('BalaExplosiva'); const ex=Lib.statsArma(pist);
    assert.equal(ex.AnimProyectil,'Bala'); assert.equal(ex.VelocidadProyectil,650); assert.equal(ex.ExplosionProyectil,'BalaExplosiva','la explosion del proyectil sale de sus datos'); assert.equal(base.ExplosionProyectil,''); assert(!('TipoEfecto' in ex)&&!('DanoArea' in ex),'restos de perks fuera'); A.setString('Bala'); }
    { const AA=Ex.getChild('ArmaActual'); eqv.getChild('Arma1').fromJSObject(Lib.nueva('Arma_Pistola',1)); map.lsFirmaArma=null; frame(map,EXP); near(AA.getChild('Stats').getChild('TiempoRecarga').getAsNumber(),base.TiempoRecarga*0.9,'expedicion.js aplica las piezas del robot al arma');
    vaciar(); map.lsFirmaArma=null; frame(map,EXP); near(AA.getChild('Stats').getChild('TiempoRecarga').getAsNumber(),base.TiempoRecarga,'sin piezas, stats base'); poner('Brazos','ActuadoresPrecision'); }
  // fichas
  assert(Rb.resumen(d('FiltroSellante')).some(t=>/Resiste Fuga leve 50%/.test(t)),'resumen: resistencia'); assert(Rb.resumen(d('ChasisReforzado')).some(t=>/Integridad \+25/.test(t)),'resumen: pieza vieja'); assert.deepEqual(Rb.resumen(d('Cinta')),[]);
  poner('Brazos','BrazosReforzados'); const fi=(c,t)=>{ const f=c.filas.find(x=>x.t===t); assert(f,t+' en '+JSON.stringify(c.filas)); return [f.a,f.b,f.d,f.s]; }; { const c=Rb.comparar(Lib.nueva('ActuadoresPrecision',1),Ex); assert.equal(c.con.ItemId,'BrazosReforzados'); assert.deepEqual(fi(c,'Integridad').slice(2),['-15',-1],'comparacion'); } assert.equal(Rb.comparar(eqv.getChild('Brazos').toJSObject(),Ex),null,'no se compara consigo mismo');
  // fase 89: comparar armas (actual -> nuevo) y mochilas (capacidad); nada si el objeto ya va puesto
  { eqv.getChild('Arma1').fromJSObject(Lib.nueva('Arma_Pistola',1)); const ca=Rb.comparar(Lib.nueva('Arma_Rifle',1),Ex); assert.equal(ca.con.ItemId,'Arma_Pistola'); assert.equal(fi(ca,'Dano')[0],'20'); const ar=Lib.statsArma(Lib.nueva('Arma_Rifle',1)), ap=Lib.statsArma(Lib.nueva('Arma_Pistola',1)); ca.filas.forEach(f=>assert([-1,0,1].includes(f.s)));
    assert.equal(fi(ca,'Dano')[3],Math.sign(ar.Dano-ap.Dano),'subir dano mejora'); assert.equal(fi(ca,'Recarga')[3],Math.sign(ap.TiempoRecarga-ar.TiempoRecarga),'recargar mas lento empeora'); assert.equal(Rb.comparar(eqv.getChild('Arma1').toJSObject(),Ex),null,'arma puesta: nada');
    eqv.getChild('Mochila').fromJSObject(Lib.nueva('MochilaPequena',1)); const cm=Rb.comparar(Lib.nueva('MochilaGrande',1),Ex); assert.deepEqual(fi(cm,'Capacidad'),['5x4','8x6','+28',1],'mochila'); assert.equal(Rb.comparar(Lib.nueva('Cinta',1),Ex),null,'sin comparacion'); }
  eqv.fromJSObject(snapE); Ex.getChild('Robot').fromJSObject(snapR); run(SAL,map);
  // inventario del Santuario: arrastrar a los huecos nuevos (posiciones por datos) y ficha con modificadores
  const PM=G('Perfil').getChild('Mochila'), PE=G('Perfil').getChild('Equipo'), snapP=G('Perfil').toJSObject(), P2=()=>G('Perfil').toJSObject();
  PE.fromJSObject(Lib.equipoDe({})); PM.fromJSObject([]); run(SAL,hub);
  Lib.meter(PM,Lib.nueva('BrazosReforzados',1),'Mochila'); Lib.meter(PM,Lib.nueva('FiltroSellante',1),'Mochila'); Lib.meter(PM,Lib.nueva('ChasisReforzado',1),'Mochila');
  if(!hub.lsInvUI||!hub.lsInvUI.abierto){ inp('Inventario',1); frame(hub,UI); } hub.lsInvUI.sucio=true; frame(hub,UI);
  const xP=80+10*C, fila=i=>70+i*(2*C+26), sl=k=>[xP+H[k].Pos.Col*(2*C+14)+10,fila(H[k].Pos.Fila)+10], pm=id=>{ const e=PM.toJSObject().find(e=>e.ItemId===id); return [40+e.X*C+5,200+e.Y*C+5]; };
  const arrastra=(a,b)=>{ mouse(hub,a[0],a[1],true); frame(hub,UI); mouse(hub,b[0],b[1],true); frame(hub,UI); mouse(hub,b[0],b[1],false); frame(hub,UI); };
  mouse(hub,...pm('BrazosReforzados'),false); frame(hub,UI); assert(/Integridad \+15/.test(hub.lsInvUI.tip.text)&&/Proteccion \+5%/.test(hub.lsInvUI.tip.text),'ficha con modificadores');
  arrastra(pm('BrazosReforzados'),sl('Acc1')); assert.equal(P2().Equipo.Acc1.ItemId,'','brazos no entran en un complemento'); assert(P2().Mochila.some(e=>e.ItemId==='BrazosReforzados'),'vuelve a la mochila');
  arrastra(pm('BrazosReforzados'),sl('Brazos')); assert.equal(P2().Equipo.Brazos.ItemId,'BrazosReforzados');
  arrastra(pm('FiltroSellante'),sl('Brazos')); assert.equal(P2().Equipo.Brazos.ItemId,'BrazosReforzados','el complemento no entra en brazos');
  arrastra(pm('FiltroSellante'),sl('Acc3')); assert.equal(P2().Equipo.Acc3.ItemId,'FiltroSellante');
  arrastra(pm('ChasisReforzado'),sl('Acc2')); assert.equal(P2().Equipo.Acc2.ItemId,''); arrastra(pm('ChasisReforzado'),sl('Torso')); assert.equal(P2().Equipo.Torso.ItemId,'ChasisReforzado');
  // la mochila queda junto al torso (columna siguiente, misma fila) y la barra del robot no se solapa con los huecos
  assert.equal(H.Mochila.Pos.Fila,H.Torso.Pos.Fila,'mochila junto al torso'); assert.equal(H.Mochila.Pos.Col,H.Torso.Pos.Col+1);
  hub.lsInvUI.sucio=true; frame(hub,UI); assert(hub.getObjects('UI_Inv_Icono').some(o=>!o.dead&&o.anim==='Hueco_Mochila'),'silueta en el hueco vacio de la mochila');
  // cerrar, guardar y cargar: el equipo nuevo sobrevive; Partida.Carga con una mochila mas pequena no pierde nada
  inp('Atras',1); frame(hub,UI); inp('Atras',0); frame(hub,UI);
  const ant=G('Perfil').toJSObject(), S=G('Partida').getChild('Sistema'), cfgA=G('DatosGame').getChild('Config').getChild('Inventario').getChild('Alijo');
  const carga=(c)=>{ G('Partida').getChild('Carga').fromJSObject(c); S.getChild('Aplicable').setNumber(1); S.getChild('VersionLeida').setNumber(3); run(codeMarked('// Perfil v3 por defecto'),hub); run(CAR,hub); };
  carga(JSON.parse(JSON.stringify(ant))); assert.deepEqual([P2().Equipo.Brazos.ItemId,P2().Equipo.Acc3.ItemId,P2().Equipo.Torso.ItemId],['BrazosReforzados','FiltroSellante','ChasisReforzado'],'equipo nuevo guardado y cargado');
  const kits=[...Array(8)].map((_,i)=>Object.assign(Lib.nueva('KitReparacion',1),{X:(i%2)*2,Y:Math.floor(i/2)})), contar=(l,id)=>l.filter(e=>e.ItemId===id).reduce((s,e)=>s+e.Cantidad,0);
  const IM2=G('DatosGame').getChild('Config').getChild('Inventario').getChild('Mochila'), iw=IM2.getChild('Ancho').getAsNumber(), ih=IM2.getChild('Alto').getAsNumber(); IM2.getChild('Ancho').setNumber(4); IM2.getChild('Alto').setNumber(3);
  const c2=JSON.parse(JSON.stringify(ant)); c2.Mochila=kits; c2.Alijo=[]; c2.Equipo.Mochila=Lib.vacio(); carga(c2);
  const tot=()=>contar(P2().Mochila,'KitReparacion')+contar(P2().Alijo,'KitReparacion')+contar(P2().Excedente,'KitReparacion');
  assert.equal(tot(),8,'nada se pierde'); assert.equal(contar(P2().Mochila,'KitReparacion'),6,'mochila base 4x3'); assert.equal(P2().Excedente.length,0,'lo que sobra va al alijo');
  const aw=cfgA.getChild('Ancho').getAsNumber(), ah=cfgA.getChild('Alto').getAsNumber(); cfgA.getChild('Ancho').setNumber(2); cfgA.getChild('Alto').setNumber(1); carga(c2);
  assert.equal(tot(),8,'nada se pierde (alijo diminuto)'); assert(P2().Excedente.length>=1,'sin sitio en el alijo: excedente'); const ex=P2().Excedente;
  cfgA.getChild('Ancho').setNumber(aw); cfgA.getChild('Alto').setNumber(ah); const c3=JSON.parse(JSON.stringify(ant)); c3.Excedente=ex; c3.Mochila=[]; carga(c3);
  assert.equal(P2().Excedente.length,0,'el excedente se reintenta al cargar'); assert.equal(contar(P2().Alijo,'KitReparacion'),contar(ex,'KitReparacion'));
  IM2.getChild('Ancho').setNumber(iw); IM2.getChild('Alto').setNumber(ih); G('Perfil').fromJSObject(snapP); G('Partida').getChild('Carga').fromJSObject({}); S.getChild('Aplicable').setNumber(0); hub.lsInvUI.sucio=true; }
// fase 28: 3 ranuras de uso rapido (Q cicla, E usa): datos, interfaz, HUD, guardado
{ const CAR=codeMarked('// Aplica Partida.Carga'), HUDR=codeMarked('// Uso rapido en el HUD'), S=G('Partida').getChild('Sistema');
  const CI=G('ConfigGame').getChild('Input'); assert.equal(CI.getChild('Rapido').getAsString(),'q'); assert.equal(CI.getChild('Curar').getAsString(),'e'); assert.notEqual(CI.getChild('Rapido').getAsString(),CI.getChild('Curar').getAsString(),'ciclar y usar son teclas distintas');
  assert(G('Input').hasChild('Rapido'),'Input.Rapido declarado');
  { const ei=proj.externalEvents.find(e=>e.name==='Sis_Input'), txt=JSON.stringify(ei.events); assert(txt.includes('"Input.Rapido","=","1"')&&txt.includes('ConfigGame.Input.Rapido')&&txt.includes('"Input.Rapido","=","0"'),'Sis_Input lee y reinicia Input.Rapido'); }
  assert.deepEqual(toJS(proj.variables.find(v=>v.name==='Perfil')).Rapido,['','',''],'Perfil.Rapido declarado'); assert.deepEqual(Lib.perfilDefecto().Rapido,['','','']);
  // referencias: nada invalido, repetido ni incompatible
  const PR=G('Perfil').getChild('Rapido'), snapP=G('Perfil').toJSObject();
  PR.fromJSObject(['Cinta','Cinta','Arma_Pistola']); assert.deepEqual(Lib.rapidoSlots(),['Cinta','','']); PR.fromJSObject(['NoExiste','KitReparacion','Municion_9mm']); assert.deepEqual(Lib.rapidoSlots(),['','KitReparacion','']);
  PR.fromJSObject(['Cinta','','']); assert(Lib.rapidoAsignar(2,'Cinta')); assert.deepEqual(Lib.rapidoSlots(),['','','Cinta'],'un objeto en una sola ranura'); assert(Lib.rapidoAsignar(2,'')); assert.deepEqual(Lib.rapidoSlots(),['','','']);
  // interfaz del Santuario: soltar un consumible en la ranura lo enlaza (el objeto sigue en la mochila); el resto no entra; clic derecho vacia; no se arrastra desde la ranura
  const PM=G('Perfil').getChild('Mochila'), PE=G('Perfil').getChild('Equipo'); PE.fromJSObject(Lib.equipoDe({})); PM.fromJSObject([]); run(SALSTA(),hub);
  Lib.meter(PM,Lib.nueva('Cinta',3),'Mochila'); Lib.meter(PM,Lib.nueva('KitReparacion',1),'Mochila'); Lib.meter(PM,Lib.nueva('Chatarra',1),'Mochila');
  if(!hub.lsInvUI.abierto){ inp('Inventario',1); frame(hub,UI); } hub.lsInvUI.sucio=true; frame(hub,UI);
  const pm=id=>{ const e=PM.toJSObject().find(e=>e.ItemId===id); return [40+e.X*C+5,200+e.Y*C+5]; }, q=i=>[40+i*(2*C+14)+10,720-130+10], P2=()=>G('Perfil').toJSObject();
  const arrastra=(a,b)=>{ mouse(hub,a[0],a[1],true); frame(hub,UI); mouse(hub,b[0],b[1],true); frame(hub,UI); mouse(hub,b[0],b[1],false); frame(hub,UI); };
  const antes=JSON.stringify(P2().Mochila);
  arrastra(pm('Cinta'),q(0)); assert.deepEqual(P2().Rapido,['Cinta','','']); assert.equal(JSON.stringify(P2().Mochila).length>0&&P2().Mochila.filter(e=>e.ItemId==='Cinta').reduce((s,e)=>s+e.Cantidad,0),3,'el objeto sigue en la mochila: sin duplicar ni perder'); assert.equal(P2().Mochila.length,3);
  arrastra(pm('Chatarra'),q(1)); assert.deepEqual(P2().Rapido,['Cinta','',''],'un no consumible no entra'); assert.equal(P2().Mochila.length,3);
  arrastra(pm('Cinta'),q(2)); assert.deepEqual(P2().Rapido,['','','Cinta'],'al moverlo a otra ranura deja la anterior');
  arrastra(pm('KitReparacion'),q(0)); assert.deepEqual(P2().Rapido,['KitReparacion','','Cinta']);
  hub.lsInvUI.sucio=true; frame(hub,UI); const tx=()=>hub.getObjects('UI_Inv_Texto').map(t=>t.text); assert(tx().some(t=>/USO RAPIDO/.test(t)),'titulo de las ranuras');
  mouse(hub,...q(0),true); frame(hub,UI); mouse(hub,600,650,true); frame(hub,UI); mouse(hub,600,650,false); frame(hub,UI); assert.equal(hub.lsInvUI.drag,null,'desde la ranura no se arrastra'); assert.deepEqual(P2().Rapido,['KitReparacion','','Cinta']); assert.equal(P2().Mochila.length,3);
  mouse(hub,...q(0),false); frame(hub,UI); hub.inputM.right=true; frame(hub,UI); hub.inputM.right=false; frame(hub,UI); assert.deepEqual(P2().Rapido,['','','Cinta'],'clic derecho: vacia la ranura'); assert.equal(P2().Mochila.length,3,'vaciar no toca la mochila');
  inp('Atras',1); frame(hub,UI); inp('Atras',0); frame(hub,UI);
  // guardado: sobrevive; una referencia invalida se descarta y partidas viejas (sin Rapido) quedan vacias
  const ant=P2(), carga=c=>{ G('Partida').getChild('Carga').fromJSObject(c); S.getChild('Aplicable').setNumber(1); S.getChild('VersionLeida').setNumber(3); run(codeMarked('// Perfil v3 por defecto'),hub); run(CAR,hub); };
  carga(JSON.parse(JSON.stringify(ant))); assert.deepEqual(P2().Rapido,['','','Cinta'],'cargado igual');
  const c2=JSON.parse(JSON.stringify(ant)); c2.Rapido=['Cinta','Fantasma','Arma_Pistola']; carga(c2); assert.deepEqual(P2().Rapido,['Cinta','','']);
  const c3=JSON.parse(JSON.stringify(ant)); delete c3.Rapido; carga(c3); assert.deepEqual(P2().Rapido,['','','']);
  // HUD (solo en expedicion): casillas, cantidad real, seleccion
  const Ex=G('Expedicion'), snapE=Ex.toJSObject(); G('Perfil').getChild('Rapido').fromJSObject(['Cinta','KitReparacion','']); Ex.getChild('Rapido').fromJSObject({Sel:1}); Ex.getChild('Estado').setString('EnCurso'); const mo=Ex.getChild('Mochila'); mo.fromJSObject([]); Lib.meter(mo,Lib.nueva('Cinta',3),'Mochila');
  hub.hasLayer=map.hasLayer=()=>true; run(HUDR,hub); assert(!hub.lsHudRapido.dib,'fuera de una expedicion no se dibuja'); map.lsHudRapido=null; map.lsExpedicion=true; run(HUDR,map);
  const HT=map.lsHudRapido.t.map(o=>o.text), HV=map.lsHudRapido.t.filter(o=>!o.hidden);
  assert(HT.includes('x3')&&HT.includes('x0')&&map.lsHudRapido.i.filter(o=>!o.hidden).map(o=>o.anim).join()==='Cinta,KitReparacion','cantidades reales (3 cintas, 0 kits) y su icono'); assert(HT.some(t=>/\[Q\].*\[E\]/.test(t)),'teclas marcadas'); assert(map.lsHudRapido.dib.rects>=3,'casillas');
  Ex.fromJSObject(snapE); G('Perfil').fromJSObject(snapP); G('Partida').getChild('Carga').fromJSObject({}); S.getChild('Aplicable').setNumber(0); hub.lsInvUI.sucio=true; }
// fase 29: migracion del hueco Armadura (partidas viejas): el chaleco pasa al Torso o, si esta ocupado, al alijo
{ const CAR=codeMarked('// Aplica Partida.Carga'), S=G('Partida').getChild('Sistema'), snap=G('Perfil').toJSObject(), P2=()=>G('Perfil').toJSObject();
  const carga=c=>{ G('Partida').getChild('Carga').fromJSObject(c); S.getChild('Aplicable').setNumber(1); S.getChild('VersionLeida').setNumber(3); run(codeMarked('// Perfil v3 por defecto'),hub); run(CAR,hub); };
  const base=Object.assign(JSON.parse(JSON.stringify(snap)),{}); base.Equipo=Lib.equipoDe({}); base.Equipo.Arma1=Lib.nueva('Arma_Pistola',1); base.Alijo=[]; base.Mochila=[]; base.Equipo.Armadura=Lib.nueva('ChalecoPesado',1);
  carga(JSON.parse(JSON.stringify(base))); assert.equal(P2().Equipo.Torso.ItemId,'ChalecoPesado','chaleco viejo -> torso'); assert(!('Armadura' in P2().Equipo),'sin hueco Armadura');
  base.Equipo.Torso=Lib.nueva('ChasisReforzado',1); carga(JSON.parse(JSON.stringify(base)));
  assert.equal(P2().Equipo.Torso.ItemId,'ChasisReforzado'); assert(P2().Alijo.some(e=>e.ItemId==='ChalecoPesado'),'torso ocupado: el chaleco va al alijo, no se pierde');
  G('Perfil').fromJSObject(snap); G('Partida').getChild('Carga').fromJSObject({}); S.getChild('Aplicable').setNumber(0); }
// ---------- Fabricacion (B7 + fase 41): mesa de trabajo con su panel de lista; lista de encargos del NPC ----------
{ const COM=HUB(), snap=G('Perfil').toJSObject(), PF=()=>G('Perfil'), cnt=(c,id)=>Lib.contar(PF().getChild(c),e=>e.ItemId===id), CO=hub.getGame().lsComercio;
  assert.equal(typeof CO.version,'number'); assert.deepEqual(CO.recetas('Taller').sort(),Object.entries(G('DatosGame').getChild('Recetas').toJSObject()).filter(([,r])=>r.Banco==='Taller').map(([k])=>k).sort(),'una sola estacion con todas las recetas');
  { const PF=G('Perfil'), sv=PF.toJSObject(); PF.getChild('Equipo').fromJSObject(Lib.equipoDe({})); PF.getChild('Mochila').fromJSObject([]); PF.getChild('Alijo').fromJSObject([]); PF.getChild('Kit').fromJSObject({Entregas:0,Marca:-1});
    let f=CO.filasKit(); assert.equal(f.length,1); assert(f[0].ok&&/Pistola/i.test(f[0].lineas[0]),'fila de kit lista: '+f[0].lineas[0]); assert.equal(f[0].hacer(),G('DatosGame').getChild('Textos').getChild('Kit').getChild('Hecho').getAsString()); assert.equal(PF.getChild('Equipo').getChild('Arma1').toJSObject().ItemId,'Arma_Pistola');
    f=CO.filasKit(); assert(!f[0].ok&&f[0].lineas[0]===G('DatosGame').getChild('Textos').getChild('Kit').getChild('Tiene').getAsString(),'ya no se ofrece'); assert.equal(PF.getChild('Kit').getChild('Entregas').getAsNumber(),1);
    assert(DLG0.Encargado.Opciones.includes('Kit'),'el Encargado ofrece el kit'); PF.fromJSObject(sv); }
  PF().getChild('Mochila').fromJSObject([]); PF().getChild('Alijo').fromJSObject([]); PF().getChild('Creditos').setNumber(100);
  Lib.meter(PF().getChild('Alijo'),Lib.nueva('Chatarra',5),'Alijo'); Lib.meter(PF().getChild('Alijo'),Lib.nueva('Componentes',2),'Alijo');
  const ofertas=CO.ofertas; CO.ofertas=()=>({}); // primero, sin tiendas
  const mesa=hub.createObject('MesaTrabajo'); mesa.getVariables().get('Id').setString('Taller'); mesa.setPosition(530,400);
  hub.lsAviso=null; hub.lsInteraccion.props=[]; frame(hub,COM,UI); assert(hub.lsInteraccion.props.some(x=>x.includes('Usar')&&x.includes('Mesa de trabajo')),'prompt de la mesa');
  inp('Interactuar',1); frame(hub,COM,UI); frame(hub,COM,UI);
  const U=hub.lsInvUI; assert(U.abierto && U.menu && U.menu.tipo==='fabricar' && !U.tienda && !U.otro,'abre la interfaz de la mesa (no una tienda)');
  const boton=id=>U.botones.find(b=>b.fila&&b.fila.id===id), click=b=>{ hub.inputM.cx=b.x+5; hub.inputM.cy=b.y+5; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI); };
  assert(boton('Rec_Cinta').ok && !boton('Rec_FiltroSellante').ok,'boton activo solo con material'); assert(/Chatarra 5\/2/.test(boton('Rec_Cinta').fila.lineas[0]),'tienes/necesitas: '+boton('Rec_Cinta').fila.lineas[0]);
  assert.deepEqual(U.pestL.map(k=>[k.cat,k.ok]),[['Medicina',true],['Armas',false],['Armaduras',false],['Consumibles',true],['Reparacion',false]],'B1: pestanas por categoria (Orden), las del Taller cerradas'); assert(!boton('Rec_Bateria'),'solo la categoria elegida');
  { const tab=c=>U.pestL.find(k=>k.cat===c); const k=tab('Consumibles'); hub.inputM.cx=k.x+5; hub.inputM.cy=k.y+5; hub.inputM.down=true; frame(hub,COM,UI); assert(boton('Rec_Bateria')&&!boton('Rec_Cinta'),'B1: el clic cambia la lista'); assert(U.objs.some(o=>o.text===Lib.nombre('Bateria')),'B1: y sus textos en el mismo fotograma'); hub.inputM.down=false; frame(hub,COM,UI);
    click(tab('Armas')); assert(U.botones.length===1&&/Requiere: Taller 1/.test(U.botones[0].fila.lineas[0])&&!U.botones[0].ok,'B1: categoria cerrada = motivo'); click(tab('Medicina')); }
  click(boton('Rec_Cinta')); assert.equal(cnt('Mochila','Cinta'),2,'fabrica 2 cintas'); assert.equal(cnt('Alijo','Chatarra'),3,'gasta 2 chatarra'); assert(/Fabricado: Sellador de cinta x2/.test(hub.lsAviso.texto),hub.lsAviso.texto);
  click(boton('Rec_FiltroSellante')); assert.equal(cnt('Mochila','FiltroSellante'),0,'sin material no fabrica'); assert.equal(cnt('Alijo','Chatarra'),3,'ni gasta');
  assert.equal(CO.fabricar('Rec_FiltroSellante'),'Falta'); PF().getChild('Alijo').fromJSObject([]); Lib.meter(PF().getChild('Alijo'),Lib.nueva('Componentes',3),'Alijo');
  assert.equal(CO.fabricar('Rec_FiltroSellante'),'Hecho'); assert.equal(cnt('Mochila','FiltroSellante'),1); assert.equal(PF().getChild('Creditos').getAsNumber(),85,'paga 15 cr'); assert.equal(cnt('Alijo','Componentes'),0);
  // el material de la mochila (botin recien extraido) tambien cuenta
  PF().getChild('Alijo').fromJSObject([]); PF().getChild('Mochila').fromJSObject([]); Lib.meter(PF().getChild('Mochila'),Lib.nueva('Chatarra',2),'Mochila');
  assert.equal(CO.fabricar('Rec_Cinta'),'Hecho'); assert.equal(cnt('Mochila','Cinta'),2,'paga con la chatarra de la mochila'); assert.equal(cnt('Mochila','Chatarra'),0);
  // mochila llena: el resultado va al alijo; si tampoco cabe, no se cobra
  PF().getChild('Mochila').fromJSObject([]); const gr=Lib.grid('Mochila'); for(let k=0;k<gr.w*gr.h;k++) Lib.meter(PF().getChild('Mochila'),Lib.nueva('KitReparacion',1),'Mochila');
  Lib.meter(PF().getChild('Alijo'),Lib.nueva('Componentes',2),'Alijo'); assert.equal(CO.fabricar('Rec_Bateria'),'HechoAlijo'); assert.equal(cnt('Alijo','Bateria'),1,'al alijo');
  { // ADR-132: lo que falta y se vende se compra al fabricar
    CO.ofertas=ofertas; const cr=PF().getChild('Creditos'), M=PF().getChild('Mochila'), A=PF().getChild('Alijo'), f=id=>CO.filasMesa('Taller').find(x=>x.id===id), c0=cr.getAsNumber(), of=CO.ofertas(); ['Chatarra','Componentes','Aceite','Refrigerante','PlacaCircuito','LenteOptica'].forEach(k=>assert(of[k]>0,k+' se vende')); assert(!of.CristalEnergia&&!of.FragmentoAnomalo,'lo mas raro hay que encontrarlo');
    M.fromJSObject([]); A.fromJSObject([]); Lib.meter(A,Lib.nueva('Componentes',1),'Alijo'); const p=15+Math.ceil(of.Componentes*2); cr.setNumber(p-1);
    assert.deepEqual([f('Rec_FiltroSellante').ok,f('Rec_FiltroSellante').boton,CO.fabricar('Rec_FiltroSellante')],[false,'Falta dinero','Falta']); assert.equal(cnt('Alijo','Componentes'),1,'sin dinero no gasta nada');
    cr.setNumber(p); const q=f('Rec_FiltroSellante'); assert(q.ok&&q.boton==='Comprar y fabricar'&&/Componentes 1\/3/.test(q.lineas[0])&&q.lineas[0].includes('/'+p)&&/2 Componentes/.test(q.lineas[1]),JSON.stringify(q)); assert(/Fabricado/.test(q.hacer()));
    assert.deepEqual([cr.getAsNumber(),cnt('Alijo','Componentes'),cnt('Mochila','FiltroSellante')],[0,0,1]); assert(Lib.comprado(M.toJSObject()[0]),'lo hecho con material comprado no se vende hasta extraerlo');
    CO.ofertas=()=>({Componentes:5}); cr.setNumber(500); assert.equal(CO.fabricar('Rec_KitReparacion'),'Falta','si solo se vende una parte, no compra nada'); assert.equal(cr.getAsNumber(),500); cr.setNumber(c0); CO.ofertas=ofertas; }
  // paginas: con pocas filas no hay botones de pagina
  assert(!U.botones.some(b=>b.pagina),'4 recetas caben en una pagina');
  inp('Atras',1); frame(hub,COM,UI); frame(hub,UI); assert(!U.abierto); mesa.deleteFromScene();
  // Encargado: F abre la lista de encargos; Aceptar desde el boton
  const MI=hub.getGame().lsMisiones; G('Perfil').getChild('Misiones').fromJSObject({Activas:{},Hechas:{}});
  const npc=hub.createObject('Vendedor'); npc.getVariables().get('Id').setString('Encargado'); npc.setPosition(530,400);
  hub.lsAviso=null; hub.lsInteraccion.props=[]; frame(hub,COM,UI); inp('Interactuar',1); frame(hub,COM,UI); frame(hub,COM,UI);
  assert(U.abierto && U.menu && U.menu.tipo==='misiones','abre la lista de encargos');
  const fila=id=>U.botones.find(b=>b.fila&&b.fila.id===id);
  assert.equal(fila('Mis_Nivel1').fila.boton,'Bloqueada'); assert(/Permiso del Nivel 1/.test(fila('Mis_Nivel1').fila.lineas[1]),'dice que falta');
  assert.equal(fila('Mis_Limpieza').fila.boton,'Aceptar'); click(fila('Mis_Limpieza')); assert(MI.activas().includes('Mis_Limpieza'),'aceptada con el boton');
  assert.equal(fila('Mis_Limpieza').fila.boton,'En curso'); assert(/Matar Vastago 0\/3/.test(fila('Mis_Limpieza').fila.lineas[0]),'progreso en la fila');
  click(fila('Mis_Chatarra')); Lib.meter(PF().getChild('Alijo'),Lib.nueva('Chatarra',10),'Alijo'); hub.lsInvUI.sucio=true; frame(hub,COM,UI);
  assert.equal(fila('Mis_Chatarra').fila.boton,'Entregar'); const c0=PF().getChild('Creditos').getAsNumber(); click(fila('Mis_Chatarra'));
  assert.equal(PF().getChild('Creditos').getAsNumber(),c0+120,'entrega con el boton'); assert.equal(fila('Mis_Chatarra').fila.boton,'Hecha');
  inp('Atras',1); frame(hub,COM,UI); frame(hub,UI); npc.deleteFromScene();
  G('Perfil').fromJSObject(snap); hub.lsInvUI.sucio=true; }
// doble toque = mover rapido (movil): dos clics seguidos sin mover sobre un objeto de la mochila lo llevan al alijo
{ const COM=HUB(), snap=G('Perfil').toJSObject(), PF=()=>G('Perfil');
  PF().getChild('Mochila').fromJSObject([]); PF().getChild('Alijo').fromJSObject([]); Lib.meter(PF().getChild('Mochila'),Lib.nueva('Chatarra',3),'Mochila');
  hub.lsAviso=null; inp('Inventario',1); frame(hub,UI); frame(hub,UI); const U=hub.lsInvUI; assert(U.abierto);
  const C2=G('DatosGame').getChild('Config').getChild('Inventario').getChild('Celda').getAsNumber(), x=40+5, y=120+2*C2+5;
  const tap=()=>{ hub.inputM.cx=x; hub.inputM.cy=y; hub.inputM.down=true; frame(hub,UI); hub.inputM.down=false; frame(hub,UI); };
  tap(); assert.equal(Lib.contar(PF().getChild('Mochila'),e=>e.ItemId==='Chatarra'),3,'un toque no mueve'); tap();
  assert.equal(Lib.contar(PF().getChild('Alijo'),e=>e.ItemId==='Chatarra'),3,'doble toque: al alijo'); inp('Atras',1); frame(hub,UI); frame(hub,UI);
  G('Perfil').fromJSObject(snap); U.sucio=true; }
// idiomas (lsIdioma): ingles por encima de la base, vuelta al espanol, numeros intactos, indice guardado en ConfigGame
{ const IDI=codeMarked('// lsIdioma'), D=()=>G('DatosGame').toJSObject(); G('ConfigGame').getChild('Idioma').setNumber(0); run(IDI,hub); const L=hub.getGame().lsIdioma, d0=D();
  assert.equal(typeof L.version,'number'); assert.equal(L.actual,'es'); assert.equal(D().Textos.Botones.Atras,'Atrás');
  assert(L.aplicar('en')); assert.equal(G('ConfigGame').getChild('Idioma').getAsNumber(),1,'indice');
  assert.equal(D().Textos.Botones.Atras,'Back'); assert.equal(Lib.nombre('Chatarra'),'Scrap');
  assert.equal(D().Items.Arma_SB24.Nombre,'SB24','sin traduccion = base'); assert.equal(D().Items.Chatarra.Valor,d0.Items.Chatarra.Valor,'numeros intactos');
  assert.equal(D().Misiones.Mis_Nivel1.Objetivos[1].Nombre,'the reinforced crate'); assert.equal(D().Misiones.Mis_Nivel1.Objetivos[1].Id,d0.Misiones.Mis_Nivel1.Objetivos[1].Id);
  run(IDI,hub); assert.equal(L.actual,'en','cada escena reaplica solo si cambia');
  assert.equal(L.aplicar('xx'),false); assert(L.aplicar('es')); assert.deepEqual(D(),d0,'vuelta exacta a la base'); }
// fase 48 (S3, ADR-031): cupos por categoria en el alijo (una sola lista) y migracion segura de las cajas del Santuario
{ const CFG=G('DatosGame').getChild('Config'), PM=G('Perfil').getChild('Mochila'), PA=G('Perfil').getChild('Alijo'), AL=CFG.getChild('Inventario').getChild('Alijo');
  const cnt=ls=>ls.reduce((r,l)=>(l.forEach(e=>r[e.ItemId]=(r[e.ItemId]||0)+e.Cantidad),r),{});
  // secciones (ADR-036): categoria -> seccion; lo de una seccion cerrada va a General; Materiales abierta; General siempre
  const SM=()=>G('Perfil').getChild('Santuario').getChild('Modulos'), its=['Arma_Pistola','CargadorAmpliado','Municion_9mm','KitReparacion','Chatarra','ChalecoLigero','MochilaGrande'];
  assert.deepEqual(its.map(i=>Lib.categoria(i)),['Armas','Armas','Municion','Medicina','Materiales','General','General']);
  assert.deepEqual(its.map(i=>Lib.seccion(i)),['General','General','General','General','Materiales','General','General'],'sin modulos: lo cerrado va a General');
  SM().getChild('Armeria').getChild('Nivel').setNumber(1); assert.equal(Lib.seccion('Arma_Pistola'),'Armas','con su modulo, su seccion'); SM().fromJSObject({});
  assert.deepEqual([Lib.gridAlijo('Armas'),Lib.gridAlijo('Materiales')],[{w:8,h:5},{w:8,h:5}]); assert.deepEqual(Lib.gridAlijo('General'),Lib.grid('Alijo'));
  // meter: cada objeto a su seccion; las mismas coordenadas en secciones distintas no se pisan
  SM().getChild('Armeria').getChild('Nivel').setNumber(1); PA.fromJSObject([]);
  Lib.meter(PA,Lib.nueva('Arma_Pistola',1),'Alijo'); Lib.meter(PA,Lib.nueva('Chatarra',1),'Alijo'); Lib.meter(PA,Lib.nueva('KitReparacion',1),'Alijo');
  assert.deepEqual(PA.toJSObject().map(e=>[e.ItemId,e.Seccion,e.X,e.Y]),[['Arma_Pistola','Armas',0,0],['Chatarra','Materiales',0,0],['KitReparacion','General',0,0]],'tres secciones, tres (0,0)');
  // llenar una seccion no toca las demas
  PA.fromJSObject([]); const resto=Lib.meter(PA,Lib.nueva('Chatarra',99999),'Alijo'); assert(resto>0,'todo lleno'); const cel=s=>PA.toJSObject().filter(e=>e.Seccion===s).length, gG=Lib.gridAlijo('General'); assert.deepEqual([cel('Materiales'),cel('General')],[40,gG.w*gG.h],'primero su seccion y luego General');
  // fase 117: General acepta todo (tambien con la Armeria al maximo); una seccion solo lo suyo; la pestana que se ve manda
  SM().getChild('Armeria').getChild('Nivel').setNumber(2); assert.deepEqual([Lib.acepta('General','Arma_Pistola'),Lib.acepta('Armas','Arma_Pistola'),Lib.acepta('Armas','Chatarra')],[true,true,false]); assert.deepEqual([Lib.secciones('Arma_Pistola','General'),Lib.secciones('Arma_Pistola','Materiales'),Lib.secciones('Arma_Pistola')],[['General','Armas'],['Armas','General'],['Armas','General']]);
  PA.fromJSObject([]); Lib.meter(PA,Lib.nueva('Arma_Pistola',1),'Alijo','General'); assert.equal(PA.toJSObject()[0].Seccion,'General');
  // Ordenar todo: lo de General va a su seccion si cabe (nada se pierde); lo que no cabe se queda en General; una seccion cerrada no recibe
  { const cu=l=>l.reduce((r,e)=>(r[e.ItemId]=(r[e.ItemId]||0)+e.Cantidad,r),{}), pon=l=>{ let y=0; return l.map(([id,n,s])=>{ const e=Lib.nueva(id,n); e.X=0; e.Y=y; e.Seccion=s; y+=Lib.tam(id).h; return e; }); };
    let l=pon([['Arma_Pistola',1,'General'],['Chatarra',5,'General'],['Chatarra',7,'Materiales'],['ChalecoLigero',1,'General'],['Municion_9mm',30,'General']]), o=Lib.ordenarAlijo(l);
    assert.equal(o.movidos,2); assert.deepEqual(cu(o.lista),cu(l)); const se=id=>o.lista.filter(e=>e.ItemId===id).map(e=>e.Seccion+e.Cantidad); assert.deepEqual([se('Arma_Pistola'),se('Chatarra'),se('ChalecoLigero'),se('Municion_9mm')],[['Armas1'],['Materiales12'],['General1'],['General30']]);
    l=pon(Array.from({length:30},()=>['Arma_Rifle',1,'General'])); o=Lib.ordenarAlijo(l); assert(o.movidos>0&&o.movidos<30,'caben '+o.movidos); assert.equal(o.lista.length,30); assert(['General','Armas'].every(s=>{ const g=Lib.gridAlijo(s); return s==='General'||Lib.cabeEn(o.lista.filter(e=>e.Seccion===s),g); })); }
  SM().fromJSObject({}); PA.fromJSObject([]); PM.fromJSObject([]);
  // interfaz: abre en General, que lo guarda todo; una seccion rechaza con aviso lo que no es suyo; en su pestana entra con su Seccion
  if(!hub.lsInvUI.abierto){ inp('Inventario',1); frame(hub,UI); inp('Inventario',0); frame(hub,UI); } assert(hub.lsInvUI.abierto); assert.equal(hub.lsInvUI.cat,'General','abre en General');
  Lib.meter(PM,Lib.nueva('Chatarra',1),'Mochila'); hub.lsInvUI.sucio=true; hub.lsAviso=null; frame(hub,UI);
  const arrastra=(x,y)=>{ mouse(hub,45,205,true); frame(hub,UI); mouse(hub,x,y,true); frame(hub,UI); mouse(hub,x,y,false); frame(hub,UI); };
  arrastra(1205,100); assert.deepEqual(PA.toJSObject().map(e=>[e.ItemId,e.Seccion]),[['Chatarra','General']],'General guarda materiales');
  PA.fromJSObject([]); Lib.meter(PM,Lib.nueva('Cinta',1),'Mochila'); hub.lsInvUI.cat='Materiales'; hub.lsInvUI.sucio=true; frame(hub,UI); arrastra(1205,100); assert.equal(PA.toJSObject().length,0,'Materiales solo guarda lo suyo'); assert(/Va en la seccion/.test(hub.lsAviso.texto)); PM.fromJSObject([]); Lib.meter(PM,Lib.nueva('Chatarra',1),'Mochila');
  hub.lsInvUI.cat='Materiales'; hub.lsInvUI.sucio=true; frame(hub,UI); arrastra(1205,100); assert.deepEqual(PA.toJSObject().map(e=>[e.ItemId,e.Seccion]),[['Chatarra','Materiales']]); assert.equal(PM.toJSObject().length,0);
  // intercambio con un hueco de equipo: el arma que vuelve al alijo va a su seccion (cerrada = General)
  const EQ1=G('Perfil').getChild('Equipo').getChild('Arma1'); PA.fromJSObject([]); PM.fromJSObject([]); hub.lsInvUI.cat='General';
  EQ1.fromJSObject(Lib.nueva('Arma_Pistola',1)); Lib.meter(PA,Lib.nueva('Arma_Rifle',1),'Alijo'); hub.lsInvUI.sucio=true; frame(hub,UI);
  mouse(hub,845,75,true); frame(hub,UI); mouse(hub,60,80,true); frame(hub,UI); mouse(hub,60,80,false); frame(hub,UI);
  assert.equal(EQ1.toJSObject().ItemId,'Arma_Rifle','se intercambia'); assert.deepEqual(PA.toJSObject().map(e=>[e.ItemId,e.Seccion]),[['Arma_Pistola','General']],'vuelve a su seccion'); assert(!EQ1.toJSObject().Seccion,'el hueco de equipo no guarda Seccion');
  EQ1.fromJSObject(Lib.vacio()); PA.fromJSObject([]); PM.fromJSObject([]); hub.lsInvUI.sucio=true; frame(hub,UI);
  // terminal del Santuario (Contenedor Tipo Almacen) = el mismo alijo que Tab, sin crear una caja aparte
  inp('Atras',1); frame(hub,UI); inp('Atras',0); frame(hub,UI); assert(!hub.lsInvUI.abierto,'cerrado'); Lib.meter(PA,Lib.nueva('Chatarra',3),'Alijo');
  hub.lsAviso=null; const term=hub.createObject('Contenedor'); term.getVariables().get('Tipo').setString('Almacen'); term.setPosition(520,400); frame(hub,CONT,UI); inp('Interactuar',1); frame(hub,CONT,UI); inp('Interactuar',0);
  assert(hub.lsInvUI.abierto&&hub.lsInvUI.otroTipo==='Alijo','la terminal abre el alijo'); assert.deepEqual(hub.lsInvUI.otro.toJSObject().map(e=>e.ItemId),['Chatarra'],'mismo contenido que el alijo'); assert(!G('Perfil').getChild('Contenedores').hasChild('Almacen_520_400'),'no crea caja');
  inp('Atras',1); frame(hub,UI); inp('Atras',0); frame(hub,UI); term.deleteFromScene(); PA.fromJSObject([]);
  // migracion de las cajas del Santuario (carga): conteo por ItemId invariante, idempotente, sin cupos, y no vacia las cajas si algo falla
  const CAR=codeMarked('// Aplica Partida.Carga'), S=G('Partida').getChild('Sistema'), snap=G('Perfil').toJSObject(), Pf=()=>G('Perfil').toJSObject();
  const carga=c=>{ G('Partida').getChild('Carga').fromJSObject(c); S.getChild('Aplicable').setNumber(1); S.getChild('VersionLeida').setNumber(3); run(codeMarked('// Perfil v3 por defecto'),hub); run(CAR,hub); };
  const guardado=(extra)=>Object.assign({Posicion:{X:400,Y:400},Equipo:{},Mochila:[],Alijo:[Object.assign(Lib.nueva('Arma_Pistola',1),{X:0,Y:0})],Excedente:[],Creditos:10,Rapido:['','',''],
    Contenedores:{Prueba_1:{Tipo:'Prueba',Contenido:[Object.assign(Lib.nueva('Municion_9mm',20),{X:0,Y:0}),Object.assign(Lib.nueva('KitReparacion',1),{X:1,Y:0})]},Prueba_2:{Tipo:'Prueba',Contenido:[Object.assign(Lib.nueva('Chatarra',5),{X:0,Y:0})]}}},extra||{});
  const g0=guardado(), esperado=cnt([g0.Alijo,g0.Contenedores.Prueba_1.Contenido,g0.Contenedores.Prueba_2.Contenido]); G('Guardado').getChild('Pedir').setNumber(0);
  carga(g0); let P1=Pf(); assert.deepEqual(cnt([P1.Alijo,P1.Excedente]),esperado,'nada se pierde ni se duplica'); assert.equal(P1.Migraciones.CajasSantuario,1); assert.deepEqual([P1.Contenedores.Prueba_1.Contenido,P1.Contenedores.Prueba_2.Contenido],[[],[]],'cajas vacias');
  assert.equal(hub.getVariables().get('Guardado').getChild('Pedir').getAsNumber(),1,'se pide guardar'); assert.deepEqual(P1.Excedente,[]);
  carga(P1); const P2=Pf(); assert.deepEqual(cnt([P2.Alijo,P2.Excedente]),esperado,'idempotente'); assert.equal(P2.Alijo.length,P1.Alijo.length);
  // fase 78: la posicion solo cuenta si venia marcada como guardada (partidas viejas: 0)
  carga(guardado({Posicion:{X:700,Y:800,Guardada:1}})); assert.equal(Pf().Posicion.Guardada,0,'del Santuario anterior: se descarta una vez'); assert.equal(Pf().Migraciones.SantuarioHabitacion,1); carga(guardado({Posicion:{X:700,Y:800,Guardada:1},Migraciones:{SantuarioHabitacion:1}})); assert.deepEqual([Pf().Posicion.X,Pf().Posicion.Y,Pf().Posicion.Guardada],[700,800,1],'posicion guardada se carga'); carga(guardado()); assert.equal(Pf().Posicion.Guardada,0,'partida vieja: sin posicion');
  // con la marca puesta no se vuelve a migrar aunque la caja tenga algo
  const g1=guardado({Migraciones:{CajasSantuario:1}}); carga(g1); assert.equal(Pf().Contenedores.Prueba_1.Contenido.length,2,'con marca: no se toca'); assert.deepEqual(cnt([Pf().Alijo]),cnt([g1.Alijo]));
  // alijo diminuto: lo que no cabe fisicamente va a Excedente (no se pierde)
  const w=AL.getChild('Ancho').getAsNumber(), h=AL.getChild('Alto').getAsNumber(); AL.getChild('Ancho').setNumber(2); AL.getChild('Alto').setNumber(1);
  const g2=guardado({Alijo:[]}); carga(g2); const P3=Pf(); assert.deepEqual(cnt([P3.Alijo,P3.Excedente]),cnt([g2.Contenedores.Prueba_1.Contenido,g2.Contenedores.Prueba_2.Contenido]),'sobrante al excedente'); assert(P3.Excedente.length>0); assert.equal(P3.Migraciones.CajasSantuario,1);
  AL.getChild('Ancho').setNumber(w); AL.getChild('Alto').setNumber(h);
  // si la comprobacion falla (meter pierde objetos) se restaura el alijo, las cajas siguen llenas y no hay marca
  const meter0=Lib.meter; Lib.meter=function(a,e,t,sc){ return meter0.call(Lib,a,Object.assign({},e,{Cantidad:e.Cantidad-1}),t,sc); }; const warn0=console.warn; let avisos=0; console.warn=()=>{avisos++;};
  carga(guardado()); Lib.meter=meter0; console.warn=warn0; const P4=Pf(); assert.equal(P4.Migraciones.CajasSantuario,0,'sin marca'); assert.equal(P4.Contenedores.Prueba_1.Contenido.length,2,'cajas intactas'); assert.equal(P4.Contenedores.Prueba_2.Contenido.length,1); assert(avisos>0); assert.equal(P4.Alijo.length,1,'alijo restaurado');
  carga(guardado()); assert.equal(Pf().Migraciones.CajasSantuario,1,'se reintenta y funciona');
  G('Perfil').fromJSObject(snap); G('Partida').getChild('Sistema').getChild('Aplicable').setNumber(0); }
// fase 46 (S1, ADR-030): lsStats reproduce EXACTAMENTE los valores y la velocidad de antes; capas, resumen y proveedores sin ciclos
{ const STA=SALSTA(), pv=hub.getObjects('Player')[0].getVariables(), PE=G('Perfil').getChild('Equipo'), snap=PE.toJSObject(), M=pv.get('Movimiento'), SP=pv.get('Sprint');
  const poner=(k,id)=>PE.getChild(k).fromJSObject(id?Lib.nueva(id,1):Lib.vacio()); let n=0;
  run(STA,hub); const Rb=hub.getGame().lsRobot, St=hub.getGame().lsStats; assert.equal(typeof Rb.version,'number'); assert.equal(typeof St.version,'number');
  // valores de Config.Jugador.Base = los que tenia el Player antes de S1
  assert.deepEqual([M.getChild('VelocidadBase').getAsNumber(),M.getChild('MultiplicadorSigilo').getAsNumber(),SP.getChild('MultiplicadorSprint').getAsNumber(),SP.getChild('StaminaMaxima').getAsNumber(),SP.getChild('StaminaDrenaje').getAsNumber(),SP.getChild('StaminaRegen').getAsNumber(),SP.getChild('RegenDelay').getAsNumber(),SP.getChild('UmbralRecuperacion').getAsNumber()],[VA,0.5,BASE.FactorCorrer,100,0,20,1.2,25],'S1 conserva los valores (B4: correr fuera de combate no gasta: drenaje 0)');
  ['','ChalecoLigero','ChalecoEstandar','ChalecoPesado','ChasisReforzado'].forEach(t=>['','NucleoLigero'].forEach(a=>['','DisipadorImpacto'].forEach(c=>{
    poner('Torso',t); poner('Acc2',a); poner('Acc1',c); run(STA,hub); const raiz=G('Perfil'), A=Rb.armadura(raiz);
    assert.equal(M.getChild('VelocidadActual').getAsNumber(),VA*((A&&A.def.Velocidad>0?A.def.Velocidad:1)*Rb.modulos(raiz).vel),'velocidad igual que la formula anterior: '+[t,a,c]); n++; })));
  poner('Torso',''); poner('Acc2',''); poner('Acc1','');
  // tratamiento (aun fuera de lsStats)
  pv.get('Curacion').getChild('Usando').setNumber(1); run(STA,hub); assert.equal(M.getChild('VelocidadActual').getAsNumber(),VA*Rb.cfg().FactorMovTratando); pv.get('Curacion').getChild('Usando').setNumber(0);
  // resumen y capas
  poner('Acc2','NucleoLigero'); const r=St.resumen('VelocidadAndar',G('Perfil')); assert.equal(r.Base,VA); assert(Math.abs(r.Mult-1.05)<1e-9&&Math.abs(r.Valor-VA*1.05)<1e-9,'resumen con Nucleo ligero'); assert.equal(St.resumen('EnergiaMax',G('Perfil')).Valor,100);
  // proveedores: puros (no escriben el equipo) y sin ciclos (el de lsRobot no menciona lsStats); una capa nueva llega a las variables
  const antes=JSON.stringify(PE.toJSObject()); St.capas(G('Perfil')); assert.equal(JSON.stringify(PE.toJSObject()),antes,'capas no escribe');
  assert(!/lsStats/.test(Rb.stats.toString()),'lsRobot.stats no llama a lsStats');
  // S4: el Reactor (lsModulos.stats) llega a lsStats y al Player; sin modulos todo sigue igual
  G('Perfil').getChild('Santuario').getChild('Modulos').getChild('Reactor').getChild('Nivel').setNumber(2); run(STA,hub); assert.equal(St.valor('EnergiaMax',G('Perfil')),140); assert.equal(SP.getChild('StaminaMaxima').getAsNumber(),140); assert.equal(St.resumen('EnergiaRegen',G('Perfil')).Suma,8);
  G('Perfil').getChild('Santuario').getChild('Modulos').fromJSObject({}); run(STA,hub); assert.equal(SP.getChild('StaminaMaxima').getAsNumber(),100);
  St.proveedores.push(()=>({Suma:{EnergiaMax:10},Mult:{EnergiaMax:2}})); run(STA,hub); assert.equal(SP.getChild('StaminaMaxima').getAsNumber(),220,'(100+10)x2 llega al Player'); St.proveedores.pop(); run(STA,hub); assert.equal(SP.getChild('StaminaMaxima').getAsNumber(),100);
  PE.fromJSObject(snap); assert(n===20); }
// fase 50 (S5): pestanas del almacen, estacion Taller (modulo) y reparacion de chalecos de pago
{ const COM=HUB(), CO=hub.getGame().lsComercio, PF=()=>G('Perfil'), SM=()=>PF().getChild('Santuario').getChild('Modulos'), cr=()=>PF().getChild('Creditos').getAsNumber(), SAL50=SALSTA();
  assert.equal(typeof CO.version,'number'); PF().getChild('Mochila').fromJSObject([]); PF().getChild('Alijo').fromJSObject([]); PF().getChild('Creditos').setNumber(500); SM().fromJSObject({});
  // una categoria se abre con su modulo (solo la pestana)
  assert.deepEqual(['Armas','Municion','Medicina','Materiales','General'].map(c=>Lib.catAbierta(c)),[false,false,false,true,true]);
  SM().getChild('Armeria').getChild('Nivel').setNumber(1); assert.equal(Lib.catAbierta('Armas'),true,'Armeria 1 abre Armas'); SM().fromJSObject({});
  Lib.meter(PF().getChild('Alijo'),Lib.nueva('Arma_Pistola',1),'Alijo'); Lib.meter(PF().getChild('Alijo'),Lib.nueva('Chatarra',3),'Alijo');
  const term=hub.createObject('Contenedor'); term.getVariables().get('Tipo').setString('Almacen'); term.setPosition(520,400); hub.lsAviso=null; frame(hub,CONT,UI); inp('Interactuar',1); frame(hub,CONT,UI); inp('Interactuar',0); frame(hub,UI);
  const U=hub.lsInvUI, tab=c=>U.pest.find(k=>k.cat===c), click=k=>{ hub.inputM.cx=k.x+3; hub.inputM.cy=k.y+3; hub.inputM.down=true; frame(hub,UI); hub.inputM.down=false; frame(hub,UI); };
  assert.deepEqual(U.pest.map(k=>k.cat),['General','Armas','Municion','Medicina','Materiales'],'una pestana por seccion, General primero'); assert.equal(U.cat,'General','siempre abre en General');
  click(tab('Armas')); assert.equal(U.cat,'General','cerrada: no cambia'); assert(/Requiere: Armeria 1/.test(hub.lsAviso.texto),hub.lsAviso&&hub.lsAviso.texto);
  click(tab('Materiales')); assert.equal(U.cat,'Materiales','abierta: cambia la vista'); { const di=U.objs.map(o=>o.anim); assert(di.includes('Chatarra'),'B3: el mismo clic redibuja la seccion nueva'); assert(!di.includes('Pistola'),'B3: sin dibujos de la seccion vieja'); } assert.equal(PF().getChild('Alijo').toJSObject().length,2,'el contenido no cambia'); assert.deepEqual(PF().getChild('Alijo').toJSObject().map(e=>[e.ItemId,e.Seccion]),[['Arma_Pistola','General'],['Chatarra','Materiales']],'cerrada -> General; Materiales abierta');
  SM().getChild('Armeria').getChild('Nivel').setNumber(1); U.sucio=true; frame(hub,UI); click(tab('Armas')); assert.equal(U.cat,'Armas','con el modulo abre'); assert.equal(PF().getChild('Alijo').toJSObject().filter(e=>e.Seccion==='Armas').length,0,'lo que estaba en General se queda'); click(tab('General')); assert.equal(U.cat,'General');
  inp('Atras',1); frame(hub,UI); inp('Atras',0); frame(hub,UI); term.deleteFromScene(); SM().fromJSObject({}); PF().getChild('Alijo').fromJSObject([]);
  // Taller: bloqueada sin su modulo, con motivo; con el modulo trae sus recetas
  let f=CO.filasMesa('Taller').filter(x=>x.catBloq); assert(f.length===3 && f.every(x=>!x.ok && /Requiere: Taller 1/.test(x.lineas[0])),JSON.stringify(f)); assert(CO.filasMesa('Taller').every(x=>x.cat),'toda fila con categoria');
  assert(CO.filasMesa('Taller').some(x=>x.id==='nadaReparacion')===false,'cerrada: sin fila vacia');
  SM().getChild('Taller').getChild('Nivel').setNumber(1); assert(['Rec_Municion9mm','Rec_ChalecoLigero'].every(i=>CO.filasMesa('Taller').some(x=>x.id===i)));
  // reparacion de pago: equipado, mochila y alijo; precio = puntos que faltan x 0,3; no hay reparacion automatica
  PF().getChild('Equipo').getChild('Torso').fromJSObject(Object.assign(Lib.nueva('ChalecoEstandar',1),{Estado:{Durabilidad:40}}));
  Lib.meter(PF().getChild('Mochila'),Object.assign(Lib.nueva('ChalecoLigero',1),{Estado:{Durabilidad:30}}),'Mochila'); Lib.meter(PF().getChild('Alijo'),Lib.nueva('ChalecoPesado',1),'Alijo');
  run(SAL50,hub); assert.equal(PF().getChild('Equipo').getChild('Torso').getChild('Estado').getChild('Durabilidad').getAsNumber(),40,'el Santuario ya no repara');
  let rep=()=>CO.filasMesa('Taller').filter(x=>/^rep/.test(x.id)); assert.equal(rep().length,2,'el pesado entero no sale'); assert(CO.filasMesa('Taller').some(x=>x.id==='todoRep'),'con dos o mas, reparar todo'); assert(/Reparar .*40\/100/.test(rep()[0].titulo) && /18 /.test(rep()[0].lineas[0]),rep()[0].titulo+rep()[0].lineas[0]);
  assert.equal(rep()[0].hacer(),'Reparado: '+Lib.def('ChalecoEstandar').Nombre); assert.equal(cr(),482,'60 puntos x 0,3'); assert.equal(PF().getChild('Equipo').getChild('Torso').getChild('Estado').getChild('Durabilidad').getAsNumber(),100);
  assert.equal(rep().length,1); rep()[0].hacer(); assert.equal(cr(),473,'30 puntos x 0,3'); assert.equal(PF().getChild('Mochila').toJSObject()[0].Estado.Durabilidad,60); assert.equal(rep().length,0);
  PF().getChild('Equipo').getChild('Torso').getChild('Estado').getChild('Durabilidad').setNumber(10); PF().getChild('Creditos').setNumber(5); const r0=rep()[0]; assert(!r0.ok); assert.equal(r0.hacer(),'Te faltan creditos'); assert.equal(cr(),5,'sin dinero no cobra ni repara');
  PF().getChild('Equipo').getChild('Torso').fromJSObject(Lib.vacio()); PF().getChild('Mochila').fromJSObject([]); PF().getChild('Alijo').fromJSObject([]); SM().fromJSObject({}); PF().getChild('Creditos').setNumber(0); }
// fase 51 (S3c, ADR-036): migracion del alijo a secciones (conteo por ItemId, idempotente, sin perdidas) y carga tolerante
{ const PF=()=>G('Perfil'), Pf=()=>PF().toJSObject(), CAR=codeMarked('// Aplica Partida.Carga'), S=G('Partida').getChild('Sistema'), snap=Pf(), SEC=G('DatosGame').getChild('Config').getChild('Almacen').getChild('Secciones');
  const cnt=ls=>ls.reduce((r,l)=>(l.forEach(e=>r[e.ItemId]=(r[e.ItemId]||0)+e.Cantidad),r),{});
  const carga=c=>{ G('Partida').getChild('Carga').fromJSObject(c); S.getChild('Aplicable').setNumber(1); S.getChild('VersionLeida').setNumber(3); run(codeMarked('// Perfil v3 por defecto'),hub); run(CAR,hub); };
  const at=(id,n,x,y)=>Object.assign(Lib.nueva(id,n),{X:x,Y:y});
  const guardado=(extra)=>Object.assign({Posicion:{X:400,Y:400},Equipo:{},Mochila:[],Excedente:[],Creditos:10,Rapido:['','',''],Migraciones:{CajasSantuario:1},Santuario:{Modulos:{Armeria:{Nivel:1}}},
    Alijo:[at('Arma_Pistola',1,0,0),at('Chatarra',5,1,0),at('Chatarra',3,2,0),at('KitReparacion',1,3,0),at('ChalecoLigero',1,4,0)]},extra||{});
  G('Guardado').getChild('Pedir').setNumber(0); const g0=guardado(), esperado=cnt([g0.Alijo]);
  carga(g0); let P1=Pf(); const sec=id=>P1.Alijo.filter(e=>e.ItemId===id).map(e=>e.Seccion);
  assert.deepEqual(cnt([P1.Alijo,P1.Excedente]),esperado,'nada se pierde ni se duplica'); assert.equal(P1.Migraciones.AlijoSecciones,1,'marca');
  assert.deepEqual([sec('Arma_Pistola'),sec('Chatarra'),sec('KitReparacion'),sec('ChalecoLigero')],[['Armas'],['Materiales'],['General'],['General']],'cada uno a su seccion; lo cerrado se queda en General');
  assert.equal(P1.Alijo.find(e=>e.ItemId==='KitReparacion').X,3,'lo que no se mueve conserva su sitio'); assert.equal(hub.getVariables().get('Guardado').getChild('Pedir').getAsNumber(),1,'se pide guardar');
  carga(P1); const P2=Pf(); assert.deepEqual(P2.Alijo,P1.Alijo,'idempotente: recargar no cambia nada'); assert.deepEqual(cnt([P2.Alijo,P2.Excedente]),esperado);
  // con la marca no se vuelve a migrar aunque haya algo "fuera de sitio"
  const g1=guardado({Migraciones:{CajasSantuario:1,AlijoSecciones:1}}); carga(g1); assert(Pf().Alijo.every(e=>e.Seccion==='General'),'con marca: no se toca');
  // una seccion diminuta: lo que no cabe va a Excedente (no se pierde)
  const w=SEC.getChild('Materiales').getChild('Ancho').getAsNumber(), h=SEC.getChild('Materiales').getChild('Alto').getAsNumber(); SEC.getChild('Materiales').getChild('Ancho').setNumber(1); SEC.getChild('Materiales').getChild('Alto').setNumber(1);
  carga(guardado({Alijo:[at('Chatarra',50,0,0),at('Componentes',50,1,0),at('Cinta',2,2,0)]})); const P3=Pf(); assert.deepEqual(cnt([P3.Alijo]),cnt([[{ItemId:'Chatarra',Cantidad:50},{ItemId:'Componentes',Cantidad:50},{ItemId:'Cinta',Cantidad:2}]]),'lo que no cabe en su seccion se queda en General'); assert.equal(P3.Migraciones.AlijoSecciones,1);
  SEC.getChild('Materiales').getChild('Ancho').setNumber(w); SEC.getChild('Materiales').getChild('Alto').setNumber(h);
  // si la comprobacion falla (meter pierde objetos) se restaura el alijo y no hay marca; se reintenta y funciona
  const meter0=Lib.meter; Lib.meter=function(a,e,t,sc){ return meter0.call(Lib,a,Object.assign({},e,{Cantidad:e.Cantidad-1}),t,sc); }; const warn0=console.warn; let avisos=0; console.warn=()=>{avisos++;};
  carga(guardado()); Lib.meter=meter0; console.warn=warn0; const P4=Pf(); assert.equal(P4.Migraciones.AlijoSecciones,0,'sin marca'); assert(avisos>0); assert(P4.Alijo.every(e=>e.Seccion==='General'),'alijo restaurado');
  carga(guardado()); assert.equal(Pf().Migraciones.AlijoSecciones,1,'se reintenta y funciona');
  // Seccion tolerante: una seccion que ya no existe o basura -> General
  carga(guardado({Migraciones:{CajasSantuario:1,AlijoSecciones:1},Alijo:[Object.assign(at('Cinta',1,0,0),{Seccion:'Fantasma'}),Object.assign(at('Chatarra',1,1,0),{Seccion:'Materiales'}),Object.assign(at('Cinta',1,0,0),{Seccion:'Materiales'})]}));
  assert.deepEqual(Pf().Alijo.map(e=>e.Seccion).sort(),['General','Materiales','Materiales'],'Seccion invalida = General'); assert(Pf().Alijo.length===3,'las mismas coordenadas en secciones distintas no se pisan');
  G('Perfil').fromJSObject(snap); S.getChild('Aplicable').setNumber(0); }
// fix: la carga conserva la durabilidad de los chalecos (si no, se reparaban gratis al recargar)
{ const S=G('Partida').getChild('Sistema'), snap=G('Perfil').toJSObject();
  G('Partida').getChild('Carga').fromJSObject({Posicion:{X:400,Y:400},Equipo:{},Mochila:[Object.assign(Lib.nueva('ChalecoLigero',1),{X:0,Y:0,Estado:{Durabilidad:12}})],Excedente:[],Creditos:1,Rapido:['','',''],Migraciones:{CajasSantuario:1,AlijoSecciones:1},Alijo:[Object.assign(Lib.nueva('ChalecoLigero',1),{X:0,Y:0,Seccion:'General',Estado:{Durabilidad:7}})]});
  S.getChild('Aplicable').setNumber(1); S.getChild('VersionLeida').setNumber(3); run(codeMarked('// Perfil v3 por defecto'),hub); run(codeMarked('// Aplica Partida.Carga'),hub);
  assert.equal(G('Perfil').toJSObject().Mochila[0].Estado.Durabilidad,12,'mochila'); assert.deepEqual(G('Perfil').toJSObject().Robot,{Actual:-1,Estructural:0},'guardado viejo sin Robot = entero'); assert.equal(G('Perfil').toJSObject().Alijo[0].Estado.Durabilidad,7,'alijo');
  G('Perfil').fromJSObject(snap); S.getChild('Aplicable').setNumber(0); }
// fase 52 (S6, ADR-034) + fase 60 (B5): centro de expediciones por conexiones (Config.Expediciones.Salidas + portales), ficha y Partir
{ let MEJ; const COM=HUB(), snap=G('Perfil').toJSObject(), PF=()=>G('Perfil'), MA=hub.getGame().lsExpediciones, est=hub.svars.get('EstadosGame'), SAL=G('DatosGame').getChild('Config').getChild('Expediciones').getChild('Salidas');
  { const Q=G('DatosGame').getChild('Mapas'), d=Q.toJSObject(); Q.fromJSObject({Nivel0:d.Nivel0,Nivel1:d.Nivel1}); SAL.fromJSObject(['Nivel0']); } // este bloque prueba las reglas con dos mapas conocidos; que cada mapa este bien lo miran datos.py y mapa.py
  assert.equal(typeof MA.version,'number'); PF().getChild('Mapas').fromJSObject({}); MEJ=PF().getChild('Progreso').getChild('Mejoras'); MEJ.getChild('Mejora_AccesoNivel1').setNumber(1); PF().getChild('Santuario').getChild('Modulos').fromJSObject({});
  G('DatosGame').getChild('Mapas').getChild('Nivel0').getChild('Jefes').fromJSObject([]);
  assert.deepEqual(MA.rutas(),{Nivel0:{desde:''},Nivel1:{desde:'Nivel0'}},'B5: el Nivel 1 se alcanza por el portal del Nivel 0'); assert(MA.ficha('Nivel0').lineas.some(l=>/Zonas: .*Cocina/.test(l)),'la ficha dice que zonas de botin hay');
  // descubrir (fase 139): al empezar solo el Nivel 0; lo que hay tras su portal asoma sin nombre; llegar lo abre si es Fija; la mision lo abre aunque no lo sea
  const DM=G('DatosGame').getChild('Mapas'), PM=PF().getChild('Mapas'), n1=()=>MA.filas().find(x=>x.id==='Nivel1');
  assert.deepEqual([MA.estado('Nivel0'),MA.estado('Nivel1')],['abierto','']); assert(n1().titulo==='???' && !n1().boton && !n1().hacer && /Nivel 0/.test(n1().lineas[1]),'asoma sin nombre: '+JSON.stringify(n1())); assert(n1().cat==='Estratos' && n1().catNombre==='Estratos  1/2',n1().catNombre);
  { const q=MA.ficha('Nivel1'); assert(q.titulo==='???' && !/Botin|Enemigos/.test(q.lineas.join('|')) && q.lineas.length===3,'la ficha tampoco lo cuenta: '+q.lineas); }
  { const d=DM.toJSObject(); DM.fromJSObject(Object.assign({},d,{Secreto:Object.assign({},d.Nivel1,{Ficha:{},Requiere:[],Fija:0})})); assert.deepEqual(MA.filas().map(x=>x.id),['Nivel0','Nivel1'],'sin portal ni mision no aparece'); MA.descubrir(['Secreto'],2); assert(MA.filas().find(x=>x.id==='Secreto').ok,'con su ubicacion se sale directo'); DM.fromJSObject(d); PM.fromJSObject({}); }
  assert.deepEqual(MA.descubrir(['Nivel1','NoExiste'],1),['Nivel1']); assert.deepEqual(MA.descubrir(['Nivel1'],1),[],'solo una vez'); assert(n1().ok && n1().hacer && n1().catNombre==='Estratos  2/2','es Fija: ya se sale directo');
  DM.getChild('Nivel1').getChild('Fija').setNumber(0); assert.equal(MA.estado('Nivel1'),'visto'); assert.deepEqual(MA.descubrir(['Nivel1'],2),['Nivel1']); assert(n1().ok,'por mision, aunque no sea Fija'); MA.descubrir(['Nivel1'],1); assert.equal(PM.getChild('Nivel1').getAsNumber(),2,'nunca baja'); PM.getChild('Nivel1').setNumber(1); // sigue: conocido, sin Fija
  let f=MA.filas(); assert.deepEqual(f.map(x=>x.id),['Nivel0','Nivel1']);
  const g0=f[0], m0=f[1]; assert(g0.ok && /Peligro 1\/3/.test(g0.titulo) && /Enemigos 12 +Cajas 24 +Salidas 4/.test(g0.lineas[1]),'fila: '+g0.titulo+' | '+g0.lineas[1]);
  assert(!m0.ok && !m0.hacer && m0.boton==='Por portal' && /Se llega desde Nivel 0/.test(m0.lineas[1]),'B5: el Nivel 1 no es destino directo aunque este abierto: '+m0.lineas[1]);
  const fm=MA.ficha('Nivel1'); assert(/Nivel 1 +Peligro 2\/3/.test(fm.titulo) && fm.imagen==='' && fm.sinImagen,'ficha: titulo y marcador de imagen');
  ['Se llega desde Nivel 0','Requiere: .*\\(cumplido\\)','Patrullas: hasta 5 grupos','Enemigos: .*Unidad pesada x1.*\\(\\+6 en zonas\\)','Jefe: Capataz Skorn 40%','Botin: ','Salidas: .*Muelle 5 s','Portales: Nivel 0'].forEach(r=>assert(fm.lineas.some(l=>new RegExp(r).test(l)),'ficha Nivel 1: '+r+' | '+fm.lineas.join(' / ')));
  assert(/Sales desde el Santuario/.test(MA.ficha('Nivel0').lineas[0]));
  // salida configurable por datos: si el Santuario saliera a el Nivel 1, se respetaria su requisito
  DM.getChild('Nivel1').getChild('Fija').setNumber(1);
  SAL.fromJSObject(['Nivel1']); MEJ.getChild('Mejora_AccesoNivel1').setNumber(0); f=MA.filas(); assert.deepEqual(f.map(x=>x.id),['Nivel1','Nivel0']); assert(!f[0].ok && /Requiere/.test(f[0].lineas[1]) && /Bloqueado/.test(f[0].boton),'salida cerrada muestra lo que falta');
  MEJ.getChild('Mejora_AccesoNivel1').setNumber(1); assert(MA.filas()[0].ok,'con la mejora se abre'); SAL.fromJSObject(['Nivel0']); DM.getChild('Nivel1').getChild('Fija').setNumber(0);
  { // fase 192: muchos niveles. Orden dentro de la pestana, filas bajas por paginas, rueda y pestanas en varias lineas
    const d=DM.toJSObject(), CX=G('DatosGame').getChild('Config').getChild('Expediciones').getChild('Categorias'), c0=CX.toJSObject(), p0=PM.toJSObject(), muchos={}, cats=['Estratos','Ciudad','C3','C4','C5','C6']; for(let i=0;i<40;i++) muchos['M'+i]=Object.assign({},d.Nivel0,{Requiere:i%5===0?['Mejora_NoExiste']:[],Fija:i%7===0?0:1,Peligro:3-i%3,Categoria:cats[i%2?0:i%12/2],Ficha:{}});
    DM.fromJSObject(Object.assign({},d,muchos)); CX.fromJSObject(cats); MA.descubrir(Object.keys(muchos),1); const F=MA.filas(), g=x=>x.ok?0:x.boton==='Bloqueado'?1:x.boton==='Por portal'?2:3, pe=x=>DM.getChild(x.id).getChild('Peligro').getAsNumber(); assert.equal(F.length,42);
    F.slice(1).forEach((b,i)=>{ const a=F[i], o=x=>cats.indexOf(x.cat)*1000+g(x)*100+pe(x); assert(o(a)<=o(b),a.id+' antes que '+b.id); });
    const abre=()=>{ hub.lsInvUI.pedir={lista:null,tipo:'',titulo:'E',menu:{tipo:'expediciones',id:''}}; frame(hub,COM,UI); frame(hub,COM,UI); return hub.lsInvUI; }; if(!hub.lsInvUI) frame(hub,COM,UI); const U=abre(), fi=()=>U.botones.filter(b=>b.fila); assert.equal(fi().length,5,'cinco por pagina'); assert(U.pestL.length===6&&U.pestL.some(t=>t.y>U.pestL[0].y)&&U.pestL.every(t=>t.w>=100),'las pestanas que no caben bajan'); assert(U.pestL.every((t,i)=>U.pestL.slice(i+1).every(q=>t.x+t.w<=q.x||q.x+q.w<=t.x||t.y+t.h<=q.y)));
    assert(fi().every((b,i)=>b.h===32&&(!i||b.y>=fi()[i-1].y+40)&&b.y>=U.pestL[5].y+28)); assert(U.objs.some(o=>!o.dead&&/^1\/\d$/.test(o.text)),'dice la pagina'); const a=fi()[0].fila.id; hub.inputM.cx=fi()[0].x-50; hub.inputM.cy=fi()[0].y+5; inp('Rueda',-1); frame(hub,COM,UI); inp('Rueda',0); frame(hub,COM,UI); assert.notEqual(fi()[0].fila.id,a,'la rueda pasa pagina'); inp('Rueda',1); frame(hub,COM,UI); frame(hub,COM,UI); inp('Rueda',0); frame(hub,COM,UI); assert.equal(fi()[0].fila.id,a); hub.inputM.cx=5; inp('Rueda',-1); frame(hub,COM,UI); inp('Rueda',0); frame(hub,COM,UI); assert.equal(fi()[0].fila.id,a,'fuera de la lista no');
    inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); assert(!U.abierto); DM.fromJSObject(d); CX.fromJSObject(c0); PM.fromJSObject(p0); }
  const pl=hub.getObjects('Player')[0], tv=hub.createObject('TV_MapaSelector'); tv.setPosition(pl.getX()+10,pl.getY());
  hub.lsAviso=null; hub.lsInteraccion.props=[]; frame(hub,COM,UI); assert(hub.lsInteraccion.props.some(x=>x.includes('Expediciones')),'prompt de la tele');
  inp('Interactuar',1); frame(hub,COM,UI); frame(hub,COM,UI); inp('Interactuar',0);
  const U=hub.lsInvUI; assert(U.abierto && U.menu && U.menu.tipo==='expediciones','F abre el centro de expediciones');
  assert.equal(U.menu.sel,'Nivel0','B5: elegida la primera'); assert(U.objs.some(o=>/^Nivel 0 +Peligro/.test(o.text)),'ficha pintada');
  const LPy=U.botones.find(x=>x.fila&&x.fila.id==='Nivel1'); hub.inputM.cx=LPy.x-200; hub.inputM.cy=LPy.y+5; hub.inputM.down=true; frame(hub,COM,UI);
  assert.equal(U.menu.sel,'Nivel1','B5: clic en la fila la elige'); assert(U.objs.some(o=>/^Nivel 1 +Peligro 2/.test(o.text)) && U.objs.some(o=>/Capataz Skorn/.test(o.text)),'B5: la ficha cambia en el mismo fotograma'); assert(U.abierto,'elegir no parte');
  hub.inputM.down=false; frame(hub,COM,UI);
  { const ob=codeMarked('// Centro de expediciones (Sis_Objetos'); hub.getGame().lsExpediciones.partirA='X'; run(ob,hub); assert.equal(hub.getGame().lsExpediciones.partirA,'X','fase 90: Sis_Objetos no recrea la libreria cada fotograma (la guarda de version coincide)'); hub.getGame().lsExpediciones.partirA=''; }
  const b=U.botones.find(x=>x.fila&&x.fila.id==='Nivel0'); assert(b && b.ok,'boton Partir del Nivel 0'); assert(!U.botones.find(x=>x.fila&&x.fila.id==='Nivel1').ok,'Nivel1 sin Partir');
  hub.inputM.cx=b.x+5; hub.inputM.cy=b.y+5; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI); frame(hub,COM,UI);
  assert(!U.abierto,'Partir cierra el panel'); assert.equal(est.getChild('Pausa').getAsNumber(),0,'y quita la pausa');
  assert.equal(G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').getAsString(),'Mapa_Nivel0'); assert.equal(hub.svars.get('UI').getChild('Transiciones').getChild('TransicionEstado').getAsNumber(),1); assert.equal(G('Partida').getChild('Actual').getChild('EscenaBase').getAsString(),'Santuario'); assert.equal(MA.partirA,'');
  tv.deleteFromScene(); G('Perfil').fromJSObject(snap); hub.svars.get('UI').getChild('Transiciones').getChild('TransicionEstado').setNumber(0); }
// fase 53 (S2, ADR-035): rodar, estado de combate y capa temporal de lsStats
{ const MOV=codeMarked('// Movimiento (Sis_Jugador_Control'), STA2=codeMarked('// Estadisticas del jugador'), CMB=codeMarked('// Estado de combate (Sis_Enemigos'), COL2=codeMarked('// Enemigos colocados a mano');
  const gm=hub.getGame(), pl=hub.getObjects('Player')[0], pv=pl.getVariables(), R=k=>pv.get('Rodar').getChild(k), I=k=>G('Input').getChild(k), M=k=>pv.get('Movimiento').getChild(k), ST=pv.get('Sprint').getChild('StaminaActual'), est2=hub.svars.get('EstadosGame');
  const snapI=G('Input').toJSObject(); run(MOV,hub); const LM=gm.lsMovimiento; assert.equal(typeof LM.version,'number');
  const CFG=G('DatosGame').getChild('Config').getChild('Jugador').getChild('Rodar'); assert.deepEqual(['Velocidad','Duracion','Coste','Recuperacion','Inmune','CosteFuera'].map(k=>CFG.getChild(k).getAsNumber()),[470,0.22,30,0.8,1,0],'G (fase 68): rodar ~103 px, sin invulnerabilidad'); assert(CFG.getChild('Velocidad').getAsNumber()<=600);
  const reset=()=>{ ['Disparo','Recargar','Arma1','Arma2','Interactuar','InteractuarMantener','Curar','Rapido','Correr','Sigilo','Rodar','Derecha','Izquierda','Arriba','Abajo'].forEach(k=>inp(k,0)); R('Activo').setNumber(0); R('Tiempo').setNumber(0); R('Recuperacion').setNumber(0); ST.setNumber(100); est2.getChild('Muerte').setNumber(0); est2.getChild('Pausa').setNumber(0); pv.get('Curacion').getChild('Usando').setNumber(0); pv.get('Estado').getChild('Actual').setNumber(0); };
  // fase 69: fuera de combate (y en el Santuario) rodar es gratis; en combate cuesta Coste
  reset(); ST.setNumber(5); inp('Derecha',1); inp('Rodar',1); LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),1,'rueda sin energia fuera de combate'); assert.equal(ST.getAsNumber(),5,'gratis fuera de combate');
  const CBa=G('Expedicion').getChild('Combate').getChild('Activo'), cba0=CBa.getAsNumber(); CBa.setNumber(1); reset(); assert.equal(LM.coste(hub,LM.cfg()),0,'Santuario: gratis aunque quede Combate.Activo'); hub.lsExpedicion=true;
  reset(); inp('Derecha',1); inp('Rodar',1); inp('Disparo',1); inp('Correr',1); inp('Sigilo',1); LM.entrada(hub);
  assert.equal(R('Activo').getAsNumber(),1,'empieza a rodar'); assert.equal(ST.getAsNumber(),70,'en combate cuesta 30 de energia'); assert.equal(R('DirX').getAsNumber(),1);
  ['Disparo','Correr','Sigilo'].forEach(k=>assert.equal(I(k).getAsNumber(),0,'rodando se apaga '+k));
  run(MOV,hub); assert.equal(M('VelocidadX').getAsNumber(),470,'velocidad fija mientras rueda'); assert.equal(M('VelocidadY').getAsNumber(),0);
  inp('Rodar',0); for(let i=0;i<10;i++) LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),1,'0,22 s aun no han pasado (10 x 16 ms)'); for(let i=0;i<3;i++) LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),1,'13 x 16 ms < 0,22 s'); for(let i=0;i<2;i++) LM.entrada(hub);
  assert.equal(R('Activo').getAsNumber(),0,'termina a los 0,22 s'); assert(R('Recuperacion').getAsNumber()>0,'recuperacion'); assert(Math.abs(M('VelocidadX').getAsNumber()-470*CFG.getChild('Salida').getAsNumber())<1e-6,'sale con impulso, no se clava (P1.5)');
  R('Recuperacion').setNumber(0.1); inp('Rodar',1); LM.entrada(hub); inp('Rodar',0); for(let i=0;i<7;i++) LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),1,'pulsar 0,1 s antes de tiempo vale'); R('Activo').setNumber(0); R('Recuperacion').setNumber(0.3); inp('Rodar',1); LM.entrada(hub); inp('Rodar',0); for(let i=0;i<25;i++) LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),0,'0,3 s antes, no'); R('Recuperacion').setNumber(0.1); inp('Rodar',1); LM.entrada(hub); est2.getChild('Pausa').setNumber(1); LM.entrada(hub); est2.getChild('Pausa').setNumber(0); inp('Rodar',0); for(let i=0;i<9;i++) LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),0,'la pausa la olvida'); R('Recuperacion').setNumber(0.3);
  inp('Rodar',1); LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),0,'no rueda en recuperacion'); R('Recuperacion').setNumber(0);
  // sin direccion: hacia el raton; sin energia, tratando, muerto o en pausa: no
  reset(); inp('Rodar',1); inp('ApuntarX',pl.getCenterXInScene()); inp('ApuntarY',pl.getCenterYInScene()-100); LM.entrada(hub); assert.equal(R('DirY').getAsNumber(),-1,'quieto rueda hacia donde apunta'); assert(Math.abs(R('DirX').getAsNumber())<1e-9);
  [['energia',()=>ST.setNumber(29)],['tratando',()=>pv.get('Curacion').getChild('Usando').setNumber(1)],['muerto',()=>est2.getChild('Muerte').setNumber(1)],['pausa',()=>est2.getChild('Pausa').setNumber(1)]].forEach(([n,fn])=>{ reset(); fn(); inp('Rodar',1); inp('Derecha',1); LM.entrada(hub); assert.equal(R('Activo').getAsNumber(),0,'no rueda: '+n); });
  // diagonal normalizada
  reset(); inp('Rodar',1); inp('Derecha',1); inp('Abajo',1); LM.entrada(hub); assert(Math.abs(Math.hypot(R('DirX').getAsNumber(),R('DirY').getAsNumber())-1)<1e-9,'diagonal normalizada');
  delete hub.lsExpedicion; CBa.setNumber(cba0); reset();
  // ---- combate ----
  const mpl=map.getObjects('Player')[0], mpv=mpl.getVariables(); map.lsExpedicion=true; run(codeMarked('// Sis_Enemigos'),map);
  const CB=G('Expedicion').getChild('Combate'), cfgC=G('DatosGame').getChild('Config').getChild('Combate'), TS=cfgC.getChild('TiempoSalida').getAsNumber();
  const sk2=map.createObject('Skorn'); sk2.setPosition(mpl.getX()+100,mpl.getY()); sk2.getVariables().get('Estado').getChild('Inicializado').setNumber(1);
  const act=()=>CB.getChild('Activo').getAsNumber(); run(CMB,map); assert.equal(act(),0,'guardia: no es amenaza'); assert.equal(CB.getChild('Amenazas').getAsNumber(),0);
  sk2.getVariables().get('Estado').getChild('Encombate').setNumber(1); run(CMB,map); assert.equal(act(),1,'te persigue: combate'); assert.equal(CB.getChild('Amenazas').getAsNumber(),1);
  sk2.getVariables().get('Estado').getChild('Encombate').setNumber(0); run(CMB,map); assert.equal(act(),1,'aun dentro: TiempoSalida'); assert.equal(CB.getChild('Amenazas').getAsNumber(),0);
  for(let i=0;i<Math.ceil(TS*1000/16)+2;i++) run(CMB,map); assert.equal(act(),0,'sale tras TiempoSalida sin amenazas');
  sk2.getVariables().get('Estado').getChild('Encombate').setNumber(1); sk2.setPosition(mpl.getX()+5000,mpl.getY()); run(CMB,map); assert.equal(act(),0,'fuera de DistMax no cuenta');
  sk2.getVariables().get('Estado').getChild('Encombate').setNumber(0); mpv.get('Vida').getChild('Actual').setNumber(mpv.get('Vida').getChild('Actual').getAsNumber()-5); run(CMB,map); assert.equal(act(),1,'perder integridad entra en combate');
  sk2.deleteFromScene();
  // ---- capa temporal de lsStats: el coste de correr sale de la config segun el combate ----
  const SP=pv.get('Sprint').getChild('StaminaDrenaje'), PV0=pv; hub.lsExpedicion=true; const cc=cfgC.getChild('CosteCorrer').getAsNumber(), cf=cfgC.getChild('CosteCorrerFuera').getAsNumber();
  assert.equal(cc,20); assert.equal(cf,0,'en el Santuario correr no gasta');
  CB.getChild('Activo').setNumber(0); run(STA2,hub); assert.equal(SP.getAsNumber(),20,'en partida cuesta aunque no haya combate (fase 131)');
  CB.getChild('Activo').setNumber(1); run(STA2,hub); assert.equal(SP.getAsNumber(),20,'y en combate, lo mismo');
  G('Expedicion').getChild('Efectos').getChild('Prueba').fromJSObject({Mult:{VelocidadAndar:2},Suma:{}}); run(STA2,hub); assert.equal(pv.get('Movimiento').getChild('VelocidadActual').getAsNumber(),VA*2,'un efecto temporal multiplica la velocidad');
  G('Expedicion').getChild('Efectos').fromJSObject({}); CB.getChild('Activo').setNumber(0); delete hub.lsExpedicion; run(STA2,hub); assert.equal(SP.getAsNumber(),0,'Santuario: correr gratis');
  G('Input').fromJSObject(snapI); mpv.get('Vida').getChild('Actual').setNumber(100); }
// fase 54 (S7): el panel de lista es comun y sale de datos (Config.UI): un proveedor nuevo funciona sin tocar Sis_Inventario
{ const UIc=G('DatosGame').getChild('Config').getChild('UI'), COM=HUB(), gm=hub.getGame();
  assert.deepEqual(Object.keys(UIc.getChild('Paneles').toJSObject()).sort(),['desarmar','equipo','expediciones','fabricar','kit','medico','misiones','modulos','npc']); assert.equal(UIc.getChild('Paneles').getChild('expediciones').getChild('Ficha').getAsString(),'ficha');
  let llamadas=0; gm.lsPrueba={ filas:(id)=>{ llamadas++; return [{id:'a'+id,titulo:'Fila de prueba',lineas:['uno','dos'],boton:'Pulsa',ok:true,hacer:()=>'hecho!'}]; } };
  UIc.getChild('Paneles').getChild('prueba').fromJSObject({Lib:'lsPrueba',Filas:'filas',Vacio:'Fabricar.Vacia',Ayuda:'Inventario.AyudaLista'});
  hub.lsInvUI.pedir={lista:null,tipo:'',titulo:'Prueba',menu:{tipo:'prueba',id:'X'}}; frame(hub,COM,UI); frame(hub,COM,UI);
  const U2=hub.lsInvUI; assert(U2.abierto && U2.menu.tipo==='prueba' && llamadas>0,'abre el panel con el proveedor nuevo'); const b=U2.botones.find(x=>x.fila&&x.fila.id==='aX'); assert(b&&b.ok,'su fila tiene boton');
  hub.lsAviso=null; hub.inputM.cx=b.x+5; hub.inputM.cy=b.y+5; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI); assert(/hecho!/.test(hub.lsAviso.texto),'hacer() se ejecuta y su aviso sale');
  // el tema viene de datos: otro alto de fila cambia la posicion de los botones
  const y0=b.y; U2.sucio=true; UIc.getChild('Lista').getChild('Alto').setNumber(100); frame(hub,COM,UI); frame(hub,COM,UI); const b2=hub.lsInvUI.botones.find(x=>x.fila&&x.fila.id==='aX'); assert.equal(b2.y,y0+16,'Config.UI.Lista.Alto cambia la fila'); UIc.getChild('Lista').getChild('Alto').setNumber(68);
  // tipo desconocido: no se rompe (sin filas)
  gm.lsPrueba=null; U2.sucio=true; frame(hub,COM,UI); inp('Inventario',1); frame(hub,COM,UI); frame(hub,COM,UI); UIc.getChild('Paneles').removeChild('prueba'); }
// fase 62 (bloque A): durabilidad opcional, desgaste de armas y chalecos, rotos sin efecto, suelo, reparacion y panel de estado del equipo
{ const SUP=codeMarked('// Supervivencia en expedicion'), SAL=SALSTA(), Rb=map.getGame().lsRobot, EQv=G('Expedicion').getChild('Equipo'), IT=G('DatosGame').getChild('Items'), pv=map.getObjects('Player')[0].getVariables();
  const snapE=G('Expedicion').toJSObject(), snapP=G('Perfil').toJSObject(), old=Math.random, vida=()=>pv.get('Vida').getChild('Actual').getAsNumber();
  const con=(id,d)=>Object.assign(Lib.nueva(id,1),d===undefined?{}:{Estado:Object.assign(Lib.nueva(id,1).Estado||{},{Durabilidad:d})});
  // umbrales de datos
  assert.equal(Lib.dur(Lib.nueva('Chatarra',1)),null,'sin DurabilidadMax no hay durabilidad'); assert.equal(Lib.dur(con('ChalecoEstandar')).estado,'Bueno','sin dato = llena');
  assert.deepEqual(['ChalecoEstandar',51,50,20,0].slice(1).map(d=>Lib.dur(con('ChalecoEstandar',d)).estado),['Bueno','Danado','Critico','Roto']);
  assert.equal(Lib.dur(con('ChalecoEstandar',0)).color,G('DatosGame').getChild('Config').getChild('Durabilidad').getChild('Colores').getChild('Roto').getAsString());
  // pieza rota: no da nada
  ['Cabeza','Brazos','Torso','Piernas','Acc1','Acc2','Acc3'].forEach(k=>EQv.getChild(k).fromJSObject(Lib.vacio()));
  IT.getChild('BrazosReforzados').getChild('DurabilidadMax').setNumber(50); EQv.getChild('Brazos').fromJSObject(con('BrazosReforzados',10));
  assert.equal(Rb.modulos(G('Expedicion')).bonus,15,'pieza con durabilidad: da su bonus'); EQv.getChild('Brazos').fromJSObject(con('BrazosReforzados',0));
  assert.deepEqual([Rb.modulos(G('Expedicion')).bonus,Rb.modulos(G('Expedicion')).prot],[0,0],'pieza rota: sin efecto'); IT.getChild('BrazosReforzados').removeChild('DurabilidadMax'); EQv.getChild('Brazos').fromJSObject(Lib.vacio());
  // chaleco: solo se desgasta por lo que absorbe el (no por la proteccion de los complementos)
  const golpe=d=>{ Math.random=()=>0.99; pv.get('Dano').getChild('Pendiente').setNumber(d); pv.get('Dano').getChild('Fuente').setString(''); run(SAL,map); run(SUP,map); Math.random=old; run(SAL,map); };
  G('Expedicion').getChild('Robot').fromJSObject({Actual:-1,Estructural:0,Estados:{}}); EQv.getChild('Torso').fromJSObject(con('ChalecoEstandar',100)); EQv.getChild('Acc1').fromJSObject(con('DisipadorImpacto')); run(SAL,map);
  let v0=vida(); golpe(20); assert.equal(Math.round((v0-vida())*100)/100,20*(1-0.35),'protege chaleco + complemento'); assert.equal(E().Equipo.Torso.Estado.Durabilidad,97,'desgaste = 20 x 0,3 (lo del chaleco) x 0,5');
  EQv.getChild('Acc1').fromJSObject(Lib.vacio()); EQv.getChild('Torso').fromJSObject(con('ChalecoEstandar',0)); run(SAL,map); v0=vida(); golpe(20); assert.equal(v0-vida(),20,'chaleco roto: no protege'); assert.equal(E().Equipo.Torso.Estado.Durabilidad,0,'no baja de 0 ni desaparece');
  EQv.getChild('Torso').fromJSObject(Lib.vacio());
  // arma: se desgasta por bala gastada (Items.<Id>.Desgaste), rota no dispara; recargar no desgasta
  const AA=G('Expedicion').getChild('ArmaActual'), sl=map.getObjects('Player')[0].getVariables().get('Armas').getChild('Slots'), pis=con('Arma_Pistola');
  EQv.getChild('Arma1').fromJSObject(pis); sl.getChild('ArmaActual').setNumber(1); frame(map,EXP); const du=()=>Lib.dur(EQv.getChild('Arma1').toJSObject()).dur;
  assert.equal(AA.getChild('Uid').getAsString(),pis.uid); assert.equal(du(),400);
  AA.getChild('Cargador').setNumber(AA.getChild('Cargador').getAsNumber()-3); frame(map,EXP); assert.equal(du(),397,'3 balas = 3 de desgaste');
  AA.getChild('Cargador').setNumber(12); frame(map,EXP); assert.equal(du(),397,'recargar no desgasta');
  EQv.getChild('Arma1').getChild('Estado').getChild('Durabilidad').setNumber(0); map.lsAviso=null; inp('Disparo',1); inp('DisparoSoltar',1); run(EXP,map);
  assert.deepEqual([G('Input').getChild('Disparo').getAsNumber(),G('Input').getChild('DisparoSoltar').getAsNumber()],[0,0],'arma rota: no dispara (auto ni semi)'); assert(/inutilizada/.test(map.lsAviso.texto),'aviso'); inp('Disparo',0);
  // panel "Estado del equipo" (Tab en la expedicion): filas reales, rota en rojo, sin botones
  G('Expedicion').getChild('Estado').setString('EnCurso'); inp('Inventario',1); frame(map,UI); frame(map,UI); const U=map.lsInvUI; assert(U.abierto && U.menu.tipo==='equipo','Tab abre el estado del equipo');
  const fs=Rb.filasEquipo('Expedicion'); assert.equal(fs[0].titulo,'Arma 1: Pistola'); assert(/Durabilidad 0\/400 \(0%\) · INUTILIZADO/.test(fs[0].lineas[0]),fs[0].lineas[0]); assert.equal(fs[0].color,'200;40;40');
  assert(fs.some(f=>f.id==='Mochila'&&/Capacidad/.test(f.lineas[0]+f.lineas[1])),'capacidad de mochila'); assert.equal(U.botones.filter(b=>b.fila).length,0,'sin botones');
  assert(map.getObjects('UI_Inv_Texto').some(t=>/Arma 1: Pistola/.test(t.text)),'se dibuja');
  inp('Inventario',1); frame(map,UI); assert(!U.abierto); frame(map,UI);
  // suelo: recoger conserva la durabilidad
  const pl=map.getObjects('Player')[0]; map.getObjects('ItemRecolectable').forEach(o=>o.deleteFromScene()); const it=map.createObject('ItemRecolectable'); it.setPosition(pl.x+10,pl.y);
  assert.equal(it.getVariables().get('Durabilidad').getAsNumber(),-1,'por defecto sin dato'); it.getVariables().get('ItemId').setString('Arma_Rifle'); it.getVariables().get('Durabilidad').setNumber(123);
  G('Expedicion').getChild('Mochila').fromJSObject([]); inp('ApuntarX',it.getCenterXInScene()); inp('ApuntarY',it.getCenterYInScene()); inp('Tocar',1); frame(map,CONT); inp('Tocar',0);
  const rif=G('Expedicion').getChild('Mochila').toJSObject().find(e=>e.ItemId==='Arma_Rifle'); assert(rif && rif.Estado.Durabilidad===123,'recogido con su durabilidad');
  // reparacion: el arma equipada tambien
  G('Perfil').getChild('Equipo').getChild('Arma1').fromJSObject(con('Arma_Pistola',100)); const rp=hub.getGame().lsComercio.reparables(); const x=rp.find(r=>r.nombre==='Pistola'); assert(x && x.dur===100 && x.max===400,'arma equipada reparable');
  x.poner(); assert.equal(G('Perfil').getChild('Equipo').getChild('Arma1').getChild('Estado').getChild('Durabilidad').getAsNumber(),400);
  G('Expedicion').fromJSObject(snapE); G('Perfil').fromJSObject(snapP); run(SAL,map); }
// fase 63 (bloque B): integridad persistente (extraer no cura, morir = Supervivencia.TrasMuerte), carga y servicio medico
{ const SAL=SALSTA(), PFv=G('Perfil'), snapP=PFv.toJSObject(), CH=G('Partida').getChild('Sistema').getChild('CargaHecha'), ch0=CH.getAsNumber(), EG=G('Expedicion'), snapE=EG.toJSObject();
  const nueva=()=>{ const sc=mkScene('Mapa_Nivel1'); sc.game.lsInv=Lib; sc.game.lsExpediciones=hub.getGame().lsExpediciones; sc.lsInteraccion={rango:()=>200,proponer:()=>{}}; EG.getChild('Estado').setString(''); run(EXP,sc); return sc; };
  // llegar a un mapa lo descubre y lo guarda, una vez; en una previsualizacion suelta no (fase 139)
  { const id=G('Partida').getChild('MapaId'), i0=id.getAsString(), PM=PFv.getChild('Mapas'); id.setString('Nivel1'); PM.fromJSObject({}); CH.setNumber(0); nueva(); assert.deepEqual(PM.toJSObject(),{},'previsualizar no descubre');
    CH.setNumber(1); let q=nueva(); assert.deepEqual(PM.toJSObject(),{Nivel1:1}); assert(/Nivel descubierto: Nivel 1/.test(q.lsAviso.texto),'avisa'); assert.equal(q.svars.get('Guardado').getChild('Pedir').getAsNumber(),1);
    q.svars.get('EstadosGame').getChild('Muerte').setNumber(2); run(EXP,q); assert.deepEqual(PM.toJSObject(),{Nivel1:1},'morir no lo borra'); q=nueva(); assert(!q.lsAviso||!/descubierto/.test(q.lsAviso.texto),'la segunda vez no avisa');
    PM.fromJSObject({}); const t=mkScene('Mapa_Nivel1'); t.game.lsInv=Lib; t.game.lsExpediciones=hub.getGame().lsExpediciones; t.lsInteraccion={rango:()=>200,proponer:()=>{}}; EG.getChild('Estado').setString('EnCurso'); EG.getChild('Mapas').fromJSObject({}); EG.getChild('Transito').setNumber(1); run(EXP,t); assert.deepEqual(PM.toJSObject(),{Nivel1:1},'tambien por un portal'); id.setString(i0); }
  CH.setNumber(1); PFv.getChild('Robot').fromJSObject({Actual:60,Estructural:10}); let sc=nueva();
  assert.deepEqual(EG.getChild('Robot').toJSObject(),{Actual:60,Estructural:10,Estados:{}},'sale con la integridad del perfil');
  EG.getChild('Robot').fromJSObject({Actual:45,Estructural:12,Estados:{SangradoLeve:{Pilas:1,Resto:5,Tick:1}}});
  PFv.getChild('Estadisticas').getChild('MejorBotin').setNumber(0);
  const pe=sc.createObject('PuntoExtraccion'), pl=sc.getObjects('Player')[0]; pe.setPosition(pl.x,pl.y); pe.getVariables().get('Tiempo').setNumber(0.001); run(EXP,sc); run(EXP,sc);
  assert.equal(EG.getChild('Resultado').getChild('Tipo').getAsString(),'Extraido'); assert.deepEqual(PFv.getChild('Robot').toJSObject(),{Actual:45,Estructural:12},'extraer: vuelve con 45, sin curar ni estados');
  // Santuario: salud.js muestra la del perfil (no cura sola)
  run(SAL,hub); const hv=hub.getObjects('Player')[0].getVariables().get('Vida').toJSObject(); assert.deepEqual([hv.Actual,hv.Maxima],[45,88],'Santuario 45/88 (100 - 12 estructural)');
  // morir: regla por datos (hoy entero)
  sc=nueva(); sc.svars.get('EstadosGame').getChild('Muerte').setNumber(2); const lr0=sc.getGame().lsRed, ap=[]; sc.getGame().lsRed=Object.assign({},lr0,{apunta:(l,b)=>ap.push([l,b])}); if(!PFv.getChild('ExpedicionEnCurso').getAsString()) PFv.getChild('ExpedicionEnCurso').setString('x'); run(EXP,sc); sc.getGame().lsRed=lr0; assert.equal(ap.length,1,'al morir se apunta lo que trajiste, una vez'); assert(Array.isArray(ap[0][0])&&ap[0][1].Pilas); assert.deepEqual(PFv.getChild('Robot').toJSObject(),{Actual:-1,Estructural:0},'morir: Supervivencia.TrasMuerte');
  // fase 113: caido (1) no cierra la run y se puede revivir; muerto (2) si
  { sc=nueva(); const mu=sc.svars.get('EstadosGame').getChild('Muerte'), pv=sc.getObjects('Player')[0].getVariables(), RB=G('Expedicion').getChild('Robot'), q=G('DatosGame').getChild('Config').getChild('Muerte').getChild('Revivir').toJSObject(), SU=codeMarked('// Supervivencia en expedicion'); run(SALSTA(),sc);
    RB.fromJSObject({Actual:0,Estructural:0,Estados:{Fuga:{Pilas:1,Resto:9,Tick:1}}}); mu.setNumber(1); run(EXP,sc); assert.equal(G('Expedicion').getChild('Estado').getAsString(),'EnCurso','caido: la run sigue');
    pv.get('Estado').getChild('Revivir').setNumber(1); run(SU,sc); assert.equal(RB.getChild('Actual').getAsNumber(),0,'los eventos lo ponen en pie primero'); mu.setNumber(0); pv.get('Dano').getChild('Pendiente').setNumber(50); run(SU,sc);
    const mx=sc.game.lsRobot.maxima(G('Expedicion'),0); assert.equal(RB.getChild('Actual').getAsNumber(),Math.round(mx*q.Integridad),'revive con parte de su integridad'); assert.deepEqual(RB.getChild('Estados').toJSObject(),{}); assert(sc.lsGracia>q.Inmune-0.1); assert.equal(pv.get('Estado').getChild('Revivir').getAsNumber(),0);
    pv.get('Dano').getChild('Pendiente').setNumber(10); run(SU,sc); assert.equal(RB.getChild('Actual').getAsNumber(),Math.round(mx*q.Integridad),'inmune un momento'); mu.setNumber(2); run(EXP,sc); assert.equal(G('Expedicion').getChild('Resultado').getChild('Tipo').getAsString(),'Muerto'); }
  // medico: estado, parcial, completa, confirmar en dos pasos, sin dinero no cobra
  const CO=hub.getGame().lsComercio, cr=()=>PFv.getChild('Creditos').getAsNumber(), f=id=>CO.filasMedico().find(x=>x.id===id), M=G('DatosGame').getChild('Config').getChild('Medico').toJSObject();
  PFv.getChild('Robot').fromJSObject({Actual:45,Estructural:12}); PFv.getChild('Creditos').setNumber(10); CO.medicoPend=null;
  assert.equal(f('estado').titulo,'Integridad 45/88'); assert(!f('Parcial').ok && f('Parcial').boton==='Te faltan créditos','sin dinero');
  assert.equal(f('Parcial').hacer(),''); assert.equal(f('Parcial').hacer(),'Te faltan créditos'); assert.equal(cr(),10,'no cobra'); assert.equal(PFv.getChild('Robot').getChild('Actual').getAsNumber(),45,'no cura');
  PFv.getChild('Creditos').setNumber(500); assert.equal(f('Parcial').hacer(),'','primer clic: pide confirmar'); assert.equal(f('Parcial').boton,'Confirmar'); assert(f('cancelar'),'fila cancelar');
  f('cancelar').hacer(); assert.equal(f('Parcial').boton,'Reparar','cancelado'); assert.equal(cr(),500);
  f('Parcial').hacer(); assert.equal(f('Parcial').hacer(),'Integridad 70/88'); assert.equal(cr(),500-M.Parcial*M.CreditosPorPunto,'cobra la parcial');
  const pc=CO.opcionMedico('Completa').pago.Precio; assert.equal(pc,18*M.CreditosPorPunto+12*M.CreditosPorEstructural); f('Completa').hacer(); f('Completa').hacer();
  assert.deepEqual(PFv.getChild('Robot').toJSObject(),{Actual:-1,Estructural:0},'completa: entero'); assert.equal(cr(),500-25-pc);
  assert(!f('Parcial').ok && f('Parcial').boton==='-','entero: no hay nada que curar'); f('Parcial').hacer(); assert.equal(cr(),500-25-pc,'no cobra si no hace nada');
  // partida nueva y partidas viejas sin Robot = entero
  assert.deepEqual(Lib.perfilDefecto().Robot,{Actual:-1,Estructural:0},'partida nueva: entero');
  CH.setNumber(ch0); PFv.fromJSObject(snapP); EG.fromJSObject(snapE); run(SAL,hub); }
// fase 64 (bloque C): dialogo comun de NPC por datos: opciones -> servicios existentes (tienda, medico, encargos...), hablar, salir, requisitos
// ---------- Vendedor de mercancia al azar (EST-85 y 86): calidad por lo extraido, categorias, precios, una tanda por extraccion y cada articulo una vez ----------
{ const COM=HUB(); frame(hub,COM); const g=hub.getGame(), CO=g.lsComercio, X=g.lsExpediciones, PF=G('Perfil'), sn=PF.toJSObject(), A=G('DatosGame').getChild('Vendedores').getChild('Ambulante').getChild('Azar').toJSObject(), I=G('DatosGame').getChild('Items').toJSObject(), mr=Math.random; let S=77; Math.random=()=>{ S=(S+0x6D2B79F5)|0; let t=Math.imul(S^S>>>15,1|S); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; };
  const MP=G('DatosGame').getChild('Mapas'), mp0=MP.toJSObject(); MP.fromJSObject({Nivel0:{Ajustes:{RarezaMax:2}},Nivel1:{Ajustes:{RarezaMax:3}},Centro:{Ajustes:{RarezaMax:4}}}); g.lsDatos.limpiar();
  const EX=PF.getChild('Extraidos'); EX.fromJSObject({}); assert.equal(X.ganado(),2); PF.getChild('Mapas').getChild('Centro').setNumber(2); assert.equal(X.ganado(),2,'un mapa abierto no cuenta'); EX.fromJSObject({Nivel1:1,NoExiste:3}); assert.equal(X.ganado(),3); EX.fromJSObject({Nivel0:4,Centro:1}); assert.equal(X.ganado(),4);
  const venta=Math.max(...Object.values(G('DatosGame').getChild('Vendedores').toJSObject()).map(v=>v.FactorCompra||0)), cat={}, cal=[0,0,0], n=1500; let esp=0, tot=0;
  for(const tope of [2,3,4]) for(let k=0;k<n;k++){ const l=CO.sorteaTanda(A,tope), c={}; assert.equal(l.length,A.Articulos); assert.equal(new Set(l.map(q=>q.ItemId)).size,l.length,'nada repetido'); assert(l.filter(q=>q.Especial).length<=1); l.forEach(q=>{ const d=I[q.ItemId], z=A.Categorias.find(w=>w.Tipos.includes(d.Tipo)); c[z.Cat]=(c[z.Cat]||0)+1; cat[z.Cat]=(cat[z.Cat]||0)+1; tot++; esp+=q.Especial; assert.equal(d.Rareza,q.Especial?tope+1:Math.min(tope,d.Rareza),q.ItemId+' pasa del tope'); if(!q.Especial) cal[d.Rareza===tope?0:d.Rareza===tope-1?1:2]++;
    assert(q.Cantidad>=1&&q.Cantidad<=Lib.maxPila(d)); const u=CO.referencia(q.ItemId,A)*q.Cantidad; assert(q.Precio<=Math.ceil(Math.max(u*(1-A.Descuento.Min),d.Valor*A.Suelo*q.Cantidad))&&q.Precio>=Math.floor(u*(1-A.Descuento.Max))-1,'precio '+q.ItemId); assert(q.Precio>=d.Valor*q.Cantidad*venta,'no se revende con ganancia '+q.ItemId); }); assert(Object.values(c).every(w=>w<=A.MaxCategoria)); }
  const pc=o=>Object.keys(o).map(k=>k+' '+Math.round(o[k]*100/tot)+'%').join(', '); console.log('Viajante: '+pc(cat)+'; calidad mejor/anterior/resto '+cal.map(q=>Math.round(q*100/tot)).join('/')+' %; especiales '+(esp*100/tot).toFixed(1)+' %'); assert(cat.Curativos>cat.Equipo&&cat.Equipo>cat.Otros); assert(esp/tot>0.01&&esp/tot<A.Especial+0.01);
  PF.getChild('Tandas').fromJSObject({}); assert(CO.renueva()); const l0=CO.tanda('Ambulante'); assert(!CO.renueva(),'una por extraccion'); assert.deepEqual(CO.tanda('Ambulante'),l0); PF.getChild('Progreso').getChild('Mejoras').getChild('Mejora_Descuento').setNumber(1); const st=CO.stock('Ambulante'); assert.equal(st.length,l0.length,'cabe todo'); st.forEach(e=>assert.equal(e.Tienda.Precio,l0.find(q=>q.ItemId===e.ItemId).Precio,'sin otro descuento'));
  PF.getChild('Creditos').setNumber(1e6); PF.getChild('Mochila').fromJSObject([]); PF.getChild('Alijo').fromJSObject([]); const e=st.find(q=>['material','reparacion'].includes(I[q.ItemId].Tipo)), cl=()=>JSON.parse(JSON.stringify(e)); assert.equal(CO.trato('Ambulante',[cl(),Object.assign(cl(),{uid:'otro'})],[]).motivo,'TratoAgotado'); assert.equal(PF.getChild('Creditos').getAsNumber(),1e6,'no cobra'); assert.equal(PF.getChild('Mochila').toJSObject().length,0);
  assert(CO.trato('Ambulante',[cl()],[]).ok); assert.equal(PF.getChild('Creditos').getAsNumber(),1e6-e.Tienda.Precio); assert(!CO.tanda('Ambulante').some(q=>q.ItemId===e.ItemId),'ya no lo tiene'); assert.equal(CO.stock('Ambulante').length,l0.length-1); assert.equal(PF.getChild('Mochila').toJSObject()[0].Estado.Comprado,1); assert.equal(CO.trato('Ambulante',[cl()],[]).motivo,'TratoAgotado'); assert(!CO.renueva()); PF.getChild('Estadisticas').getChild('Extracciones').add(1); assert(CO.renueva(),'tras extraer, otra'); assert.equal(CO.tanda('Ambulante').length,A.Articulos);
  MP.fromJSObject(mp0); g.lsDatos.limpiar(); Math.random=mr; PF.fromJSObject(sn); }
{ const COM=HUB(), CO=hub.getGame().lsComercio, VE=G('DatosGame').getChild('Vendedores');
  Object.keys(DLG0).forEach(k=>VE.getChild(k).getChild('Dialogo').fromJSObject(DLG0[k]));
  hub.getObjects('Vendedor').slice().forEach(o=>o.deleteFromScene()); hub.getObjects('MesaTrabajo').slice().forEach(o=>o.setPosition(9999,9999)); (hub.getObjects('TV_MapaSelector')||[]).forEach(o=>o.setPosition(9999,9999));
  const pl=hub.getObjects('Player')[0], v=hub.createObject('Vendedor'); v.getVariables().get('Id').setString('Mecanico'); v.setPosition(pl.x+20,pl.y);
  const U=()=>hub.lsInvUI, clic=b=>{ hub.inputM.cx=b.x+5; hub.inputM.cy=b.y+5; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI); };
  const boton=t=>U().botones.find(b=>b.fila&&b.fila.boton===t), hablarCon=()=>{ if(U().abierto){ inp('Inventario',1); frame(hub,COM,UI); } hub.lsAviso=null; hub.lsInteraccion.props=[]; frame(hub,COM,UI); inp('Interactuar',1); frame(hub,COM,UI); frame(hub,COM,UI); };
  hub.lsInteraccion.props=[]; frame(hub,COM,UI); assert(hub.lsInteraccion.props.some(x=>/Hablar con.*Mecanico/.test(x)),'prompt Hablar');
  hablarCon(); assert(U().abierto && U().menu.tipo==='npc' && U().menu.id==='Mecanico','F abre el dialogo');
  assert.deepEqual(U().botones.filter(b=>b.fila).map(b=>b.fila.boton),['Comerciar','Curarme','Reparar','Hablar','Salir'],'opciones del Mecanico por datos');
  const txt=()=>hub.getObjects('UI_Inv_Texto').map(t=>t.text).join('|'); assert(/Vaya abolladuras/.test(txt()),'saludo en la ficha');
  clic(boton('Hablar')); assert(/Extraer no te arregla/.test(txt()),'hablar: respuesta'); clic(boton('Hablar')); assert(/estructural baja/.test(txt()),'siguiente frase');
  clic(boton('Curarme')); frame(hub,COM,UI); frame(hub,COM,UI); assert(U().abierto && U().menu.tipo==='medico','Curarme abre el medico');
  hablarCon(); clic(boton('Comerciar')); frame(hub,COM,UI); frame(hub,COM,UI); assert(U().abierto && U().tienda==='Mecanico','Comerciar abre la tienda (una sola opcion para ver y vender)');
  hablarCon(); clic(boton('Reparar')); frame(hub,COM,UI); frame(hub,COM,UI); assert(U().menu && U().menu.tipo==='fabricar' && U().menu.cat==='Reparacion','Reparar abre la mesa en Reparacion');
  hablarCon(); clic(boton('Salir')); frame(hub,COM,UI); frame(hub,COM,UI); assert(!U().abierto,'Salir cierra'); assert.equal(hub.getObjects('UI_Inv_Texto').length,0,'Salir no deja textos en pantalla'); assert(!U().dib,'ni el dibujo');
  // requisito por opcion y Encargado (encargos)
  VE.getChild('Mecanico').getChild('Dialogo').getChild('Opciones').fromJSObject([{Id:'Reparar',Requiere:['Taller:9']},'Salir']);
  const fs=CO.filasNPC('Mecanico'); assert(!fs[0].ok && /Requiere/.test(fs[0].lineas[0]),'requisito: opcion cerrada con motivo');
  VE.getChild('Mecanico').getChild('Dialogo').fromJSObject(DLG0.Mecanico); v.getVariables().get('Id').setString('Encargado');
  hablarCon(); clic(boton('Encargos')); frame(hub,COM,UI); frame(hub,COM,UI); assert(U().menu && U().menu.tipo==='misiones' && U().menu.id==='Encargado','Encargado: encargos');
  inp('Inventario',1); frame(hub,COM,UI); v.deleteFromScene(); frame(hub,COM,UI); }
// fase 65 (bloque D): saqueo contextual (varios objetivos, rueda, seleccion estable) y recogida con tiempo (sin duplicar ni perder)
{ const RMax=G('DatosGame').getChild('Config').getChild('Saqueo').getChild('Recogida').getChild('Max'); RMax.setNumber(REC0);
  const snapE=G('Expedicion').toJSObject(), pl=map.getObjects('Player')[0], pv=pl.getVariables(), moch=G('Expedicion').getChild('Mochila'), est=map.svars.get('EstadosGame');
  G('Expedicion').getChild('Estado').setString('EnCurso'); est.getChild('Pausa').setNumber(0); est.getChild('Muerte').setNumber(0); map.lsBusqueda=null; map.lsRecogida=null; map.lsAviso=null; inp('ApuntarX',-9999);
  ['Contenedor','Cuerpo','ItemRecolectable','PuntoExtraccion','Portal'].forEach(n=>(map.getObjects(n)||[]).slice().forEach(o=>o.setPosition(9000,9000)));
  const cx=pl.getCenterXInScene(), cy=pl.getCenterYInScene(), suelo=(id,dx)=>{ const o=map.createObject('ItemRecolectable'); o.setPosition(0,0); o.setPosition(cx+dx-o.getCenterXInScene(),cy-o.getCenterYInScene()); o.getVariables().get('ItemId').setString(id); o.getVariables().get('Cantidad').setNumber(1); o.getVariables().get('Recogido').setNumber(0); return o; };
  const caja=map.createObject('Contenedor'); caja.getVariables().get('Tipo').setString('Caja'); caja.getVariables().get('Id').setString('SaqueoTest'); caja.setPosition(0,0); caja.setPosition(cx-14-caja.getCenterXInScene(),cy-caja.getCenterYInScene());
  const a=suelo('Chatarra',6), b=suelo('Arma_Rifle',-4); moch.fromJSObject([]);
  const f=()=>{ map.lsInteraccion.props=[]; frame(map,CONT); }, sel=()=>map.lsSaqueo.sel, prompt=()=>map.lsInteraccion.props.find(x=>/^(Contenedor|Recoger):/.test(x))||'';
  f(); assert.equal(map.lsSaqueo.n,3,'3 objetivos a tu alcance'); assert.equal(sel(),b,'empieza por el mas cercano'); assert(/Rifle\[\/color\] .*suelo.*\/3 · rueda/.test(prompt()),'aviso: nombre, tipo, i/n y rueda: '+prompt());
  b.setPosition(b.x-10,b.y); f(); assert.equal(sel(),b,'histeresis: un poco mas lejos no cambia');
  inp('Rueda',-1); f(); inp('Rueda',0); const s1=sel(); assert.notEqual(s1,b,'la rueda cambia'); const HS=G('DatosGame').getChild('Config').getChild('Saqueo').getChild('Histeresis'), h0=HS.getAsNumber(); HS.setNumber(1); f(); assert.equal(sel(),s1,'se queda (manual) aunque otro este mas cerca'); HS.setNumber(h0);
  inp('Rueda',-1); f(); inp('Rueda',0); inp('Rueda',-1); f(); inp('Rueda',0); assert.equal(sel(),s1===a?caja:(s1===caja?b:a),'recorre en orden fijo y vuelve'); 
  while(sel()!==caja){ inp('Rueda',-1); f(); inp('Rueda',0); } assert(/caja/.test(prompt()),'caja: '+prompt());
  caja.deleteFromScene(); f(); assert(sel()===a||sel()===b,'si desaparece, elige otro valido'); assert.equal(map.lsSaqueo.n,2);
  // recogida con tiempo: entra al terminar, una sola vez
  while(sel()!==b){ inp('Rueda',-1); f(); inp('Rueda',0); } const tR=Lib.tiempoRecogida('Arma_Rifle'); assert(tR>Lib.tiempoRecogida('Chatarra'),'objeto grande/raro tarda mas'); 
  inp('Interactuar',1); f(); assert(map.lsRecogida && map.lsRecogida.o===b,'empieza la recogida'); assert.equal(moch.toJSObject().length,0,'no entra antes de tiempo');
  f(); assert(map.lsInteraccion.props.some(x=>/Recogiendo Rifle \d\.\ds/.test(x)),'cuenta atras');
  for(let i=0;i<Math.ceil(tR*1000/16)+2;i++) f(); assert(!map.lsRecogida,'termina'); assert.equal(moch.toJSObject().filter(e=>e.ItemId==='Arma_Rifle').length,1,'entra una vez'); assert(b.dead,'sale del suelo');
  for(let i=0;i<5;i++) f(); assert.equal(moch.toJSObject().filter(e=>e.ItemId==='Arma_Rifle').length,1,'sin duplicar');
  // cortes: moverse, abrir el inventario, objeto que desaparece (nada se pierde)
  inp('Interactuar',1); f(); assert(map.lsRecogida); pv.get('Movimiento').getChild('EstaMoviendose').setNumber(1); f(); pv.get('Movimiento').getChild('EstaMoviendose').setNumber(0); assert(map.lsRecogida,'andar no corta (Recogida.Andando)'); inp('Disparo',1); f(); inp('Disparo',0); assert(!map.lsRecogida && !a.dead,'disparar corta; sigue en el suelo');
  inp('Interactuar',1); f(); est.getChild('Pausa').setNumber(1); f(); est.getChild('Pausa').setNumber(0); assert(!map.lsRecogida,'abrir el inventario corta');
  inp('Interactuar',1); f(); a.deleteFromScene(); f(); assert(!map.lsRecogida,'objeto desaparecido: corta'); const n0=moch.toJSObject().length;
  // mochila llena: se queda en el suelo con aviso
  const c=suelo('Arma_SKD9',2); while(Lib.meter(moch,Lib.nueva('Arma_Pistola',1),'Mochila')===0); const n1=moch.toJSObject().length; f(); inp('Interactuar',1); f(); for(let i=0;i<120;i++) f();
  assert(!c.dead && moch.toJSObject().length===n1,'no cabe: no se pierde ni entra'); assert(/Mochila llena/.test((map.lsAviso||{}).texto||''),'aviso');
  // tiempo por datos
  G('DatosGame').getChild('Items').getChild('Chatarra').getChild('TiempoRecogida').setNumber(0); assert.equal(Lib.tiempoRecogida('Chatarra'),0,'TiempoRecogida del objeto manda'); G('DatosGame').getChild('Items').getChild('Chatarra').removeChild('TiempoRecogida');
  c.deleteFromScene(); G('Expedicion').fromJSObject(snapE); map.lsAviso=null; map.lsSaqueo=null; }
// fase 66 (bloque E): resumen de expedicion con datos reales (lo que llevabas, botin, lo que vuelve o se pierde, combate, cajas, misiones) y panel al volver una vez
{ const COM=HUB(), PFv=G('Perfil'), snapP=PFv.toJSObject(), CH=G('Partida').getChild('Sistema').getChild('CargaHecha'), ch0=CH.getAsNumber(), EG=G('Expedicion'), snapE=EG.toJSObject(), LM=hub.getGame().lsMisiones, X=hub.getGame().lsExpediciones;
  const nueva=()=>{ const sc=mkScene('Mapa_Nivel1'); sc.game.lsInv=Lib; sc.game.lsMisiones=LM; sc.lsInteraccion={rango:()=>200,proponer:()=>{}}; EG.getChild('Estado').setString(''); run(EXP,sc); return sc; };
  CH.setNumber(1); PFv.getChild('Equipo').fromJSObject(Lib.equipoDe({})); PFv.getChild('Mochila').fromJSObject([]); Lib.meter(PFv.getChild('Mochila'),Lib.nueva('Municion_9mm',30),'Mochila'); Lib.meter(PFv.getChild('Mochila'),Lib.nueva('ChalecoLigero',1),'Mochila');
  PFv.getChild('Misiones').getChild('Activas').fromJSObject({}); assert(LM.aceptar('Mis_Limpieza') && LM.aceptar('Mis_Chatarra'));
  let sc=nueva(); const I=EG.getChild('Inicio').toJSObject(); assert.deepEqual([I.Objetos,I.Valor],[31,30*Lib.def('Municion_9mm').Valor+Lib.def('ChalecoLigero').Valor],'al salir: unidades y valor de lo que llevas');
  assert.equal(EG.getChild('Tiempo').getAsNumber(),0,'cada expedicion empieza de cero'); EG.getChild('Tiempo').setNumber(125.2); // 2:05 jugados (sin pausas: lo suma lsExtraccion.paso)
  { const ch=Lib.nueva('Chatarra',5); ch.Estado.Comprado=1; Lib.meter(EG.getChild('Mochila'),ch,'Mochila'); } EG.getChild('Stats').getChild('Kills').setNumber(4);
  EG.getChild('Mapas').fromJSObject({Nivel1:{Visitado:1,Jefe:'Mision_Evento0_0_0',Muertos:{Mision_Evento0_0_0:1,Skorn_3:1},Cajas:{A:{Buscado:1},B:{Buscado:0}}},Nivel0:{Visitado:0}});
  EG.getChild('Misiones').fromJSObject({Mis_Limpieza:{0:3},Mis_Chatarra:{0:0}});
  PFv.getChild('Estadisticas').getChild('MejorBotin').setNumber(0);
  const pe=sc.createObject('PuntoExtraccion'), pl=sc.getObjects('Player')[0]; pe.setPosition(pl.x,pl.y); pe.getVariables().get('Tiempo').setNumber(0.001); run(EXP,sc); run(EXP,sc);
  assert(PFv.getChild('Mochila').toJSObject().some(e=>e.ItemId==='Chatarra')&&!PFv.getChild('Mochila').toJSObject().some(Lib.comprado),'extraer quita la marca de comprado');
  let R=EG.getChild('Resultado').toJSObject(); assert.equal(R.Tipo,'Extraido');
  assert.deepEqual([R.Inicio,R.Botin,R.Unidades,R.Kills,R.Jefes,R.Cajas,R.Misiones,R.Listas,R.Visto],[31,5,36,4,1,1,1,1,0],'resumen: '+JSON.stringify(R)); assert.deepEqual(R.Mapas,['Nivel1'],'solo mapas visitados'); assert.equal(R.Duracion,125,'lo jugado, sin contar pausas (EST-10)');
  // final de partida (fase 155): se abre una vez, en el mapa; la primera pulsacion termina la cuenta y la segunda vuelve al Santuario
  let T0=1000; const perfOld=globalThis.performance; Object.defineProperty(globalThis,'performance',{value:{now:()=>T0},configurable:true,writable:true});
  const REs=codeMarked('// Final de partida (Sis_Resumen'), son=[], ab=s=>s.lsFinal, txt=s=>ab(s).objs.map(q=>q.o.text), pasa=(s,seg)=>{ T0+=seg*1000; run(REs,s); };
  const listo=s=>{ s.getGame().lsExpediciones=X; s.getGame().lsSonido={tocar:(_,n)=>son.push(n),pide:n=>son.push(n)}; }; listo(sc); { const g=sc.getGame(), c0=g.lsRed, mu=sc.svars.get('EstadosGame').getChild('Muerte'), ti=G('Expedicion').getChild('Resultado').getChild('Tipo'), t0=ti.getAsString(), m0=mu.getAsNumber(); ti.setString('Muerto'); mu.setNumber(3); let v=0; g.lsRed={mirar:()=>{ v++; return true; }}; run(REs,sc); assert(v===1&&!ab(sc),'mirando a un amigo, los resultados esperan (ADR-146)'); ti.setString(t0); mu.setNumber(m0); g.lsRed=c0; } { const g=sc.getGame(), c0=g.lsCine; g.lsCine={activa:()=>true}; run(REs,sc); assert(!ab(sc),'los resultados esperan al cierre de la extraccion'); g.lsCine=c0; let d=0; G('DatosGame').getChild('Cinematicas').getChild('Extraccion').toJSObject().Pasos.forEach(q=>{ if(!q.Junto) d+=q.Duracion||0; }); assert(d>1&&d<2,'cierre de menos de 2 s'); } run(REs,sc); const F=sc.getGame().lsResumen; assert(ab(sc),'se abre al extraer'); assert.equal(EG.getChild('Resultado').getChild('Visto').getAsNumber(),1); assert.equal(sc.tm.scale,0); assert.equal(sc.svars.get('EstadosGame').getChild('UIAbierta').getAsNumber(),1);
  const K=F.cuentas(R); assert.equal(K.total,R.BotinValor,'ganado = botin nuevo'); assert.equal(K.botin.n,5); assert.equal(K.equipo.n,31); assert.equal(K.botin.v+K.equipo.v+K.caja.v,R.Valor,'todo cuadra con lo que llevas'); assert.equal(K.mejor.ItemId,'Chatarra');
  assert.equal(R.Record,1); assert.equal(PFv.getChild('Estadisticas').getChild('MejorBotin').getAsNumber(),R.BotinValor); assert(/^Saliste de Nivel 1 tras 2:05\. Lo mejor que te llevas es .+ x5, \d+ cr\. Misiones listas para entregar: 1/.test(F.historia(R)),F.historia(R));
  assert(ab(sc).objs.every(q=>!/undefined|NaN|\{/.test(q.o.text)),txt(sc).join('|')); const UT=()=>sc.svars.get('UI').getChild('Transiciones').getChild('TransicionEstado').getAsNumber(); assert.equal(UT(),0);
  pasa(sc,1); inp('MenuAceptar',1); pasa(sc,0.01); assert.equal(UT(),0,'termina la cuenta'); inp('MenuAceptar',0); pasa(sc,0.01); assert.equal(ab(sc).txt,'+'+R.BotinValor+' cr'); assert(son.includes('CuentaFin')); assert.equal(UT(),0); inp('MenuAceptar',1); pasa(sc,0.01); assert.equal(UT(),1,'continua'); inp('MenuAceptar',0); assert.equal(G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').getAsString(),G('Partida').getChild('Actual').getChild('EscenaBase').getAsString()); assert.equal(sc.tm.scale,1);
  sc.svars.get('UI').getChild('Transiciones').getChild('TransicionEstado').setNumber(0); G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').setString('');
  listo(hub); hub.lsFinal=null; run(REs,hub); assert(!ab(hub),'en el Santuario no se repite');
  // abandonar: sale al llegar al Santuario y Continuar solo la cierra
  { const u=hub.svars.get('EstadosGame').getChild('UIAbierta'); u.setNumber(0); EG.getChild('Resultado').fromJSObject(Object.assign({},R,{Tipo:'Abandonado',Visto:0})); run(REs,sc); hub.lsTransicion=false; run(REs,hub); assert(ab(hub),'abandonar: al llegar'); assert.equal(F.cuentas(EG.getChild('Resultado').toJSObject()).total,-R.Valor); pasa(hub,30); inp('MenuAceptar',1); pasa(hub,0.01); inp('MenuAceptar',0); assert.equal(u.getAsNumber(),1); run(REs,hub); assert.equal(u.getAsNumber(),0); assert(!ab(hub)); assert.equal(hub.getObjects('UI_Inv_Icono').length,0); hub.getGame().lsSonido=undefined; }
  // morir: lo llevado se pierde y el progreso de misiones tambien
  PFv.getChild('Mochila').fromJSObject([]); Lib.meter(PFv.getChild('Mochila'),Lib.nueva('Chatarra',2),'Mochila'); sc=nueva(); EG.getChild('Misiones').fromJSObject({Mis_Limpieza:{0:3}}); // completa, pero al morir no cuenta como lista
  sc.svars.get('EstadosGame').getChild('Muerte').setNumber(2); run(EXP,sc); sc.svars.get('EstadosGame').getChild('Muerte').setNumber(0); R=EG.getChild('Resultado').toJSObject();
  assert.deepEqual([R.Tipo,R.Inicio,R.Botin,R.Unidades,R.Kills,R.Jefes,R.Misiones,R.Listas],['Muerto',2,0,2,0,0,1,0],'muerte: '+JSON.stringify(R));
  R.Causa='Skorn'; assert(/^Skorn te derribó en Nivel 1 a los \d+:\d\d\. Pierdes \d+ cr en total; lo que más duele es /.test(F.historia(R)),F.historia(R)); listo(sc); run(REs,sc); assert(!ab(sc),'espera a que acabe la animacion de muerte'); sc.svars.get('EstadosGame').getChild('Muerte').setNumber(3); run(REs,sc); assert(ab(sc)); assert(F.cuentas(R).total<0);
  pasa(sc,30); inp('MenuAceptar',1); pasa(sc,0.01); inp('MenuAceptar',0); assert.equal(sc.svars.get('EstadosGame').getChild('Muerte').getAsNumber(),4); assert.equal(G('ConfigGame').getChild('Transicion').getChild('Tipo').getAsString(),'Senal'); G('ConfigGame').getChild('Transicion').getChild('Tipo').setString(''); G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').setString('');
  Object.defineProperty(globalThis,'performance',{value:perfOld,configurable:true,writable:true});
  // la caja fuerte: lo nuevo de dentro cuenta al extraer y se salva al morir
  { const l=[{ItemId:'Chatarra',Cantidad:3,Valor:30,Nuevo:1,Caja:1},{ItemId:'Cinta',Cantidad:1,Valor:8,Nuevo:1,Caja:0},{ItemId:'Cinta',Cantidad:1,Valor:8,Nuevo:0,Caja:0}]; assert.equal(F.cuentas({Tipo:'Extraido',Lista:l}).total,38); assert.equal(F.cuentas({Tipo:'Muerto',Lista:l}).total,-16); assert.deepEqual(F.reparte([25,0,3],10,4),[3,0,1]); assert.deepEqual(F.reparte([90,90,90],10,4),[2,1,1]); }
  CH.setNumber(ch0); PFv.fromJSObject(snapP); EG.fromJSObject(snapE); }
// fase 67 (bloque F): textos largos envueltos y cortados con "…" dentro de su caja (filas, botones, ficha, ficha flotante), sin reducir la letra
{ const UIc=G('DatosGame').getChild('Config').getChild('UI'), COM=HUB(), gm=hub.getGame(), largo=n=>Array.from({length:n},(_,i)=>'palabra'+i).join(' ');
  gm.lsPrueba={ filas:()=>[{id:'a',titulo:largo(30),lineas:[largo(40),largo(40)],boton:'Te faltan muchísimos créditos',ok:true,hacer:()=>''},{id:'b',titulo:'Corta',lineas:['uno',''],ok:false}],
    ficha:()=>({titulo:largo(20),lado:[largo(60)],lineas:[largo(80),largo(80)],imagen:'',sinImagen:'-'}) };
  UIc.getChild('Paneles').getChild('prueba').fromJSObject({Lib:'lsPrueba',Filas:'filas',Vacio:'Fabricar.Vacia',Ayuda:'Inventario.AyudaLista',Ficha:'ficha'});
  if(hub.lsInvUI&&hub.lsInvUI.abierto){ inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); }
  hub.lsInvUI.pedir={lista:null,tipo:'',titulo:'Prueba',menu:{tipo:'prueba',id:'X'}}; frame(hub,COM,UI); frame(hub,COM,UI);
  const U=hub.lsInvUI, T=()=>U.objs.filter(o=>o.name==='UI_Inv_Texto'&&!o.dead), b=U.botones.find(x=>x.fila&&x.fila.id==='a'); assert(U.abierto&&b);
  const dentro=(o,x0,y0,x1,y1)=>o.x>=x0-1&&o.y>=y0-1&&o.x+o.getWidth()<=x1+1&&o.y+o.getHeight()<=y1+1;
  const fila=T().filter(o=>/palabra/.test(o.text)&&o.y>=b.y+b.h/2-34&&o.y<b.y+b.h/2+34&&o.x<b.x); assert(fila.length>=2,'textos de la fila');
  fila.forEach(o=>assert(dentro(o,b.x-1000,b.y+b.h/2-34,b.x,b.y+b.h/2+34),'fila: no pisa el boton ni sale de la fila: '+o.text.slice(0,30)+' '+o.x+','+o.y+' '+o.getWidth()+'x'+o.getHeight()));
  assert(fila.some(o=>/\.\.\.$/.test(o.text)),'lo que no cabe acaba en ...'); assert(fila.every(o=>o.tam>=12),'no se reduce la letra');
  const bt=T().find(o=>/créditos|Te faltan/.test(o.text)); assert(bt&&bt.align==='center'&&dentro(bt,b.x,b.y,b.x+b.w,b.y+b.h),'texto del boton dentro del boton');
  const fi=T().filter(o=>/palabra/.test(o.text)&&o.y>b.y+b.h+20); assert(fi.length>=3,'ficha con textos');
  assert(fi.every(o=>o.wrap),'ficha envuelta'); assert(fi.some(o=>o.lineasTxt().length>1),'varias lineas');
  // sin solaparse: cada texto de la ficha empieza debajo del anterior de su columna
  const col=fi.filter(o=>o.x===Math.min(...fi.map(q=>q.x))).sort((a,b2)=>a.y-b2.y); for(let i=1;i<col.length;i++) assert(col[i].y>=col[i-1].y+col[i-1].getHeight(),'ficha: sin solapes');
  // ficha flotante: ancho fijo por datos, alto adaptable
  assert(U.tip.wrap && U.tip.ww===UIc.getChild('Texto').getChild('AnchoTip').getAsNumber(),'tooltip envuelto a Config.UI.Texto.AnchoTip');
  inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); gm.lsPrueba=null; UIc.getChild('Paneles').removeChild('prueba'); }
// fase 89: Ordenar (junta pilas, por categoria; null si no cabria) y botones Ordenar / Tomar todo del inventario
{ const COM=HUB(), U=()=>hub.lsInvUI, PM=G('Perfil').getChild('Mochila'), PE=G('Perfil').getChild('Equipo'), snapP=G('Perfil').toJSObject();
  const n=(l,id)=>l.filter(e=>e.ItemId===id), it=(id,c,x,y)=>Object.assign(Lib.nueva(id,c),{X:x,Y:y});
  const o=Lib.ordenar([it('Chatarra',5,3,2),it('Cinta',1,1,1),it('Chatarra',7,0,0),it('Arma_Pistola',1,2,0)],{w:4,h:3});
  assert(o && n(o,'Chatarra').length===1 && n(o,'Chatarra')[0].Cantidad===12,'junta las pilas'); const pi=n(o,'Arma_Pistola')[0]; assert(pi.X===0&&pi.Y===0,'armas primero');
  assert.equal(Lib.ordenar([it('Arma_SKD9',1,0,0)],{w:4,h:3}),null,'no cabria: null');
  PE.fromJSObject(Lib.equipoDe({})); PM.fromJSObject([it('Chatarra',5,3,2),it('Chatarra',7,0,0),it('Arma_Pistola',1,1,1)]); hub.lsAviso=null;
  const clic=(x,y)=>{ hub.inputM.cx=x; hub.inputM.cy=y; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI); };
  inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); assert(U().abierto,'Tab abre');
  const bO=U().botInv.find(b=>b.k==='Ordenar'&&b.p.tipo==='Mochila'); assert(bO && U().botInv.some(b=>b.k==='Ordenar'&&b.p.tipo==='Alijo'),'Ordenar en mochila y almacen'); assert(!U().botInv.some(b=>b.k==='TomarTodo'),'el almacen no tiene Tomar todo');
  clic(bO.x+5,bO.y+5); const m=PM.toJSObject(); assert(n(m,'Chatarra').length===1 && n(m,'Chatarra')[0].Cantidad===12 && n(m,'Arma_Pistola')[0].X===0,'mochila ordenada: '+JSON.stringify(m.map(e=>[e.ItemId,e.X,e.Y,e.Cantidad])));
  assert(hub.getObjects('UI_Inv_Texto').some(t=>/^Ordenar( \[|$)/.test(t.text)),'texto del boton');
  // atajos (fase 225): R ordena la mochila, Q guarda todo, E equipa lo que señalas, un numero lo enlaza; X no tira nada en el Santuario
  { const T=o=>{ hub.lsTeclasInv=o; frame(hub,COM,UI); hub.lsTeclasInv={}; frame(hub,COM,UI); }, eqA=()=>PE.toJSObject(); PM.fromJSObject([it('Chatarra',5,3,2),it('Arma_Pistola',1,1,1)]); U().sucio=true; hub.inputM.cx=5; hub.inputM.cy=5; T({Ordenar:true}); assert.equal(n(PM.toJSObject(),'Arma_Pistola')[0].X,0,'R ordena');
    const mp=[45,205]; hub.inputM.cx=mp[0]; hub.inputM.cy=mp[1]; T({Soltar:true}); assert.equal(PM.toJSObject().length,2); T({Usar:true}); assert(['Arma1','Arma2'].some(h=>eqA()[h].ItemId==='Arma_Pistola'),'E equipa'); assert.equal(PM.toJSObject().length,1); PE.fromJSObject(Lib.equipoDe({}));
    const rp=G('Perfil').getChild('Rapido').toJSObject(); PM.fromJSObject([it('Cinta',1,0,0)]); T({Ranura:3}); assert.equal(Lib.rapidoSlots()[2],'Cinta','3 lo enlaza'); G('Perfil').getChild('Rapido').fromJSObject(rp); const al=G('Perfil').getChild('Alijo'), na=al.toJSObject().filter(e=>e.ItemId==='Cinta').reduce((q,e)=>q+e.Cantidad,0); T({Todo:true}); assert.equal(PM.toJSObject().length,0,'Q guarda todo'); assert.equal(al.toJSObject().filter(e=>e.ItemId==='Cinta').reduce((q,e)=>q+e.Cantidad,0),na+1); }
  inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); assert(!U().abierto);
  // Tomar todo: lo descubierto pasa a la mochila; lo que se busca aun se queda
  let caja=[it('Cinta',2,0,0),it('Chatarra',3,1,0),Object.assign(it('Componentes',1,2,0),{Busqueda:{Resto:1,Total:1}})]; const CV={toJSObject:()=>JSON.parse(JSON.stringify(caja)),fromJSObject:l=>{caja=l;}};
  PM.fromJSObject([]); hub.lsInvUI.pedir={lista:CV,tipo:{w:6,h:4},titulo:'Caja'}; frame(hub,COM,UI); frame(hub,COM,UI); assert(U().abierto && U().otro===CV,'abre la caja');
  const bT=U().botInv.find(b=>b.k==='TomarTodo'); assert(bT,'boton Tomar todo'); clic(bT.x+5,bT.y+5);
  assert(n(PM.toJSObject(),'Cinta').length && n(PM.toJSObject(),'Chatarra')[0].Cantidad===3,'tomado'); assert.deepEqual(caja.map(e=>e.ItemId),['Componentes'],'lo oculto se queda');
  inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); G('Perfil').fromJSObject(snapP); hub.lsAviso=null; }
// fase 199: arrastrar balas a un arma la carga (en las manos o guardada); lo que sobra, no va o no cabe vuelve a su sitio
{ const ahora0=performance.now.bind(performance), U199=()=>hub.lsInvUI; let reloj=ahora0(); performance.now=()=>reloj; const COM=HUB(), PF=G('Perfil'), PM=PF.getChild('Mochila'), PE=PF.getChild('Equipo'), snapP=PF.toJSObject(), tx=G('DatosGame').getChild('Textos').getChild('Inventario'), gr=Lib.grid('Mochila');
  const it=(id,c,x,y,est)=>{ const e=Object.assign(Lib.nueva(id,c),{X:x,Y:y}); Object.assign(e.Estado,est); return e; }, bala=(Lib.def('Arma_Rifle'),G('DatosGame').getChild('Armas').getChild('Rifle').getChild('Calibre').getAsString());
  const cap=Lib.statsArma(it('Arma_Rifle',1,0,0),null).CapacidadCargador, otra=Object.keys(G('DatosGame').getChild('Items').toJSObject()).find(k=>k.startsWith('Municion_')&&Lib.cabenBalas(it('Arma_Rifle',1,0,0,{Cargador:0}),it(k,1,0,0),null)<0);
  const buena=Object.keys(G('DatosGame').getChild('Items').toJSObject()).find(k=>Lib.cabenBalas(it('Arma_Rifle',1,0,0,{Cargador:0}),it(k,1,0,0),null)===1); assert(bala&&buena&&otra,'calibres del ejemplo');
  const raton=(x,y,d)=>{ hub.inputM.cx=x; hub.inputM.cy=y; hub.inputM.down=d; frame(hub,COM,UI); }, tab=()=>{ inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); };
  const px=40, py=120+2*C, suelta=(x,y,a,b)=>{ hub.lsAviso=null; raton(x,y,false); raton(x,y,true); raton(a,b,true); raton(a,b,false); if(U199().carga){ const n0=JSON.stringify(PM.toJSObject()); reloj+=60; raton(a,b,false); assert(U199().carga&&JSON.stringify(PM.toJSObject())===n0,'cargar un arma tarda'); for(let i=0;i<80&&U199().carga;i++){ reloj+=100; frame(hub,COM,UI); } assert(!U199().carga,'termina'); } };
  const mun=k=>PM.toJSObject().filter(e=>e.ItemId===k).reduce((n,e)=>n+e.Cantidad,0), carga=()=>PE.getChild('Arma1').toJSObject().Estado.Cargador;
  const monta=(c1,c2)=>{ PE.fromJSObject(Lib.equipoDe({})); PE.getChild('Arma1').fromJSObject(it('Arma_Rifle',1,0,0,{Cargador:c1})); PM.fromJSObject([it(buena,10,0,0),it(otra,5,1,0),it('Arma_Rifle',1,0,1,{Cargador:c2})]); tab(); assert(hub.lsInvUI.abierto,'inventario'); };
  monta(cap-4,0); assert(gr.h>=3);
  suelta(px+5,py+5,60,90); assert.deepEqual([carga(),mun(buena)],[cap,6],'arma en las manos: entran 4 y vuelven 6');
  suelta(px+5,py+5,60,90); assert.deepEqual([carga(),mun(buena)],[cap,6],'llena: no gasta'); assert(hub.getObjects('UI_Inv_Texto').some(t=>t.text===tx.getChild('ArmaLlena').getAsString())||JSON.stringify(hub.lsAviso||'').includes(tx.getChild('ArmaLlena').getAsString()),'lo dice');
  suelta(px+C+5,py+5,px+5,py+C+5); const enM=()=>PM.toJSObject().find(e=>e.ItemId==='Arma_Rifle').Estado; assert.deepEqual([enM().Cargador,mun(otra)],[0,5],'otro calibre: no entra ni se pierde');
  suelta(px+5,py+5,px+5,py+C+5); assert.deepEqual([enM().Cargador,mun(buena)],[Math.min(6,cap),Math.max(0,6-cap)],'arma guardada en la misma mochila'); tab();
  monta(0,0); PM.getChild(0).getChild('Estado').getChild('Kit').setNumber(1); hub.lsInvUI.sucio=true; suelta(px+5,py+5,60,90); assert.equal(PE.getChild('Arma1').toJSObject().Estado.BalasKit,Math.min(10,cap),'las balas del kit siguen marcadas'); tab();
  monta(0,0); raton(px+5,py+5,false); raton(px+5,py+5,true); raton(60,90,true); raton(60,90,false); assert(U199().carga); reloj+=500; raton(px+5,py+5,true); raton(px+5,py+5,true); assert(!U199().carga,'coger las balas corta la carga'); raton(px+5,py+5,false); reloj+=1e4; frame(hub,COM,UI); assert.deepEqual([carga(),mun(buena)],[0,10],'y no se pierde nada'); tab();
  monta(0,0); raton(px+5,py+5,false); raton(px+5,py+5,true); raton(60,90,true); raton(60,90,false); assert(U199().carga); tab(); assert(!U199().carga,'cerrar la corta'); assert.deepEqual([carga(),mun(buena)],[0,10]);
  performance.now=ahora0; PF.fromJSObject(snapP); hub.lsAviso=null; }
// fase 92 (J1): reglas de accion (Config.Jugador.Acciones, lsMovimiento v4)
{ const MOV=codeMarked('// Movimiento (Sis_Jugador_Control'); run(MOV,map); const LM=map.getGame().lsMovimiento; assert.equal(typeof LM.version,'number');
  assert(codeMarked('// Reglas de accion y rodar'),'entrada() al final de Sis_Input');
  const pv=map.getObjects('Player')[0].getVariables(), est=map.svars.get('EstadosGame'), snapI=G('Input').toJSObject(), AA=G('Expedicion').getChild('ArmaActual'), snapA=AA.toJSObject(), exp0=map.lsExpedicion;
  const RO=pv.get('Rodar').getChild('Activo'), CU=pv.get('Curacion').getChild('Usando'), RE=pv.get('Armas').getChild('Recarga').getChild('Recargando'), I=k=>G('Input').getChild(k).getAsNumber();
  const limpio=()=>{ RO.setNumber(0); pv.get('Rodar').getChild('Tiempo').setNumber(0.2); CU.setNumber(0); RE.setNumber(0); pv.get('Rodar').getChild('Recuperacion').setNumber(0); pv.get('Sprint').getChild('StaminaActual').setNumber(100); est.getChild('Muerte').setNumber(0); est.getChild('Pausa').setNumber(0); pv.get('Estado').getChild('Actual').setNumber(0); ['Disparo','DisparoSoltar','Recargar','Curar','Rodar','Derecha','Izquierda','Arriba','Abajo'].forEach(k=>inp(k,0)); AA.getChild('Cargador').setNumber(5); };
  const R=G('DatosGame').getChild('Config').getChild('Jugador').getChild('Acciones').toJSObject(); assert.deepEqual(Object.keys(R).sort(),['Apuntar','Dano','Disparar','Lanzar','Recargar','Rodar','Tratar']);
  [['Libre',()=>{},{Rodar:1,Disparar:1,Recargar:1,Tratar:1}],['Rodar',()=>RO.setNumber(1),{Disparar:0,Recargar:0,Tratar:0}],['Tratar',()=>CU.setNumber(1),{Rodar:0,Disparar:1,Recargar:0}],
   ['Recargar',()=>RE.setNumber(1),{Rodar:1,Disparar:0,Tratar:0}],['Muerto',()=>pv.get('Estado').getChild('Actual').setNumber(3),{Rodar:0,Disparar:0,Recargar:0,Tratar:0}],['Muerto',()=>est.getChild('Muerte').setNumber(1),{Rodar:0,Tratar:0}]]
   .forEach(([a,fn,exp])=>{ limpio(); fn(); assert.equal(LM.accion(map),a); Object.keys(exp).forEach(k=>assert.equal(LM.puede(map,k),!!exp[k],a+': puede '+k)); });
  limpio(); RE.setNumber(1); inp('Rodar',1); inp('Derecha',1); LM.entrada(map); assert.equal(RO.getAsNumber(),1,'rueda recargando'); assert.equal(RE.getAsNumber(),0,'rodar cancela la recarga');
  limpio(); CU.setNumber(1); inp('Rodar',1); inp('Derecha',1); LM.entrada(map); assert.equal(RO.getAsNumber(),0,'tratando no se rueda'); assert.equal(CU.getAsNumber(),1);
  limpio(); CU.setNumber(1); inp('Disparo',1); LM.entrada(map); assert.equal(CU.getAsNumber(),0,'disparar cancela el tratamiento'); assert.equal(I('Disparo'),1,'y dispara');
  limpio(); RE.setNumber(1); inp('Disparo',1); inp('DisparoSoltar',1); inp('Curar',1); LM.entrada(map); assert.deepEqual([I('Disparo'),I('DisparoSoltar'),I('Curar')],[0,0,0],'recargando: ni disparo ni tratamiento'); assert.equal(RE.getAsNumber(),1);
  limpio(); CU.setNumber(1); inp('Recargar',1); LM.entrada(map); assert.equal(I('Recargar'),0,'tratando no se recarga'); assert.equal(CU.getAsNumber(),1);
  limpio(); RO.setNumber(1); inp('Disparo',1); inp('Recargar',1); inp('Curar',1); LM.entrada(map); assert.deepEqual([I('Disparo'),I('Recargar'),I('Curar')],[0,0,0],'rodando: nada');
  limpio(); pv.get('Estado').getChild('Actual').setNumber(3); inp('Disparo',1); inp('Recargar',1); LM.entrada(map); assert.deepEqual([I('Disparo'),I('Recargar')],[0,0],'muerto: nada');
  // conflicto: no se esconde
  limpio(); const c0=LM.conflictos, w=console.warn; let avisos=0; console.warn=()=>avisos++; CU.setNumber(1); RE.setNumber(1); assert.equal(LM.accion(map),'Conflicto'); LM.accion(map); assert.equal(LM.conflictos,c0+1,'se cuenta una vez'); assert.equal(avisos,1,'aviso en consola');
  assert(!LM.puede(map,'Disparar') && !LM.puede(map,'Rodar'),'en conflicto no empieza nada'); console.warn=w;
  limpio(); assert.equal(LM.accion(map),'Libre');
  // dano: corta segun Acciones.Dano.Cancela
  limpio(); CU.setNumber(1); RE.setNumber(0); assert.deepEqual(LM.cancela(map,'Dano'),['Tratar']); assert.equal(CU.getAsNumber(),0); assert.equal(pv.get('Curacion').getChild('Uid').getAsString(),'');
  // recarga automatica por las mismas reglas
  map.lsExpedicion=true; limpio(); AA.getChild('Cargador').setNumber(0); AA.getChild('Reserva').setNumber(5); LM.entrada(map); assert.equal(I('Recargar'),1,'cargador vacio: pide recargar');
  limpio(); AA.getChild('Cargador').setNumber(0); AA.getChild('Reserva').setNumber(5); CU.setNumber(1); LM.entrada(map); assert.equal(I('Recargar'),0,'tratando: la automatica espera');
  limpio(); AA.getChild('Cargador').setNumber(0); AA.getChild('Reserva').setNumber(0); LM.entrada(map); assert.equal(I('Recargar'),0,'sin reserva no');
  limpio(); AA.fromJSObject(snapA); G('Input').fromJSObject(snapI); map.lsExpedicion=exp0; }
// fase 93 (J2): el dano corta recarga y tratamiento, reinicia la espera de energia y Config.Jugador.Gracia
{ const SUP=codeMarked('// Supervivencia en expedicion'), SAL=SALSTA(), pv=map.getObjects('Player')[0].getVariables(), old=Math.random, snapE=G('Expedicion').toJSObject();
  const J=G('DatosGame').getChild('Config').getChild('Jugador'), GR=J.getChild('Gracia'), vida=()=>pv.get('Vida').getChild('Actual').getAsNumber(), F=()=>pv.get('Dano').getChild('Fuente').getAsString();
  assert.equal(GR.getAsNumber(),0,'Gracia desactivada por defecto'); assert.deepEqual(J.getChild('Acciones').getChild('Dano').getChild('Cancela').toJSObject().sort(),['Recargar','Tratar']);
  const RB=G('Expedicion').getChild('Robot'); RB.fromJSObject({Actual:100,Estructural:0,Estados:{}}); run(SAL,map);
  const golpe=d=>{ Math.random=()=>0.99; pv.get('Dano').getChild('Pendiente').setNumber(d); pv.get('Dano').getChild('Fuente').setString('Skorn'); run(SUP,map); Math.random=old; run(SAL,map); };
  const nada=()=>{ pv.get('Dano').getChild('Fuente').setString(''); run(SUP,map); run(SAL,map); };
  map.lsGracia=0; map.timersReset=[]; const RE=pv.get('Armas').getChild('Recarga').getChild('Recargando'); RE.setNumber(1);
  golpe(10); assert.equal(RE.getAsNumber(),0,'el golpe corta la recarga'); assert.deepEqual(map.timersReset,['RegenStamina'],'y reinicia la espera de energia'); assert.equal(vida(),90);
  golpe(10); assert.equal(vida(),80,'Gracia 0: el siguiente golpe entra como antes'); assert.equal(F(),'Skorn','y avisa');
  // gracia
  GR.setNumber(0.5); map.lsGracia=0; RB.getChild('Actual').setNumber(100); run(SAL,map); map.timersReset=[];
  golpe(10); assert.equal(vida(),90,'primer golpe entra'); golpe(10); assert.equal(vida(),90,'dentro de la gracia no entra'); assert.equal(F(),'','ni avisa'); assert.equal(map.timersReset.length,1,'ni reinicia la energia');
  for(let i=0;i<20;i++) golpe(10); assert.equal(vida(),90,'golpes seguidos no alargan ni entran (21 x 16 ms < 0,5 s... la marca es del primero)');
  for(let i=0;i<12;i++) golpe(10); assert.equal(vida(),80,'pasada la gracia del primero (0,5 s) entra uno, aunque llovieran golpes'); 
  golpe(10); assert.equal(vida(),80,'y abre otra gracia');
  // los ticks de estado no miran la gracia ni reinician la energia
  map.lsGracia=0; G('Expedicion').getChild('Estado').setString('EnCurso'); RB.fromJSObject({Actual:60,Estructural:0,Estados:{SangradoLeve:{Pilas:1,Resto:40,Tick:0.01}}}); run(SAL,map); map.timersReset=[]; nada(); assert(vida()<60,'el tick quita'); assert.equal(map.timersReset.length,0,'el tick no reinicia la energia');
  GR.setNumber(0); map.lsGracia=0; G('Expedicion').fromJSObject(snapE); pv.get('Dano').getChild('Fuente').setString(''); RE.setNumber(0); run(SAL,map); }
// fase 94: linea libre de muros compartida (lsEnemigos despejado; la usan la IA y las explosiones)
{ run(codeMarked('// Sis_Enemigos: libreria'),map); const E=map.getGame().lsEnemigos; assert.equal(typeof E.version,'number');
  const mu=map.createObject('Colisiones'); mu.muro=[5000,5010];
  assert(E.despejado(map,4900,100,4990,100,8),'sin muro en medio'); assert(!E.despejado(map,4900,100,5100,100,8),'el muro tapa'); assert(E.despejado(map,5100,100,5200,100),'paso por defecto');
  mu.deleteFromScene(); }
// fase 242: muros por tiles. Un muro (8-12) corta; una mesa (13) no; lo colgado de un muro solo desde el sur; una explosion se recorta y cada una dice cuanto pasa
{ run(codeMarked('// Niveles por tiles'),map); run(codeMarked('// Explosivos (Sis_Armas'),map); const g=map.getGame(), N=g.lsNivel, E=g.lsEnemigos, X=g.lsExplosivos, e0=map.lsNivelEstado, P0=g.lsPuertas, T=[]; for(let y=0;y<12;y++){ T.push(Array(20).fill(-1)); T[y][10]=9; } T[5][4]=13; T[8].fill(9); // columna 10 y fila 8, muros; mesa en (4,5)
  map.lsNivelEstado={listo:true,tiles:T,x:0,y:0,tema:{SinSombra:[13,14,29]}}; g.lsPuertas=null; const en=(x,y)=>{ const o=map.createObject('Contenedor'); o.setPosition(x,y); const c={getCenterXInScene:()=>x,getCenterYInScene:()=>y}; o.deleteFromScene(); return c; };
  assert.deepEqual([N.muro(map,300,80,360,80),N.muro(map,300,80,200,80),N.muro(map,110,176,180,176)],[true,false,false],'muro, libre y mesa'); assert.deepEqual([E.despejado(map,300,80,360,80),E.despejado(map,110,176,180,176)],[false,false],'para una explosion tapan los dos');
  assert(!N.alMano(map,310,100,en(362,100)),'al otro lado'); assert(N.alMano(map,310,100,en(290,110))); const bot=en(100,284); assert(N.alMano(map,100,310,bot),'de pared, por delante'); assert(!N.alMano(map,100,235,bot),'de pared, por detras');
  map.lsBucleE={}; assert(N.muro(map,300+640,80-384,360+640,80-384),'en la copia de un mapa sin fin'); delete map.lsBucleE;
  g.lsPuertas={corta:(s,a,b,c,d)=>Math.min(a,c)<=200&&Math.max(a,c)>=200}; assert(N.muro(map,180,80,220,80)&&!N.alMano(map,180,80,en(220,80)),'una puerta cerrada'); g.lsPuertas=null;
  const z=N.alcance(map,290,100,110); assert(z.every(q=>q[0]<=336&&Math.hypot(q[0]-290,q[1]-100)<=111)&&z.some(q=>q[0]<190),'recortada solo por el muro');
  const F=G('DatosGame').getChild('Explosiones').toJSObject(); assert.deepEqual([X.pasa(map,F.Fragmentacion,300,80,360,80),X.pasa(map,F.Fragmentacion,300,80,250,80)],[0,1]); assert(Math.abs(X.pasa(map,F.Pulso,300,80,360,80)-0.4)<1e-9,'el pulso pasa en parte');
  const pl=map.getObjects('Player')[0], x0=pl.x, y0=pl.y, D=pl.getVariables().get('Dano').getChild('Pendiente'), d0=D.getAsNumber(), f0=pl.getVariables().get('Dano').getChild('Fuente').getAsString(); pl.setPosition(360,80); D.setNumber(0); X.explotar(map,300,80,'FragmentacionRobot','Vastago'); assert.equal(D.getAsNumber(),0,'granada enemiga tras un muro: nada'); pl.setPosition(270,80); X.explotar(map,300,80,'FragmentacionRobot','Vastago'); assert(D.getAsNumber()>0);
  { const GO=codeMarked('// Un golpe no atraviesa'), h=map.createObject('HitboxEnemys'), nv=g.lsNav, w={getVariables:()=>new Map([['Identificacion',new V({c:{IDPropio:7}},'c')]]),getCenterXInScene:()=>300,getCenterYInScene:()=>80}; g.lsNav={todos:[{e:w}]}; h.getVariables().get('PropietarioID').setNumber(7); const ta=()=>h.getVariables().get('Tapado').getAsNumber(); pl.setPosition(345,80); run(GO,map); assert.equal(ta(),1,'golpe a traves de un muro'); pl.setPosition(270,80); run(GO,map); assert.equal(ta(),0); g.lsNav=nv; h.deleteFromScene(); }
  pl.setPosition(x0,y0); D.setNumber(d0); pl.getVariables().get('Dano').getChild('Fuente').setString(f0); map.lsNivelEstado=e0; g.lsPuertas=P0; map.getObjects('Explosion').slice().forEach(o=>o.deleteFromScene()); map.lsFxLista=[]; }
// fase 95: granadas y explosiones (lsExplosivos): area con caida, muros, ciclo de vida, uso rapido y reglas
{ const EX=codeMarked('// Explosivos (Sis_Armas'), SUP=codeMarked('// Supervivencia en expedicion'), SAL=SALSTA();
  const VXE=codeMarked('// Efectos visuales (Sis_Objetos'), durE=G('DatosGame').getChild('VFX').getChild('Explosion').getChild('Duracion').getAsNumber();
  run(codeMarked('// Sis_Enemigos: libreria'),map); run(codeMarked('// Movimiento (Sis_Jugador_Control'),map); run(VXE,map); run(EX,map); const X=map.getGame().lsExplosivos; assert.equal(typeof X.version,'number');
  const exp0=map.lsExpedicion, snapE=G('Expedicion').toJSObject(), snapR=G('Perfil').getChild('Rapido').toJSObject(), snapI=G('Input').toJSObject(); map.lsExpedicion=true;
  const pl=map.getObjects('Player')[0], pv=pl.getVariables(), px0=pl.x, py0=pl.y, XD=G('DatosGame').getChild('Explosiones').getChild('Fragmentacion'), D=XD.toJSObject();
  const PD=()=>pv.get('Dano').getChild('Pendiente').getAsNumber();
  const mk=(x,y)=>{ const e=map.createObject('Skorn'); e.setPosition(x,y); const v=e.getVariables(); v.get('Estado').getChild('Inicializado').setNumber(1); v.get('Estado').getChild('Muriendo').setNumber(0); v.get('Dano').getChild('Pendiente').setNumber(0); return e; };
  const dp=e=>e.getVariables().get('Dano').getChild('Pendiente').getAsNumber(), ox=9000, oy=500;
  pl.setPosition(ox+40,oy); pv.get('Dano').getChild('Pendiente').setNumber(0);
  const c=mk(ox,oy), b=mk(ox+D.Radio/2,oy), f=mk(ox+D.Radio+20,oy), m=mk(ox,oy+60), mu=map.createObject('Colisiones'); mu.muro=[ox,ox];
  const n=X.explotar(map,ox,oy,'Fragmentacion');
  assert.equal(dp(c),D.Dano,'centro: Dano'); assert.equal(dp(b),Math.round(D.Dano-(D.Dano-D.DanoMin)/2),'mitad del radio: caida lineal'); assert.equal(dp(f),0,'fuera del radio: nada');
  assert.equal(dp(m),0,'tras un muro: nada'); assert.equal(n,3,'cuenta los tocados'); assert.equal(c.getVariables().get('Dano').getChild('Tipo').getAsString(),D.TipoDano);
  assert.equal(PD(),Math.round(D.Dano-(D.Dano-D.DanoMin)*40/D.Radio),'la suya tambien le hiere'); pv.get('Dano').getChild('Pendiente').setNumber(0); assert.equal(map.getObjects('Explosion').length,1,'visual creado'); assert(pv.get('Armas').getChild('Temblor').getAsNumber()>=G('DatosGame').getChild('VFX').getChild(D.VFX).getChild('Temblor').getAsNumber(),'temblor');
  XD.getChild('Jugador').setNumber(0); X.explotar(map,ox,oy,'Fragmentacion'); assert.equal(PD(),0,'Jugador 0: no le hiere'); assert.equal(pv.get('Dano').getChild('Fuente').getAsString(),'Explosion'); XD.getChild('Jugador').setNumber(D.Jugador);
  { const D2=c.getVariables().get('Dano'), v0=dp(c); X.explotar(map,ox,oy,'FragmentacionRobot','Skorn',''); const FR=G('DatosGame').getChild('Explosiones').getChild('FragmentacionRobot').toJSObject(); assert.equal(dp(c)-v0,FR.Dano,'la de un robot hiere a los suyos'); assert.equal(D2.getChild('Tipo').getAsString(),'Rival','y no cuenta como tuya'); assert(PD()>0,'y a ti');
    pv.get('Dano').getChild('Pendiente').setNumber(0); X.explotar(map,ox,oy,'GolpeCapataz','Skorn',''); assert.equal(dp(c)-v0,FR.Dano,'un golpe con el cuerpo, no (Propios 0)'); assert(PD()>0); pv.get('Dano').getChild('Pendiente').setNumber(0); X.explotar(map,ox,oy,'FragmentacionRobot','Skorn','',true); assert.equal(dp(c)-v0,FR.Dano,'la de otra pantalla solo hiere al jugador'); assert(PD()>0); D2.getChild('Pendiente').setNumber(v0); D2.getChild('Tipo').setString('Normal'); } pv.get('Dano').getChild('Pendiente').setNumber(0); pv.get('Dano').getChild('Fuente').setString('');
  [c,b,f,m].forEach(e=>e.getVariables().get('Estado').getChild('Muriendo').setNumber(1)); X.explotar(map,ox,oy,'Fragmentacion'); assert.equal(dp(c),D.Dano*2,'muriendo: no suma mas'); pv.get('Dano').getChild('Pendiente').setNumber(0);
  for(let i=0;i<Math.ceil(durE/0.016)+2;i++) run(VXE,map); assert.equal(map.getObjects('Explosion').length,0,'el visual se borra a su Duracion');
  [c,b,f,m,mu].forEach(e=>e.deleteFromScene());
  // lanzar con E desde el uso rapido
  const XM=G('Expedicion').getChild('Mochila'); G('Expedicion').getChild('Estado').setString('EnCurso'); XM.fromJSObject([]); Lib.meter(XM,Lib.nueva('Granada',2),'Mochila');
  assert(Lib.rapidoAsignar(0,'Granada'),'la granada va al uso rapido'); G('Expedicion').getChild('Rapido').fromJSObject({Sel:0});
  const cuenta=()=>Lib.rapidoCantidad(XM,'Granada'), Li=G('DatosGame').getChild('Items').getChild('Granada').getChild('Lanzar').toJSObject();
  pv.get('Armas').getChild('Recarga').getChild('Recargando').setNumber(1); inp('Curar',1); run(SUP,map); inp('Curar',0); assert.equal(cuenta(),2,'recargando: no se lanza ni se gasta'); assert.equal((map.lsArrojados||[]).length,0); pv.get('Armas').getChild('Recarga').getChild('Recargando').setNumber(0);
  inp('ApuntarX',pl.x+5000); inp('ApuntarY',pl.y); inp('Curar',1); run(SUP,map); inp('Curar',0); assert.equal(cuenta(),1,'E lanza y gasta una'); assert.equal(map.lsArrojados.length,1); const g0=map.getObjects('Arrojadizo')[0], x0=g0.x;
  for(let i=0;i<Math.floor(Li.Mecha/0.016)-1;i++) run(EX,map); assert.equal(map.getObjects('Arrojadizo').length,1,'aun no explota'); assert(Math.abs(g0.x-x0-Li.Alcance)<1,'no pasa de Alcance: '+(g0.x-x0)); assert(g0.getAngle()!==0,'gira en vuelo');
  for(let i=0;i<3;i++) run(EX,map); assert.equal(map.getObjects('Arrojadizo').length,0,'explota a los Mecha s y se borra'); assert.equal(map.lsArrojados.length,0); assert.equal(map.getObjects('Explosion').length,1);
  // pausa: quieto; muro: se para
  inp('ApuntarX',pl.x+5000); inp('Curar',1); run(SUP,map); inp('Curar',0); const g1=map.getObjects('Arrojadizo')[0], m2=map.createObject('Colisiones'); m2.muro=[g1.x+40,g1.x+60];
  const P=map.svars.get('EstadosGame').getChild('Pausa'); P.setNumber(1); const xp=g1.x; for(let i=0;i<10;i++) run(EX,map); assert.equal(g1.x,xp,'en pausa no se mueve'); P.setNumber(0);
  for(let i=0;i<30;i++) run(EX,map); assert(g1.x<m2.muro[0],'el muro la para'); m2.deleteFromScene(); for(let i=0;i<120;i++) run(EX,map); assert.equal(map.getObjects('Arrojadizo').length,0);
  for(let i=0;i<60;i++) run(VXE,map); assert.equal(map.getObjects('Explosion').length,0,'limpio');
  // fase 96: bala con explosion (Bala.ExplosionPropia -> lsExplosivos.proyectil): una sola vez, retrocede si llego dentro de un muro, el muro sigue tapando lo de detras
  { const BD=G('DatosGame').getChild('Explosiones').getChild('BalaExplosiva').toJSObject(), mkE=x=>{ const e=map.createObject('Skorn'), v=e.getVariables(); e.setPosition(x,1500); v.get('Estado').getChild('Inicializado').setNumber(1); v.get('Estado').getChild('Muriendo').setNumber(0); v.get('Dano').getChild('Pendiente').setNumber(0); return e; };
    const dpe=e=>e.getVariables().get('Dano').getChild('Pendiente').getAsNumber(), bx=9000, by=1500, bl=map.createObject('Bala'), arm=()=>bl.getVariables().get('ExplosionPropia').setString('BalaExplosiva');
    const e1=mkE(bx+20); bl.setPosition(bx,by); bl.setAngle(0);
    assert.equal(X.proyectil(map,bl),0,'sin ExplosionPropia: nada'); assert.equal(dpe(e1),0);
    arm(); assert.equal(X.proyectil(map,bl),1,'explota y toca al enemigo cercano'); assert(dpe(e1)>=BD.DanoMin&&dpe(e1)<=BD.Dano); assert.equal(bl.getVariables().get('ExplosionPropia').getAsString(),'','una sola vez'); assert.equal(X.proyectil(map,bl),0);
    // llego 14 px dentro de un muro (22 de grosor) viniendo de la izquierda: retrocede y el enemigo de este lado sigue recibiendo; el de detras no
    const mw=map.createObject('Colisiones'); mw.muro=[bx-12,bx+10]; bl.setPosition(bx+4,by); const e2=mkE(bx-40), e3=mkE(bx+30); arm();
    assert.equal(X.proyectil(map,bl),1,'dentro del muro: retrocede'); assert(dpe(e2)>0,'el de este lado recibe'); assert.equal(dpe(e3),0,'el de detras del muro no');
    [e1,e2,e3,bl,mw].forEach(e=>e.deleteFromScene()); for(let i=0;i<120;i++) run(VXE,map); assert.equal(map.getObjects('Explosion').length,0); }
  pl.setPosition(px0,py0); G('Expedicion').fromJSObject(snapE); G('Perfil').getChild('Rapido').fromJSObject(snapR); G('Input').fromJSObject(snapI); map.lsExpedicion=exp0; }
// fase 119 (ADR-054): lsOpciones y lsMenu con un almacenamiento de mentira (mismas funciones que gdjs.evtTools.storage)
{ const disco={}, nodo=(f,k,crear)=>k.split('/').reduce((o,q)=>o&&(o[q]||(crear?o[q]={}:undefined)),disco[f]||(disco[f]={})), et=gdjs.evtTools, et0=Object.assign({},et), just=new Set(), sosten=new Set(); let ultimaT='', completa=false, reloj=5000; const perfOld=globalThis.performance;
  et.storage={ elementExistsInJSONFile:(f,k)=>!!nodo(f,k), clearJSONFile:f=>{ disco[f]={}; }, writeNumberInJSONFile:(f,k,v)=>{ nodo(f,k,1).value=v; }, writeStringInJSONFile:(f,k,v)=>{ nodo(f,k,1).str=v; },
    readNumberFromJSONFile:(f,k,s,v)=>{ const n=nodo(f,k); if(n&&n.value!==undefined) v.setNumber(n.value); }, readStringFromJSONFile:(f,k,s,v)=>{ const n=nodo(f,k); if(n&&n.str!==undefined) v.setString(n.str); } };
  et.window={isFullScreen:()=>completa,setFullScreen:(s,b)=>{ completa=b; }}; et.input={keysNameToCode:{w:1,s:1,a:1,d:1,e:1,f:1,q:1,r:1,c:1,x:1,Tab:1,Space:1,LShift:1,Escape:1,Num1:1,Num2:1},isKeyPressed:(s,n)=>sosten.has(n),wasKeyJustPressed:(s,n)=>just.has(n),lastPressedKey:()=>ultimaT};
  Object.defineProperty(globalThis,'performance',{value:{now:()=>reloj},configurable:true,writable:true});
  const CG=()=>G('ConfigGame').toJSObject(), snap=['ConfigGame','DatosGame','Partida','Input','Menus'].map(n=>[n,G(n).toJSObject()]);
  const ENT=codeMarked('// Entrada de los menus'), COM=codeMarked('// Menus (Sis_Menu_Comun'), PRI=[codeMarked('// Partida nueva e introduccion'),codeMarked('// Menu principal (Sis_Menu_Principal')], PAU=codeMarked('// Menu de pausa (Sis_EstadosGame'), OPC=codeMarked('// Opciones del juego (Sis_Config');
  const me=mkScene('Menu_Principal'), gm=me.getGame(), capa=[]; me.getLayer('').enableEffect=(n,b)=>capa.push([n,b]); let vol=null; gm.getSoundManager=()=>({setGlobalVolume:v=>{ vol=v; },getMusicOnChannel:()=>null});
  G('ConfigGame').getChild('Idioma').setNumber(0); disco.ConfigGlobal={Audio:{VolumenMaster:{value:33}},Controles:{Rodar:{str:'x'},Correr:{str:'NoExiste'}},Video:{Temblor:{value:900}}}; // archivo viejo o tocado a mano
  run(OPC,me); run(codeMarked('// lsIdioma'),me); const O=gm.lsOpciones; assert.equal(typeof O.version,'number');
  assert.equal(CG().Audio.VolumenMaster,35,'se lee y se ajusta al paso'); assert.equal(vol,35); assert.equal(CG().Input.Rodar,'x'); assert.equal(CG().Input.Correr,'LShift','tecla que no existe: se queda la del proyecto'); assert.equal(CG().Video.Temblor,100,'fuera de rango: al limite'); assert.deepEqual(capa,[['CRT',true]]);
  O.lista().forEach(id=>assert(O.texto(id)!==''&&!/undefined|NaN/.test(O.texto(id)),id));
  assert(O.poner(me,'Interactuar','e')); assert.equal(CG().Input.Interactuar,'e'); assert.equal(CG().Input.Curar,'f','tecla ocupada: se intercambian'); assert.equal(CG().Input.EtiquetaInteractuar,'E'); assert.equal(CG().Input.EtiquetaCurar,'F'); assert.equal(disco.ConfigGlobal.Controles.Curar.str,'f'); assert(!O.poner(me,'Interactuar','Escape'),'Esc no se puede asignar');
  { const mp=mkScene('Mapa_Nivel0'); O.cargar(mp); const F=c=>mp.getLayer(c).fx; assert(F('').CRT.on&&F('Pausa').CTR.on,'fase 162: el filtro de tele va en el juego y en la pausa'); assert.equal(F('Pausa').CTR.animationFrequency,Infinity,'en pausa el grano se sigue moviendo');
    O.poner(mp,'EfectoTele',0); assert(!F('').CRT.on&&!F('Pausa').CTR.on,'opcion apagada'); O.poner(mp,'EfectoTele',1); assert(F('').CRT.on&&F('Pausa').CTR.on,'y encendida otra vez'); }
  O.restablecer(me,'Controles'); assert.equal(CG().Input.Interactuar,'f'); assert.equal(CG().Input.Curar,'e'); assert.equal(CG().Input.Rodar,'Space','vuelve al valor del proyecto, no al guardado');
  assert(!O.mover(me,'VolumenSFX',1),'la barra se para en el maximo'); O.mover(me,'PantallaCompleta',1); assert(completa); O.mover(me,'PantallaCompleta',1); assert(!completa);
  { const n=O.def('PunteroColor').Valores.length; assert.equal(O.elegido('PunteroColor'),'Blanco'); O.mover(me,'PunteroColor',1); assert.equal(O.texto('PunteroColor'),'Verde','lista: nombre traducible'); assert.equal(O.valida(O.def('PunteroColor'),99),n-1); O.mover(me,'PunteroColor',-1); O.mover(me,'PunteroColor',-1); assert.equal(CG().Video.PunteroColor,n-1,'da la vuelta'); O.mover(me,'PunteroColor',1); }
  O.mover(me,'Idioma',1); assert.equal(G('DatosGame').toJSObject().Textos.Botones.Jugar,'Play'); O.mover(me,'Idioma',1); assert.equal(disco.ConfigGlobal.Idioma.Indice.value,0);
  // menu principal
  const intro=G('Menus').getChild('Estado').getChild('Intro').getChild('Estado'); let ctx=PRI, esc=me;
  const paso=(...t)=>{ reloj+=1000; just.clear(); t.forEach(k=>just.add(k)); ultimaT=t[0]||''; inp('Atras',t.includes('Escape')?1:0); ['Arriba','Abajo','Izquierda','Derecha','Interactuar','Rodar'].forEach(k=>inp(k,0)); if(t.includes('w')) inp('Arriba',1); if(t.includes('s')) inp('Abajo',1); if(t.includes('d')) inp('Derecha',1); if(t.includes('a')) inp('Izquierda',1); limpiaDibujos(esc); run(ENT,esc); run(COM,esc); [].concat(ctx).forEach(c=>run(c,esc)); };
  const S=()=>esc.lsMenuUI, it=id=>S().P.items.find(q=>q.id===id), ids=()=>S().P.items.map(q=>q.id), clic=(id,fx)=>{ const q=it(id); assert(q,'no hay '+id+' en '+ids()); mouse(esc,q.x+q.w*(fx||0.5),q.y+q.h/2,true); paso(); mouse(esc,esc.inputM.cx,esc.inputM.cy,false); paso(); };
  intro.setNumber(1); paso(); assert.equal(me.getObjects('UI_Inv_Texto').length,0,'durante la intro no hay menu'); intro.setNumber(3); mouse(me,0,0,true); paso(); assert.deepEqual(ids(),['Jugar','Opciones','Extras','Salir'],'fase 220: jugar con un amigo no esta hasta encenderlo en Opciones'); { let n=0; gm.lsRed={rol:'',salir:()=>n++}; O.mover(me,'Multijugador',1); assert.equal(n,0); gm.lsRed.rol='anfitrion'; O.mover(me,'Multijugador',1); assert.equal(n,1,'al apagarlo se corta'); O.mover(me,'Multijugador',1); delete gm.lsRed; S().v++; paso(); } assert.deepEqual(ids(),['Jugar','Unirse','Opciones','Extras','Salir'],'sin partidas no hay Continuar');
  paso(); mouse(me,0,0,false); paso(); assert.equal(S().sel,'Jugar'); paso('s'); assert.equal(S().sel,'Unirse'); paso(); paso('w'); paso(); paso('w'); assert.equal(S().sel,'Salir','arriba desde el primero: da la vuelta');
  { const L=S().lienzo; paso(); paso(); const n=L.rects, t=S().txt[0]; t.text='sin tocar'; assert.equal(n,3+5+2,"panel, franja, ayuda, 5 botones y la seleccion"); for(let i=0;i<20;i++){ paso(); assert.equal(L.rects,n,'el menu se dibuja entero en cada fotograma (si no, parpadea)'); } assert.equal(t.text,'sin tocar','sin cambios no se rehacen los textos'); paso('s'); assert.notEqual(t.text,'sin tocar'); paso('w'); assert.equal(S().entra,1); }
  clic('Jugar'); assert.deepEqual(ids(),['partida1','partida2','partida3','atras']); clic('partida2');
  // partida nueva (fase 226): cuatro kits con sus datos; elegir, comenzar, y la introduccion (fase 227) antes de entrar
  { const KB=G('DatosGame').toJSObject().Config.KitBasico, KI=gm.lsInicio.kits(), box=S().P.caja; assert.deepEqual(ids(),KI.map(k=>'kit'+k).concat(['atras','comenzar'])); assert.equal(KI.length,4); assert.equal(S().sel,'comenzar'); assert.equal(S().kit,KB.Defecto);
    paso(); paso(); [...S().P.items,...S().P.rects,...S().P.iconos].forEach(q=>assert(q.x>=box.x&&q.y>=box.y&&q.x+q.w<=box.x+box.w&&q.y+q.h<=box.y+box.h&&q.w>0,'dentro del panel')); assert.equal(me.getObjects('UI_Inv_Icono').length,4,'un dibujo por kit'); if(process.env.FOTO) require('fs').writeFileSync(process.env.FOTO,JSON.stringify(Object.assign({E:G('Menus').toJSObject().Config.Estilo,sel:S().sel},S().P))); S().P.rects.forEach(q=>assert(Number.isFinite(q.w))); assert(S().P.textos.every(q=>typeof q.s==='string'&&!/undefined|NaN/.test(q.s)));
    paso('Escape'); assert.deepEqual(ids(),['partida1','partida2','partida3','atras'],'Esc vuelve'); assert(!disco.Partida2||!disco.Partida2.Meta,'sin comenzar no se crea nada'); clic('partida2'); clic('kitChoque'); assert.equal(S().kit,'Choque'); clic('comenzar');
    const IN=me.lsIntroE, CI=G('DatosGame').toJSObject().Config.Introduccion; assert(IN&&!disco.Partida2.Meta,'primero la introduccion'); assert.equal(me.getObjects('Niebla').length,CI.Niebla.length); const vistos=new Set(); for(let i=0;i<400&&!IN.fin;i++){ const r0=reloj; paso(); reloj=r0+90; if(IN.txt) vistos.add(IN.txt.text); } assert(IN.fin,'acaba sola'); assert.equal(vistos.size,CI.Pasos.length,'salen todos los textos'); assert.equal(disco.Partida2.Meta.Kit.str,'Choque');
    // carga de esa partida: se entrega ese kit y se recuerda para el Encargado
    const PF=G('Perfil'), snP=PF.toJSObject(), sis=G('Partida').getChild('Sistema'), snS=sis.toJSObject(), h2=mkScene('Santuario'); h2.getGame().lsInv=Lib; PF.fromJSObject(Lib.perfilDefecto()); sis.getChild('Resultado').setString('Nuevo'); sis.getChild('Aplicable').setNumber(0); run(codeMarked('// Aplica Partida.Carga'),h2); const pf=PF.toJSObject();
    assert.equal(pf.Kit.Id,'Choque'); assert.equal(pf.Kit.Entregas,1); assert.deepEqual([pf.Equipo.Arma1.ItemId,pf.Equipo.Torso.ItemId,pf.Equipo.Mochila.ItemId],['Arma_Recortada','ChalecoLigero','MochilaPequena']); assert.equal(pf.Mochila.reduce((n,e)=>n+(e.ItemId==='Municion_12g'?e.Cantidad:0),0),14); assert.equal(Lib.kitCumple(PF),'Tiene','y no se pide dos veces');
    KI.forEach(k=>{ PF.fromJSObject(Lib.perfilDefecto()); PF.getChild('Kit').getChild('Id').setString(k); assert(Lib.kitEntregar(PF,true)); const q=PF.toJSObject(); assert.equal(q.Alijo.length,0,k+': cabe en la mochila'); assert.equal(!!q.Equipo.Torso.ItemId,k==='Choque',k+': el entero, sin reposicion'); assert([].concat(q.Mochila,Object.values(q.Equipo).filter(e=>e.ItemId)).every(e=>e.Estado.Kit===1)); }); PF.getChild('Kit').getChild('Id').setString('YaNoExiste'); assert.equal(Lib.kitObjetos()[0].ItemId,'Arma_Pistola','un kit retirado: el de Defecto');
    PF.fromJSObject(snP); sis.fromJSObject(snS); }
  const T=()=>me.getVariables().get('UI').getChild('Transiciones').getChild('TransicionEstado').getAsNumber(), DE=()=>G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').getAsString();
  assert.equal(T(),1); assert.equal(DE(),'Santuario','crear va a una escena que existe'); assert(proj.layouts.some(l=>l.name===DE())); assert.equal(G('Partida').getChild('Actual').getChild('Archivo').getAsString(),'Partida2'); assert.equal(disco.Partida2.Meta.Existe.value,1);
  paso('Return'); assert(!disco.Partida1||!disco.Partida1.Meta,'mientras cambia de escena no se pulsa nada mas'); me.lsIntroE=null;
  // de vuelta en el menu: continuar, datos y borrar
  disco.Partida2.Perfil={str:JSON.stringify({Creditos:320,Estadisticas:{Expediciones:4,Extracciones:2}})}; disco.Partida3={Meta:{Existe:{value:1}},Perfil:{str:'{roto'}};
  me.lsMenuUI=null; paso(); paso(); assert.equal(ids()[0],'Continuar'); clic('Jugar'); assert(it('partida2').sub.includes('320')&&it('partida2').sub.includes('4')); assert.equal(it('partida3').sub,G('DatosGame').toJSObject().Textos.Menu.PartidaDanada);
  paso(); clic('borrar2'); assert.deepEqual(ids(),['no','si']); assert.equal(S().sel,'no','por defecto No'); paso('Return'); assert(disco.Partida2.Meta,'No: no borra'); clic('borrar2'); paso('Escape'); assert(ids().includes('borrar2'),'Esc cierra la pregunta'); clic('borrar2'); clic('si'); assert(!disco.Partida2.Meta&&!disco.Partida2.Perfil,'borrada'); assert(!ids().includes('borrar2')); assert(disco.Partida3.Meta,'las demas siguen');
  // P0.5 (ADR-103): copia buena. Una carga legible la deja; un guardado roto o perdido la usa; sin copia, como siempre; borrar la quita
  { const COP=codeMarked('// Copia buena de la partida'), SI=G('Partida').getChild('Sistema'), h2=mkScene('Santuario'), pide=h2.getVariables().get('Guardado').getChild('Pedir'), bueno=JSON.stringify({Version:3,Creditos:777}); h2.getGame().lsInv=Lib;
    const carga=t=>{ disco.Partida3={Meta:{Existe:{value:1}},Perfil:t===null?undefined:{str:t}}; G('Partida').getChild('Actual').getChild('Archivo').setString('Partida3'); SI.getChild('JSONTexto').setString(t||''); pide.setNumber(0); h2.lsAviso=null; run(COP,h2); return SI.getChild('JSONTexto').getAsString(); };
    assert.equal(carga('{roto'),'{roto','sin copia no inventa nada'); assert.equal(pide.getAsNumber(),0); assert.equal(carga(bueno),bueno); assert.equal(disco.Partida3_Copia.Perfil.str,bueno); assert(!h2.lsAviso);
    carga(JSON.stringify({Version:99})); assert.equal(disco.Partida3_Copia.Perfil.str,bueno,'un guardado de una version futura no pisa la copia');
    for(const t of ['{roto','{}','null',null]){ assert.equal(carga(t),bueno,'recupera: '+t); assert.equal(pide.getAsNumber(),1); assert(/copia buena/.test(h2.lsAviso.texto)); assert.equal(disco.Partida3_Copia.Perfil.str,bueno); if(t) assert.equal(disco.Partida3.Perfil_Backup_Danado_v0.str,t); }
    { const ESC=codeMarked('// Comprueba lo guardado'), pon=(t,d)=>{ SI.getChild('JSONTexto').setString(t); disco.Partida3.Perfil={str:d}; h2.lsAviso=null; run(ESC,h2); return h2.lsAviso; }; assert(!pon(bueno,bueno),'guardado bien: callado'); assert(/No se ha podido guardar/.test(pon(bueno,'viejo').texto),'almacenamiento lleno: avisa'); assert(!pon(bueno,'viejo'),'una vez'); assert(!pon(bueno,bueno)); assert(pon(bueno,'viejo'),'si vuelve a fallar, otra vez'); disco.Partida3.Perfil={str:bueno}; }
    assert.equal(gm.lsMenu.partida(3).info.Creditos,777,'el menu ensena la copia'); disco.Partida3={}; assert(gm.lsMenu.partida(3).existe,'archivo perdido entero: la partida sigue en el menu'); gm.lsMenu.borrar(me,3); assert(!gm.lsMenu.partida(3).existe,'borrar quita tambien la copia'); }
  paso('Escape'); assert.equal(ids()[0],'Jugar','sin su ultima partida no hay Continuar');
  // opciones: barra con el raton, tecla nueva y Esc
  clic('Opciones'); clic('catSonido'); { const q=it('VolumenMaster').barra; mouse(me,q.x+q.w*0.5,it('VolumenMaster').y+10,true); paso(); assert.equal(vol,50); mouse(me,q.x-40,5,true); paso(); assert.equal(vol,0,'se arrastra aunque salga de la barra'); mouse(me,0,0,false); paso(); }
  S().sel='VolumenMaster'; paso('d'); assert.equal(vol,5,'derecha sube'); clic('catControles'); clic('Rodar'); assert.equal(S().espera,'Rodar'); paso('x'); assert.equal(CG().Input.Rodar,'x'); clic('Rodar'); paso('Escape'); assert.equal(S().espera,''); assert(ids().includes('Rodar'),'Esc solo cancela'); clic('restablecer'); assert.equal(CG().Input.Rodar,'Space');
  O.categorias().forEach(c=>{ clic('cat'+c); const b=S().P.caja; S().P.items.forEach((a,i)=>{ assert(a.x>=b.x&&a.y>=b.y&&a.x+a.w<=b.x+b.w&&a.y+a.h<=b.y+b.h,'dentro: '+a.id); S().P.items.slice(i+1).forEach(z=>assert(a.x+a.w<=z.x||z.x+z.w<=a.x||a.y+a.h<=z.y||z.y+z.h<=a.y,a.id+' pisa '+z.id)); }); });
  // fase 191 (ADR-106): editor de los controles tactiles. Mover, tamano y opacidad de uno o de todos; se guarda en el aparato y vale en la partida
  { const TL=()=>{ gm.lsTactil=null; run(codeMarked('// Controles en pantalla'),me); return gm.lsTactil; }; const DT0=G('DatosGame').toJSObject(), DT=DT0.Config.Tactil, B=DT.Botones, dado=()=>JSON.parse(disco.ConfigGlobal.Controles.TactilAjuste.str); gm.lsDatos={leer:q=>q.split('.').reduce((o,k)=>o&&o[k],DT0)}; let T=TL();
    clic('catControles'); clic('EditarTactil'); assert(ids().includes('tactil_Disparo')&&ids().includes('tactil_Joystick')&&!ids().includes('tactil_Cerrar'),ids().join()); { const b=S().P.caja; assert.equal(b.x+b.w/2,640,'centrado, tambien en el menu principal'); S().P.items.filter(q=>q.circulo).forEach(q=>assert(q.circulo.X+q.circulo.R<=b.x||q.circulo.X-q.circulo.R>=b.x+b.w||q.circulo.Y-q.circulo.R>=b.y+b.h||q.circulo.Y+q.circulo.R<=b.y,'el panel no tapa '+q.id)); }
    const arr=(n,x,y)=>{ const q=it('tactil_'+n); mouse(me,q.x+q.w/2,q.y+q.h/2,true); paso(); assert.equal(S().tactil,n); mouse(me,x,y,true); paso(); mouse(me,x,y,false); paso(); };
    paso(); assert.deepEqual([T.sitios().Disparo.X,T.sitios().Disparo.R],[B.Disparo.X,B.Disparo.R],'abrirlo no cambia nada'); arr('Disparo',800,600); assert.deepEqual([T.sitios().Disparo.X,T.sitios().Disparo.Y],[800,600]); assert.deepEqual(dado(),{Disparo:{X:800,Y:600}},'solo se guarda lo tocado'); arr('Rodar',5000,5000); { const q=T.sitios().Rodar; assert.deepEqual([q.X,q.Y],[1280-q.R,720-q.R],'no se sale'); }
    S().sel='tactilTam'; const t0=T.sitios().Rodar.R; paso('d'); assert(T.sitios().Rodar.R>t0&&T.sitios().Usar.R===B.Usar.R,'solo el elegido'); assert.equal(dado().Rodar.Tam,105); for(let i=0;i<60;i++) { paso(); paso('d'); } assert.equal(dado().Rodar.Tam,DT.Editor.TamMax);
    clic('tactilTodos'); { const q=it('tactilOpacidad'); mouse(me,q.barra.x,q.y+5,true); paso(); paso(); mouse(me,q.barra.x,q.y+5,false); paso(); } T.nombres().concat('Joystick').forEach(n=>assert.equal(T.sitios()[n].Opacidad,DT.Editor.OpacidadMin/100,n));
    arr('Joystick',1000,400); T=TL(); assert.deepEqual([T.sitios().Disparo.X,T.sitios().Joystick.X,T.sitios().Joystick.Opacidad],[800,1000,DT.Editor.OpacidadMin/100],'al volver a abrir el juego sigue igual');
    { const im=me.inputM, lee=t=>{ im.toques=t; return T.leer(me,{visibles:['Disparo'],joystick:true,reservado:()=>false}); }; lee({}); lee({2:[1100,300]}); assert.equal(lee({2:[1100,200]}).sy,-1,'marca a la derecha: joystick para zurdos'); lee({}); lee({2:[200,300]}); assert.equal(T.estado(me).stick,null); const h=[]; lee({}); T.acciones(lee({3:[800,600]}),['Disparo'],a=>h.push(a)); T.acciones(lee({}),['Disparo'],a=>h.push(a)); assert.deepEqual(h,['Disparo','DisparoSoltar'],'el boton responde en su sitio nuevo'); im.toques={}; }
    clic('tactilTodos'); clic('restablecer'); assert.deepEqual(dado(),{}); assert.equal(T.sitios().Disparo.X,B.Disparo.X); disco.ConfigGlobal.Controles.TactilAjuste.str='{"Disparo":{"X":"a","Tam":9999,"Otro":1},"YaNoExiste":{"X":3},"Rodar":null}'; T=TL(); assert.deepEqual([T.sitios().Disparo.X,T.sitios().Disparo.k],[B.Disparo.X,DT.Editor.TamMax/100],'archivo tocado a mano'); disco.ConfigGlobal.Controles.TactilAjuste.str='{roto'; T=TL(); assert.equal(T.sitios().Usar.X,B.Usar.X);
    paso('Escape'); assert(ids().includes('catControles'),'vuelve a Opciones'); }
  // pausa: botones segun la escena; Esc vuelve de submenu y luego reanuda
  ctx=PAU; const fl=sc=>sc.getVariables().get('EstadosGame').getChild('Flujo');
  for(const [esce,b] of [['Santuario','VolverMenu'],['Mapa_Nivel1','VolverBase']]){ esc=mkScene(esce); Object.assign(esc.getGame(),{lsMenu:gm.lsMenu,lsOpciones:O,lsIdioma:gm.lsIdioma}); fl(esc).getChild('Estado').setString('Jugando'); paso(); assert.equal(esc.getObjects('UI_Inv_Dibujo').length,0);
    fl(esc).getChild('Estado').setString('Pausa'); fl(esc).getChild('Solicitud').setString(''); paso('Escape'); assert.equal(fl(esc).getChild('Solicitud').getAsString(),'','el Esc que abre no cierra'); assert.deepEqual(ids(),['Reanudar'].concat(/^Mapa_/.test(esce)?['Mapa']:[],['Amigo','Opciones',b,'Salir'])); assert.equal(S().lienzo.getLayer(),'Pausa');
    paso(); clic('Opciones'); paso('Escape'); assert(ids().includes('Reanudar')); paso(); paso('Escape'); assert.equal(fl(esc).getChild('Solicitud').getAsString(),'Continuar'); clic(b); assert.deepEqual(ids(),['no','si']); clic('si'); assert.equal(DE(),b==='VolverMenu'?'Menu_Principal':'Santuario');
    fl(esc).getChild('Estado').setString('Jugando'); paso(); assert.equal(esc.getObjects('UI_Inv_Texto').length,0,'al reanudar no queda nada'); }
  snap.forEach(([n,v])=>G(n).fromJSObject(v)); Object.keys(et).forEach(k=>delete et[k]); Object.assign(et,et0); Object.defineProperty(globalThis,'performance',{value:perfOld,configurable:true,writable:true}); }
// fase 194 (ADR-107): clima por datos. Se elige con la semilla, solo dibuja lo que se ve, se para en pausa, se desvanece dentro y su sonido acaba con la escena
{ const CL=codeMarked('// Clima (Sis_Nivel'), D0=toJS(proj.variables.find(v=>v.name==='DatosGame')), DBG=G('ConfigGame').getChild('Debug').getChild('Clima'), OP=G('ConfigGame').getChild('Video').getChild('Clima'), EXv=G('Expedicion'), snap=EXv.toJSObject(), P0=Obj.prototype, eli=P0.drawEllipse, lin=P0.drawLineV2;
  const son=[], haz=(esc)=>{ const s=mkScene(esc), g=s.getGame(); g.lsDatos={leer:q=>q.split('.').reduce((o,k)=>o&&o[k],D0),azar:t=>haz.n}; g.lsSonido={fondo:s.lsFondo=['X'],tocar:(_,n)=>son.push(n),parar:(_,n)=>son.push('-'+n)}; s.lsExpedicion={}; return s; }; haz.n=0.01; const P=s=>{ limpiaDibujos(s); s.L=[]; s.E=0; run(CL,s); }; let act=null; P0.drawLineV2=function(...a){ assert(a.every(Number.isFinite)); this.sc.L.push(a); }; P0.drawEllipse=function(x,y,a,b){ assert(a>0&&b>0); this.sc.E++; };
  EXv.getChild('MapaActual').setString('Nivel0'); let s=haz('Mapa_Nivel0'); P(s); assert(s.lsClimaE&&!s.lsClimaE.d&&!s.getObjects('Niebla').length,'sin Climas: despejado y sin coste');
  EXv.getChild('MapaActual').setString('Centro'); const l=D0.Mapas.Centro.Climas, tot=l.reduce((a,q)=>a+q.Peso,0); { let a=0; P(s=haz('Mapa_Centro')); l.forEach(q=>{ haz.n=(a+q.Peso/2)/tot; a+=q.Peso; assert.equal(s.getGame().lsClima.elegir('Centro'),q.Clima); }); }
  for(const id of Object.keys(D0.Climas).filter(k=>D0.Climas[k].Niebla)){ DBG.setString(id); const d=D0.Climas[id]; son.length=0; s=haz('Mapa_Centro'); s.lsFondo=null; P(s); assert(!s.lsClimaE,'espera al fondo de la escena'); s.lsFondo=s.getGame().lsSonido.fondo; let total=0; for(let i=0;i<60;i++){ P(s); total+=s.L.length+s.E; assert(s.L.length+s.E<=(d.Gotas?d.Gotas.Cantidad:0)); s.L.forEach(a=>assert(a[2]>-60&&a[2]<1340&&a[3]>-60&&a[3]<780,'nada fuera de la pantalla')); }
    assert.equal(s.getObjects('Niebla').length,(d.Niebla||[]).length); if(d.Gotas) assert(total>60*d.Gotas.Cantidad*0.5,id+': se ve '+total/60); assert.deepEqual(son,d.Sonido?[d.Sonido]:[]); assert.deepEqual(s.lsFondo,['X'].concat(d.Sonido||[]),'la escena siguiente lo apaga');
    const N=s.getObjects('Niebla')[0], ox=N.ox; s.svars.get('EstadosGame').getChild('Pausa').setNumber(1); const g0=JSON.stringify(s.lsClimaE.gotas); P(s); assert(N.ox===ox&&JSON.stringify(s.lsClimaE.gotas)===g0,'en pausa quieto'); assert(!d.Gotas||s.L.length+s.E>0,'pero se sigue viendo'); const cam=s.getLayer(''); cam.x+=100; P(s); assert.equal(N.ox-ox,100,'la niebla no se arrastra con la camara'); s.svars.get('EstadosGame').getChild('Pausa').setNumber(0);
    s.lsInteriorE={z:{}}; for(let i=0;i<40;i++) P(s); assert(N.op===0&&s.L.length+s.E===0,'dentro no llueve'); if(d.SonidoDentro) assert.deepEqual(son.slice(1),['-'+d.Sonido,d.SonidoDentro]); s.lsInteriorE.z=null; for(let i=0;i<40;i++) P(s); assert(N.op>0); OP.setNumber(0); P(s); assert(N.op===0&&s.L.length+s.E===0,'opcion apagada'); OP.setNumber(1); }
  DBG.setString('Apagon'); s=haz('Mapa_Nivel0'); P(s); assert(!s.getObjects('Niebla').length&&!s.L.length,'solo luz: no dibuja nada');
  DBG.setString(''); EXv.fromJSObject(snap); P0.drawEllipse=eli; P0.drawLineV2=lin; if(!lin) delete P0.drawLineV2; }
// fase 129 (ADR-062): lsNivel pone la luz y las sombras de los muros y da a cada zona su botin. Fase 130 (ADR-063): puertas. HUD por datos
{ const NIV=codeMarked('// Niveles por tiles')+'\nruntimeScene.getGame().lsNivel.miLuz(runtimeScene);', PUE=codeMarked('// Puertas (Sis_Puertas'), HUDC=codeMarked('// Paneles del HUD'), snap=['Mapa','Expedicion','Partida'].map(n=>[n,G(n).toJSObject()]), D0=()=>G('DatosGame').toJSObject();
  const P0=Obj.prototype, extra={ setRadius(r){this.radio=r}, activateBehavior(n,b){this.tapaLuz=b} }; Object.assign(P0,extra);
  const TILES=(L,n)=>JSON.parse(L.instances.find(i=>i.name===n).stringProperties.find(s=>s.name==='tilemap').value);
  const monta=(esc,cargado)=>{ const L=proj.layouts.find(l=>l.name===esc), sc=mkMapa(esc); sc.lsExpedicion={}; sc.getGame().lsInv=L_; sc.getGame().lsReparto={hueco:(s,x,y)=>[x,y],hacer:()=>true,gira:(pl,k)=>{ let l=pl.map(f=>[...f]); if(k&4) l=l[0].map((_,a)=>l.map(f=>f[a])); if(k&1) l.reverse(); return l.map(f=>(k&2?f.reverse():f).join('')); }}; sc.getGame().lsClima={elegir:()=>monta.clima||''}; /* el reparto tiene su prueba: val/reparto.js */ sc.getLayer('Lighting').setClearColor=function(...c){ this.fondo=c; };
    ['Colisiones','Decoraciones','Suelos'].forEach(n=>{ const o=sc.createObject(n), t=TILES(L,n); o.setPosition(0,0); o.getTileMap=()=>cargado.ok?{toJSObject:()=>JSON.parse(JSON.stringify(t)),getTileWidth:()=>32,getTileDefinition:i=>defs[i]||(defs[i]={animationLength:0})}:null; const defs={}, dib={tileAnim:[0,0]}; o.getRendererObject=()=>dib; o.getTileSetColumnCount=()=>8; o.invalidateTileMap=()=>{ o.rehechos=(o.rehechos||0)+1; }; const F=t.layers[0].tiles; o.setTileAtGridCoordinates=(v,c,r)=>{ assert(Number.isInteger(v)&&F[r][c]!==undefined); F[r][c]=v; }; o.removeTileAtGridCoordinates=(c,r)=>{ F[r][c]=-1; }; });
    L.instances.filter(i=>['ZonaTrigger','LuzNivel'].includes(i.name)).forEach(i=>{ const o=sc.createObject(i.name); o.setPosition(i.x,i.y); o.getWidth=()=>i.width; o.getHeight=()=>i.height; (i.initialVariables||[]).forEach(v=>o.vars.root[v.name]=toJS(v)); }); return sc; };
  const L_=Lib, ok={ok:false};
  for(const esc of ['Santuario',...Object.values(D0().Mapas).map(m=>m.Escena)]){ const id=Object.keys(D0().Mapas).find(k=>D0().Mapas[k].Escena===esc), M=D0().Mapas[id], T=D0().Temas[id?M.Tema:esc]; if(id){ G('Mapa').getChild('Tema').setString(M.Tema); G('Mapa').getChild('Bucle').setNumber(M.Bucle||0); } ok.ok=false; const sc=monta(esc,ok), N=()=>sc.getGame().lsNivel, LE=proj.layouts.find(l=>l.name===esc);
    const lc=sc.getLayer(''), vw=lc.getCameraWidth, vh=lc.getCameraHeight; lc.getCameraWidth=lc.getCameraHeight=()=>1e5; run(NIV,sc); assert.equal(sc.getObjects('SombraMuro').length,0,'espera a que carguen los tilemaps'); ok.ok=true; run(NIV,sc); run(NIV,sc);
    const AH=n=>sc.getObjects(n)[0].getTileMap().toJSObject().layers[0].tiles, col=AH('Colisiones'), so=sc.getObjects('SombraMuro'), F=col.length, C=col[0].length, bu=!!(M&&M.Bucle===1), solido=(x,y)=>{ let c=Math.floor(x/32), f=Math.floor(y/32); if(bu){ c=(c+C)%C; f=(f+F)%F; } const t=(col[f]||[])[c]; return t!==undefined&&t!==-1; }; assert(so.length>(M?20:0)&&so.length<1600,esc+' tiras: '+so.length);
    so.forEach(o=>{ assert(o.hidden,'las sombras no se ven'); if(bu) assert(Math.max(o.w,o.h)<48*32,esc+': una tira de sombra tan larga cambiaria de lado a la vista (lsBucle)'); for(let x=o.x+1;x<o.x+o.w;x+=8) for(let y=o.y+1;y<o.y+o.h;y+=8) assert(solido(x,y),esc+': tira fuera del muro en '+x+','+y); });
    const nl=AH('Decoraciones').flat().filter(t=>T.Luces.some(q=>q.Tile===t)).length+LE.instances.filter(i=>i.name==='LuzNivel').length; assert(nl>10); assert.equal(sc.getObjects('LuzNivel').length,nl+(T.LuzJugador.Radio>0?1:0),'una por lampara y la del jugador, si el tema la lleva'); assert(sc.getObjects('LuzNivel').every(o=>o.radio>0&&/^\d+;\d+;\d+$/.test(o.color))); assert.deepEqual(sc.getLayer('Lighting').fondo,T.Ambiente.split(';').map(Number));
    { // fase 195: solo existen las sombras y lamparas que rodean la camara; al volver, las mismas
      const foto=()=>['SombraMuro','LuzNivel'].flatMap(n=>sc.getObjects(n).map(o=>n+o.x+','+o.y+','+(o.w||0))).sort().join(), n0=so.length, todo=foto(), S=sc.lsNivelEstado, va=(x,y)=>{ lc.x=x; lc.y=y; run(NIV,sc); }, x0=lc.x, y0=lc.y; lc.getCameraWidth=()=>640; lc.getCameraHeight=()=>360; va(-5000,-5000); assert.equal(sc.getObjects('SombraMuro').length,0,'lejos de todo no hay ninguna');
      va(200,200); const a=foto(); assert(sc.getObjects('SombraMuro').length>0&&sc.getObjects('SombraMuro').length<=n0); S.fijas.forEach(q=>{ const d=Math.max(Math.abs(q.x-200)-q.w/2-320,Math.abs(q.y-200)-q.h/2-180); if(d<600) assert(q.o&&!q.o.dead,'falta una sombra o luz junto a la pantalla'); if(d>720) assert(!q.o); }); va(390,200); assert.equal(foto(),a,'moverse poco no rehace nada'); va(1500,900); va(200,200); assert.equal(foto(),a);
      sc.lsBucleE={w:C*32,h:F*32}; sc.getGame().lsBucle={cerca:(_,x,y,rx,ry)=>[x-Math.round((x-rx)/(C*32))*C*32,y-Math.round((y-ry)/(F*32))*F*32]}; va(200+C*32*3,200-F*32*2); assert.equal(sc.getObjects('SombraMuro').length>0,true,'sin fin: tres vueltas mas alla tambien hay sombras'); if(bu) for(let y=0;y<F*32*2;y+=250){ va(200,y); S.fijas.forEach(q=>{ if(!q.o) return; const p=sc.getGame().lsBucle.cerca(sc,q.x,q.y,200,y); assert(Math.abs(q.o.x+q.w/2-p[0])<2&&Math.abs(q.o.y+q.h/2-p[1])<2,esc+': una sombra se queda en la vuelta de antes'); }); } sc.lsBucleE=null; va(-5000,-5000); lc.getCameraWidth=lc.getCameraHeight=()=>1e5; va(x0,y0); assert.equal(foto(),todo,'todas otra vez, en su sitio'); lc.getCameraWidth=vw; lc.getCameraHeight=vh; }
    if(T.Animados){ // fase 212: agua y demas tiles animados: se dice una vez cuantos cuadros tienen y luego solo avanza el contador; con pausa, quietos
      const su=sc.getObjects('Suelos')[0], an=()=>su.getRendererObject().tileAnim[0], Pa=sc.svars.get('EstadosGame').getChild('Pausa'), n0=an(); assert(T.Animados.Tiles.every(t=>su.getTileMap().getTileDefinition(t).animationLength===8&&t%8===0)); assert.equal(su.getTileMap().getTileDefinition(6).animationLength,0); for(let i=0;i<70;i++) run(NIV,sc); const n1=an(); assert(n1>n0,'el agua no se mueve'); assert.equal(su.rehechos,1,'rehace el tilemap'); Pa.setNumber(1); for(let i=0;i<70;i++) run(NIV,sc); assert.equal(an(),n1,'con pausa'); Pa.setNumber(0); }
    const pj=sc.getObjects('Player')[0]; pj.setPosition(300,300); run(NIV,sc); assert(!T.LuzJugador.Radio||sc.getObjects('LuzNivel').some(l=>Math.round(l.x)===300&&Math.floor(l.y)===300),'la luz sigue al jugador'); if(!id) continue;
    // cada zona de botin tiene su tabla, su aviso al entrar y sus cajas dentro
    sc.getObjects('ZonaTrigger').filter(z=>z.vars.get('Botin').getAsString()).forEach(z=>{ const b=z.vars.get('Botin').getAsString(), tb=D0().ZonasBotin[b].Tablas, x=z.x+20, y=z.y+20; assert.equal(N().zona(sc,x,y),b);
      const caja=sc.createObject('Contenedor'); caja.setPosition(x,y); assert.equal(N().tabla(sc,caja,'Caja','normal'),tb.Caja); assert.equal(N().tabla(sc,caja,'CajaRica','normal'),tb.CajaRica||'normal','lo que la zona no cambia sigue igual'); caja.setPosition(-500,-500); assert.equal(N().tabla(sc,caja,'Caja','normal'),'normal'); caja.deleteFromScene();
      pj.setPosition(-500,-500); run(NIV,sc); const dice=[]; sc.getGame().lsMensajes={decir:(s,c,t)=>dice.push(c+':'+t)}; pj.setPosition(x,y); run(NIV,sc); run(NIV,sc); assert.deepEqual(dice,['Zona:'+D0().Textos.Zonas[b]],'una vez al entrar'); });
    assert.deepEqual(M.Ficha.ZonasBotin.slice().sort(),sc.getObjects('ZonaTrigger').map(z=>z.vars.get('Botin').getAsString()).filter(Boolean).sort()); }
  // fase 136 (ADR-073): salas que cambian. Misma semilla = mismas salas; otra semilla, otras; se escribe lo que dice el Plano, y nada antes de empezar la expedicion
  { ok.ok=true; const Se=G('Expedicion').getChild('Semilla'), con=n=>{ Se.setNumber(n); const sc=monta('Mapa_Nivel0',ok); run(NIV,sc); return sc; }, tl=(sc,n)=>sc.getObjects(n)[0].getTileMap().toJSObject().layers[0].tiles; G('Mapa').getChild('Tema').setString('Amarillo');
    const a=con(5), b=con(5), c=con(6), V=D0().VersionesSala, LEY=D0().Config.Salas.Leyenda, orig=TILES(proj.layouts.find(l=>l.name==='Mapa_Nivel0'),'Colisiones').layers[0].tiles; assert.deepEqual(tl(a,'Colisiones'),tl(b,'Colisiones')); assert.notDeepEqual(tl(a,'Colisiones'),tl(c,'Colisiones'));
    const zs=a.getObjects('ZonaTrigger').filter(z=>z.vars.get('Sala').getAsString()), ids=new Set(), _s=Se.setNumber(5), dentro=(c,r)=>zs.some(z=>c>=z.x/32&&c<(z.x+z.getWidth())/32&&r>=z.y/32&&r<(z.y+z.getHeight())/32); assert(zs.length>15);
    zs.forEach(z=>{ const id=a.getGame().lsNivel.sorteo(a,z), v=a.getGame().lsNivel.plano(a,z), v0=V[z.vars.get('Sala').getAsString()][id]; ids.add(id); assert.equal([...v.Plano.join('')].sort().join(''),[...v0.Plano.join('')].sort().join('')); if(!v0.Gira) assert.deepEqual(v.Plano,v0.Plano); if(v.Plano.join()!==v0.Plano.join()) ids.giradas=1; v.Plano.forEach((f,r)=>[...f].forEach((q,k)=>{ const x=z.x/32+k, y=z.y/32+r; assert.equal(tl(a,'Colisiones')[y][x],(LEY[q]||{}).Colisiones??-1); if((LEY[q]||{}).Colisiones) assert.equal(tl(a,'Decoraciones')[y][x],-1,'sin adorno debajo'); if(!v.Luz) assert(![16,17].includes(tl(a,'Decoraciones')[y][x]),'a oscuras'); })); }); assert(ids.size>=4&&ids.giradas,'hay variedad');
    tl(a,'Colisiones').forEach((f,r)=>f.forEach((t,c)=>{ if(!dentro(c,r)) assert.equal(t,orig[r][c],'fuera de esas salas no cambia nada'); }));
    const sin=monta('Mapa_Nivel0',ok); sin.lsExpedicion=false; run(NIV,sin); assert.equal(sin.lsNivelEstado.listo,false,'espera a la semilla'); assert.deepEqual(tl(sin,'Colisiones'),orig); sin.lsExpedicion={}; run(NIV,sin); assert.equal(sin.lsNivelEstado.listo,true); }
  // fase 223 (ADR-122): la luz de hoy sale del clima
  { ok.ok=true; const luz=c=>{ monta.clima=c; const sc=monta('Mapa_Nivel0',ok); run(NIV,sc); const L=sc.lsNivelEstado.fijas.filter(q=>q.luz); return [sc.getLayer('Lighting').fondo,L.length,L.filter(q=>q.falla).length]; }, C=D0().Climas, a=luz(''), b=luz('Encendido'), c=luz('Apagon'), d=luz('Averia'), e=luz('Soleado'); monta.clima='';
    assert.deepEqual(b[0],a[0].map(n=>Math.min(255,Math.round(n*C.Encendido.Luz.Brillo)))); assert.equal(b[2],0,'todas encendidas y quietas'); assert.equal(b[1],a[1]); const q=1-c[1]/a[1]; assert(Math.abs(q-C.Apagon.Luz.Apagadas)<0.2,'apagon: '+q); assert(d[2]>a[2]*1.5); assert.deepEqual(e[0].join(';'),C.Soleado.Luz.Ambiente); }
  // fase 221 (ADR-121): zonas peligrosas
  { ok.ok=true; const PEL=codeMarked('// Zonas peligrosas'), sc=monta('Mapa_Nivel0',ok), P=D0().Peligros, pj=sc.getObjects('Player')[0], z=(id,x)=>{ const o=sc.createObject('ZonaTrigger'); o.vars.get('Peligro').setString(id); o.setPosition(x,-3000); o.getWidth=o.getHeight=()=>224; return o; }, V=pj.getVariables().get('Dano'), lc=sc.getLayer('');
    z('Toxico',-3000); z('Descarga',-2000); const cam=[lc.getCameraX,lc.getCameraY]; lc.getCameraX=()=>pj.x; lc.getCameraY=()=>pj.y; run(NIV,sc); const dt=sc.getTimeManager().getElapsedTime()/1000, anda=(x,s)=>{ let g=0; pj.setPosition(x,-2900); for(let t=0;t<s;t+=dt){ limpiaDibujos(sc); run(PEL,sc); const n=V.getChild('Pendiente').getAsNumber(); if(n){ g++; assert.equal(n,P.Descarga.Golpe); assert.equal(V.getChild('Fuente').getAsString(),'Descarga'); V.getChild('Pendiente').setNumber(0); } } return g; };
    assert.equal(anda(-2950,1),0); assert.equal(pj.lsPeligro,'Toxico'); assert.equal(anda(-2500,1),0); assert.equal(pj.lsPeligro,'','fuera se quita'); const q=P.Descarga, ciclo=q.Activo+q.Descanso; assert.equal(anda(-1950,ciclo*3),3*Math.ceil(q.Activo/q.Cada),'solo da mientras esta activa'); assert.equal(pj.lsPeligro,'');
    const f=t=>sc.getGame().lsPeligro.fase(q,t); assert.deepEqual([f(0),f(q.Descanso-0.1),f(q.Descanso+0.1)],['quieta','aviso','activa']); sc.svars.get('EstadosGame').getChild('Pausa').setNumber(1); assert.equal(anda(-1950,ciclo),0,'en pausa no hiere'); sc.svars.get('EstadosGame').getChild('Pausa').setNumber(0); [lc.getCameraX,lc.getCameraY]=cam; }
  // fases 209 y 210 (ADR-112 y 113): lo que se pisa, lamparas que fallan, sombras redondas, arboles que se cruzan y escaleras
  { ok.ok=true; const PM=toJS(proj.variables.find(v=>v.name==='DatosGame')).Mapas, abre=(m)=>{ const M=PM[m]; G('Mapa').getChild('Tema').setString(M.Tema); G('Mapa').getChild('Bucle').setNumber(1); const sc=monta(M.Escena,ok); run(NIV,sc); run(NIV,sc); return sc; }, tl=(sc,n)=>sc.getObjects(n)[0].getTileMap().toJSObject().layers[0].tiles, busca=(A,v)=>{ for(let r=0;r<A.length;r++) for(let c=0;c<A[r].length;c++) if(v(A[r][c],c,r)) return [c*32+16,r*32+16]; };
    let sc=abre('Alcantarillas'), N=sc.getGame().lsNivel, S=tl(sc,'Suelos'), K=tl(sc,'Colisiones'), w=busca(S,t=>t===40), s=busca(S,t=>t===0), an=S[0].length*32; assert.equal(N.piso(sc,...w).Paso,'PasosAgua'); assert(D0().VFX[N.piso(sc,...w).Efecto]&&D0().Sonidos.PasosAgua); assert.equal(N.piso(sc,...s),null); assert.equal(N.piso(sc,-1e6,0),null); sc.lsBucleE={}; assert.equal(N.piso(sc,w[0]-3*an,w[1]).Paso,'PasosAgua','tambien pasado el borde'); sc.lsBucleE=null;
    { const E=sc.lsNivelEstado, L=E.fijas.filter(q=>q.falla); assert(L.length>2&&L.length<E.fijas.filter(q=>q.luz).length/2,'fallan unas pocas'); const lc=sc.getLayer(''), vw=lc.getCameraWidth, vh=lc.getCameraHeight; lc.getCameraWidth=lc.getCameraHeight=()=>1e5; E.cx=undefined; let apaga=0, cambios=0, ult=null, n=0; for(let i=0;i<3600;i++){ run(NIV,sc); const o=L[0].o; if(o.hidden) apaga++; if(ult!==null&&ult!==o.hidden) cambios++; ult=o.hidden; n++; } const seg=n*sc.getTimeManager().getElapsedTime()/1000; assert(apaga>0&&apaga<n/2); assert(cambios/seg<2,'sin destellos: '+cambios+' en '+seg+' s'); assert(E.fijas.filter(q=>q.luz&&!q.falla).every(q=>!q.o.hidden)); lc.getCameraWidth=vw; lc.getCameraHeight=vh; }
    sc=abre('Bosque'); K=tl(sc,'Colisiones'); assert(!K.flat().includes(15)&&tl(sc,'Decoraciones').flat().filter(t=>t===15).length>300,'los arboles no chocan'); const R=sc.lsNivelEstado.fijas.filter(q=>q.redonda); assert.equal(R.length,K.flat().filter(t=>t===12).length,'una sombra por roca');
    sc=abre('Comercio'); K=tl(sc,'Colisiones'); const De=tl(sc,'Decoraciones'), Su=tl(sc,'Suelos'), F=K.length; let esc=0; De.forEach((f,r)=>f.forEach((t,c)=>{ if(t!==30) return; esc++; assert(K[r][c]===-1&&K[(r+1)%F][c]===-1&&K[(r+F-1)%F][c]===-1,'la escalera se sube'); assert([4,5].includes(Su[(r+F-1)%F][c])&&![4,5].includes(Su[(r+1)%F][c]),'lleva de abajo a arriba'); })); assert(esc>=9&&esc%3===0); assert(K.flat().includes(29)&&K.flat().filter(t=>t===14).length>300); assert(N.sitios(sc,null).Estanteria.length>150,'estanterias con sitio para cosas'); }
  // fase 135 (ADR-072): lo que tapa la vista. Columnas y arboles por tile, techos y silueta del que ataca escondido
  { const VIS=codeMarked('// Lo que tapa la vista'), sc=mkMapa('Mapa_Nivel0'), pj=sc.getObjects('Player')[0], P1=Obj.prototype, dims={getWidth:P1.getWidth,getHeight:P1.getHeight,setColor:P1.setColor,getLayer:P1.getLayer}, C=D0().Config.Vision; G('Expedicion').getChild('Semilla').setNumber(1);
    const capa=sc.getLayer(''), l0={...capa}, mapa=Array.from({length:40},()=>Array(40).fill(-1)); Object.assign(capa,{x:320,y:320,getCameraWidth:()=>512,getCameraHeight:()=>288}); mapa[10][10]=12; const deco=mapa.map(f=>f.slice()); deco[10][10]=-1; deco[10][14]=15; mapa[39][39]=12;
    sc.lsNivelEstado={listo:false,tema:D0().Temas.Amarillo}; run(VIS,sc); assert.equal(sc.getObjects('Alto').length,0,'espera al nivel'); Object.assign(sc.lsNivelEstado,{listo:true,tiles:mapa,deco,x:0,y:0});
    const alto=(k)=>sc.getObjects('Alto').find(o=>!o.hidden&&o.anim===k), talla=o=>o.name==='Alto'?(o.anim==='Arbol'?[72,64]:[32,41]):[o.w||32,o.h||32]; P1.getWidth=function(){ return talla(this)[0]; }; P1.getHeight=function(){ return talla(this)[1]; };
    const z=sc.getObjects('ZonaTrigger').slice().forEach(o=>o.deleteFromScene()), zo=sc.createObject('ZonaTrigger'); zo.vars.get('Interior').setString('Edificio'); zo.setPosition(640,320); zo.w=224; zo.h=224;
    const en=sc.createObject('Skorn'), es=en.vars.get('Estado'); es.getChild('Inicializado').setNumber(1); en.setPosition(900,900); en.enableEffect('Silueta',true); const at=(x,y)=>pj.setPosition(x-pj.getWidth()/2+(pj.getCenterXInScene()-pj.x-pj.getWidth()/2)*0,y), centra=(o,x,y)=>{ o.setPosition(0,0); o.setPosition(x-o.getCenterXInScene(),y-o.getCenterYInScene()); };
    let muro=false; const E0=sc.game.lsEnemigos; sc.game.lsEnemigos={nombres:()=>['Skorn'],despejado:()=>!muro}; const N=(n)=>{ for(let i=0;i<n;i++) run(VIS,sc); };
    centra(pj,336,400); N(1); const col=alto('Columna_Amarillo'), arb=alto('Arbol'); assert(col&&arb); assert.equal(sc.getObjects('Alto').length,2,'solo lo que se ve'); assert.deepEqual([col.x,col.y,col.op],[320,352-18-41,255]); assert.deepEqual([arb.x,arb.y],[14*32+16-36,352-24-64]); assert.equal(col.z,7); assert.equal(en.isEffectEnabled('Silueta'),false,'la silueta empieza apagada');
    centra(pj,336,310); N(40); assert.equal(col.op,D0().Temas.Amarillo.Altos[0].Opacidad,'detras: transparente'); assert.equal(arb.op,255); centra(pj,336,343); N(40); assert.equal(col.op,255); assert.equal(col.z,4,'delante: queda debajo del jugador');
    const te=sc.getObjects('Techo'); assert.equal(te.length,1); assert.deepEqual([te[0].x,te[0].w,te[0].h,te[0].op,te[0].z],[640,224,224,255,8]); centra(pj,625,400); N(40); assert.equal(te[0].op,0,'en la puerta ya se ve lo de dentro'); centra(pj,560,400); N(40); assert.equal(te[0].op,255);
    centra(en,500,420); es.getChild('Encombate').setNumber(1); N(20); assert.equal(en.isEffectEnabled('Silueta'),false,'a la vista, sin silueta'); muro=true; N(20); assert(en.isEffectEnabled('Silueta')&&en.layer==='Avisos','tras un muro, silueta'); es.getChild('Encombate').setNumber(0); N(1); assert(!en.isEffectEnabled('Silueta')&&en.layer==='','si no ataca, no'); assert(en.lsTapado.si,'pero sigue tapado: sin barra de vida');
    es.getChild('Encombate').setNumber(1); muro=false; centra(en,700,400); N(20); assert(en.isEffectEnabled('Silueta'),'bajo un techo'); centra(en,arb.x+36,arb.y+20); N(20); assert(en.isEffectEnabled('Silueta'),'detras de un arbol'); centra(en,560,400+C.Silueta.Alcance+20); N(20); assert(!en.isEffectEnabled('Silueta'),'lejos, no');
    capa.x=39*32; capa.y=39*32; N(1); assert.equal(sc.getObjects('Alto').length,2,'se reutilizan'); assert.equal(sc.getObjects('Alto').filter(o=>!o.hidden).length,1); sc.lsBucleE={}; capa.x=-32; capa.y=-32; N(1); assert(alto('Columna_Amarillo').x===-32,'mapa sin fin');
    sc.game.lsEnemigos=E0; Object.assign(capa,l0); Object.entries(dims).forEach(([k,f])=>{ if(f) P1[k]=f; }); }
  // fase 132 (ADR-067): mapa sin fin. Copias de los tilemaps, lo lejano pasa al otro lado con sus datos, cerca() y lo que no se toca
  { const BUC=codeMarked('// Mapas sin fin'), sc=mkMapa('Mapa_Nivel0'), pj=sc.getObjects('Player')[0], W=112*32, H=72*32; assert.equal(G('Mapa').getChild('Bucle').getAsNumber(),1); const cuenta=n=>sc.getObjects(n).length;
    const mapa=n=>{ const o=sc.createObject(n); o.getWidth=()=>W; o.getHeight=()=>H; o.getCenterXInScene=()=>o.x+W/2; o.getCenterYInScene=()=>o.y+H/2; o.getStringProperties=()=>[{name:'tilemap',value:'{}'}]; return o; };
    ['Colisiones','Suelos','Decoraciones'].forEach(mapa); sc.createObjectsFrom=l=>l.forEach(d=>{ assert(d.customSize&&d.width===W&&d.stringProperties[0].name==='tilemap'); mapa(d.name).setPosition(d.x,d.y); }); sc.getAdhocListOfAllInstances=()=>Object.values(sc.objs).flat();
    const dib=Obj.prototype.drawRectangle; delete Obj.prototype.drawRectangle; /* en el motor solo lo tienen los dibujos */ const caja=sc.createObject('Contenedor'), bala=sc.createObject('Bala'), hud=sc.createObject('ItemRecolectable'); caja.setPosition(100,200); bala.setPosition(100,200); hud.setPosition(100,200); hud.setLayer('UI_HUD'); let mov=null; caja.lsMover=(x,y)=>{ mov=[x,y]; };
    pj.setPosition(W-300,H-200); run(BUC,sc); assert.equal(cuenta('Colisiones'),1,'espera a que el mapa este montado'); sc.lsMapaEstado=true; sc.lsNivelEstado={listo:true}; run(BUC,sc); const Bu=sc.game.lsBucle;
    assert.deepEqual([cuenta('Colisiones'),cuenta('Suelos'),cuenta('Decoraciones')],[9,4,4]); assert.deepEqual([caja.x,caja.y],[W+100,H+200],'la caja del otro borde esta al lado'); assert.deepEqual(mov,[W,H]); assert.deepEqual([bala.x,hud.x,pj.x],[100,100,W-300]);
    ['Colisiones','Suelos'].forEach(n=>[[-256,-144],[256,144],[-256,144]].forEach(([x,y])=>assert.equal(sc.getObjects(n).filter(o=>pj.x+x>=o.x&&pj.x+x<o.x+W&&pj.y+y>=o.y&&pj.y+y<o.y+H).length,1,n+' cubre la pantalla')));
    assert.deepEqual(Bu.cerca(sc,100,200,5*W+90,-3*H+190),[5*W+100,-3*H+200]); pj.setPosition(-7*W+50,50); run(BUC,sc); assert.equal(caja.x,W+100,'no mira en cada fotograma'); sc.tm.t+=16; for(let i=0;i<20;i++) run(BUC,sc); assert.deepEqual([caja.x,caja.y],[-7*W+100,200]);
    const otro=mkMapa('Mapa_Nivel1'); assert.deepEqual(Bu.cerca(otro,1,2,90000,0),[1,2],'sin bucle, el mismo punto'); Obj.prototype.drawRectangle=dib; }
  // fase 132 (ADR-069): con mas de un jugador, el local es siempre Player y un enemigo va a por el vivo mas cercano
  { const sc=mkMapa('Mapa_Nivel0'), J=sc.game.lsJugador, a=sc.getObjects('Player')[0]; a.setPosition(0,0); assert.equal(J.cercano(sc,900,0),a); objDefs.JugadorRemoto=objDefs.Player; const b=sc.createObject('JugadorRemoto'); b.setPosition(1000,0); b.vars.get('Vida').getChild('Actual').setNumber(50);
    assert.deepEqual([J.todos(sc).length,J.local(sc)===a,J.cercano(sc,900,0)===b,J.cercano(sc,100,0)===a],[2,true,true,true]); assert.equal(sc.getObjects('Player').length,1,'todos() no toca la lista del motor'); b.vars.get('Vida').getChild('Actual').setNumber(0); assert.equal(J.cercano(sc,900,0),a,'un caido no cuenta'); delete objDefs.JugadorRemoto; }
  // sombras: solo el borde de un muro grueso, sin rendija donde se cruzan dos muros, y lo de SinSombra (y los volteos) no confunde
  { run(NIV,hub); const N=hub.getGame().lsNivel, S=(t,sin)=>N.sombras(t,sin||[]); assert.deepEqual(S([[-1,-1,-1],[8,8,8],[-1,-1,-1]]),[[0,34,96,8],[0,34,3,28],[93,34,3,28]],'las puntas van cerradas (fase 273)'); assert.deepEqual(S([[8]]),[[0,2,32,8],[0,2,3,28],[29,2,3,28]]); assert.deepEqual(S([[8,8],[-1,-1]],[8]),[]); assert.deepEqual(S([[-1,-1],[0x80000000|13,13],[-1,-1]],[13]),[],'volteado');
    const c=S([[8,8,8],[8,-1,-1],[8,-1,-1]]); assert(c.some(q=>q[0]===0&&q[2]===96)&&c.some(q=>q[1]===2&&q[3]>=72),'esquina cerrada: '+JSON.stringify(c)); }
  // cono de vision (fase 131): apunta con el raton, se queda quieto en pausa y falta donde Radio es 0
  { ok.ok=true; G('Mapa').getChild('Tema').setString(D0().Mapas.Nivel0.Tema); const sc=monta('Mapa_Nivel0',ok), pj=sc.getObjects('Player')[0], C=D0().Temas[D0().Mapas.Nivel0.Tema].Cono; pj.setPosition(300,300); inp('ApuntarX',300); inp('ApuntarY',500); run(NIV,sc); run(NIV,sc);
    const c=sc.getObjects('LuzCono'); assert.equal(c.length,1); assert.equal(c[0].radio,C.Radio); assert.equal(c[0].color,C.Color); assert.deepEqual([c[0].x,c[0].y,Math.round(c[0].getAngle())],[300.37,300.61,90],'nunca en linea con el borde de una sombra'); const e=sc.getVariables().get('EstadosGame').getChild('Pausa'); e.setNumber(1); inp('ApuntarX',900); run(NIV,sc); assert.equal(Math.round(c[0].getAngle()),90,'en pausa no gira'); e.setNumber(0);
    const am=D0().Temas.Amarillo, sum=(...l)=>l.map(x=>x.split(';').map(Number)).reduce((a,b)=>a.map((v,i)=>v+b[i])); sum(am.Ambiente,am.Luces[0].Color).forEach(v=>assert(v<=255,'una lampara no quema el color'));
    const s2=monta('Santuario',ok); run(NIV,s2); run(NIV,s2); assert.equal(s2.getObjects('LuzCono').length,0,'Santuario sin cono'); }
  // puertas: abrir, cerrar, no pillar a nadie, romper, cerrarse sola y recordar su estado al volver
  { const sc=mkMapa('Mapa_Nivel0'), pj=sc.getObjects('Player')[0], g=sc.getGame(), est={}, son=[]; sc.lsExpedicion={}; g.lsInv=Lib; run(codeMarked('// Sis_Enemigos: libreria'),sc); run(codeMarked('// Navegacion de enemigos'),sc); g.lsNav.todos.length=0; G('Expedicion').getChild('Estado').setString('EnCurso');
    g.lsMapa={estado:()=>new V(est,'m')}; g.lsSonido={tocar:(s,n)=>son.push(n),pide:n=>son.push(n)}; run(NIV,sc);
    const crea=(s,anim,x,y)=>{ const o=s.createObject('Puerta'), r=/_H$/.test(anim)?[x,y,x+64,y+32]:[x+8,y,x+24,y+64]; o.setPosition(x,y); o.anim=anim; o.vars.get('Id').setString('P1'); o.getHitBoxes=()=>[{vertices:[[r[0],r[1]],[r[2],r[1]],[r[2],r[3]],[r[0],r[3]]]}]; o.obs={imp:true,setImpassable(b){this.imp=b},setCost(){}}; o.getBehavior=()=>o.obs; return o; };
    const otra=anim=>{ const s=mkMapa('Mapa_Nivel0'); s.lsExpedicion={}; Object.assign(s.getGame(),{lsInv:Lib,lsEnemigos:g.lsEnemigos,lsNav:g.lsNav,lsMapa:g.lsMapa}); const o=crea(s,anim,568,384); run(PUE,s); return [s.getGame().lsPuertas,s.getGame().lsPuertas.lista(s)[0],o,s]; };
    pj.separateFromObjects=()=>{}; pj.setPosition(600,360); const o=crea(sc,'Metal_H',568,384), LP=()=>g.lsPuertas, q=()=>LP().lista(sc)[0], pasa=(n,F)=>{ for(let i=0;i<n;i++){ sc.lsInteraccion.best=null; sc.lsInteraccion.props=[]; inp('Interactuar',F&&!i?1:0); G('Interaccion').getChild('Tipo').setString(F&&!i?'Puerta':''); run(CONT,sc); run(PUE,sc); } inp('Interactuar',0); };
    pasa(2); assert(q().tapa&&o.fr===0&&o.obs.imp); assert(LP().corta(sc,600,300,600,500),'cerrada: tapa la linea'); assert(!LP().corta(sc,700,300,700,500)); assert(!g.lsEnemigos.despejado(sc,600,300,600,500)); assert(sc.lsInteraccion.props.some(t=>/^Puerta:.*Abrir.*Puerta metalica/.test(t)),sc.lsInteraccion.props.join()); assert.equal(sc.getObjects('SombraMuro').length,1);
    pasa(1,true); assert(q().abierta&&q().tapa,'mientras se abre sigue tapando'); pasa(40); assert(!q().tapa&&!o.obs.imp&&o.fr===o.getAnimationFrameCount()-2); assert.equal(sc.getObjects('SombraMuro')[0].tapaLuz,false); assert(!LP().corta(sc,600,300,600,500)); assert(sc.lsInteraccion.props.some(t=>/Cerrar/.test(t))); assert.deepEqual(son,['PuertaAbrir']);
    pj.setPosition(600,372); pasa(1,true); assert(!q().abierta,'pegado a ella se cierra: antes habia que alejarse y volver'); pasa(40); pasa(1,true); assert(q().abierta,'y se abre otra vez'); pasa(40); son.length=1;
    pj.setPosition(600,400); assert.equal(LP().cerrar(sc,q()),false,'contigo dentro no se cierra'); pasa(1,true); assert(q().abierta&&/algo en medio/.test(sc.lsAviso.texto),'y lo dice'); pasa(400); assert(q().abierta,'ni sola'); pj.setPosition(600,300); pasa(2); assert(!q().abierta&&q().tapa,'se cierra sola a los Cierra s'); assert.equal(son[1],'PuertaCerrar');
    // cosas pegadas a la puerta (fase 147): cerrada, gana lo mas cercano; la rueda y el raton cambian; abierta, va despues de lo que se puede coger
    { const E0=G('Expedicion').getChild('Mochila').toJSObject(), it=sc.createObject('ItemRecolectable'), S=()=>sc.lsSaqueo; it.setPosition(600,330); it.vars.get('ItemId').setString('Chatarra'); it.vars.get('Cantidad').setNumber(1); inp('ApuntarX',-9999); pj.setPosition(600,360); S().sel=null; pasa(1); assert.equal(S().sel,o,'puerta a 24 px, objeto a 30'); assert.equal(S().n,2);
      inp('Rueda',1); pasa(1); inp('Rueda',0); assert.equal(S().sel,it); inp('ApuntarX',570); inp('ApuntarY',386); pasa(1); assert.equal(S().sel,o,'señalarla la elige'); inp('ApuntarX',-9999); pasa(1,true); pasa(40); assert(q().abierta); S().sel=null; pasa(1); assert.equal(S().sel,it,'abierta: antes lo que se coge'); it.deleteFromScene(); LP().cerrar(sc,q()); pasa(40); G('Expedicion').getChild('Mochila').fromJSObject(E0); son.length=2; }
    pj.setPosition(600,900); LP().golpear(sc,q(),100); assert(q().tapa&&!q().rota); LP().golpear(sc,q(),100); assert(q().rota&&!q().tapa&&o.fr===o.getAnimationFrameCount()-1,'rota'); assert.deepEqual(son.slice(2),['PuertaGolpe','PuertaRota']); assert.equal(est.m.Puertas.P1.Vida,-20);
    const [,q2,o2]=otra('Metal_H'); assert(q2.rota&&!o2.obs.imp,'al volver al mapa sigue rota'); est.m={}; const [L3,q3,,s3]=otra('Blindada_V'); L3.golpear(s3,q3,9999); assert(q3.tapa,'Vida 0 = irrompible'); }
  // mensajes (fase 131, ADR-064): cada canal por su lado; el ultimo sustituye al anterior; aparecen y se van solos
  { const MEN=codeMarked('// Mensajes en pantalla'), sc=mkMapa('Mapa_Nivel0'), C=D0().Config.Mensajes, T=()=>sc.getObjects('UI_Mensaje').filter(o=>!o.hidden).map(o=>o.text); run(MEN,sc); assert.equal(sc.getObjects('UI_Mensaje').length,0);
    sc.getGame().lsMensajes.decir(sc,'Zona','Taller'); Lib.aviso(sc,'Mochila llena',1); for(let i=0;i<20;i++) run(MEN,sc); assert.deepEqual(T(),['T A L L E R','Mochila llena']); const [z,a]=sc.getObjects('UI_Mensaje'); assert.equal(z.op,255); assert(z.y<200&&a.y>500,'la zona arriba y el aviso abajo'); assert(z.tam>a.tam);
    Lib.aviso(sc,'Otra cosa',1); for(let i=0;i<20;i++) run(MEN,sc); assert.deepEqual(T(),['T A L L E R','Otra cosa']); assert.equal(sc.getObjects('UI_Mensaje').length,2,'un texto por canal');
    for(let i=0;i<(C.Zona.Entra+C.Zona.Dura+C.Zona.Sale+3)/0.016;i++) run(MEN,sc); assert.deepEqual(T(),[],'se van solos'); }
  // interiores (fase 131, ADR-065): dentro, la camara fija en el centro y lo de fuera apagado; fuera, todo vuelve; la muerte y el inventario mandan mas
  { ok.ok=true; const INT=codeMarked('// Interiores (Sis_Nivel'), sc=monta('Mapa_Nivel0',ok), pj=sc.getObjects('Player')[0], z=sc.getObjects('ZonaTrigger').find(o=>o.vars.get('Botin').getAsString()==='Cocina'), q=(n)=>{ for(let i=0;i<n;i++){ sc.lsInteraccion.best=null; run(INT,sc); run(CAM,sc); } }, cam=()=>{ const l=sc.getLayer(''); return [Math.round(l.getCameraX()),Math.round(l.getCameraY())]; };
    pj.setPosition(z.x-300,z.y+100); q(200); const Z0=sc.getLayer('').getCameraZoom(); assert(!sc.lsInteriorE.dib,'fuera no se dibuja nada');
    pj.setPosition(z.x+40,z.y+60); q(300); const I=D0().Interiores.Sala; const SR=G('ConfigGame').getChild('Video').getChild('SigueRaton'), sr0=SR.getAsNumber(); SR.setNumber(0); q(200); const sale=()=>{ const e=[[z.x+z.getWidth()/2,pj.x],[z.y+z.getHeight()/2,pj.y]].map(([m,j])=>Math.round(m+(j-m)*I.Sigue)); cam().forEach((v,i)=>assert(Math.abs(v-e[i])<=1,'cerca del centro, un poco hacia el jugador: '+cam()+' / '+e)); }; sale(); pj.setPosition(z.x+200,z.y+150); q(200); sale(); SR.setNumber(1); inp('ApuntarX',cam()[0]+4000); inp('ApuntarY',cam()[1]); const c0=cam()[0]; q(100); assert(cam()[0]>c0+5,'dentro tambien se mira hacia donde apuntas'); SR.setNumber(0); q(100); SR.setNumber(sr0);
    const Zi=sc.getLayer('').getCameraZoom(); assert(Zi<=Z0*I.ZoomMax+1e-6&&Zi>=Z0*I.ZoomMin-1e-6); assert(1280/Zi>=z.getWidth()&&720/Zi>=z.getHeight()+I.Aire,'cabe entera y con aire para el HUD'); assert.equal(sc.lsInteriorE.k,1); const d=sc.lsInteriorE.dib, r0=d.rects; q(1); assert.equal(d.rects-r0,4,'cuatro lados de sombra'); assert.equal(d.getLayer(),'Avisos');
    pj.setPosition(z.x+z.getWidth()+5,z.y+100); q(2); assert(sc.lsInteriorE.z,'en el umbral no parpadea'); pj.setPosition(z.x+z.getWidth()+60,z.y+100); q(300); assert.equal(sc.lsInteriorE.k,0); assert.equal(sc.getLayer('').getCameraZoom(),Z0,'fuera, la camara de siempre'); const r1=d.rects; q(1); assert.equal(d.rects,r1); }
  // pisos (fase 265, ADR-150): una escalera sin Destino lleva a la otra punta, con fundido y sin salir de la expedicion; hacia() da la primera del camino mas corto, tambien por una planta de en medio
  { const sc=mkMapa('Mapa_Centro'), g=sc.getGame(), pj=sc.getObjects('Player')[0]; ['ZonaTrigger','Portal'].forEach(n=>(sc.getObjects(n)||[]).slice().forEach(o=>o.deleteFromScene())); sc.lsInteriorE=sc.lsPisosE=null; run(codeMarked('// Interiores (Sis_Nivel'),sc);
    const zo=(x)=>{ const z=sc.createObject('ZonaTrigger'); z.setPosition(x,0); z.getWidth=()=>400; z.getHeight=()=>400; z.vars.get('Interior').setString('Piso'); }, po=(id,ll,x,n)=>{ const o=sc.createObject('Portal'); o.setPosition(x,100); o.anim=n>0?'EscaleraSube':'EscaleraBaja'; o.getAnimationName=()=>o.anim; Object.entries({Id:id,Llegada:ll,Nombre:String(n)}).forEach(([k,v])=>o.vars.get(k).setString(v)); o.vars.get('SalidaX').setNumber(32); o.vars.get('SalidaY').setNumber(66); return o; }; zo(1000); zo(2000);
    const a=po('A1','A2',100,1), a2=po('A2','A1',1100,0), b=po('B1','B2',1300,2); po('B2','B1',2100,1); const I=g.lsInterior, P=I.pisos(sc); assert.deepEqual(P.escaleras.map(e=>[e.de,e.a]),[[0,1],[1,0],[1,2],[2,1]]); assert.equal(I.hacia(sc,50,50,500,300),null); assert.equal(I.hacia(sc,50,50,2100,200).o,a,'a la segunda se va por la primera'); assert.equal(I.hacia(sc,1100,200,2100,200).o,b); assert.equal(I.hacia(sc,2100,200,50,50).a,1); assert.equal(I.rotulo(a),'Planta 1'); assert.equal(I.rotulo(a2),'Planta baja');
    sc.lsFuentes={}; g.lsMapa=g.lsMapa||{}; run(codeMarked('// Portales entre mapas'),sc); const E=G('Expedicion').getChild('Transito'), t0=E.getAsNumber(); E.setNumber(0); const q=sc.lsFuentes.Portal.info(a); assert.equal(q.accion,D0().Textos.Portales.EscaleraSube); pj.setPosition(100,180); q.usar(); assert.deepEqual([pj.x,pj.y],[1132,166]); assert.equal(E.getAsNumber(),0,'sigue en el mismo mapa'); const En=sc.svars.get('UI').getChild('Transiciones').getChild('Entrar'); assert.equal(En.getAsString(),'Fundido'); En.setString(''); E.setNumber(t0); }
  // Unidad pesada (fases 131 y 252): solo lanzamisiles, con su propio misil, y su explosion hiere a todos
  { const sc=mkMapa('Mapa_Nivel0'), rnd=Math.random, g=sc.getGame(); g.lsInv=Lib; run(codeMarked('// Sis_Enemigos: libreria'),sc); run(codeMarked('// Explosivos (Sis_Armas'),sc); g.lsSonido={tocar(){}};
    const saca=v=>{ Math.random=()=>v; const e=sc.createObject('UnidadPesada'); g.lsEnemigos.preparar(sc,e,'UnidadPesada',false); Math.random=rnd; return e.vars.get('Colocacion').getChild('Arma').getAsString(); }; assert.equal(saca(0.5),''); { const U=D0().Enemigos.UnidadPesada; assert.equal(U.Equipo.Arma1,'Arma_Lanzamisiles'); assert(!U.Combate.Arma.Azar,'la pesada nunca lleva francotirador'); assert(D0().Explosiones.MisilRobot.Dano*1.0<=50,'un misil no quita mas de media vida'); }
    const st=(a,p)=>Lib.statsArma(Lib.nueva(a,1),[],p); assert.equal(st('Arma_SKD9','BalaExplosiva').ExplosionProyectil,'BalaExplosiva'); assert.equal(st('Arma_SKD9').ExplosionProyectil||'',''); assert.equal(st('Arma_Lanzamisiles').ExplosionProyectil,'Misil','el del jugador'); assert.equal(st('Arma_Lanzamisiles','MisilRobot').ExplosionProyectil,'MisilRobot');
    const pj=sc.getObjects('Player')[0], P=pj.vars.get('Dano'), s=sc.createObject('Skorn'); pj.setPosition(9000,500); s.setPosition(9010,500); s.vars.get('Estado').getChild('Inicializado').setNumber(1); P.getChild('Pendiente').setNumber(0); g.lsExplosivos.explotar(sc,9000,500,'Misil','UnidadPesada'); assert.equal(P.getChild('Pendiente').getAsNumber(),D0().Explosiones.Misil.Dano); assert.equal(P.getChild('Fuente').getAsString(),'UnidadPesada'); assert(s.vars.get('Dano').getChild('Pendiente').getAsNumber()>0,'y a los suyos (ADR-157)');
    // su misil (Combate.Arma.Zona): explota al llegar a su punto aunque alli no haya nada, y su aviso en el suelo se va con el; quien se aparta mas que el radio no recibe nada
    { run(codeMarked('// Navegacion de enemigos'),sc); run(codeMarked('// Armas en mano'),sc); const W=g.lsArmas, X=g.lsExplosivos, D=D0(), ex=D.Explosiones.MisilRobot, w=W.crear(sc,s), m0=st('Arma_Lanzamisiles','MisilRobot'), tira=aparta=>{ sc.lsImpactos=[]; s.deleteFromScene(); w.setPosition(8000,500); w.setAngle(0); const bx=w.getPointX('Disparo'), by=w.getPointY('Disparo'); pj.setPosition(8000+260-pj.getWidth()/2,by-pj.getHeight()/2+aparta); P.getChild('Pendiente').setNumber(0);
        W.disparar(sc,w,m0,{id:'Lanzamisiles',dano:m0.Dano*D.Enemigos.UnidadPesada.Combate.Dano,penetracion:0,error:0,velocidad:1,enemigo:'UnidadPesada',bando:'',desde:[8000,by],hasta:260,zona:X.avisa(sc,8260,by,'MisilRobot',9)}); const b=sc.getObjects('Bala').slice(-1)[0]; assert(b&&b.lsTramo.hasta===260); assert.equal(sc.lsImpactos.length,1);
        let n=0; for(;n<200&&sc.getObjects('Bala').includes(b);n++){ b.setPosition(b.getX()+5,b.getY()); W.balas(sc); } X.paso(sc); assert(n<200,'el misil explota en su punto'); assert.equal(sc.lsImpactos.length,0,'el aviso se va con el misil'); return P.getChild('Pendiente').getAsNumber(); };
      const q=tira(0); assert(q>0&&q<=50,'de lleno, media vida como mucho: '+q); assert.equal(tira(ex.Radio+30),0,'apartarse lo esquiva'); } }
  // la caja usa la tabla de su zona al abrirse
  { ok.ok=true; const sc=monta('Mapa_Nivel0',ok); run(NIV,sc); const z=sc.getObjects('ZonaTrigger').find(o=>o.vars.get('Botin').getAsString()==='Cocina'), b=sc.createObject('Contenedor'), tira=Lib.tirar, pide=[];
    b.vars.get('Tipo').setString('Caja'); b.vars.get('Id').setString('CajaZona'); b.setPosition(z.x+30,z.y+30); sc.getObjects('Player')[0].setPosition(z.x+30,z.y+40); G('Expedicion').getChild('Estado').setString('EnCurso'); G('Expedicion').getChild('MapaActual').setString('Nivel0'); sc.getGame().lsMapa={estado:()=>G('Expedicion').getChild('Mapas').getChild('Nivel0')};
    G('Expedicion').getChild('Mapas').getChild('Nivel0').getChild('Cajas').getChild('CajaZona').getChild('Buscado').setNumber(1); Lib.tirar=function(t){ pide.push(t); return tira.call(Lib,t); }; run(CONT,sc); inp('Interactuar',1); G('Interaccion').getChild('Tipo').setString(sc.lsInteraccion.best.t); run(CONT,sc); inp('Interactuar',0); Lib.tirar=tira; assert.deepEqual(pide,['Zona_Cocina']); }
  // misiones por datos (fase 143) y botin suelto (fase 144): eventos en un mapa de verdad, con sus muros y zonas
  { ok.ok=true; const DG=G('DatosGame'), dsnap=DG.toJSObject(), psnap=G('Perfil').toJSObject(), esnap=G('Expedicion').toJSObject(), isnap=G('Input').toJSObject(); G('Mapa').getChild('Tema').setString('Amarillo'); G('Mapa').getChild('Bucle').setNumber(1);
    const EXs=G('Expedicion'), MIS=codeMarked('// Misiones (Sis_Objetos)'), prep=esc=>{ const sc=monta(esc||'Mapa_Nivel0',ok), g=sc.getGame(); g.lsMapa=map.getGame().lsMapa; g.lsProgreso=hub.getGame().lsProgreso; g.lsExpediciones=hub.getGame().lsExpediciones; run(MIS,sc); run(codeMarked('// Sis_Enemigos: libreria'),sc); sc.lsMapaEstado=true; sc.lsDichos=[]; g.lsMensajes={decir:(s,c,t)=>{ if(c==='Mision') sc.lsDichos.push(t); }};
      for(const [x,y] of [[340,340],[2500,1500]]){ const o=sc.createObject('PuntoPatrulla'); o.setPosition(x,y); } sc.getObjects('Player')[0].setPosition(340,340); run(codeHas('// Jefes (Sis_Expedicion)'),sc); return sc; };
    EXs.getChild('Estado').setString('EnCurso'); EXs.getChild('MapaActual').setString('Nivel0'); EXs.getChild('Misiones').fromJSObject({}); EXs.getChild('Mapas').fromJSObject({}); EXs.getChild('Mochila').fromJSObject([]); G('Perfil').getChild('Alijo').fromJSObject([]); G('Perfil').getChild('Mapas').fromJSObject({});
    DG.getChild('Mapas').getChild('Nivel0').getChild('Jefes').fromJSObject([]); DG.getChild('Mapas').getChild('Nivel0').getChild('Eventos').fromJSObject({Min:0,Max:0,Lista:[]});
    DG.getChild('ZonasBotin').getChild('Cocina').getChild('Suelto').fromJSObject({Tabla:'Zona_Cocina',Min:2,Max:2}); DG.getChild('TablasLoot').getChild('Zona_Cocina').getChild('Tiradas').setNumber(1); DG.getChild('Mapas').getChild('Nivel0').getChild('Suelto').fromJSObject({Tabla:'Zona_Cocina',Min:3,Max:3}); Object.keys(D0().ZonasBotin).filter(k=>k!=='Cocina').forEach(k=>['Min','Max'].forEach(q=>DG.getChild('ZonasBotin').getChild(k).getChild('Suelto').getChild(q).setNumber(0)));
    DG.getChild('Misiones').getChild('Mis_T').fromJSObject({Nombre:'T',Texto:'',Requiere:['Mis_Limpieza'],Secuencial:1,Repetir:1,Desbloquea:[],Recompensa:{Creditos:5,Items:[],Mapas:['Nivel1']},
      Objetivos:[{Tipo:'Hablar',Npc:'Encargado',Mapa:'Nivel0',Cantidad:1},{Tipo:'Matar',Enemigo:['Skorn','Vastago'],Cantidad:2},{Tipo:'Recoger',ItemId:['DiscoDatos','Chatarra'],Cantidad:1},{Tipo:'Extraer',Mapa:['Nivel0','Nivel1'],Cantidad:1}],
      Eventos:[{Mapa:'Nivel0',Objetivo:0,Accion:'Npc',Npc:'Encargado',Marca:1,Texto:'Hola'},{Mapa:'Nivel0',Objetivo:1,Accion:'Encuentro',Jefe:'SkornCapataz',Donde:{X:2500,Y:1500}},{Mapa:'Nivel0',Objetivo:1,Accion:'Encuentro',Encuentro:'Patrulla_Skorn',Alerta:0,Donde:{X:2500,Y:1500}},{Mapa:'Nivel0',Objetivo:2,Accion:'Item',ItemId:'DiscoDatos',Marca:1,Donde:{Botin:'Oficinas'}},{Mapa:'Nivel1',Accion:'Mensaje',Texto:'no'}]});
    const PM=G('Perfil').getChild('Misiones'); PM.fromJSObject({Activas:{},Hechas:{}}); let sc=prep(), MI=sc.getGame().lsMisiones, pj=sc.getObjects('Player')[0]; const act=()=>PM.toJSObject().Activas;
    assert(!hub.getGame().lsProgreso.cumple(['Mis_Limpieza'])); assert.equal(hub.getGame().lsProgreso.nombre('Mis_Limpieza'),'«Limpiar el Nivel 0»'); assert(MI.aceptar('Mis_T'));
    run(NIV,sc); run(NIV,sc); const tick=n=>{ for(let i=0;i<(n||20);i++) run(MTICK,sc); }, solido=(x,y)=>{ const A=sc.lsNivelEstado.tiles, t=A[Math.floor(y/32)][Math.floor(x/32)]; return t!==-1; };
    // botin suelto: solo la primera vez, dentro de su zona, en sitio libre
    const it=()=>sc.getObjects('ItemRecolectable'), z=sc.getObjects('ZonaTrigger').find(o=>o.vars.get('Botin').getAsString()==='Cocina'), cen=o=>[o.x+o.getWidth()/2,o.y+o.getHeight()/2]; assert.equal(it().length,5,'2 de la zona y 3 del mapa'); { const TE=D0().Temas.Amarillo.Sitios, CS=D0().Config.Sitios; it().forEach(o=>{ const c=cen(o), t=sc.lsNivelEstado.tiles[Math.floor(c[1]/32)][Math.floor(c[0]/32)], d=Lib.def(o.vars.get('ItemId').getAsString()), k=t===-1?'Suelo':Object.keys(TE).find(q=>TE[q].includes(t)); assert((d.Sitio||CS[d.Tipo]).includes(k),d.Nombre+' en '+k); }); } it().slice(0,2).forEach(o=>{ const c=cen(o); assert(c[0]>z.x-20&&c[0]<z.x+z.getWidth()+20&&c[1]>z.y-20&&c[1]<z.y+z.getHeight()+20); });
    assert.equal(sc.lsMisionE,undefined); { const NV=sc.getGame().lsNivel, s=NV.sitios(sc,null); assert(s.Mesa.length>5&&s.Estanteria.length>5&&s.Libre.length>1000&&s.Suelo.length>200&&s.Suelo.length<s.Libre.length*0.7); s.Mesa.concat(s.Estanteria).forEach(q=>assert(solido(...q),'encima del mueble')); s.Suelo.forEach(q=>sc.getObjects('Puerta').forEach(o=>assert(Math.hypot(...[cen(o)[0]-q[0],cen(o)[1]-q[1]])>=56,'no estorba en una puerta')));
      const n=s.Mesa.length; assert(NV.lugar(s,'TazaCafe')); assert.equal(s.Mesa.length,n-1,'cada sitio, una vez'); assert.equal(NV.lugar({Suelo:[[1,1]],Mesa:[]},'TazaCafe'),null,'sin mesa no sale tirada'); assert.deepEqual(NV.lugar({Suelo:[[1,1]],Mesa:[[2,2]]},'Chatarra'),[2,2],'nada en el suelo (fase 224)'); for(const z of sc.getObjects('ZonaTrigger').filter(o=>o.vars.get('Botin').getAsString())){ const q=NV.sitios(sc,z); assert(q.Mesa.length>=3&&q.Estanteria.length>=3,'la zona tiene muebles'); } }
    // NPC en el mapa: lejos del jugador, con marca; hablar cuenta y da paso al siguiente objetivo
    tick(); const n=sc.getObjects('Vendedor')[0]; assert(n&&n.vars.get('Id').getAsString()==='Encargado'); assert(Math.hypot(cen(n)[0]-340,cen(n)[1]-340)>=700); assert(sc.lsMisionE.dib,'marca en el borde'); assert.equal(sc.getObjects('Skorn').length,0,'lo del objetivo 1 espera'); assert.deepEqual(MI.lineas(),['T: Hablar con Encargado']);
    MI.evento('Matar',{Enemigo:'Skorn',Mapa:'Nivel0'}); assert.equal(MI.cuanto('Mis_T',1),0,'secuencial: aun no toca');
    pj.setPosition(n.x+10,n.y+10); tick(1); { const q=sc.lsFuentes.Vendedor.info(n); assert.equal(q.nombre,'Encargado'); q.usar(); } assert(/Encargado: Hola/.test(sc.lsAviso.texto)); assert(!MI.falta('Mis_T',0)); tick(1); assert(sc.lsDichos.some(t=>/Hablar con Encargado \(hecho\)/.test(t)),'lo dice');
    // ahora toca el encuentro: el jefe y su grupo, con Id de mision
    tick(); const ids=()=>sc.lsSeguidos.map(s=>s.id).filter(i=>/^Mision_/.test(i)).sort(); assert.deepEqual(ids(),['Mision_Mis_T_1_0','Mision_Mis_T_2_0','Mision_Mis_T_2_1','Mision_Mis_T_2_2']); assert.equal(sc.lsJefes.length,1); assert.equal(Object.keys(EXs.toJSObject().Mapas.Nivel0.Eventos).length,3); tick(); assert.equal(ids().length,4,'una sola vez');
    // salir y volver: el NPC ya no hace falta y el jefe vuelve como jefe (los demas los recrea lsMapa)
    sc.getGame().lsMapa.volcar(sc); assert.equal(EXs.toJSObject().Mapas.Nivel0.Vivos.Mision_Mis_T_1_0.Jefe,'SkornCapataz'); sc=prep(); MI=sc.getGame().lsMisiones; run(NIV,sc); run(NIV,sc); tick(); assert.equal(it().length,0,'el botin suelto no se repite: lo trae lsMapa'); assert.equal(sc.getObjects('Vendedor').length,0); assert.deepEqual(ids(),['Mision_Mis_T_1_0']); assert.equal(sc.lsJefes.length,1);
    MI.evento('Matar',{Enemigo:'RobotGuardia',Mapa:'Nivel0'}); MI.evento('Matar',{Enemigo:'Skorn',Mapa:'Nivel0'}); MI.evento('Matar',{Enemigo:'Vastago',Mapa:'Nivel1'}); assert.deepEqual(MI.pendientes('Mis_T'),[2]); tick(); const d=it()[0]; assert.equal(d.vars.get('ItemId').getAsString(),'DiscoDatos'); assert(solido(...cen(d)),'en una mesa'); const zo=sc.getObjects('ZonaTrigger').find(o=>o.vars.get('Botin').getAsString()==='Oficinas'); assert(cen(d)[0]>zo.x-20&&cen(d)[0]<zo.x+zo.getWidth()+20);
    // llevarlo encima cuenta durante la expedicion; extraer cierra el ultimo y se asegura todo
    Lib.meter(EXs.getChild('Mochila'),Lib.nueva('DiscoDatos',1),'Mochila'); assert(!MI.falta('Mis_T',2)); MI.evento('Extraer',{Mapa:'Nivel0'}); MI.consolidar(); assert.deepEqual(act().Mis_T.Progreso,{0:1,1:2,3:1}); EXs.getChild('Estado').setString('Terminada'); assert(!MI.completa('Mis_T'),'falta traerlo'); const kt=Lib.nueva('DiscoDatos',1); kt.Estado.Kit=1; Lib.meter(G('Perfil').getChild('Alijo'),kt,'Alijo'); assert(!MI.completa('Mis_T'),'lo del kit no vale'); Lib.meter(G('Perfil').getChild('Alijo'),Lib.nueva('DiscoDatos',1),'Alijo');
    assert.equal(G('Perfil').getChild('Mapas').hasChild('Nivel1'),false); assert(MI.entregar('Mis_T')); assert.equal(G('Perfil').getChild('Mapas').getChild('Nivel1').getAsNumber(),2,'entregarla descubre su mapa'); assert(MI.hecha('Mis_T')&&hub.getGame().lsProgreso.tiene('Mis_T')); assert(MI.aceptar('Mis_T'),'Repetir'); assert.equal(MI.cuanto('Mis_T',0),0);
    // en el Santuario los sucesos sin Mapa se guardan ya
    DG.getChild('Misiones').getChild('Mis_F').fromJSObject({Nombre:'F',Texto:'',Requiere:[],Recompensa:{Creditos:1,Items:[]},Objetivos:[{Tipo:'Fabricar',ItemId:'Cinta',Cantidad:2},{Tipo:'Matar',Arma:'Pistola',Cantidad:1}]}); MI.aceptar('Mis_F'); MI.evento('Fabricar',{Receta:'Rec_Cinta',ItemId:'Cinta'}); assert.equal(act().Mis_F.Progreso[0],1); assert.deepEqual([MI.texto('Mis_F',0),MI.texto('Mis_F',1)],['Fabricar Sellador de cinta 1/2','Matar enemigos con Pistola']);
    DG.fromJSObject(dsnap);
    // todas las misiones de verdad: cada evento encuentra sitio en su mapa y hace lo suyo; textos en los dos idiomas; y el botin suelto de cada mapa
    for(const mapa of Object.keys(D0().Mapas)){ const M=D0().Mapas[mapa]; EXs.getChild('MapaActual').setString(mapa); EXs.getChild('Mapas').fromJSObject({}); EXs.getChild('Misiones').fromJSObject({}); EXs.getChild('Estado').setString('EnCurso'); G('Mapa').getChild('Tema').setString(M.Tema); const sc=prep(M.Escena), MI=sc.getGame().lsMisiones; run(NIV,sc); run(NIV,sc);
      const n=sc.getObjects('ItemRecolectable').length; zs=M.Ficha.ZonasBotin.map(z=>D0().ZonasBotin[z].Suelto); assert(n>=M.Suelto.Min+zs.reduce((t,z)=>t+z.Min,0)*0.8&&n<=M.Suelto.Max+zs.reduce((t,z)=>t+z.Max,0),mapa+': '+n+' cosas sueltas');
      for(const [id,m] of Object.entries(D0().Misiones)) (m.Eventos||[]).forEach((e,k)=>{ if(e.Mapa!==mapa) return; sc.lsMisionE={hechos:{},vivos:{},t:0,dib:null}; const pr={}; m.Objetivos.forEach((o,i)=>{ if(i<(e.Objetivo||0)) pr[i]=o.Cantidad; }); G('Perfil').getChild('Misiones').fromJSObject({Activas:{[id]:{Progreso:pr}},Hechas:{}}); G('Perfil').getChild('Alijo').fromJSObject([]); MI.eventos(sc,mapa); assert(sc.lsMisionE.hechos[id+'_'+k],id+': el evento '+k+' no sale en '+mapa); }); }
    // eventos del mapa (fase 160): cada uno sale en sus mapas, con su sitio y su aviso; la pelea crea dos bandos que vuelven con su color
    { const DE=G('ConfigGame').getChild('Debug').getChild('Evento'), Ti=EXs.getChild('Tiempo'); G('Perfil').getChild('Misiones').fromJSObject({Activas:{},Hechas:{}});
      const ve=mapa=>{ const M=D0().Mapas[mapa]; EXs.getChild('MapaActual').setString(mapa); EXs.getChild('Misiones').fromJSObject({}); EXs.getChild('Estado').setString('EnCurso'); G('Mapa').getChild('Tema').setString(M.Tema); const sc=prep(M.Escena); run(NIV,sc); run(NIV,sc); return sc; }, tk=(sc,n)=>{ for(let i=0;i<(n||20);i++) run(MTICK,sc); };
      for(const [mapa,M] of Object.entries(D0().Mapas)) for(const {Evento} of M.Eventos.Lista){ DE.setString(Evento); EXs.getChild('Mapas').fromJSObject({}); Ti.setNumber(0); let sc=ve(mapa); const E=D0().Eventos[Evento], base=sc.getObjects('ItemRecolectable').length; tk(sc); assert.deepEqual(Object.keys(sc.lsMisionE.hechos),[],'aun no'); Ti.setNumber(5); tk(sc);
        const H=sc.lsMisionE.hechos; assert.equal(Object.keys(H).length,E.Acciones.length,Evento); assert.equal(sc.lsDichos.join(),E.Texto); assert(Math.hypot(H.Evento0_0.s[0]-340,H.Evento0_0.s[1]-340)>=700); assert(D0().Idiomas.Traducciones.en.Eventos[Evento].Texto);
        const n=(sc.lsSeguidos||[]).filter(s=>/^Mision_Evento0_/.test(s.id)); assert.equal(n.length,E.Acciones.reduce((t,a)=>t+(a.Jefe?1:a.Encuentro?D0().Encuentros[a.Encuentro].Cantidad:a.Bandos?a.Bandos.reduce((q,b)=>q+D0().Encuentros[b.Encuentro].Cantidad,0):0),0),Evento+': enemigos'); assert.equal(sc.getObjects('ItemRecolectable').length>base,E.Acciones.some(a=>a.Accion==='Botin'),Evento+': botin');
        if(E.Acciones[0].Accion==='Pelea'){ const q=b=>n.filter(s=>s.o.lsBando===b); assert.equal(q('Centinelas').length,3); assert.equal(q('Renegados').length,3); assert.equal(q('Renegados')[0].o.color,D0().Bandos.Renegados.Color); const c=b=>q(b)[0].o; assert(Math.hypot(c('Centinelas').x-c('Renegados').x,c('Centinelas').y-c('Renegados').y)>60,'separados'); }
        sc.getGame().lsMapa.volcar(sc); sc=ve(mapa); const antes=sc.getObjects('ItemRecolectable').length; tk(sc); assert.equal(Object.keys(sc.lsMisionE.hechos).length,E.Acciones.length,'al volver sigue'); assert.equal(sc.lsDichos.length,0,'sin repetir el aviso'); assert.equal(sc.getObjects('ItemRecolectable').length,antes,'ni el botin'); }
      // sorteo: entre Min y Max, sin repetir, una vez por expedicion
      DE.setString(''); const sc=ve('Nivel1'), MI=sc.getGame().lsMisiones, vistos=new Set(), nn=new Set(); for(let i=0;i<200;i++){ EXs.getChild('Mapas').fromJSObject({}); EXs.getChild('Semilla').setNumber(i+1); const l=MI.sorteo('Nivel1',100); nn.add(l.length); l.forEach(q=>{ vistos.add(q.Evento); assert(q.T>=100); }); assert.equal(new Set(l.map(q=>q.Evento)).size,l.length); assert.deepEqual(MI.sorteo('Nivel1',900),l); } assert.deepEqual([...nn].sort(),[0,1,2]); assert.equal(vistos.size,D0().Mapas.Nivel1.Eventos.Lista.length); Ti.setNumber(0); }
    { const ES=D0(), EN=D0().Idiomas.Traducciones.en; for(const [id,m] of Object.entries(ES.Misiones)){ const t=EN.Misiones[id]||{}; assert(t.Nombre&&t.Texto,id+' sin ingles'); m.Objetivos.forEach((o,i)=>['Nombre','Texto'].forEach(c=>assert(!o[c]||((t.Objetivos||[])[i]||{})[c],id+'.Objetivos.'+i+'.'+c+' sin ingles'))); (m.Eventos||[]).forEach((e,i)=>assert(!e.Texto||((t.Eventos||[])[i]||{}).Texto,id+'.Eventos.'+i+' sin ingles')); }
      for(const [id,d] of Object.entries(ES.Items)) if(d.Tipo!=='moneda') assert(d.Icono&&EN.Items[id]&&(EN.Items[id].Nombre||d.Tipo==='arma')&&EN.Items[id].Descripcion,id+': icono e ingles'); }
    // la tienda ensena todo lo que vende (cabe en su cuadricula)
    { const CO=hub.getGame().lsComercio, PG=hub.getGame().lsProgreso, c0=PG.cumple; for(const todo of [0,1]){ if(todo) PG.cumple=()=>true; for(const [v,d] of Object.entries(D0().Vendedores)) for(const c of CO.categorias(v)) assert.equal(CO.stock(v,c.cat).length,d.Vende.filter(q=>CO.catDe(q.ItemId)===c.cat&&PG.cumple(q.Requiere)&&!(PG.esMejora(q.ItemId)&&PG.tiene(q.ItemId))).length,v+': '+c.cat); } PG.cumple=c0; }
    DG.fromJSObject(dsnap); G('Perfil').fromJSObject(psnap); EXs.fromJSObject(esnap); G('Input').fromJSObject(isnap); }
  // HUD: sin arma no hay panel de arma; con arma, balas, reserva y color de aviso
  { const sc=mkMapa('Mapa_Nivel1'), H=D0().Config.HUD, v=sc.createObject('Texto_Vida'), b=sc.createObject('Texto_MunicionActual'), n=sc.createObject('Texto_NombreArmaActual'), AA=G('Expedicion').getChild('ArmaActual'), nom=sc.getObjects('Player')[0].vars.get('Armas').getChild('Slots').getChild('NombreActual');
    nom.setString(''); run(HUDC,sc); assert(b.hidden&&n.hidden,'Santuario o sin arma'); const R=()=>{ const d=sc.lsHud.dib, r0=d.rects; run(HUDC,sc); return d.rects-r0; }; assert.equal(R(),2,'solo el panel de vida'); sc.lsExpedicion={}; assert.equal(R(),4,'en el mapa, tambien el del ruido');
    nom.setString('Pistola'); AA.getChild('Cargador').setNumber(12); AA.getChild('Reserva').setNumber(48); AA.getChild('Stats').getChild('CapacidadCargador').setNumber(12); assert.equal(R(),8); assert.equal(b.text,'12'); assert.equal(b.color,H.Arma.Color); assert(sc.getObjects('UI_Inv_Texto').some(o=>o.text==='/ 48'&&!o.hidden));
    AA.getChild('Cargador').setNumber(3); run(HUDC,sc); assert.equal(b.color,H.Arma.ColorBajo); const tc=G('ConfigGame').getChild('Input').getChild('Tactil'), t0=tc.getAsNumber(); tc.setNumber(1); run(HUDC,sc); assert(b.y<200,'con botones tactiles se aparta'); tc.setNumber(t0); v.hide(true); run(HUDC,sc); assert(b.hidden,'se oculta con el resto del HUD'); }
  Object.keys(extra).forEach(k=>delete P0[k]); snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
// fase 161: arsenal. Cada arma tiene dibujo, icono, sonido propio, ingles, y dispara de verdad lo que dicen sus datos; las que llevan los robots alcanzan a su distancia
{ const D=G('DatosGame').toJSObject(), EN=D.Idiomas.Traducciones.en.Items, sc=mkMapa('Mapa_Nivel0'), g=sc.getGame(); g.lsInv=Lib; run(codeMarked('// Armas en mano'),sc); const W=g.lsArmas, an=o=>proj.objects.find(x=>x.name===o).animations.map(a=>a.name), AN=an('Arma'), IC=an('UI_Inv_Icono'), SU=an('ItemRecolectable'), BA=an('Bala'), son=new Set(); assert(Object.keys(D.Armas).length>=30);
  for(const [id,a] of Object.entries(D.Armas)){ const [k,it]=Object.entries(D.Items).find(([,i])=>i.Tipo==='arma'&&i.ArmaId===id); assert(AN.includes(W.dibujo(id))&&IC.includes(it.Icono)&&SU.includes(it.Icono),id+': dibujo e icono'); assert(EN[k].Descripcion,id+': ingles'); assert.equal(Lib.nombreArma(id),it.Nombre); assert(D.Sonidos[a.Feedback.Sonido],id); son.add(a.Feedback.Sonido);
    const arma=sc.createObject('Arma'), n0=sc.getObjects('Bala').length, st=Lib.statsArma(Lib.nueva(k,1)); arma.lsDueno={}; W.disparar(sc,arma,st,{id,dano:st.Dano,enemigo:''}); const bs=sc.getObjects('Bala').slice(n0), q=D.Proyectiles[a.TipoProyectil]; assert.equal(bs.length,a.Proyectiles,id+': proyectiles'); assert(BA.includes(q.Animacion),id); assert.equal(bs[0].vars.get('VelocidadMax').getAsNumber(),q.Velocidad); assert.equal(bs[0].lsTramo.aturde,a.Aturde||0); assert.equal(bs[0].vars.get('ExplosionPropia').getAsString(),q.Explosion||''); }
  assert.equal(son.size,Object.keys(D.Armas).length,'cada una suena distinto'); for(const [n,l] of Object.entries(AZAR)) for(const z of l) assert(D.Armas[D.Items[z.ItemId].ArmaId].DistanciaMax>=D.Enemigos[n].Combate.Distancia.Ataque,n+': '+z.ItemId);
  // calidad = precio: a mas calidad, mas valor de media
  const v=[0,1,2,3,4,5].map(r=>{ const l=Object.values(D.Items).filter(i=>i.Tipo==='arma'&&i.Rareza===r).map(i=>i.Valor); return l.reduce((a,b)=>a+b,0)/l.length; }); v.slice(1).forEach((x,i)=>assert(x>v[i],'calidad '+(i+1)+': '+v)); }
// familias de armas (P1.4): cada una se nota distinta (retroceso, destello, casquillo), el arma solo cambia lo suyo, y los casquillos no quitan sitio a los demas efectos
{ const sc=mkMapa('Mapa_Nivel0'), g=sc.getGame(), D=G('DatosGame').toJSObject(), FM=D.Config.Familias; g.lsInv=Lib; run(LIB,sc); g.lsSonido={tocar(){}}; run(codeMarked('// Efectos visuales (Sis_Objetos'),sc); run(codeMarked('// Armas en mano'),sc); const W=g.lsArmas;
  assert.deepEqual([W.cfg('Escopeta').Retroceso,W.cfg('Escopeta').Casquillo,W.cfg('Escopeta').PausaTope],[FM.Pesada.Retroceso,'Cartucho',D.Config.FeedbackArma.PausaTope],'base < familia < arma'); assert.equal(W.cfg('Pistola').Fogonazo,FM.Ligera.Fogonazo);
  const fs=Object.entries(FM); for(const [n,a] of fs) for(const [m,b] of fs) if(n<m) assert(Object.keys(a).filter(c=>typeof a[c]==='number'?Math.max(a[c],b[c])>=1.3*Math.min(a[c],b[c]):a[c]!==b[c]).length>=4,n+' y '+m+' se parecen demasiado');
  const media=f=>{ const l=Object.keys(D.Armas).filter(k=>D.Armas[k].Familia===f).map(k=>W.cfg(k).Retroceso); return l.reduce((a,b)=>a+b,0)/l.length; }; assert(media('Pesada')>2*media('Automatica'),'pesada: el doble de retroceso');
  const arma=sc.createObject('Arma'), pl=sc.getObjects('Player')[0]; arma.lsDueno={}; const tira=(id,ang)=>{ arma.setPosition(pl.x,pl.y); arma.setAngle(ang); const [k]=Object.entries(D.Items).find(([,i])=>i.Tipo==='arma'&&i.ArmaId===id); W.disparar(sc,arma,Lib.statsArma(Lib.nueva(k,1)),{id,dano:1,enemigo:''}); }, cas=()=>sc.getObjects('Casquillo');
  tira('Pistola',0); assert.equal(cas().length,1); assert.equal(cas()[0].ang,-115,'salta hacia atras'); tira('Rifle',180); assert.equal(cas()[1].ang,-65); tira('Escopeta',0); assert.equal(cas().length,3,'uno por disparo, no por perdigon'); assert.equal(cas()[2].c1,D.VFX.Cartucho.Color); for(const id of ['Revolver','PulsoP1','Lanzamisiles']) tira(id,0); assert.equal(cas().length,3,'sin casquillo');
  for(let i=0;i<100;i++) tira('Vibora',0); assert(cas().length<=D.Config.VFX.Max/2,'con tope'); sc.lsVfx.vivos.length=D.Config.VFX.Max/2; assert.equal(g.lsFx.crear(sc,'Casquillo',pl.x,pl.y),null); assert(g.lsFx.crear(sc,'Chispas',pl.x,pl.y),'lo importante aun cabe'); }
// fase 141: armas por datos (base, Pon, dibujo compartido), gatillo al apretar, sacar balas, aturdir
{ const D0=()=>G('DatosGame').toJSObject(), DG=G('DatosGame'), snap=['Expedicion','Perfil','Input','DatosGame'].map(n=>[n,G(n).toJSObject()]), sc=mkMapa('Mapa_Nivel0'), g=sc.getGame(); g.lsInv=Lib; Lib; run(LIB,sc); g.lsSonido={tocar(){}};
  run(codeMarked('// Armas en mano'),sc); const W=g.lsArmas, LI=g.lsInv, I=G('Input'), pl=sc.getObjects('Player')[0], pv=pl.vars; assert.equal(typeof W.version,'number');
  // un accesorio cambia textos (Pon) y numeros que el arma ni declara (Config.ArmaBase)
  DG.getChild('Items').getChild('T_Nucleo').fromJSObject(Object.assign({},D0().Items.MiraHolo,{Ranura:'Nucleo',Pon:{TipoDisparo:'Auto',TipoProyectil:'BalaExplosiva'},Mult:{Dano:0.5},Suma:{Aturde:0.4,Critico:0.1}}));
  DG.getChild('Armas').getChild('T_Arma').fromJSObject(Object.assign({},D0().Armas.Pistola,{Dibujo:'Rifle'})); DG.getChild('Items').getChild('Arma_T').fromJSObject(Object.assign({},D0().Items.Arma_Pistola,{ArmaId:'T_Arma'}));
  const a=LI.nueva('Arma_T',1); a.Estado.Piezas={Nucleo:LI.nueva('T_Nucleo',1)}; const st=LI.statsArma(a); assert.deepEqual([st.TipoDisparo,st.ExplosionProyectil,st.Dano,st.Aturde,st.Critico],['Auto','BalaExplosiva',10,0.4,0.1]); assert.equal(LI.statsArma(LI.nueva('Arma_T',1)).TipoDisparo,'Semiautomatico');
  assert.equal(W.dibujo('T_Arma'),'Rifle'); assert.equal(W.dibujo('Pistola'),'Pistola');
  // gatillo: dispara al apretar una sola vez, y recuerda el clic un momento
  const S=()=>I.getChild('DisparoSoltar').getAsNumber(), t=(c,d,n)=>{ for(let i=0;i<(n||1);i++){ inp('Click',c); inp('Disparo',d); inp('DisparoSoltar',0); W.gatillo(sc); } }, ta=G('ConfigGame').getChild('Input').getChild('Tactil'), t0=ta.getAsNumber(); ta.setNumber(0); pv.get('Rodar').getChild('Activo').setNumber(0);
  t(1,1); assert.equal(S(),0,'apretado desde antes de empezar: nada'); t(0,0); t(1,1); assert.equal(S(),1,'al apretar'); t(1,1,20); assert.equal(S(),0,'mantener no repite'); t(0,0); assert.equal(S(),0,'soltar no dispara'); t(1,0); assert.equal(S(),0,'clic en un objeto del suelo: no'); t(1,1); assert.equal(S(),0,'ni al seguir apretando');
  ta.setNumber(1); inp('DisparoSoltar',1); W.gatillo(sc); assert.equal(S(),1,'tactil: al soltar, como siempre'); ta.setNumber(t0);
  // sacar balas: a la mochila, y lo que no cabe se queda
  const M=G('Expedicion').getChild('Mochila'), p=LI.nueva('Arma_Pistola',1); p.Estado.Cargador=9; M.fromJSObject([]); G('Expedicion').getChild('Estado').setString('EnCurso'); assert.equal(LI.descargar(p,M,'Mochila'),0); assert.deepEqual(M.toJSObject().map(e=>[e.ItemId,e.Cantidad]),[[LI.municionDe('9mm'),9]]); assert.equal(LI.descargar(p,M,{w:0,h:0}),0,'se apila donde ya hay'); M.fromJSObject([]); assert.equal(LI.descargar(p,M,{w:0,h:0}),9);
  // lo del kit inicial no se vende ni se mezcla, tampoco pasando sus balas por el cargador (fase 142)
  { const kb=LI.nueva('Municion_9mm',5), nb=LI.nueva('Municion_9mm',5); kb.Estado.Kit=1; M.fromJSObject([]); LI.meter(M,nb,'Mochila'); LI.meter(M,kb,'Mochila'); assert.equal(M.toJSObject().length,2,'pilas aparte'); assert.equal(LI.ordenar(M.toJSObject(),{w:6,h:6}).length,2);
    M.fromJSObject([]); const q=LI.nueva('Arma_Pistola',1); q.Estado.Cargador=9; q.Estado.BalasKit=4; assert.equal(LI.descargar(q,M,'Mochila'),0); assert.deepEqual(M.toJSObject().map(e=>[e.Cantidad,LI.esKit(e)]),[[4,true],[5,false]]);
    run(codeMarked('// Sis_Comercio'),hub); const CO=hub.getGame().lsComercio; assert.equal(CO.precioVenta('Armero',kb),0); assert(CO.precioVenta('Armero',nb)>0);
    const o=LI.soltar(sc,{ItemId:'Arma_Pistola',Cantidad:1,Cargador:3,Kit:1},0,0); assert.equal(o.vars.get('Kit').getAsNumber(),1,'en el suelo sigue siendo del kit'); o.deleteFromScene(); }
  // aturdir: quieto y sin atacar; luego, inmune un rato
  run(codeMarked('// Sis_Enemigos: libreria'),sc); run(codeMarked('// Navegacion de enemigos'),sc); run(codeMarked('// IA de enemigos')+'\n'+codeMarked('// Ataques de jefe'),sc); run(codeMarked('// Explosivos (Sis_Armas'),sc); const E=g.lsEnemigos, CA=D0().Config.Aturdir, mk=(n,x)=>{ const e=sc.createObject(n); e.setPosition(x,9000); E.preparar(sc,e,n,false); e.vars.get('Estado').getChild('Inicializado').setNumber(1); return e; };
  const e=mk('Skorn',9000), b=mk('SkornBruto',9020), ia=e.vars.get('IA').getChild('Ataca'), IAJ=codeMarked('// IA de enemigos')+'\n'+codeMarked('// Ataques de jefe'), pasa=s=>{ for(let i=0;i<Math.ceil(s/0.016);i++){ sc.tm.t+=16; run(IAJ,sc); } }; pasa(0.05);
  assert(E.aturdir(e,1)); assert(!E.aturdir(e,1),'aturdido no se vuelve a aturdir'); e.vars.get('Ataque').getChild('Fase').setNumber(1); ia.setNumber(1); pasa(0.03); assert.equal(ia.getAsNumber(),0); assert.equal(e.vars.get('Ataque').getChild('Fase').getAsNumber(),0,'corta el golpe'); assert(E.aturdido(e)); pasa(1); assert(!E.aturdido(e)); assert(!E.aturdir(e,1),'inmune'); pasa(CA.Inmune+0.1); assert(E.aturdir(e,1));
  assert(E.aturdir(b,1)); assert(Math.abs(b.lsAturde.t-D0().Enemigos.SkornBruto.Stats.Aturde)<1e-9,'aguante por datos'); const c=mk('Skorn',9040); g.lsExplosivos.explotar(sc,9040,9000,'Fragmentacion'); assert(E.aturdido(c),'la explosion aturde'); const d=mk('Skorn',12000); DG.getChild('Explosiones').getChild('Fragmentacion').getChild('Dano').setNumber(0); DG.getChild('Explosiones').getChild('Fragmentacion').getChild('DanoMin').setNumber(0); assert.equal(g.lsExplosivos.explotar(sc,12000,9000,'Fragmentacion'),1,'aturdidora: sin dano'); assert(E.aturdido(d)); assert.equal(d.vars.get('Dano').getChild('Pendiente').getAsNumber(),0);
  // golpe (P1.5): te sigue mientras lo prepara, fija la direccion Fija s antes y ya no gira; pinta donde cae. Con esos datos, rodar 0,1 s despues de fijarse saca del golpe y andar no
  { const pl=sc.getObjects('Player')[0], px=pl.x, py=pl.y, o=mk('Skorn',50000), At=o.vars.get('Ataque').getChild('Fase'), Mi=()=>o.vars.get('IA').getChild('Mirada').getAsNumber(), GG=D0().Enemigos.Skorn.Combate.Golpe, a=()=>Math.atan2(pl.getCenterYInScene()-o.getCenterYInScene(),pl.getCenterXInScene()-o.getCenterXInScene())*180/Math.PI, cerca=(x,y,m)=>assert(Math.abs(x-y)<0.5,m+': '+x+' / '+y);
    pl.setPosition(50030,9000); pasa(0.3); assert(o.lsIA.objetivo===pl); At.setNumber(1); pasa(0.05); cerca(Mi(),a(),'mira al jugador'); pl.setPosition(50000,9030); pasa(0.016); cerca(Mi(),a(),'le sigue al preparar'); assert(sc.lsDibGolpe,'pinta el aviso');
    pasa(GG.Preparacion-GG.Fija); const m0=Mi(); pl.setPosition(49970,9000); pasa(0.1); cerca(Mi(),m0,'fijado'); At.setNumber(2); pasa(0.1); cerca(Mi(),m0,'tampoco gira al golpear'); At.setNumber(3); pasa(0.1); cerca(Mi(),m0,'ni al recuperarse'); At.setNumber(0); pasa(0.2); cerca(Mi(),a(),'luego se vuelve'); assert.equal(o.lsIA.tGolpe,0);
    const J=D0().Config.Jugador, L2=D0().Config.Golpe.Lado/2+16; Object.entries(D0().Enemigos).filter(([,d])=>d.Combate.Tipo==='melee').forEach(([n,d])=>{ const q=d.Combate.Golpe; assert(q.Preparacion>q.Fija&&J.Rodar.Velocidad*(q.Fija-0.1)>L2,n+': rodar lo esquiva'); assert(J.Base.VelocidadAndar*q.Fija<L2,n+': andar de lado no basta'); });
    o.deleteFromScene(); pl.setPosition(px,py); }
  // empujar (P1.3): por arma y peso, los perdigones se suman con un tope, y una bala real empuja en su direccion
  { const CE=D0().Config.Empuje, solo=(o,px)=>assert(E.empujar(o,px,1,0));
    const cerca=(a,b,m)=>assert(Math.abs(a-b)<=1.5,m+': '+a+' y no '+b);
    const s=mk('Skorn',20000), q=mk('SkornBruto',30000), u=mk('Skorn',40000); pasa(0.02); for(const o of [s,q,u]) o.lsIA.t=99; // no piensan: solo se mide el empuje
    solo(s,20); solo(q,20); for(let i=0;i<9;i++) solo(u,13); const x=[s.x,q.x,u.x]; assert(!E.empujar(s,0,1,0)&&!E.empujar(s,5,0,0)); pasa(0.02); assert(s.x-x[0]>4,'sale rapido'); assert(E.empujar(s,0.001,1,0),'mientras va, suma'); pasa(0.28);
    cerca(s.x-x[0],20,'peso 1'); cerca(q.x-x[1],20/D0().Enemigos.SkornBruto.Stats.Peso,'el pesado se mueve menos'); cerca(u.x-x[2],CE.Max,'tope');
    assert(!E.empujar(s,20,1,0),'recien empujado: descansa'); pasa(CE.Cada); assert(E.empujar(s,20,1,0)); s.lsEmpuje=null; s.lsPeso=0; assert(!E.empujar(s,20,1,0),'peso 0: nada lo mueve'); s.lsPeso=1; s.vars.get('Estado').getChild('Muriendo').setNumber(1); assert(!E.empujar(s,20,1,0));
    const A0=D0().Armas, por=k=>(A0[k].Empuje||0)*A0[k].Proyectiles; assert(por('Pistola')===0&&por('Escopeta')>=30,'se distingue pistola de escopeta');
    const w=mk('Skorn',50000); pasa(0.02); g.lsExplosivos.explotar(sc,49980,9000,'Misil'); assert(w.lsEmpuje&&w.lsEmpuje.x>0&&Math.abs(w.lsEmpuje.y)<w.lsEmpuje.x,'una explosion aparta hacia fuera'); }
  snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
// fase 146: marca de comprado (vender, juntar, suelo, guardar, fabricar, extraer) y entregar desde la mochila
{ const snap=['Expedicion','Perfil'].map(n=>[n,G(n).toJSObject()]), PF=G('Perfil'), M=PF.getChild('Mochila'), A=PF.getChild('Alijo'); run(codeMarked('// Sis_Comercio'),hub); const CO=hub.getGame().lsComercio, MI=hub.getGame().lsMisiones, L=hub.getGame().lsInv;
  const com=(id,n)=>{ const e=L.nueva(id,n||1); e.Estado.Comprado=1; return e; }; M.fromJSObject([]); A.fromJSObject([]); PF.getChild('Creditos').setNumber(5000);
  // fase 246 (ADR-136): lo comprado que tiene su hueco libre se pone solo; lo demas, a la mochila; lo puesto no se cambia y un trato que falla lo deja todo como estaba
  { const J=G('ConfigGame').getChild('Juego').getChild('EquiparSolo'), P0=G('Perfil'), eq=P0.getChild('Equipo'), e0=eq.toJSObject(), m0=M.toJSObject(), c0=CO.creditos().getAsNumber(), vac=()=>Object.keys(L.huecos()).forEach(k=>eq.getChild(k).fromJSObject(L.vacio())), It=G('DatosGame').getChild('Items').toJSObject(), pz=Object.keys(It).find(k=>It[k].Tipo==='pieza'&&It[k].Parte==='Torso'), mo=Object.keys(It).filter(k=>It[k].Tipo==='mochila').pop(), pon=id=>Object.assign(L.nueva(id,1),{Tienda:{Precio:10,Coste:{}}}), en=k=>eq.getChild(k).toJSObject().ItemId||'';
    J.setNumber(1); CO.creditos().setNumber(1000); vac(); M.fromJSObject([]); const h=Object.keys(L.huecos()).find(k=>L.encaja(It[pz],k)), hm=Object.keys(L.huecos()).find(k=>L.encaja(It[mo],k)); assert(CO.trato('Armero',[pon(pz),pon(pz),pon(mo)],[]).ok);
    assert.equal(en(h),pz); assert.equal(en(hm),mo); assert(L.comprado(eq.getChild(h).toJSObject())&&!eq.getChild(h).toJSObject().Tienda,'puesto, pero sigue siendo comprado'); assert.deepEqual(M.toJSObject().map(e=>e.ItemId),[pz],'el segundo, guardado'); assert.equal(CO.creditos().getAsNumber(),970);
    vac(); M.fromJSObject([]); for(let i=0;i<99&&!L.meter(M,L.nueva(pz,1),'Mochila');i++); const antes=JSON.stringify([eq.toJSObject(),M.toJSObject()]); assert.equal(CO.trato('Armero',[pon(pz),pon(pz)],[]).motivo,'SinSitio'); assert.equal(JSON.stringify([eq.toJSObject(),M.toJSObject()]),antes,'todo o nada'); assert.equal(CO.creditos().getAsNumber(),970);
    J.setNumber(0); vac(); M.fromJSObject([]); assert(CO.trato('Armero',[pon(pz)],[]).ok); assert.equal(en(h),'','apagado en Opciones, a la mochila'); Object.keys(L.huecos()).forEach(k=>eq.getChild(k).fromJSObject(e0[k]||L.vacio())); M.fromJSObject(m0); CO.creditos().setNumber(c0); }
  const st=CO.stock('Armero')[0]; assert(CO.trato('Armero',[st],[]).ok); const c=M.toJSObject()[0]; assert(L.comprado(c)); assert.equal(CO.precioVenta('Armero',c),0); assert.equal(CO.trato('Armero',[],[c]).motivo,'Comprado');
  M.fromJSObject([]); L.meter(M,L.nueva('Chatarra',2),'Mochila'); L.meter(M,com('Chatarra',3),'Mochila'); assert.equal(M.toJSObject().length,2,'no se junta con lo encontrado');
  assert.equal(CO.fabricar('Rec_Cinta'),'Hecho'); assert(L.comprado(M.toJSObject().find(e=>e.ItemId==='Cinta')),'fabricado con material comprado'); assert.equal(M.toJSObject().find(e=>e.ItemId==='Chatarra'&&!L.comprado(e)).Cantidad,2,'gasta antes lo comprado');
  M.fromJSObject([]); L.meter(M,L.nueva('Chatarra',9),'Mochila'); CO.fabricar('Rec_Cinta'); assert(!L.comprado(M.toJSObject().find(e=>e.ItemId==='Cinta')));
  // suelo: la marca va y vuelve; sin tocar la del kit
  { const sc=map, E0=G('Expedicion').getChild('Mochila'), pl=map.getObjects('Player')[0]; G('Expedicion').getChild('Estado').setString('EnCurso'); map.getObjects('ItemRecolectable').slice().forEach(o=>o.deleteFromScene()); E0.fromJSObject([]);
    const p=com('Arma_Pistola'); p.Estado.BalasKit=2; assert.equal(L.marcaSuelo(p),6); assert.equal(L.marcaSuelo({ItemId:'Chatarra',Estado:{Kit:1}}),1); const o=L.soltar(map,{ItemId:'Arma_Pistola',Cantidad:1,Cargador:5,Kit:6},0,0); o.setPosition(pl.x+4,pl.y); map.lsSaqueo=null; map.lsRecogida=null; const RM=G('DatosGame').getChild('Config').getChild('Saqueo').getChild('Recogida').getChild('Max'), rm=RM.getAsNumber(); RM.setNumber(0);
    map.svars.get('EstadosGame').getChild('Pausa').setNumber(0); frame(map,CONT); G('Interaccion').getChild('Tipo').setString('Recoger'); inp('Interactuar',1); frame(map,CONT); inp('Interactuar',0); RM.setNumber(rm); const q=E0.toJSObject()[0]; assert(q&&L.comprado(q)&&!L.esKit(q)&&q.Estado.BalasKit===5,JSON.stringify(q)); }
  // extraer la quita, tambien de los accesorios; se guarda mientras tanto
  { const p=com('Arma_Pistola'); p.Estado.Piezas={Mira:com('MiraHolo')}; L.limpiaMarca(p); assert(!L.comprado(p)&&!L.comprado(p.Estado.Piezas.Mira)); }
  // EST-02: vender un arma paga el arma y devuelve lo montado y las balas (mochila y, si no caben, alijo); sin sitio no hay trato y nada cambia
  { const hay=(v,id)=>L.contar(v,e=>e.ItemId===id), venta=()=>{ const e=L.nueva('Arma_Rifle',1); e.Estado.Cargador=12; e.Estado.Piezas={Bocacha:L.nueva('Silenciador',1)}; return e; }, cr=PF.getChild('Creditos'), llena=(v,t)=>{ v.fromJSObject([]); for(let i=0;i<9999&&L.meter(v,L.nueva('Boligrafo',99),t)===0;i++); };
    M.fromJSObject([]); A.fromJSObject([]); const e=venta(), n=CO.precioVenta('Armero',e), c0=cr.getAsNumber(); assert(n>0); assert(CO.trato('Armero',[],[e]).ok); assert.deepEqual([hay(M,'Arma_Rifle'),hay(M,'Silenciador'),hay(M,'Municion_556'),A.toJSObject().length,cr.getAsNumber()-c0],[0,1,12,0,n]);
    llena(M,'Mochila'); A.fromJSObject([]); assert(CO.trato('Armero',[],[venta()]).ok); assert.deepEqual([hay(A,'Silenciador'),hay(A,'Municion_556')],[1,12],'mochila llena: al alijo');
    llena(A,'Alijo'); const v=venta(), antes=JSON.stringify([M.toJSObject(),A.toJSObject(),cr.getAsNumber(),v]); assert.equal(CO.trato('Armero',[],[v]).motivo,'SinSitio'); assert.equal(JSON.stringify([M.toJSObject(),A.toJSObject(),cr.getAsNumber(),v]),antes,'todo o nada'); }
  // mision de recoger: vale lo de la mochila, y se gasta antes que lo del alijo
  { G('Expedicion').getChild('Estado').setString(''); const id='Mis_Chatarra', n=MI.def(id).Objetivos[0].Cantidad; PF.getChild('Misiones').fromJSObject({Activas:{[id]:{Progreso:{}}},Hechas:{}}); M.fromJSObject([]); A.fromJSObject([]); L.meter(M,L.nueva('Chatarra',n-1),'Mochila'); L.meter(A,L.nueva('Chatarra',3),'Alijo'); assert(MI.completa(id)); assert(MI.entregar(id)); const cu=v=>L.contar(v,e=>e.ItemId==='Chatarra'); assert.deepEqual([cu(M),cu(A)],[0,2]); }
  snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
// fase 148: rayo del botin (color de la mejor calidad, solo a la vista, luz en lo raro, cuerpo que se vacia)
{ const snap=['Expedicion','Input'].map(n=>[n,G(n).toJSObject()]), sc=mkMapa('Mapa_Nivel0'), g=sc.getGame(), est={}, RAY=codeMarked('// Rayo del botin'), RZ=G('DatosGame').getChild('Rarezas').toJSObject(); g.lsInv=Lib; sc.lsExpedicion={}; G('Expedicion').getChild('Estado').setString('EnCurso');
  g.lsMapa={estado:()=>new V(est,'m')}; let ve=true; g.lsEnemigos={despejado:()=>ve}; g.lsNivel={luz:(s,x,y,d)=>{ const o=s.createObject('LuzNivel'); o.d=d; return o; }}; const pl=sc.getObjects('Player')[0]; pl.setPosition(500,500); const q=()=>sc.lsRayos.l, pasa=n=>{ for(let i=0;i<n;i++) run(RAY,sc); }, luces=()=>sc.getObjects('LuzNivel').length;
  const raro=Object.keys(G('DatosGame').toJSObject().Items).find(k=>G('DatosGame').toJSObject().Items[k].Rareza===3), comun=Object.keys(G('DatosGame').toJSObject().Items).find(k=>G('DatosGame').toJSObject().Items[k].Rareza===0), medio=Object.keys(G('DatosGame').toJSObject().Items).find(k=>G('DatosGame').toJSObject().Items[k].Rareza===1);
  const l0=luces(), a=Lib.soltar(sc,{ItemId:raro,Cantidad:1},560,500); Lib.soltar(sc,{ItemId:comun,Cantidad:1},440,500); pasa(60); assert.equal(q().length,2,'lo comun solo lleva su charco'); q().sort((x,y)=>y.r-x.r); assert.equal(q()[1].R.Alto,0); sc.getObjects('ItemRecolectable').slice(-1)[0].deleteFromScene(); pasa(1); assert.equal(q()[0].r,3); assert(q()[0].k>0.95); assert.equal(luces(),l0+1); assert.deepEqual(sc.getObjects('LuzNivel').slice(-1)[0].d,{Radio:RZ[3].Rayo.Luz,Color:RZ[3].Color});
  const D=sc.lsRayos.dib, r0=D.rects; pasa(1); assert(D.rects>r0,'se dibuja cada fotograma'); assert.equal(D.getLayer(),'Avisos'); ve=false; pasa(80); assert.equal(q().length,0,'tapado: se apaga'); assert.equal(luces(),l0); ve=true; pasa(60); a.deleteFromScene(); pasa(1); assert.equal(q().length,0); assert.equal(luces(),l0,'recogido: sin luz suelta');
  const c=sc.createObject('Cuerpo'); c.setPosition(520,520); c.vars.get('Id').setString('C1'); est.m=est.m||{}; new V(est,'m').getChild('Cajas').getChild('C1').fromJSObject({Tipo:'Cuerpo',Contenido:[Lib.nueva(medio,1)],Equipo:{Arma1:Lib.nueva(raro,1)}}); pasa(20); assert.equal(q()[0].r,3,'lo puesto cuenta');
  new V(est,'m').getChild('Cajas').getChild('C1').getChild('Equipo').fromJSObject({}); pasa(20); assert.equal(q()[0].r,1,'baja al quitarlo'); new V(est,'m').getChild('Cajas').getChild('C1').getChild('Contenido').fromJSObject([]); pasa(80); assert.equal(q().length,0,'vacio: sin rayo'); pl.setPosition(5000,5000); snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
// fase 158: calidades. La casilla se pinta con el color de la suya y los seis colores son distintos
{ const RZ=G('DatosGame').getChild('Rarezas').toJSObject(), I=G('DatosGame').getChild('Items').toJSObject(), c=[], D={setFillColor(x){c.push(x)},setFillOpacity(){},setOutlineSize(){},setOutlineColor(){},drawRectangle(){}};
  assert.equal(new Set(Object.values(RZ).map(r=>r.Color)).size,6); for(const n in RZ){ const id=Object.keys(I).find(k=>I[k].Rareza===+n); assert(id,'hay objetos de calidad '+n); assert.equal(Lib.rareza(id).Nombre,RZ[n].Nombre); c.length=0; Lib.casilla(D,0,0,36,36,id); assert(c.indexOf(RZ[n].Color)>=0&&Object.values(RZ).every(r=>r===RZ[n]||c.indexOf(r.Color)<0)); } assert.equal(Lib.rareza('').Color,RZ[0].Color); }
// fase 159: desarmar. Material de su calidad, nunca mas valor que el objeto, devuelve lo montado y las balas, y todo o nada
{ const snap=G('Perfil').toJSObject(), PF=G('Perfil'), g=hub.getGame(), CO=g.lsComercio, D=G('DatosGame').toJSObject(), Mo=PF.getChild('Santuario').getChild('Modulos'), A=PF.getChild('Alijo'), M=PF.getChild('Mochila'), hay=id=>Lib.contar(A,e=>e.ItemId===id)+Lib.contar(M,e=>e.ItemId===id);
  const val=r=>Object.keys(r).reduce((s,k)=>s+r[k]*D.Items[k].Valor,0), van=Object.keys(D.Items).filter(k=>D.Config.Desarme.Tipos.includes(D.Items[k].Tipo));
  Mo.fromJSObject({Desguace:{Nivel:1}}); const n1=van.map(k=>val(CO.desarme(Lib.nueva(k,1)))); Mo.fromJSObject({Desguace:{Nivel:3}}); van.forEach((k,i)=>{ const r=CO.desarme(Lib.nueva(k,1)), v=val(r); assert(v>0&&v<=D.Items[k].Valor,k+' '+v); assert(v>=n1[i],'mas nivel, mas material: '+k); });
  for(const n of ['3','4','5']){ const k=van.find(q=>String(D.Items[q].Rareza)===n), m=D.Config.Desarme.Materiales[n][0].ItemId; assert(CO.desarme(Lib.nueva(k,1))[m]>0,'calidad '+n+' da '+m); }
  const rifle=()=>{ const e=Lib.nueva('Arma_Rifle',1); e.Estado.Cargador=12; e.Estado.Piezas={Bocacha:Lib.nueva('Silenciador',1)}; return e; };
  A.fromJSObject([]); M.fromJSObject([]); Lib.meter(M,rifle(),'Mochila'); const u=M.toJSObject()[0].uid, r=CO.desarme(M.toJSObject()[0]); assert.equal(CO.desarmar('Mochila',u),'Hecho'); assert.equal(hay('Arma_Rifle'),0); assert.equal(hay('Silenciador'),1); assert.equal(hay('Municion_556'),12); Object.keys(r).forEach(k=>assert.equal(hay(k),r[k])); assert.equal(CO.desarmar('Mochila',u),'Error','ya no esta');
  const kit=Lib.nueva('Arma_Pistola',1); kit.Estado.Kit=1; assert.equal(CO.desarme(kit),null,'el kit no'); assert.equal(CO.desarme(Lib.nueva('Chatarra',1)),null);
  const c=rifle(); c.Estado.Comprado=1; A.fromJSObject([]); Lib.meter(A,c,'Alijo'); CO.desarmar('Alijo',A.toJSObject()[0].uid); assert(A.toJSObject().filter(e=>D.Items[e.ItemId].Tipo==='material').every(e=>Lib.comprado(e)),'lo comprado da material sin vender');
  // recuperado (ADR-147): nada le quita la marca, no se junta, no se vende y lo que sale de el tampoco
  { const re=(i,n)=>{ const e=Lib.nueva(i,n||1); e.Estado.Recuperado=1; return e; }, todo=()=>A.toJSObject().concat(M.toJSObject()), a=re('Arma_Rifle'); assert(Lib.marcado(a)&&Lib.recuperado(Lib.limpiaMarca(a)),'extraer no se la quita'); assert.equal(Lib.marcaSuelo(a),8); assert.equal(CO.noVende(a),'Recuperado'); assert.equal(CO.precioVenta('Armero',a),0);
    A.fromJSObject([]); M.fromJSObject([]); Lib.meter(M,Lib.nueva('Chatarra',2),'Mochila'); Lib.meter(M,re('Chatarra',2),'Mochila'); assert.equal(M.toJSObject().length,2,'pilas aparte'); M.fromJSObject([]); a.Estado.Cargador=0; Lib.meter(A,a,'Alijo'); assert.equal(CO.desarmar('Alijo',A.toJSObject()[0].uid),'Hecho'); assert(todo().length&&todo().every(e=>Lib.recuperado(e)),'su material tampoco');
    const id='Rec_FiltroSellante', rc=CO.receta(id), t=CO.pagoReceta(rc); const hace=uno=>{ A.fromJSObject([]); M.fromJSObject([]); CO.creditos().setNumber(9999); Object.keys(t.Coste).forEach((k,i)=>Lib.meter(A,uno&&!i?re(k,t.Coste[k]):Lib.nueva(k,t.Coste[k]),'Alijo')); assert(/^Hecho/.test(CO.fabricar(id)),id); return todo().find(e=>e.ItemId===rc.Resultado); }; assert(Lib.recuperado(hace(true)),'fabricar con ello'); assert(!Lib.recuperado(hace(false))); A.fromJSObject([]); M.fromJSObject([]); }
  A.fromJSObject([]); M.fromJSObject([]); for(let i=0;i<500&&Lib.meter(A,Lib.nueva('Arma_Rifle',1),'Alijo')===0;i++); for(let i=0;i<999&&Lib.meter(A,Lib.nueva('Boligrafo',1),'Alijo')===0;i++); for(let i=0;i<99&&Lib.meter(M,Lib.nueva('Boligrafo',1),'Mochila')===0;i++); const lleno=JSON.stringify([A.toJSObject(),M.toJSObject()]);
  const bol=A.toJSObject().find(e=>e.ItemId==='Arma_Rifle'); if(bol){ const l=A.toJSObject(), q=l.find(e=>e.uid===bol.uid); q.Estado.Cargador=30; q.Estado.Piezas={}; ['Bocacha','Mira','Cargador','Culata','Nucleo','A','B','C'].forEach(k=>q.Estado.Piezas[k]=Lib.nueva('MochilaMediana',1)); A.fromJSObject(l); const antes=JSON.stringify([A.toJSObject(),M.toJSObject()]); assert.equal(CO.desarmar('Alijo',bol.uid),'SinSitio'); assert.equal(JSON.stringify([A.toJSObject(),M.toJSObject()]),antes,'sin sitio no cambia nada'); } else assert(lleno);
  A.fromJSObject([]); Lib.meter(A,Lib.nueva('Arma_SKD9',1),'Alijo'); let f=CO.filasDesarme('Desguace'); assert.equal(f.length,2,'el arma y la mejora'); assert.equal(f[0].hacer(),'','lo bueno pide confirmar'); f=CO.filasDesarme('Desguace'); assert.equal(f[0].boton,D.Textos.Desarmar.Confirmar); assert(/Desarmado: SKD9/.test(f[0].hacer())); assert.equal(hay('Arma_SKD9'),0);
  const F=g.lsModulos.fuente(hub), o=hub.createObject('Instalacion'); o.getVariables().get('Modulo').setString('Desguace'); F.info(o).usar(); assert.equal(hub.lsInvUI.pedir.menu.tipo,'desarmar'); Mo.fromJSObject({}); F.info(o).usar(); assert.equal(hub.lsInvUI.pedir.menu.tipo,'modulos','sin construir: se construye'); hub.lsInvUI.pedir=null; o.deleteFromScene(); PF.fromJSObject(snap); }
// fase 150: planos. Se leen en el Santuario, se gastan y abren su receta; repetidos no se gastan; en expedicion no; se guardan
{ const snap=['Expedicion','Perfil'].map(n=>[n,G(n).toJSObject()]), PF=G('Perfil'), M=PF.getChild('Mochila'), g=hub.getGame(), CO=g.lsComercio, PG=g.lsProgreso, D=G('DatosGame').toJSObject(); PF.getChild('Santuario').getChild('Modulos').fromJSObject({Taller:{Nivel:1}}); PF.getChild('Planos').fromJSObject({});
  const pl=Object.keys(D.Items).filter(k=>D.Items[k].Tipo==='plano'), f=()=>CO.filasMesa('Taller').find(q=>q.id==='Rec_Silenciador'); assert(pl.length>=8); assert(!f().ok&&/Requiere: Plano de silenciador/.test(f().lineas[0]),f().lineas[0]); assert.equal(CO.fabricar('Rec_Silenciador'),'Bloqueada');
  const U=()=>hub.lsInvUI, C=48; if(U().abierto){ inp('Inventario',1); frame(hub,UI); frame(hub,UI); } hub.lsVendedores=true; hub.getObjects('Vendedor').slice().forEach(o=>o.deleteFromScene()); G('Expedicion').getChild('Estado').setString('');
  const usar=(id)=>{ M.fromJSObject([]); Lib.meter(M,Lib.nueva(id,1),'Mochila'); hub.lsAviso=null; if(!U().abierto){ inp('Inventario',1); frame(hub,UI); frame(hub,UI); } U().sucio=true; frame(hub,UI);
    dcho(hub,45,205,UI); const o=U().ctx&&U().ctx.ops.find(q=>q.k==='Aprender'); assert(o,'menu del objeto'); mouse(hub,o.x+3,o.y+3,true); frame(hub,UI); mouse(hub,o.x+3,o.y+3,false); frame(hub,UI); return (hub.lsAviso||{}).texto; };
  assert(/aprendido.*Silenciador/.test(usar('Plano_Silenciador'))); assert.equal(M.toJSObject().length,0,'se gasta'); assert.deepEqual(PF.getChild('Planos').toJSObject(),{Plano_Silenciador:1}); assert(!/Requiere/.test(f().lineas[0])); assert.notEqual(CO.fabricar('Rec_Silenciador'),'Bloqueada');
  assert(/Ya conoces/.test(usar('Plano_Silenciador'))); assert.equal(M.toJSObject().length,1,'repetido: no se gasta'); assert(CO.precioVenta('Chatarrero',M.toJSObject()[0])>0); assert.equal(PG.aprender('Chatarra'),'');
  { const T=G('DatosGame').getChild('TablasLoot'), A=G('DatosGame').getChild('Mapas').getChild('Nivel0').getChild('Ajustes').getChild('RarezaMax'), E=G('Expedicion'), e0=E.toJSObject(), a0=A.getAsNumber(); T.getChild('PruebaPlano').fromJSObject({Tiradas:3,Entradas:['Plano_Silenciador','Plano_Decodificador','Plano_Arma_SKD9'].map(i=>({ItemId:i,Min:1,Max:1,Peso:1}))}); E.getChild('Estado').setString('EnCurso'); E.getChild('MapaActual').setString('Nivel0'); A.setNumber(2); g.lsDatos.limpiar(); // ADR-149
    assert.deepEqual([...new Set([0,0,0,0,0,0].flatMap(()=>Lib.tirar('PruebaPlano')).map(i=>i.ItemId))],['Plano_Decodificador'],'uno por encima del tope si; dos, no; el que ya sabes, tampoco'); assert(!Lib.dentroTope('Arma_Lince'),'lo demas sigue con su tope'); T.removeChild('PruebaPlano'); A.setNumber(a0); E.fromJSObject(e0); g.lsDatos.limpiar(); }
  { const n=Lib.nueva('Arma_VK47',1), v=n.Estado, K=D.Config.Reparacion.ValorRoto, todo=CO.precioVenta('Chatarrero',n); v.Durabilidad=0; const roto=CO.precioVenta('Chatarrero',n); assert(Math.abs(roto-todo*K)<=1,'roto se paga '+K); v.Durabilidad=450; assert(CO.precioVenta('Chatarrero',n)>roto&&CO.precioVenta('Chatarrero',n)<todo,'a medias, a medias'); } inp('Inventario',1); frame(hub,UI);
  { const d=PF.toJSObject(), e=Lib.nueva('Chatarra',1); e.Estado.Comprado=1; d.Planos={Plano_Silenciador:1,NoExiste:1,Chatarra:1}; const mp0=Object.keys(G('DatosGame').getChild('Mapas').toJSObject())[0]; d.Cartografia={[mp0]:'1 2.3'}; /* partidas de antes de la fase 246 */ d.Marcadores={[mp0]:Array(40).fill({X:1,Y:1}).concat([{X:-1,Y:2},null,{X:'a',Y:1},{X:3,Y:4,Z:1}]),NoExiste:[{X:1,Y:1}]}; d.Mochila=[e]; const S=G('Partida').getChild('Sistema'); G('Partida').getChild('Carga').fromJSObject(d); S.getChild('Aplicable').setNumber(1); S.getChild('VersionLeida').setNumber(3); run(codeMarked('// Aplica Partida.Carga'),hub); assert.deepEqual(PF.getChild('Planos').toJSObject(),{Plano_Silenciador:1}); assert(!PF.hasChild('Cartografia')); { const mk=PF.getChild('Marcadores').toJSObject(); assert.deepEqual(Object.keys(mk),[mp0]); assert.deepEqual(mk[mp0][0],{X:3,Y:4}); assert.equal(mk[mp0].length,G('DatosGame').getChild('Config').getChild('Mapa').getChild('Marcas').getAsNumber()); } assert(Lib.comprado(M.toJSObject()[0]),'la marca de comprado se guarda'); }
  assert.deepEqual(Lib.perfilDefecto().Planos,{}); snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
// fase 151: salidas por datos (corriente, tiempo, pago, ruido con oleadas) y selector comun
{ const snap=['Expedicion','Perfil','Interaccion'].map(n=>[n,G(n).toJSObject()]), D=G('DatosGame').toJSObject(), sc=mkMapa('Mapa_Nivel0'), g=sc.getGame(), SAL=codeMarked('// Salidas de la expedicion'), E=G('Expedicion'); g.lsInv=Lib; g.lsSonido={tocar(){}}; run(codeOf('Sis_Base',0),sc);  sc.lsMapaEstado=true; sc.lsExpedicion=true;
  E.getChild('Estado').setString('EnCurso'); E.getChild('Tiempo').setNumber(0); E.getChild('Mapas').fromJSObject({}); E.getChild('Mochila').fromJSObject([]); E.getChild('MapaActual').setString('Nivel0'); sc.getObjects('PuntoExtraccion').slice().forEach(o=>o.deleteFromScene());
  const pl=sc.getObjects('Player')[0]; pl.setPosition(500,500); const mk=(n,t,x)=>{ const o=sc.createObject('PuntoExtraccion'); o.setPosition(x,500); o.vars.get('Nombre').setString(n); o.vars.get('Tipo').setString(t); o.vars.get('Tiempo').setNumber(5); return o; };
  const ruidos=[], grupos=[]; g.lsIA={ruido:(s,x,y,n,a,hx,hy)=>ruidos.push([x,y,a,hx,hy])}; g.lsEnemigos={grupo:(s,e,x,y,id)=>grupos.push([e,x,y,id]),despejado:()=>true}; g.lsMapa={estado:()=>E.getChild('Mapas').getChild('Nivel0')};
  run(SAL,sc); const X=g.lsExtraccion, f=o=>X.estado(o).fase, pasa=s=>{ E.getChild('Tiempo').add(s); sc.lsSalidas.ruido-=s; run(SAL,sc); };
  const li=mk('Li','',500), co=mk('Co','Corriente',3000), pa=mk('Pa','Pago',4000), ta=mk('Ta','Tardia',5000), ru=mk('Ru','Ruidosa',6000), it=sc.createObject('Interruptor'); it.vars.get('Salida').setString('Co'); it.setPosition(3100,500);
  assert.deepEqual([li,co,pa,ta,ru].map(f),['abierta','corriente','llamar','tiempo','llamar']); assert.equal(X.abierta(sc,500,500).o,li); assert.equal(X.abierta(sc,3000,500),null,'cerrada: no se extrae'); assert.equal(X.info(sc,li),null);
  // selector comun: el generador se enciende con F y la salida abre
  pl.setPosition(3100,500); sc.lsInteraccion.props=[]; frame(sc,SAL,CONT); assert(sc.lsInteraccion.props.some(q=>/^Salida:.*Encender.*Generador · Co/.test(q)),sc.lsInteraccion.props.join()); inp('Interactuar',1); frame(sc,SAL,CONT); assert.equal(f(co),'abierta'); assert.equal(ruidos.length,1,'arrancar el generador se oye'); run(SAL,sc); assert.equal(it.anim,'Encendido'); assert.equal(co.anim,'Abierta'); assert.equal(X.encender(sc,it),false);
  // pago: sin material no; con el, se gasta y tarda en llegar
  assert(X.info(sc,pa).no); assert.equal(X.llamar(sc,pa),false); assert.equal(f(pa),'llamar'); const c=D.Extracciones.Pago; c.Coste.Items.forEach(q=>Lib.meter(E.getChild('Mochila'),Lib.nueva(q.ItemId,q.Cantidad),'Mochila')); assert(!X.info(sc,pa).no); assert(X.llamar(sc,pa)); assert.equal(E.getChild('Mochila').toJSObject().length,0,'se gasta'); assert.equal(f(pa),'espera'); assert.equal(X.llamar(sc,pa),false,'no se paga dos veces'); pasa(c.Espera+0.1); assert.equal(f(pa),'abierta');
  G('Perfil').getChild('Creditos').setNumber(D.Extracciones.Contrabando.Coste.Creditos-1); const cb=mk('Cb','Contrabando',7000); assert.equal(X.llamar(sc,cb),false); G('Perfil').getChild('Creditos').add(1); assert(X.llamar(sc,cb)); assert.equal(G('Perfil').getChild('Creditos').getAsNumber(),0);
  // ruidosa: llama a los de cerca y saca grupos fuera de la camara que van a la salida
  const w=D.Extracciones.Ruidosa; ruidos.length=0; X.llamar(sc,ru); for(let i=0;i<w.Oleadas.Grupos;i++){ const p=sc.createObject('PuntoPatrulla'); p.setPosition(6000+w.Oleadas.Distancia+50*i,500); } const dentro=sc.createObject('PuntoPatrulla'); dentro.setPosition(6010,500);
  for(let t=0;t<w.Espera+3;t+=0.5) pasa(0.5); assert.equal(f(ru),'abierta'); assert.equal(grupos.length,w.Oleadas.Grupos); assert(grupos.every(q=>Math.hypot(q[1]-6000,q[2]-500)>=w.Oleadas.Distancia)); assert.equal(new Set(grupos.map(q=>q[3])).size,grupos.length,'Id distinto'); assert(ruidos.some(r=>r[2]===w.Ruido&&r[3]===undefined)&&ruidos.some(r=>r[3]===6000),'van a la salida'); assert(E.getChild('Mapas').toJSObject().Nivel0.Salidas.Ru.Avisada===1);
  // fase 166 (P1.1 y P1.2): extraer es sostener un enlace
  { const near=(x,y,m)=>assert(Math.abs(x-y)<1e-6,(m||'')+': '+x+' / '+y), V=E.getChild('Extraccion'), Z=D.Config.Salidas.Enlace, pr=()=>V.getChild('Progreso').getAsNumber(), son=[]; g.lsSonido={tocar:(s,n,x,y,q)=>son.push([n,q&&q.TonoMin])}; V.fromJSObject({Progreso:0,Punto:''}); ruidos.length=0; sc.lsAviso=null;
    const en=(x,s)=>{ let r; pl.setPosition(x,500); for(let i=0;i<Math.round(s/0.1);i++){ r=X.enlazar(sc,x,500,0.1); E.getChild('Tiempo').add(0.1); sc.lsSalidas.ruido-=0.1; sc.lsSalidas.pitido-=0.1; run(SAL,sc); } return r; };
    en(500,2); near(pr(),2,'dentro, sube'); assert.equal(li.lsCartel.text.split('\n')[1],'Enlazando: 40 %');
    X.golpe(sc); const antes=pr(); assert.equal(son[son.length-1][0],'EnlaceCorte'); assert(X.enlazar(sc,500,500,0.1).corte); near(pr(),antes,'un golpe lo para'); run(SAL,sc); assert(/cortado/.test(li.lsCartel.text)); assert.equal(li.lsCartel.color,D.Config.Salidas.ColorCerrada); en(500,Z.Golpe); assert(pr()>antes,'y luego sigue');
    const p0=pr(); en(560,Z.Gracia-0.15); near(pr(),p0,'salir un instante no lo pierde'); assert(/Vuelve: \d+ %/.test(li.lsCartel.text),li.lsCartel.text); en(560,1); assert(pr()<p0&&pr()>p0-1,'baja poco a poco'); const p1=pr(); en(500,0.2); assert(pr()>p1,'se retoma donde iba'); en(560,20); assert.equal(pr(),0); assert(/Enlace perdido/.test(sc.lsAviso.texto||sc.lsAviso.t||JSON.stringify(sc.lsAviso)),'dice por que');
    en(500,1); en(3000,0.1); near(pr(),0.1,'otra salida empieza de cero'); pl.setPosition(500,500); V.getChild('Progreso').setNumber(0); son.length=0; const r=en(500,4.9), tt=son.filter(q=>q[0]==='EnlaceTono'); assert(r.falta>0&&r.falta<0.2); assert(tt.length>8&&tt.every((q,i)=>!i||q[1]>=tt[i-1][1])&&tt[tt.length-1][1]>1.5,'el tono sube: se oye cuanto falta'); assert(ruidos.some(r=>r[2]===D.Extracciones.Libre.Enlace.Ruido),'la libre se oye');
    ruidos.length=0; pl.setPosition(4000,500); en(4000,5); assert.equal(ruidos.length,0,'la de pago es silenciosa');
    const lz=o=>o.lsLuzC, CS=D.Config.Salidas; assert.deepEqual(['corriente','tiempo','llamar','espera','abierta'].map(f=>X.color(f)),[CS.ColorCerrada,CS.ColorCerrada,CS.ColorEspera,CS.ColorEspera,CS.ColorAbierta]);
    V.fromJSObject({Progreso:0,Punto:''}); g.lsSonido={tocar(){}}; pl.setPosition(500,500); }
  // una oleada sin sitio se reintenta, y avisa de por donde viene; al menos 1,5 s entre salir y el primer golpe
  { const pts=sc.getObjects('PuntoPatrulla').slice(), x0=pts.map(o=>[o.x,o.y]); grupos.length=0; const r2=mk('R2','Ruidosa',20000); X.llamar(sc,r2); pts.forEach(o=>o.setPosition(20010,500)); pasa(1); pasa(1); assert.equal(grupos.length,0); assert.equal(E.getChild('Mapas').getChild('Nivel0').getChild('Salidas').getChild('R2').getChild('Oleada').getAsNumber(),0,'no se gasta'); pts.forEach(o=>o.setPosition(20600,500)); pasa(1.1); assert.equal(grupos.length,1); assert(/Refuerzos por el este/.test(JSON.stringify(sc.lsAviso)),JSON.stringify(sc.lsAviso)); pts.forEach((o,i)=>o.setPosition(x0[i][0],x0[i][1])); r2.deleteFromScene();
    w.Oleadas.Encuentros.forEach(k=>D.Encuentros[k].Tipos.forEach(q=>{ const en=D.Enemigos[q.Tipo]; assert((w.Oleadas.Distancia-en.Combate.Distancia.Ataque)/en.Stats.Velocidad>=1.5,'sin tiempo de reaccion: '+q.Tipo); })); }
  // ningun tipo gana ni empata en todo a otro (menos es mejor); la Ruidosa tiene a favor que siempre esta en el mismo sitio
  { const X_=D.Extracciones, v=t=>{ const d=X_[t], c=d.Coste||{}; return [d.Interruptor||0,d.Desde||0,c.Creditos||0,(c.Items||[]).length,(d.Oleadas||{}).Grupos||0,d.Ruido||0,(d.Enlace||{}).Ruido||0,t==='Ruidosa'?0:1]; }, T_=Object.keys(X_); T_.forEach(a=>T_.forEach(b=>{ if(a!==b) assert(v(a).some((n,i)=>n>v(b)[i]),a+' siempre mejor que '+b); })); }
  // pestana Salidas del inventario: solo dice donde estan las vistas
  { ['Co','Pa'].forEach(n=>E.getChild('Mapas').getChild('Nivel0').getChild('Salidas').getChild(n).getChild('Vista').setNumber(0)); pl.setPosition(500,500); run(SAL,sc); const l=X.filas(), q=n=>l.find(z=>z.id===n); assert.equal(l.length,sc.getObjects('PuntoExtraccion').length);
    assert(/^a 0 pasos/.test(q('Li').lineas[0]) && /Sin encontrar/.test(q('Pa').lineas[0]),JSON.stringify(l)); pl.setPosition(3900,600); run(SAL,sc); assert(/^a 4 pasos al noreste/.test(X.filas().find(z=>z.id==='Pa').lineas[0]),JSON.stringify(X.filas())); }
  // por tiempo, y en pausa el reloj no corre
  E.getChild('Tiempo').setNumber(D.Extracciones.Tardia.Desde-1); assert.equal(f(ta),'tiempo'); sc.svars.get('EstadosGame').getChild('Pausa').setNumber(1); const t0=E.getChild('Tiempo').getAsNumber(); run(SAL,sc); assert.equal(E.getChild('Tiempo').getAsNumber(),t0); sc.svars.get('EstadosGame').getChild('Pausa').setNumber(0); pasa(1.1); assert.equal(f(ta),'abierta');
  snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
// fase 156: opcion de lista (da la vuelta y se elige por clave), resultados sin espera y Guardar todo
{ const s=G('Perfil').toJSObject(), PM=G('Perfil').getChild('Mochila'), PA=G('Perfil').getChild('Alijo'), COM=HUB(); PM.fromJSObject([]); PA.fromJSObject([]); hub.lsAviso=null; Lib.meter(PM,Lib.nueva('Chatarra',5),'Mochila'); Lib.meter(PM,Lib.nueva('ChalecoEstandar',1),'Mochila');
  inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); const b=hub.lsInvUI.botInv.find(q=>q.k==='GuardarTodo'); assert(b); hub.inputM.cx=b.x+4; hub.inputM.cy=b.y+4; hub.inputM.down=true; frame(hub,COM,UI); hub.inputM.down=false; frame(hub,COM,UI);
  assert.equal(PM.toJSObject().length,0); assert.deepEqual(PA.toJSObject().map(e=>e.ItemId).sort(),['ChalecoEstandar','Chatarra'],'al almacen, nada se equipa'); inp('Inventario',1); frame(hub,COM,UI); inp('Inventario',0); frame(hub,COM,UI); G('Perfil').fromJSObject(s); hub.lsAviso=null; }
// fase 153: que suena al coger algo sale de los datos
{ const c=G('DatosGame').getChild('Config').getChild('Saqueo').getChild('Sonido').toJSObject(), I=G('DatosGame').getChild('Items').toJSObject(), de=f=>Object.keys(I).find(k=>!I[k].Sonido&&f(I[k].Rareza));
  assert.equal(Lib.suena(de(r=>r<c.DesdeRareza)),c.Normal); assert.equal(Lib.suena(de(r=>r<c.DesdeRareza),true),''); assert.equal(Lib.suena(de(r=>r>=c.DesdeRareza),true),c.Raro); }
// fase 152: puertas con llave (selector, se gasta, queda abierta, los robots no la abren)
{ const snap=['Expedicion','Interaccion'].map(n=>[n,G(n).toJSObject()]), sc=mkMapa('Mapa_Nivel0'), g=sc.getGame(), E=G('Expedicion'), son=[]; g.lsInv=Lib; g.lsSonido={tocar:(s,n)=>son.push(n),pide:n=>son.push(n)}; run(codeOf('Sis_Base',0),sc);  run(codeMarked('// Sis_Enemigos: libreria'),sc); run(codeMarked('// Navegacion de enemigos'),sc); sc.lsExpedicion={};
  E.getChild('Estado').setString('EnCurso'); E.getChild('Mapas').fromJSObject({}); E.getChild('Mochila').fromJSObject([]); E.getChild('MapaActual').setString('Nivel0'); g.lsMapa={estado:()=>E.getChild('Mapas').getChild('Nivel0'),log(){}}; const pl=sc.getObjects('Player')[0]; pl.separateFromObjects=()=>{}; pl.setPosition(600,410);
  const o=sc.createObject('Puerta'); o.setAnimationName('Candado_H'); o.getBehavior=()=>({setImpassable(b){this.i=b},setCost(){}}); o.setPosition(600,384); o.vars.get('Id').setString('K'); o.vars.get('Llave').setString('LlaveArchivo'); const PUE=codeMarked('// Puertas (Sis_Puertas'); run(PUE,sc);
  const LP=g.lsPuertas, q=LP.lista(sc)[0], I=()=>sc.lsFuentes.Puerta.info(o); assert(q&&q.tapa); assert.equal(LP.llave(q),'LlaveArchivo'); assert(I().no&&/Llave del archivo/.test(I().accion)); I().usar(); assert(!q.abierta); assert.deepEqual(son,['Denegado']); LP.golpear(sc,q,999); assert(!q.rota,'no se rompe');
  Lib.meter(E.getChild('Mochila'),Lib.nueva('LlaveArchivo',1),'Mochila'); assert(!I().no&&/^Abrir con/.test(I().accion)); I().usar(); assert(q.abierta&&son.includes('LlaveAbre')); assert.equal(E.getChild('Mochila').toJSObject().length,0,'se gasta'); assert.equal(LP.llave(q),''); assert.equal(E.getChild('Mapas').toJSObject().Nivel0.Puertas.K.Llave,1,'queda abierta'); assert.equal(I().accion,'Cerrar');
  snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
// fase 163: accesorios y equipo (ADR-097): atributos, rescate, abrir sin llave, sensores y conjuntos de los enemigos
{ const snap=['Expedicion','Interaccion','Perfil'].map(n=>[n,G(n).toJSObject()]), D=G('DatosGame').toJSObject(), sc=mkMapa('Mapa_Nivel0'), g=sc.getGame(), E=G('Expedicion'), EQ=E.getChild('Equipo'), SAL=SALSTA(), ruidos=[], son=[], old=Math.random;
  g.lsInv=Lib; g.lsRobot=hub.game.lsRobot; g.lsSonido={tocar:(s,n)=>son.push(n),pide:()=>{}}; run(codeMarked('// Sis_Enemigos: libreria'),sc); run(codeMarked('// Navegacion de enemigos'),sc); sc.lsExpedicion={}; E.getChild('Estado').setString('EnCurso'); E.getChild('Mapas').fromJSObject({}); E.getChild('Mochila').fromJSObject([]); E.getChild('MapaActual').setString('Nivel0'); E.getChild('Robot').fromJSObject({Actual:-1,Estructural:0,Estados:{}}); run(EXP,sc); g.lsIA={ruido:(...a)=>ruidos.push(a.slice(1))};
  const pl=sc.getObjects('Player')[0], pv=pl.getVariables(), viste=o=>{ EQ.fromJSObject({}); Object.entries(o).forEach(([h,id])=>EQ.getChild(h).fromJSObject(Lib.nueva(id,1))); run(SAL,sc); }, act=()=>g.lsStats.actual;
  viste({}); const base={...act()}; assert.deepEqual([base.Pasos,base.Saqueo],[1,1]);
  // todo lo que toca un atributo lo mueve, y la ficha lo dice
  Object.entries(D.Items).forEach(([id,d])=>{ const h={complemento:'Acc1',pieza:d.Parte,mochila:'Mochila'}[d.Tipo]; if(!h) return; viste({[h]:id}); Object.entries((d.Mod||{}).Stat||{}).forEach(([a,o])=>{ assert(Math.abs(act()[a]-(base[a]+(o.Suma||0))*(o.Mult||1))<1e-6||a==='EnergiaDrenaje',id+' '+a); assert(g.lsRobot.resumen(d).some(l=>l.startsWith(g.lsRobot.atributo(a)+' ')),id+': la ficha no dice '+a); }); assert(g.lsRobot.maxima(E,0)>=D.Supervivencia.IntegridadMinima); });
  viste({Piernas:'PiernasCarrera'}); const filas=g.lsRobot.comparar(Lib.nueva('PiernasBlindadas',1),E).filas; assert(filas.some(f=>/Velocidad al correr/.test(f.t)&&f.s===-1)&&filas.some(f=>/Gasto de energia/.test(f.t)&&f.s===-1),'gastar menos es mejor: '+JSON.stringify(filas));
  { const RU=codeHas('// Ruido del jugador'), nivel=()=>{ pv.get('Ruido').getChild('Nivel').setNumber(0); pv.get('Movimiento').getChild('EstaMoviendose').setNumber(1); pv.get('Sprint').getChild('Activo').setNumber(0); pv.get('Movimiento').getChild('Sigilo').setNumber(0); run(RU,sc); return pv.get('Ruido').getChild('Nivel').getAsNumber(); }; viste({}); const a=nivel(); viste({Acc1:'SuelasGoma'}); assert(Math.abs(nivel()/a-D.Items.SuelasGoma.Mod.Stat.Pasos.Mult)<1e-6,'pasos mas callados'); }
  // rescate: una vez, en pie; gastado hasta repararlo
  { const SUP=codeMarked('// Supervivencia en expedicion'), A=E.getChild('Robot').getChild('Actual'), R=D.Items.InyectorEmergencia.Rescate; viste({Acc2:'InyectorEmergencia'}); const mx=g.lsRobot.maxima(E,0), q=()=>EQ.getChild('Acc2').toJSObject(); A.setNumber(mx*R.Umbral+1); run(SUP,sc); assert(A.getAsNumber()<mx*R.Umbral+2&&g.lsRobot.con(E,'Rescate').length===1,'aun no');
    E.getChild('Robot').getChild('Estados').fromJSObject({SangradoLeve:{Pilas:1,Resto:9,Tick:9}}); A.setNumber(10); run(SUP,sc); assert.equal(A.getAsNumber(),10+R.Repara); assert.deepEqual(E.getChild('Robot').toJSObject().Estados,{}); assert.equal(q().Estado.Durabilidad,0); A.setNumber(10); run(SUP,sc); assert.equal(A.getAsNumber(),10,'un solo uso'); assert.equal(Lib.dur(q()).estado,'Roto'); A.setNumber(0); viste({Acc2:'InyectorEmergencia'}); A.setNumber(0); run(SUP,sc); assert.equal(A.getAsNumber(),0,'no resucita'); A.setNumber(100); }
  // decodificador: solo hasta su calidad de llave, gasta material y se oye
  { pl.separateFromObjects=()=>{}; pl.setPosition(600,410); const puerta=(id,llave,x)=>{ const o=sc.createObject('Puerta'); o.setAnimationName('Candado_H'); o.getBehavior=()=>({setImpassable(){},setCost(){}}); o.setPosition(x,384); o.vars.get('Id').setString(id); o.vars.get('Llave').setString(llave); return o; }, a=puerta('Ka','LlaveArchivo',600), b=puerta('Kb','TarjetaRoja',800); viste({}); run(codeMarked('// Puertas (Sis_Puertas'),sc); const I=o=>sc.lsFuentes.Puerta.info(o), AB=D.Items.Decodificador.AbreLlaves; assert(I(a).no&&/Hace falta/.test(I(a).accion));
    viste({Acc1:'Decodificador'}); assert(I(a).no&&/^Forzar con .*0\/4/.test(I(a).accion),I(a).accion); I(a).usar(); assert.equal(g.lsPuertas.lista(sc)[0].abierta,false); Lib.meter(E.getChild('Mochila'),Lib.nueva('Componentes',5),'Mochila'); assert(I(b).no&&/Hace falta/.test(I(b).accion),'la tarjeta roja, no'); assert(!I(a).no); I(a).usar(); assert(g.lsPuertas.lista(sc)[0].abierta); assert.equal(Lib.llevas('Componentes'),1); assert.deepEqual([ruidos.length,ruidos[0][3]],[1,AB.Ruido]);
    // con la llave encima se usa la llave
    ruidos.length=0; const c=puerta('Kc','LlaveArchivo',1000); sc.lsPuertasLista=null; run(codeMarked('// Puertas (Sis_Puertas'),sc); Lib.meter(E.getChild('Mochila'),Lib.nueva('LlaveArchivo',1),'Mochila'); assert(/^Abrir con/.test(I(c).accion)); I(c).usar(); assert.deepEqual([Lib.llevas('Componentes'),Lib.llevas('LlaveArchivo'),ruidos.length],[1,0,0]); }
  // sensores: que ve cada uno, a que alcance y cada cuanto; el radar se oye
  { const SEN=codeMarked('// Sensores del equipo'), en=(n,x,f)=>{ const o=sc.createObject(n); o.setPosition(x,500); if(f) f(o.vars); return o; }; ['PuntoExtraccion','Contenedor','ItemRecolectable'].concat(Object.keys(D.Enemigos)).forEach(n=>sc.getObjects(n).slice().forEach(o=>o.deleteFromScene())); pl.setPosition(500,500); run(codeMarked('// Salidas de la expedicion'),sc);
    en('Skorn',700); en('Skorn',500+D.Items.RadarPulso.Sensor.Alcance+80); const mu=en('Skorn',600); mu.vars.get('Estado').getChild('Muriendo').setNumber(1); en('Contenedor',650,v=>{v.get('Tipo').setString('Caja');v.get('Id').setString('C1');}); en('Contenedor',560,v=>{v.get('Tipo').setString('Caja');v.get('Id').setString('C2');}); E.getChild('Mapas').getChild('Nivel0').getChild('Cajas').getChild('C2').fromJSObject({Tipo:'Caja',Contenido:[],Buscado:1}); en('ItemRecolectable',620,v=>v.get('ItemId').setString('Chatarra')); en('ItemRecolectable',630,v=>v.get('ItemId').setString('Arma_Pistola')); en('PuntoExtraccion',3000,v=>{v.get('Nombre').setString('Lejos');v.get('Tipo').setString('Pago');}); en('PuntoExtraccion',2000,v=>v.get('Nombre').setString('Cerca'));
    ruidos.length=0; viste({}); run(SEN,sc); assert(!sc.lsSensoresE.dib,'sin sensor no hay esfera'); const M=id=>g.lsSensores.marcas(sc,D.Items[id].Sensor,pl.getCenterXInScene(),pl.getCenterYInScene());
    assert.deepEqual(M('RadarPulso').map(m=>m.tipo),['Enemigos']); assert.deepEqual(M('DetectorRecursos').map(m=>m.tipo).sort(),['Cajas','Materiales']); assert.deepEqual(M('LocalizadorSalidas').map(m=>m.nombre),['Cerca']);
    viste({Acc1:'RadarPulso',Acc2:'LocalizadorSalidas'}); { const c0=g.lsCarto, dej=[]; g.lsCarto={tile:(s,o)=>[o.getCenterXInScene(),0],senal:(...a)=>dej.push(a.slice(1))}; sc.lsCartoE={}; run(SEN,sc); g.lsCarto=c0; delete sc.lsCartoE; assert.deepEqual(dej.map(a=>[a[0],a[3],a[4]]),[['Salida','Cerca',D.Items.LocalizadorSalidas.Sensor.Senal]],'el localizador deja su salida en el mapa; el radar, nada'); }
    assert.deepEqual([ruidos.length,ruidos[0][3]],[1,D.Items.RadarPulso.Sensor.Ruido]); assert(/^Cerca: \d+ pasos$/.test(sc.lsSensoresE.txt.text),sc.lsSensoresE.txt.text); const T=Math.ceil(D.Items.RadarPulso.Sensor.Cada/0.016); for(let i=0;i<T-2;i++) run(SEN,sc); assert.equal(ruidos.length,1); for(let i=0;i<4;i++) run(SEN,sc); assert.equal(ruidos.length,2,'un pulso cada Cada s'); sc.svars.get('EstadosGame').getChild('Pausa').setNumber(1); for(let i=0;i<T*2;i++) run(SEN,sc); assert.equal(ruidos.length,2,'en pausa no'); sc.svars.get('EstadosGame').getChild('Pausa').setNumber(0); }
  // conjuntos: cada uno viste bien, sale segun su peso, se guarda con el mapa y vuelve
  { const EL=g.lsEnemigos, DE=G('DatosGame').getChild('Enemigos'); Object.entries(CONJ).forEach(([n,l])=>{ DE.getChild(n).getChild('Conjuntos').fromJSObject(l); l.forEach(q=>{ const o=sc.createObject(n); o.vars.get('Identificacion').getChild('Conjunto').setString(q.Conjunto); assert(EL.preparar(sc,o,n,false)); Object.entries(D.Conjuntos[q.Conjunto]||{}).forEach(([h,id])=>assert.equal(o.lsEquipo[h].ItemId,id,n+' '+q.Conjunto)); assert.equal(o.vars.get('Stats').getChild('VidaActual').getAsNumber(),D.Enemigos[n].Stats.Vida+g.lsRobot.modulosDe(o.lsEquipo).bonus); }); });
    Math.random=()=>0.99; const o=sc.createObject('RobotGuardia'); EL.preparar(sc,o,'RobotGuardia',true); Math.random=old; const cj=o.vars.get('Identificacion').getChild('Conjunto').getAsString(); assert(D.Conjuntos[cj]); g.lsMapa.seguir(sc,o,'Zona9_0'); g.lsMapa.volcar(sc); assert.equal(E.getChild('Mapas').toJSObject().Nivel0.Vivos.Zona9_0.Conjunto,cj); Object.keys(CONJ).forEach(n=>DE.getChild(n).getChild('Conjuntos').fromJSObject([])); }
  snap.forEach(([n,v])=>G(n).fromJSObject(v)); }
console.log('OK simulacion: menus y opciones, textos largos, resumen de expedicion, saqueo contextual y recogida, dialogo de NPC, salud persistente y medico, durabilidad, idiomas, barra de integridad, recoger con clic, supervivencia (estructural, estados, armadura, tratamientos), sonidos, debug mapa, disparo por arma, transiciones, balas por tramo, efectos por datos, robots (dos armas, botin, cobertura), armado de armas, jefes, busqueda con lupa, cuerpos, ruido, portales y estado de mapa, santuario, comercio, creditos, patrulla, ruido, expedicion, contenedor, suelo, enemigos, spawn por zona, IA de deteccion, mochilas, piezas, tactil, extraccion, loot');
