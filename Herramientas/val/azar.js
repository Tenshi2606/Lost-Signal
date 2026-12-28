// Pruebas al azar (fase 157): pulsa, arrastra, compra, dispara y viaja sin orden y comprueba que nada se corta, se duplica ni se sale de su sitio.
//   node Herramientas/val/azar.js Lost_Signal_Extraction.json [cuantas] [primera semilla]
// `santuario`: inventario, tiendas y paneles. `mapa`: TODOS los bloques JavaScript de la escena en su orden real, con los objetos del nivel, hasta extraer o morir.
// Los eventos normales de GDevelop no se ejecutan: lo que hacen falta (mover balas y jugador, pausa, muerte, cambio de escena) se imita aqui. Una semilla repite siempre la misma partida.
const fs=require('fs'), path=require('path'), cp=require('child_process');
if(!process.env.AZAR){ const n=Number(process.argv[3]||6), s0=Number(process.argv[4]||1); let mal=0;
  for(let s=s0;s<s0+n;s++) for(const modo of ['santuario','mapa']){ const r=cp.spawnSync(process.execPath,[__filename,process.argv[2],s],{env:Object.assign({},process.env,{AZAR:modo}),encoding:'utf8',maxBuffer:1<<28}); const ok=(r.stdout||'').split('\n').find(l=>/^AZAR/.test(l)); if(r.status===0&&ok) console.log(ok); else { mal++; console.log('FALLO '+modo+' semilla '+s+'\n'+(r.stderr||'').split('\n').filter(l=>l.length<400).slice(-22).join('\n')); } }
  console.log(mal?mal+' fallos':'OK azar'); process.exit(mal?1:0); }
