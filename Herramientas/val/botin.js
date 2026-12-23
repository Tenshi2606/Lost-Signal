// Botin de cada nivel por todas sus fuentes (P2.1-P2.3, ADR-099). Tira con las librerias del juego (lsInv.tirar, lsEnemigos.preparar y botin), no con una copia de sus reglas.
//   node Herramientas/val/botin.js Lost_Signal_Extraction.json [expediciones = 1000] [mapa]
// Fallo = una fuente o una tabla que este archivo no conoce; algo por encima de Ajustes.RarezaMax sin estar en Excepciones; mas de un excepcional por expedicion; una fuente con riesgo que vale menos que una caja reforzada de su nivel, o un evento sin vigilar que vale mas.
// Lo demas son medidas: valor medio y probabilidad de cada color por unidad (una caja, un cuerpo, un evento) y de la expedicion entera (abrirlo todo).
const fs=require('fs');
if(require.main===module){ const cp=require('child_process'), path=require('path'), [,,P,n,mapa]=process.argv; let mal=0;
const D=JSON.parse(fs.readFileSync(P,'utf8')).variables.find(v=>v.name==='DatosGame').children, L=D.find(v=>v.name==='Mapas').children.map(m=>m.name);
Promise.all((mapa?[mapa]:L).map(m=>new Promise(fin=>cp.execFile(process.execPath,[path.join(__dirname,'azar.js'),P,'1'],{env:Object.assign({},process.env,{AZAR:'mapa',MAPA:m,PRUEBA:__filename,VECES:n||'1000'}),encoding:'utf8',maxBuffer:1<<28},(er,out,err)=>{ process.stdout.write(out||''); if(er){ mal++; console.log('FALLO '+m+'\n'+(err||'').split('\n').filter(l=>l.length<900).slice(0,30).join('\n')); } fin(); }))))
.then(()=>{ console.log(mal?mal+' fallos':'OK botin'); process.exit(mal?1:0); }); return; }
module.exports=X=>{
const {nueva,paso,G,assert,MAPA,proj}=X, D=G('DatosGame').toJSObject(), M=D.Mapas[MAPA], A=M.Ajustes||{RarezaMax:5,Excepciones:[]}, V=Number(process.env.VECES), E=G('Expedicion'), I=D.Items, COL=['gris','verde','azul','morado','dorado','rojo'];
const sc=nueva('Mapa_'+MAPA); for(let i=0;i<8&&!(sc.lsNivelEstado&&sc.lsNivelEstado.listo);i++) paso(sc); const L=sc.game.lsInv, EL=sc.game.lsEnemigos; assert.equal(E.getChild('Estado').getAsString(),'EnCurso'); assert.equal(E.getChild('MapaActual').getAsString(),MAPA);
// ---------- quien puede dar botin: un sitio nuevo que tire tablas se apunta aqui ----------
const TIRA={Sis_Objetos:1,Sis_Contenedores:1,Sis_Enemigos:1,Sis_Nivel:2}, hay={}, cuenta=(evs,n)=>(evs||[]).forEach(e=>{ const k=((e.inlineCode||[]).join('\n').match(/\.tirar\(/g)||[]).length; if(k) hay[n]=(hay[n]||0)+k; cuenta(e.events,n); }); proj.externalEvents.forEach(x=>cuenta(x.events,x.name));
assert.deepEqual(hay,TIRA,'cambio en quien llama a lsInv.tirar: revisa si es una fuente nueva');
const usadas=new Set(['Prueba','']), F=[], tabla=(nombre,t,fuente,veces,riesgo)=>{ if(!t) return; assert(D.TablasLoot[t],nombre+': no existe la tabla '+t); usadas.add(t); F.push({nombre,fuente:fuente||'',riesgo:!!riesgo,n:veces||1,tira:f=>L.tirar(t,f)}); };
const exc=f=>(A.Excepciones||[]).some(q=>q.Fuente===f);
const R=M.Reparto||{}, ficha=M.Ficha||{}, Cj=D.Contenedores, tipos=new Set(Object.keys(ficha.Enemigos||{})), jefes=new Map((M.Jefes||[]).map(j=>[j.Jefe,j.Chance])), enc=id=>{ if(id) D.Encuentros[id].Tipos.forEach(t=>tipos.add(t.Tipo)); };
const zonas=(ficha.ZonasBotin||[]), son=sc.getObjects('Contenedor').map(o=>({t:o.vars.get('Tipo').getAsString(),z:sc.game.lsNivel.fuente(sc,o),i:o.lsInteres})), cuantas=(t,z)=>son.filter(o=>o.t===t&&o.z===z&&!o.i).length;
Object.keys(ficha.Cajas||{}).forEach(t=>tabla('caja '+t,Cj[t].TablaLoot,'',cuantas(t,'')||1));
zonas.forEach(z=>{ const q=D.ZonasBotin[z], f='Sala_'+z; Object.keys(q.Tablas).forEach(t=>{ const n=cuantas(t,f); if(n) tabla('sala '+z+' '+t,q.Tablas[t],f,n,exc(f)); }); tabla('suelto '+z,q.Suelto.Tabla,'',Math.round((q.Suelto.Min+q.Suelto.Max)/2)); });
if(M.Suelto) tabla('suelto del mapa',M.Suelto.Tabla,'',Math.round((M.Suelto.Min+M.Suelto.Max)/2));
((R.Interes||{}).Lista||[]).forEach(q=>{ const d=D.PuntosInteres[q.Id]; d.Cajas.forEach(c=>tabla('punto '+q.Id+' '+c.Tipo,c.Tabla||Cj[c.Tipo].TablaLoot,'')); tabla('punto '+q.Id+' suelto',d.Suelto,''); enc(d.Encuentro); });
((R.Enemigos||{}).Encuentros||[]).concat((M.Patrullas||{}).Grupos||[]).forEach(q=>enc(q.Encuentro));
const accion=(q,f)=>{ if(q.Accion==='Botin') tabla(f.replace('_',' '),q.Tabla,f,q.Veces,exc(f)); else if(q.Accion==='Encuentro'){ if(q.Jefe) jefes.set(q.Jefe,jefes.get(q.Jefe)||1); else enc(q.Encuentro); } else if(q.Accion==='Pelea') q.Bandos.forEach(b=>enc(b.Encuentro)); else if(q.Accion==='Item') { const r=I[q.ItemId].Rareza; assert(r<=A.RarezaMax||exc(f),f+': deja '+q.ItemId+' ('+COL[r]+')'); } else assert(['Npc','Mensaje','Descubrir','Cinematica'].includes(q.Accion),'accion de evento sin contar: '+q.Accion); };
((M.Eventos||{}).Lista||[]).forEach(q=>D.Eventos[q.Evento].Acciones.forEach(a=>accion(a,'Evento_'+q.Evento))); Object.keys(D.Misiones).forEach(k=>(D.Misiones[k].Eventos||[]).filter(e=>e.Mapa===MAPA).forEach(e=>accion(e,'Mision_'+k)));
const cuerpo=(tipo,t,f)=>()=>{ const e=sc.createObject(tipo); assert(EL.preparar(sc,e,tipo,false),tipo); const b=EL.botin(e,tipo), l=b.Lleva.concat(Object.values(b.Equipo).filter(i=>i&&i.ItemId)); e.deleteFromScene(); return l.concat(L.tirar(t,f)); };
tipos.forEach(t=>{ const c=D.Enemigos[t].Loot.Tabla; usadas.add(c); F.push({nombre:'cuerpo '+t,fuente:'',n:3,tira:cuerpo(t,c,'')}); });
jefes.forEach((c,j)=>{ const q=D.Jefes[j], f='Jefe_'+j; usadas.add(q.TablaLoot); assert(exc(f),f+' sin su riesgo en Excepciones de '+MAPA); F.push({nombre:'jefe '+j,fuente:f,n:1,riesgo:true,tira:g=>cuerpo(q.Objeto,q.TablaLoot,g)()}); });
// tablas que no usa ningun mapa
if(MAPA===Object.keys(D.Mapas)[0]){ const todo=JSON.stringify([D.Contenedores,D.ZonasBotin,D.PuntosInteres,D.Eventos,D.Jefes,D.Enemigos,D.Mapas,D.Misiones]); Object.keys(D.TablasLoot).forEach(t=>assert(todo.includes('"'+t+'"'),'tabla sin fuente conocida: '+t)); }
// ---------- Excepciones ----------
(A.Excepciones||[]).forEach(q=>{ const mis=/^Mision_(.*)/.exec(q.Fuente); assert(q.Motivo&&q.Chance>0&&q.Chance<=1&&q.Rareza>A.RarezaMax,'Excepciones de '+MAPA+' '+q.Fuente+': falta Motivo, Chance o Rareza por encima del tope'); if(mis) assert(D.Misiones[mis[1]],q.Fuente); else { assert(q.Rareza===A.RarezaMax+1,q.Fuente+': como mucho un color por encima'); assert(F.some(f=>f.fuente===q.Fuente),q.Fuente+': no da botin en '+MAPA); } });
Object.keys(D.Misiones).forEach(k=>{ const m=D.Misiones[k], en=(m.Eventos||[]).concat(m.Objetivos).map(o=>o.Mapa).find(Boolean)||Object.keys(D.Mapas)[0]; if(en!==MAPA) return; const x=(A.Excepciones||[]).find(q=>q.Fuente==='Mision_'+k); ((m.Recompensa||{}).Items||[]).forEach(i=>assert(I[i.ItemId].Rareza<=(x?x.Rareza:A.RarezaMax),'mision '+k+' da '+i.ItemId+' ('+COL[I[i.ItemId].Rareza]+') sin estar en Excepciones de '+MAPA)); });
// ---------- medidas por unidad ----------
const nom=l=>l.map(e=>I[e.ItemId]), vale=l=>l.reduce((s,e)=>s+I[e.ItemId].Valor*e.Cantidad,0), max=l=>nom(l).reduce((s,d)=>Math.max(s,d.Rareza),-1), pc=v=>(100*v).toFixed(v>0&&v<0.01?1:0).padStart(4)+'%', T=Math.max(1500,V*2);
const mide=f=>{ const q={v:0,c:[0,0,0,0,0,0]}; for(let i=0;i<T;i++){ const l=f.tira(''); q.v+=vale(l)/T; const r=max(l); assert(r<=A.RarezaMax,f.nombre+': '+l.map(e=>e.ItemId)+' supera el tope de '+MAPA); if(r>=0) new Set(nom(l).map(d=>d.Rareza)).forEach(k=>{ q.c[k]+=1/T; }); } return q; };
console.log('BOTIN '+MAPA+' (tope '+COL[A.RarezaMax]+'), por unidad: valor medio y probabilidad de que salga cada color');
const rica=mide({nombre:'',tira:()=>L.tirar(Cj.CajaRica.TablaLoot)}); const flojas=[]; F.forEach(f=>{ const q=mide(f), x=(A.Excepciones||[]).find(e=>e.Fuente===f.fuente); if(f.riesgo&&q.v*(/^Evento/.test(f.fuente)?f.n:1)<=rica.v) flojas.push(f.nombre+' '+Math.round(q.v*(/^Evento/.test(f.fuente)?f.n:1))); if(/^Evento/.test(f.fuente)&&!f.riesgo&&q.v*f.n>rica.v*1.15) flojas.push(f.nombre+' '+Math.round(q.v*f.n)+' sin que nadie lo vigile'); console.log('  '+f.nombre.padEnd(28)+String(Math.round(q.v)).padStart(5)+'  '+q.c.slice(0,A.RarezaMax+1).map((c,k)=>COL[k]+pc(c)).join('  ')+(x?'   + '+COL[x.Rareza]+' '+pc(x.Chance).trim():'')); });
// ---------- expediciones enteras ----------
let con=0, val=0; const alto=[0,0,0,0,0,0]; for(let s=1;s<=V;s++){ E.getChild('Semilla').setNumber(s*7919); E.getChild('Excepcional').setNumber(0); let ex=0; const c=new Set(); F.slice().sort(()=>Math.random()-0.5).forEach(f=>{ for(let i=0;i<f.n;i++){ const l=f.tira(f.fuente); val+=vale(l)/V; l.forEach(e=>{ const r=I[e.ItemId].Rareza; c.add(r); if(r<=A.RarezaMax) return; ex++; const x=(A.Excepciones||[]).find(q=>q.Fuente===f.fuente); assert(x&&r<=x.Rareza,f.nombre+' da '+e.ItemId+' sin permiso'); }); } }); assert(ex<=1,ex+' excepcionales en la expedicion '+s); con+=ex; c.forEach(r=>alto[r]+=1/V); }
console.log('  '+V+' expediciones abriendo TODO, con todos los eventos y jefes a la vez: valor '+Math.round(val)+'; '+COL.map((c,k)=>c+pc(alto[k])).join('  ')+'; con excepcional '+pc(con/V).trim());
assert(!flojas.length,'riesgo mal pagado (una caja reforzada vale '+Math.round(rica.v)+'): '+flojas.join(', '));
process.exit(0);
};
