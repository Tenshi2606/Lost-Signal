// Pruebas del guardado (fase 198): partidas al azar que se guardan y se cargan, y guardados estropeados a proposito.
//   node Herramientas/val/guardado.js Lost_Signal_Extraction.json [semillas]
// 1) Guardar y cargar devuelve el MISMO Perfil, entero: si alguien anade un campo a Perfil o a Estado y olvida la carga, falla y dice cual.
// 2) Con valores rotos (de otro tipo, negativos, ids que ya no existen) la carga no se corta, no deja objetos imposibles y lo cargado se puede volver a guardar igual.
const fs=require('fs'), path=require('path'), SIM=fs.readFileSync(path.join(__dirname,'sim.js'),'utf8'), CORTE='// fase 67 (bloque F): textos largos'; // de sim.js, los dobles y el perfil de prueba
if(!SIM.includes(CORTE)) throw new Error('guardado.js: falta en sim.js la marca '+CORTE);
const CASO=function(){
{ const N=Number(process.argv[3]||60), DG=toJS(proj.variables.find(v=>v.name==='DatosGame')), I=DG.Items, ids=Object.keys(I), PF=G('Perfil'), SI=G('Partida').getChild('Sistema'); let S=0;
 const rnd=()=>{ S=(S+0x6D2B79F5)|0; let t=Math.imul(S^S>>>15,1|S); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }, R=n=>Math.floor(rnd()*n), de=l=>l[R(l.length)];
 for(const k of ['Mapas','Modulos','Misiones','Config','Jugador','Contenedores']) G('DatosGame').getChild(k).fromJSObject(DG[k]); hub.getGame().lsDatos.limpiar();
 for(const m of ['// Modulos del Santuario','// Centro de expediciones']) if(!hub.getGame().lsModulos||m[3]==='C') try{ run(codeMarked(m),hub); }catch(e){}
 const carga=c=>{ run(codeMarked('// Perfil v3 por defecto'),hub); G('Partida').getChild('Carga').fromJSObject(c); SI.getChild('Aplicable').setNumber(1); SI.getChild('VersionLeida').setNumber(3); run(codeMarked('// Aplica Partida.Carga'),hub); return PF.toJSObject(); };
 const texto=o=>JSON.stringify(o), copia=o=>JSON.parse(texto(o));
 const objeto=id=>{ const e=Lib.nueva(id,1+R(Lib.maxPila(Lib.def(id)))), q=Lib.armaId(e); if(R(4)===0) e.Estado.Kit=1; else if(R(4)===0) e.Estado.Comprado=1; if(Lib.dur(e)) e.Estado.Durabilidad=R(50); if(q){ e.Estado.Cargador=R(8); if(e.Estado.Kit&&e.Estado.Cargador) e.Estado.BalasKit=1;
   (DG.Armas[q].Ranuras||[]).forEach(r=>{ const a=ids.filter(k=>Lib.encajaPieza(I[k],q,r)); if(a.length&&R(2)){ (e.Estado.Piezas=e.Estado.Piezas||{})[r]=Lib.nueva(de(a),1); } }); } return e; };
 const partida=()=>{ run(codeMarked('// Perfil v3 por defecto'),hub); const p=PF.toJSObject();
  Object.keys(DG.Modulos).forEach(m=>{ const n=R(3); if(n) p.Santuario.Modulos[m]={Nivel:Math.min(n,hub.getGame().lsModulos.max(m))}; }); PF.fromJSObject(p);
  Object.keys(p.Equipo).forEach(h=>{ const a=ids.filter(k=>Lib.encaja(I[k],h)); if(a.length&&R(3)) PF.getChild('Equipo').getChild(h).fromJSObject(objeto(de(a))); });
  for(let k=0;k<40;k++) Lib.meter(PF.getChild('Alijo'),objeto(de(ids)),'Alijo'); for(let k=0;k<12;k++) Lib.meter(PF.getChild('Mochila'),objeto(de(ids)),'Mochila');
  if(Lib.grid('CajaFuerte').w) for(let k=0;k<3;k++){ const id=de(ids.filter(Lib.cajaAcepta)); Lib.meter(PF.getChild('CajaFuerte'),objeto(id),'CajaFuerte'); }
  const q=PF.toJSObject(), mi=Object.keys(DG.Misiones), ma=Object.keys(DG.Mapas), pl=ids.filter(k=>I[k].Tipo==='plano');
  Object.assign(q,{Creditos:R(9000),Posicion:{X:R(900),Y:R(900),Guardada:1},Robot:{Actual:R(100),Estructural:R(20)},Kit:{Entregas:R(3),Marca:R(5),Id:'Choque'},Estadisticas:{Expediciones:9,Extracciones:5,Muertes:3,Abandonos:1,MejorBotin:R(5000)}});
  q.Migraciones={CajasSantuario:1,AlijoSecciones:1,SantuarioHabitacion:1}; q.Misiones.Activas[mi[0]]={Progreso:{0:1}}; q.Misiones.Hechas[mi[1]]=1; ma.forEach(m=>{ q.Mapas[m]=2; }); pl.forEach(k=>{ if(R(2)) q.Planos[k]=1; }); q.Marcadores[ma[0]]=[{X:3,Y:4}]; q.Extraidos={[ma[0]]:3}; q.Vuelta={Semilla:R(9999),Salio:R(2),Lista:[0,1].map(()=>Object.assign(objeto(de(ids)),{X:0,Y:0}))}; q.Vuelta.Lista.forEach(e=>{ e.Estado.Recuperado=1; }); q.Reconexion={Codigo:'12345678',Ficha:'55',Escena:'Mapa_Nivel0',X:R(900),Y:R(900),Exp:'{"Id":"a"}'}; q.Tandas={Ambulante:{N:5,Lista:[{ItemId:ids[R(ids.length)],Cantidad:1,Precio:9,Fijo:1,Especial:0}]}};
  q.Progreso.Mejoras.Mejora_AccesoNivel1=1; Lib.accesos.lista().forEach(c=>{ q.Accesos[c]=de(['',...ids.filter(k=>Lib.accesos.compat(c,I[k]))]); }); return q; };
 const dif=(a,b,r='')=>{ if(texto(a)===texto(b)) return ''; if(a&&b&&typeof a==='object'&&typeof b==='object') for(const k of new Set(Object.keys(a).concat(Object.keys(b)))){ const d=dif(a[k],b[k],r+'.'+k); if(d) return d; } else return r+': '+texto(a)+' -> '+texto(b); return ''; };
 const cuadra=(p,t)=>{ const v={}, ve=(e,k)=>{ if(!e||!e.ItemId) return; assert(I[e.ItemId],t+k+' id '+e.ItemId); assert(Number.isInteger(e.Cantidad)&&e.Cantidad>0&&(e.Cantidad<=Lib.maxPila(Lib.def(e.ItemId))||k==='Excedente'),t+k+' cantidad '+e.Cantidad+' de '+e.ItemId); assert(!v[e.uid],t+k+' uid repetido'); v[e.uid]=1; Object.values(e.Estado.Piezas||{}).forEach(z=>ve(z,k+'.pieza')); };
  ['Mochila','CajaFuerte','Alijo','Excedente'].forEach(k=>{ assert(Array.isArray(p[k]),t+k+' no es lista'); p[k].forEach(e=>ve(e,k)); }); Object.keys(p.Equipo).forEach(k=>ve(p.Equipo[k],k));
  ['Creditos'].forEach(k=>assert(Number.isFinite(p[k])&&p[k]>=0,t+k)); };
 const sinUid=p=>{ p.Excedente.forEach(e=>{ delete e.uid; delete e.Seccion; }); return p; }; // lo que no cabe recibe otro uid en cada intento y no es de ninguna seccion
 const BASURA=[null,'',-5,1e9,'x',[],{},true,0.5,{ItemId:'NoExiste',Cantidad:1},[null],undefined]; let rotos=0; const w0=console.warn; console.warn=()=>{};
 for(let s=1;s<=N;s++){ S=s*7919; const a=partida(), b=copia(carga(copia(a))); assert.equal(dif(copia(a),b),'','semilla '+s+': guardar y cargar cambia el perfil'); cuadra(b,'semilla '+s+' ');
  for(let q=0;q<12;q++){ const c=copia(a); for(let n=1+R(4);n>0;n--){ let o=c; for(let d=0;d<9;d++){ const ks=Object.keys(o); if(!ks.length) break; const k=de(ks); if(o[k]&&typeof o[k]==='object'&&R(4)){ o=o[k]; continue; } if(!(o===c&&k==='Version')) { const z=de(BASURA); o[k]=z===undefined?z:copia(z); } break; } }
   const t='semilla '+s+'/'+q+' '; let r; try{ r=copia(carga(copia(c))); }catch(e){ console.error(t+dif(copia(a),copia(c))); throw e; } cuadra(r,t); assert.equal(dif(sinUid(r),sinUid(copia(carga(copia(r))))),'',t+'lo recuperado no se guarda igual'); rotos++; } }
 console.warn=w0; console.log('OK guardado: '+N+' partidas iguales tras guardar y cargar, '+rotos+' guardados estropeados sin cortes'); process.exit(0); }
}.toString();
const M=new (require('module'))(path.join(__dirname,'sim.js')); M.paths=module.paths; M._compile(SIM.slice(0,SIM.indexOf(CORTE))+CASO.slice(CASO.indexOf('{')),path.join(__dirname,'sim.js'));