const SIM=fs.readFileSync(path.join(__dirname,'sim.js'),'utf8'), CORTE='// fase 67 (bloque F): textos largos'; // de sim.js, los dobles y el perfil de prueba que deja montados antes de esa marca
if(!SIM.includes(CORTE)) throw new Error('azar.js: falta en sim.js la marca '+CORTE);
const ALAZAR=`const alAzar=n=>{ let S=n; const rnd=()=>{ S=(S+0x6D2B79F5)|0; let t=Math.imul(S^S>>>15,1|S); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; return rnd; };\n`;
const CASO={ santuario:function(){
{ const rnd=alAzar(SEM), R=n=>Math.floor(rnd()*n);
 CELDA.setNumber(CELDA0); { const b=toJS(proj.variables.find(v=>v.name==='DatosGame')).Config.Inventario.Mochila, IM=G('DatosGame').getChild('Config').getChild('Inventario').getChild('Mochila'); IM.getChild('Ancho').setNumber(b.Ancho); IM.getChild('Alto').setNumber(b.Alto); G('Perfil').getChild('Mochila').fromJSObject([]); }
 const COM=HUB(), PF=G('Perfil'), it=(id,c)=>Lib.nueva(id,c), I=G('DatosGame').getChild('Items').toJSObject(), ids=Object.keys(I), g=hub.getGame();
 run(SALSTA(),hub); hub.lsAviso=null; PF.getChild('Creditos').setNumber(60000);
 for(const [m] of Object.entries(G('DatosGame').getChild('Modulos').toJSObject())) PF.getChild('Santuario').getChild('Modulos').getChild(m).getChild('Nivel').setNumber(R(3)?1:0);
 PF.getChild('Alijo').fromJSObject([]); for(let k=0;k<25;k++){ const id=ids[R(ids.length)]; Lib.meter(PF.getChild('Alijo'),it(id,1+R(I[id].MaxStack||I[id].Pila||1)),'Alijo'); }
 for(let k=0;k<8;k++){ const id=ids[R(ids.length)]; Lib.meter(PF.getChild('Mochila'),it(id,1),'Mochila'); }
 Lib.meter(PF.getChild('Mochila'),Object.assign(it('Arma_Pistola',1)),'Mochila');
 const mesas=Object.keys(G('DatosGame').getChild('Mesas').toJSObject()); Object.keys(DLG0).forEach(k=>G('DatosGame').getChild('Vendedores').getChild(k).getChild('Dialogo').fromJSObject(DLG0[k])); const vend=Object.keys(G('DatosGame').getChild('Vendedores').toJSObject()), D=G('DatosGame');
 const listas=()=>{ const p=PF.toJSObject(), l=[]; ['Mochila','Alijo','CajaFuerte'].forEach(k=>(p[k]||[]).forEach(e=>l.push([k,e]))); Object.keys(p.Equipo).forEach(k=>p.Equipo[k].ItemId&&l.push(['Eq.'+k,p.Equipo[k]])); const U=hub.lsInvUI; if(U&&U.drag&&!U.drag.tienda) l.push(['drag',U.drag.e]); for(let q=0;q<l.length;q++) Lib.lleva(l[q][1]).forEach(z=>l.push([l[q][0]+'>'+l[q][1].ItemId,z])); return l; };
 const comprueba=(t,q)=>{ const l=listas(), v={}; l.forEach(([k,e])=>{ const d=Lib.def(e.ItemId); assert(d,t+' item sin def '+e.ItemId); assert(e.uid,t+' sin uid '+k); assert(!v[e.uid],t+' '+q+' uid repetido '+e.ItemId+' en '+k+' y '+v[e.uid]); v[e.uid]=k; assert(e.Cantidad>0,t+' '+q+' cantidad '+e.Cantidad+' '+e.ItemId+' '+k); });
  [['Mochila',''],['Mochila','Bolsa'],['Mochila','Llavero'],['CajaFuerte','']].forEach(([k,z])=>{ const gr=Lib.gridDe(k,z); const oc={}; (PF.getChild(k).toJSObject()||[]).filter(e=>(e.Seccion||'')===z).forEach(e=>{ assert(k==='Mochila'&&z==='Bolsa'||I[e.ItemId].Tipo!=='mochila',t+' '+q+' mochila en '+k+z); const tt=Lib.tam(e.ItemId); for(let a=0;a<tt.w;a++)for(let b=0;b<tt.h;b++){ const c=(e.X+a)+','+(e.Y+b); assert(!oc[c],t+' '+q+' solape '+k+' '+c+' '+e.ItemId+'/'+oc[c]); oc[c]=e.ItemId; assert(e.X+a<gr.w&&e.Y+b<gr.h,t+' '+q+' fuera de '+k+' '+e.ItemId); } }); });
  const cr=PF.getChild('Creditos').getAsNumber(); assert(cr>=0&&Number.isFinite(cr),t+' creditos '+cr); };
 const cnt={}; const pl=hub.getObjects('Player')[0]; let T=performance.now(); const pn=performance.now.bind(performance); performance.now=()=>T;
 for(let t=0;t<4000;t++){ T+=60; hub.tm.t+=60; const U=hub.lsInvUI||{}; let q='';
  const r=R(100);
  if(!U.abierto && r<50){ const m=R(3); if(m===0){ inp('Inventario',1); q='tab'; } else { const g2=hub.lsInvUI, id=vend[R(vend.length)], ps=[['npc',id],['npc',id],['fabricar',mesas[R(mesas.length)]],['misiones',id],['modulos',id],['medico',id],['kit',id],['expediciones',''],['equipo',id],['equipar',''],['equipar','Nivel0']], q2=ps[R(ps.length)]; g.lsComercio&&(g.lsComercio.npcResp[id]=''); if(R(3)===0&&g.lsComercio&&(D.getChild('Vendedores').getChild(id).toJSObject().Ancho)) g.lsComercio.pedido={tienda:id}; else g2.pedir={lista:null,tipo:'',titulo:'x',menu:{tipo:q2[0],id:q2[1]}}; q=JSON.stringify(g2.pedir||id); } }
  const im=hub.inputM; 
  if(r<70){ // apunta a algo interesante
    const z=[].concat((U.botones||[]),(U.paneles||[]),(U.ctx&&U.ctx.ops)||[],(U.pestL||[]),(U.abierto&&U.plantilla&&U.plantilla.bot)||[]); const b=z.length&&R(5)?z[R(z.length)]:null;
    if(b&&b.x!==undefined&&!R(3)){ im.cx=b.x+3+rnd()*((b.w||30)-4); im.cy=b.y+3+rnd()*((b.h||20)-4); } else { im.cx=R(1280); im.cy=R(720); } }
  if((U.botones||[]).length&&R(4)===0){ const b=U.botones[R(U.botones.length)]; im.cx=b.x+3; im.cy=b.y+3; }
  if(U.tienda&&R(3)===0){ im.cx=500+R(760); im.cy=60+R(620); }
  const c=R(10); if(c<5) im.down=!im.down; if(c===4||(U.tienda&&R(3)===0)) im.right=!im.right; else im.right=false; if(R(40)===0) inp('Atras',1); inp('Correr',R(6)===0?1:0);
  inp('MenuArriba',R(9)===0?1:0); inp('MenuAbajo',R(9)===0?1:0); inp('MenuAceptar',R(9)===0?1:0);
 
  try{ frame(hub,COM,UI); }catch(e){ console.error('t='+t+' '+q+' menu='+JSON.stringify(U.menu||null).slice(0,200)); throw e; }
  const nom=(U.abierto&&U.tienda)?'tienda':(U.menu&&(U.menu.tipo||U.menu.id))||(U.abierto?'inv':'-'); cnt[nom]=(cnt[nom]||0)+1;
  comprueba('t='+t,nom+' '+q);
 }
 console.log('AZAR santuario '+SEM+': '+Object.keys(cnt).length+' pantallas'); process.exit(0); }
}, mapa:function(){
{ let FINAL=0, FIN=0, PAU=0, VIA=0; const S0=SEM, N=7000, PLA=process.env.MAPA||(SEM%2?'Nivel0':'Nivel1'), ESC='Mapa_'+PLA /* la escena: un mapa o uno de sus planos */, rnd=alAzar(SEM), R=n=>Math.floor(rnd()*n); Math.random=rnd;
 let T=performance.now(); performance.now=()=>T; const DN=Date.now(); Date.now=()=>DN+T;
 const ARM=Object.keys(toJS(proj.variables.find(v=>v.name==='DatosGame')).Items).filter(k=>/^Arma_/.test(k)); const it=(id,c)=>Lib.nueva(id,c), D=G('DatosGame'), I=D.getChild('Items').toJSObject(), ids=Object.keys(I), PF=G('Perfil');
 CELDA.setNumber(CELDA0); D.getChild('Mapas').fromJSObject(toJS(proj.variables.find(v=>v.name==='DatosGame')).Mapas); const MAPA=(q=>Object.keys(q).find(k=>q[k].Escena===ESC||(q[k].Planos||{})[ESC]))(D.getChild('Mapas').toJSObject()); // sim.js deja solo dos y retocados
 gdjsStub.evtTools.input={isKeyPressed:()=>false,wasKeyJustPressed:()=>false,wasKeyReleased:()=>false,lastPressedKey:()=>'',showCursor(){},hideCursor(){},keysNameToCode:{}}; gdjsStub.evtTools.window={isFullScreen:()=>false,setFullScreen(){}}; gdjsStub.evtTools.storage={elementExistsInJSONFile:()=>false,writeStringInJSONFile(){},writeNumberInJSONFile(){},readStringFromJSONFile(){},readNumberFromJSONFile(){}}; gdjs=gdjsStub;
 // bloques en el orden real de la escena
 const ex={}; let lay=null; proj.externalEvents.forEach(e=>ex[e.name]=e.events); lay=proj.layouts.find(l=>l.name===ESC); const B=[];
 (function w(evs,src,una){ for(const e of evs){ if(e.disabled) continue; if(/Link$/.test(e.type)){ w(ex[e.target],e.target,una); continue; } const u=una||(e.conditions||[]).some(c=>/SceneJustBegins|DepartScene/.test(c.type.value)); if(e.inlineCode) B.push({f:new Function('runtimeScene','"use strict";'+e.inlineCode.join('\n')+'\n//# sourceURL='+src+'_'+e.inlineCode[0].replace(/\W+/g,'_').slice(0,40)),n:src+' '+e.inlineCode[0].slice(0,50),una:u,src}); w(e.events||[],src,u); } })(lay.events,'esc',false);
 const w0=console.warn; const avisos={}; console.warn=(...a)=>{ const k=String(a[0]).slice(0,120); avisos[k]=(avisos[k]||0)+1; };
 // jugador
 G('Expedicion').getChild('Estado').setString('Terminada'); 
 PF.getChild('Equipo').fromJSObject(Object.assign(Lib.equipoDe({}),{Arma1:it(ARM[R(ARM.length)],1),Arma2:it(ARM[R(ARM.length)],1),Torso:it('ChalecoEstandar',1),Mochila:it('MochilaMediana',1)})); PF.getChild('Mochila').fromJSObject([]);
 Object.keys(I).filter(k=>/^Mejora_/.test(k)).forEach(k=>PF.getChild('Progreso').getChild('Mejoras').getChild(k).setNumber(1));
 const mira=ids.find(k=>/Mira/.test(k)); [['Municion_9mm',60],['Municion_762',40],['Municion_12',20],['Cinta',2],[ids[R(ids.length)],1],[ids[R(ids.length)],1],['Granada',2],['GranadaAturdidora',2]].forEach(q=>Lib.def(q[0])&&Lib.meter(PF.getChild('Mochila'),it(q[0],q[1]),'Mochila'));
 const nueva=(nm)=>{ const sc=mkScene(nm||ESC), cre=sc.createObject; sc.createObject=n=>{ if(!objDefs[n]) return null; const o=cre(n); o.separateFromObjects=()=>false; o.activateBehavior=()=>{}; if(n==='ZonaTrigger'){ o.w=o.h=64; o.getWidth=()=>o.w; o.getHeight=()=>o.h; o.getCenterXInScene=()=>o.x+o.w/2; o.getCenterYInScene=()=>o.y+o.h/2; } if(n==='Puerta'){ const ob={setImpassable(v){this.imp=v},setCost(){},isImpassable(){return !!this.imp}}, gb=o.getBehavior.bind(o); o.getBehavior=k=>k==='PathfindingObstacle'?ob:gb(k); } if(/Light/.test(objDefs[n].type)) { o.setRadius=v=>assert(v>0,'radio '+v); o.setColor=c=>esColor(c,'luz'); o.getRadius=()=>100; } if(/Drawer/.test(objDefs[n].type)) o.drawRectangle=function(){this.rects++}; return o; }; sc.objs.Player=[]; delete sc.lsInteraccion; sc.objs.Arma=[]; created.length=0;
  lay.instances.forEach(q=>{ const o=sc.createObject(q.name); o.setPosition(q.x,q.y); o.ang=q.angle||0; if(q.customSize){o.w=q.width;o.h=q.height;o.getWidth=()=>o.w;o.getHeight=()=>o.h;} const an=(q.numberProperties||[]).find(z=>z.name==='animation'); if((objDefs[q.name].animations||[]).length) o.anim=objDefs[q.name].animations[an?an.value:0].name; (q.initialVariables||[]).forEach(v=>{ try{ o.vars.get(v.name).fromJSObject(toJS(v)); }catch(e){ const x=toJS(v); typeof x==='number'?o.vars.get(v.name).setNumber(x):o.vars.get(v.name).setString(String(x)); } }); });
  const z0=0;
  const G0=sc.game; const SM={setGlobalVolume(){},getGlobalVolume:()=>100,setMusicVolume(){}}; G0.getSoundManager=()=>SM; G0.getRenderer=()=>({getPIXIRenderer:()=>null});
  const gl=sc.getLayer; sc.getLayer=n=>{ const c=gl(n); c.setClearColor=()=>{}; c.setAmbientLightColor=()=>{}; c.hasEffect=()=>true; return c; };
  const im2=sc.inputM; Object.assign(im2,{isKeyPressed:()=>false,wasKeyJustPressed:()=>false,wasKeyReleased:()=>false,getLastPressedKey:()=>0});
  const mapaDe=(o,base)=>{ const q=lay.instances.find(z=>z.name===o.name); const t=base||JSON.parse(q.stringProperties.find(z=>z.name==='tilemap').value); const F=t.layers[0].tiles; const w=F[0].length*32,h=F.length*32; o.getWidth=()=>w; o.getHeight=()=>h; o.getCenterXInScene=()=>o.x+w/2; o.getCenterYInScene=()=>o.y+h/2; o.F=t; o.getStringProperties=()=>[{name:'tilemap',value:JSON.stringify(t)}]; o.getTileMap=()=>({toJSObject:()=>JSON.parse(JSON.stringify(t)),getTileWidth:()=>32,getTileDefinition:()=>({})}); o.getRendererObject=()=>({tileAnim:[0,0]}); o.getTileSetColumnCount=()=>8; o.invalidateTileMap=()=>{}; o.setTileAtGridCoordinates=(v,c,r)=>{F[r][c]=v;}; o.removeTileAtGridCoordinates=(c,r)=>{F[r][c]=-1;}; o.getTileAtGridCoordinates=(c,r)=>F[r][c]===-1?-1:F[r][c]&0x1FFFFFFF; };
  ['Colisiones','Suelos','Decoraciones'].forEach(n=>mapaDe(sc.objs[n][0]));
  sc.createObjectsFrom=l=>l.forEach(d=>{ const o=sc.createObject(d.name); mapaDe(o,JSON.parse(d.stringProperties[0].value)); o.setPosition(d.x,d.y); }); sc.getAdhocListOfAllInstances=()=>Object.values(sc.objs).flat();
  return sc; };
 delete Obj.prototype.drawRectangle; // en el motor solo lo tienen los dibujos
 const MIR=ids.filter(k=>I[k].Tipo==='accesorio'); ['Arma1','Arma2'].forEach(k=>{ const e=PF.getChild('Equipo').getChild(k), a=MIR.filter(m=>I[m].Ranura==='Mira'); const pz=e.getChild('Estado').getChild('Piezas'); if(a.length&&R(2)) pz.getChild('Mira').fromJSObject(it(a[R(a.length)],1)); });
 let sc=nueva(), t=0; const paso=()=>{ T+=16; sc.tm.t+=16; for(const b of B){ if(b.una&&sc.dentro) continue; try{ b.f(sc); }catch(e){ console.error('t='+t+' bloque '+b.n); throw e; } } sc.dentro=1; };
 const im=()=>sc.inputM; const E=()=>G('Expedicion').toJSObject();
 const K=['Arriba','Abajo','Izquierda','Derecha'];
 if(process.env.PRUEBA) require(process.env.PRUEBA)({nueva,lay:()=>lay,paso:(q)=>{ sc=q; paso(); },G,assert,avisos,MAPA,ESC,Lib,I,proj}); // val/reparto.js y val/botin.js usan este mismo montaje
 // Semillas pares: con un amigo en el mismo mapa (lsRed, lsEspejos) que va y viene, unas veces lleva el los enemigos y otras yo, y manda cosas al azar: bien formadas, viejas y rotas
 { const nada=()=>false; gdjsStub.evtTools.p2p={isReady:()=>true,onError:nada,onDisconnect:nada,onConnection:nada,getEvent:()=>({isTriggered:nada}),getConnectionInstance:nada,sendDataTo(){},disconnectFromAllPeers(){}}; }
 let viejas=[], PIE=0, ESP=0, DUE=0; const DOS={}; const RD=(l)=>l[R(l.length)], EN=Object.keys(D.getChild('Enemigos').toJSObject());
 const amigo=pl=>{ const A=sc.game.lsRed, X=sc.game.lsEspejos; if(!A||!X||!pl||!A.fuera(sc)) return; if(!A.rol) Object.assign(A,{rol:'invitado',estado:'dentro',codigo:'12345678',destino:'x',yo:1});
  if(t%6===0&&t%900<750){ const Z=A.fuera(sc)?A.presentes(sc):{}, mio=JSON.parse(JSON.stringify(A.mio(sc,pl))), v=X.revisa(mio); ['k','h','u','c','b'].forEach(q=>assert.equal(v[q].length,(mio[q]||[]).length,'lo que mando lo entiende el otro: '+q+' '+JSON.stringify(mio[q]))); assert(JSON.stringify(mio).length<12000);
   const manda=(t/400|0)%2, filas=(sc.lsSeguidos||[]).filter(s=>s.o.lsIA&&s.o.vars.get('Estado').getChild('Muriendo').getAsNumber()!==1).slice(0,24).map(s=>{ const k=X.foto(sc,s.o,s.id,0); k[2]+=R(60)-30; k[3]+=R(60)-30; k[4]=R(360); k[5]=Math.max(1,k[5]-R(3)); k[6]=R(6); k[8]=R(8); k[9]+=R(8)===0?1:0; k[10]+=R(4)===0?R(3):0; k[11]+=R(20)===0?1:0; k[13]=R(30)===0?1.5:0; k[14]=R(2); if(R(40)===0){ k[19]+=1; k[20]=pl.x; k[21]=pl.y; } return k; });
   if(R(5)===0) filas.push(['Amigo_'+R(6),RD(EN),pl.x+R(400)-200,pl.y+R(400)-200,0,20,3,1,4,0,0,0,0,0,0,'','','',0,0,0,0]); if(R(9)===0) filas.push(RD(viejas.concat([[1],null,'x']))); viejas=filas.slice(0,5);
   const id=()=>filas.length?String((RD(filas)||['q'])[0]):'q', P=(sc.game.lsPuertas?sc.game.lsPuertas.lista(sc):[]);
   const d={n:0,e:sc.getName(),s:G('Expedicion').getChild('Semilla').getAsNumber(),x:pl.x+100,y:pl.y+R(80),a:R(360),m:'walk',w:'Pistola',d:t,v:t%700<200?0:R(50)?1:0,o:manda,r:R(100),p:1,k:manda?filas:[],f:R(15)===0?[id()]:[],h:manda?[]:[[id(),t,t/50|0,1]],u:R(20)?[]:[[t,pl.x,pl.y,80,0,pl.x,pl.y]],c:R(20)?[]:[['Zona'+R(9)+'_0',RD(EN),pl.x+90,pl.y,'','','','']],b:[],cae:t%700<200?[1+(t/700|0),.5]:0,lev:t%5?0:[1,A.nCae||1,R(3)?.5:1]};
   if(R(30)===0) d[RD(Object.keys(d))]=RD([null,-1,'x',[],{},1e99]); A.pon(sc,0,JSON.parse(JSON.stringify(d))); }
  if(t%900===800) A.otros={}; const E=sc.lsEspejosE; if(E){ if(E.dueno) DUE++; ESP=Math.max(ESP,E.espejos.size); const ids={}; if(t%50===0) Object.keys(DOS).forEach(k=>delete DOS[k]); (sc.lsSeguidos||[]).forEach(s=>{ if(ids[s.id]) DOS[s.id]=(DOS[s.id]||0)+1; assert(!(DOS[s.id]>3),'t='+t+' dos enemigos con el Id '+s.id); ids[s.id]=1; assert(Number.isFinite(s.o.x+s.o.y),'t='+t+' '+s.id+' sin sitio'); }); } };
 for(t=0;t<N;t++){ 
  if(t%20===0) K.forEach(k=>inp(k,R(3)===0?1:0)); inp('Correr',R(2)); ['Interactuar','Rodar','Recargar','Inventario','Atras','Curar','Tratar','Granada','Embestir','CambiarArma','Mapa'].forEach(k=>{ if(G('Input').hasChild(k)) inp(k,R(k==='Inventario'||k==='Mapa'?200:k==='Atras'?150:25)===0?1:0); });
  if(R(20)===0) inp('Disparo',R(2)); if(R(60)===0) inp('Apuntar',R(2)); inp('ApuntarX',sc.getObjects('Player')[0]?sc.getObjects('Player')[0].x+R(600)-300:0); inp('ApuntarY',R(600));
  if(R(3)===0){ im().cx=R(1280); im().cy=R(720); } if(R(6)===0) im().down=!im().down; im().right=R(12)===0;
  const pl=sc.getObjects('Player')[0]; if(pl&&t%60===0){ const q=['Contenedor','ItemRecolectable','Cuerpo','PuntoExtraccion','Interruptor','Puerta','Portal','ZonaTrigger','Vastago','RobotGuardia','Terminal'][R(11)], l=sc.getObjects(q); if(l.length){ const o=l[R(l.length)]; pl.setPosition(o.x+20,o.y+20); } }
  if(R(300)===0){ const e=['Skorn','RobotGuardia','Vastago'][R(3)], l=sc.getObjects(e); if(l.length) l[0].vars.get('Estado').getChild('Muriendo').setNumber(1); }
  sc.getObjects('Bala').slice().forEach(b=>{ b.edad=(b.edad||0)+1; const a=b.getAngle()*Math.PI/180; b.setPosition(b.x+Math.cos(a)*14,b.y+Math.sin(a)*14); if(b.edad>60) b.deleteFromScene(); });
  sc.getObjects('Effect_Arma').slice().forEach(b=>{ if((b.edad=(b.edad||0)+1)>10) b.deleteFromScene(); });
  Object.keys(sc.objs).forEach(n=>sc.objs[n].slice().forEach(o=>{ if(D.getChild('Enemigos').hasChild(n)&&o.vars.get('Estado').getChild('Muriendo').getAsNumber()===1&&(o.mu=(o.mu||0)+1)>40) o.deleteFromScene(); }));
  if(pl&&!sc.lsFinal&&(!sc.lsInvUI||!sc.lsInvUI.abierto)){ const I=G('Input'),v=k=>I.getChild(k).getAsNumber(); pl.setPosition(pl.x+3*(v('Derecha')-v('Izquierda')),pl.y+3*(v('Abajo')-v('Arriba'))); }
  if(t%700===600&&sc.getObjects('Portal').length) { const o=sc.getObjects('Portal')[0]; pl.setPosition(o.x,o.y); sc.enP=200; } if(sc.enP>0){ const o=sc.getObjects('Portal')[0], v=sc.lsViajeE&&sc.lsViajeE.v; sc.enP--; if(o) pl.setPosition(o.x,o.y); inp('Inventario',0); inp('Interactuar',!v&&R(4)===0?1:0); }
  if(t>N*0.6&&pl&&G('Expedicion').getChild('Estado').getAsString()==='EnCurso'){ if(S0%2){ const l=sc.getObjects('PuntoExtraccion'); let o=l[(S0>>1)%l.length]; const ge=sc.getObjects('Interruptor')[0]; if(t<N*0.65&&ge) o=ge; pl.setPosition(o.x+5,o.y+5); if(sc.lsInvUI&&sc.lsInvUI.abierto) inp('Atras',R(5)===0?1:0); else {inp('Inventario',0);inp('Atras',0);} inp('Interactuar',R(4)===0?1:0); } else pl.vars.get('Dano').getChild('Pendiente').add(3),pl.vars.get('Dano').getChild('Fuente').setString('Skorn'); }
  { const es=sc.svars.get('EstadosGame'), M=es.getChild('Muerte'), m=M.getAsNumber(), F=es.getChild('Flujo'); if(m===0&&t>30&&pl.vars.get('Vida').getChild('Actual').getAsNumber()<=0){ M.setNumber(1); pl.vars.get('Estado').getChild('Actual').setNumber(3); sc.tm1=t; } else if(m===1&&pl.vars.get('Estado').getChild('Revivir').getAsNumber()===1){ M.setNumber(0); pl.vars.get('Estado').getChild('Actual').setNumber(0); PIE++; } else if(m===1&&t-sc.tm1>40&&pl.vars.get('Estado').getChild('Ayuda').getAsNumber()===0) M.setNumber(2); else if(m===2&&G('Expedicion').getChild('Estado').getAsString()==='Terminada') M.setNumber(3);
   const so=F.getChild('Solicitud').getAsString(); if(so==='Pausa'){ F.getChild('Estado').setString('Pausa'); es.getChild('Pausa').setNumber(1); F.getChild('Solicitud').setString(''); PAU++; } else if(so==='Continuar'){ F.getChild('Estado').setString('Jugando'); es.getChild('Pausa').setNumber(0); F.getChild('Solicitud').setString(''); }
   const de=G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').getAsString(); if(/^Mapa_/.test(de)&&de!==sc.getName()){ if((sc.tv=(sc.tv||0)+1)>60){ VIA++; G('ConfigGame').getChild('Transicion').getChild('TransicionDestino').setString(''); lay=proj.layouts.find(l=>l.name===de); const g0=sc.game; sc=nueva(de); Object.keys(g0).filter(k=>/^ls/.test(k)).forEach(k=>{ sc.game[k]=g0[k]; }); } } }
  if(S0%2===0) amigo(pl);
  paso(); if(sc.lsFinal) FINAL++;
  const x=E(), v={}; if(x.Estado==='EnCurso'){ const l=[]; (x.Mochila||[]).forEach(e=>l.push(['Mochila',e])); Object.keys(x.Equipo||{}).forEach(k=>x.Equipo[k].ItemId&&l.push(['Eq.'+k,x.Equipo[k]])); const U=sc.lsInvUI; if(U&&U.drag) l.push(['drag',U.drag.e]); for(let q=0;q<l.length;q++) Lib.contenido(l[q][1]).forEach(z=>l.push([l[q][0]+'>',z])); const mp=(x.Mapas||{})[x.MapaActual]||{}; Object.keys(mp.Cajas||{}).forEach(c=>((mp.Cajas[c]||{}).Contenido||[]).forEach(e=>l.push(['Caja '+c,e])));
   l.forEach(([k,e])=>{ if(!e.uid) return; assert(!v[e.uid],'t='+t+' uid repetido '+e.ItemId+' en '+k+' y '+v[e.uid]); v[e.uid]=k; assert(e.Cantidad>0,'t='+t+' cantidad '+e.ItemId+' '+k); }); }
  assert((sc.lsJefes||[]).length<=1,'t='+t+' dos jefes en el mapa');
  if(x.Estado==='Terminada'&&!FIN) FIN=t;
 }
 assert.deepEqual(avisos,{},'avisos del juego'); assert(!FIN||FINAL>0,'la partida acaba sin pantalla de resultados');
 console.log('AZAR mapa '+SEM+': '+(FIN?E().Resultado.Tipo:'sin acabar')+', viajes '+VIA+(S0%2?'':', con un amigo: hasta '+ESP+' espejos, '+PIE+' veces en pie, mios '+Math.round(DUE/N*100)+' %')); process.exit(0); }
} }[process.env.AZAR].toString();
const M=new (require('module'))(path.join(__dirname,'sim.js')); M.paths=module.paths; M._compile(SIM.slice(0,SIM.indexOf(CORTE))+'\nconst SEM=Number(process.argv[3]);\n'+ALAZAR+CASO.slice(CASO.indexOf('{')),path.join(__dirname,'sim.js'));
