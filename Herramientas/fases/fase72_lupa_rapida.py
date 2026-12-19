"""Fase 72: vuelve la lupa del mundo (fase <70) antes del panel de saqueo, pero mucho mas rapida. En un mapa, F sobre una caja/cuerpo aun no abierto
hace una busqueda corta con lupa (Contenedores.<Tipo>.Busqueda, ahora 0,6 / 1 / 1,5 / 0,5 s) y al acabar abre el panel de busqueda por objeto (fase 70, sin cambios).
Una caja ya abierta (Buscado = 1) se abre al momento. Texto/logica de la lupa = los de antes de la fase 70. Uso: python3 Herramientas/fases/fase72_lupa_rapida.py Lost_Signal_Extraction.json"""
import sys, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
old = json.loads(subprocess.check_output(["git", "show", "311eb8f:Lost_Signal_Extraction.json"]))
def bloque(pr, hoja="Sis_Contenedores"):
    for ex in pr["externalEvents"]:
        if ex["name"] == hoja:
            def w(evs):
                for e in evs:
                    if "inlineCode" in e: yield e
                    yield from w(e.get("events", []))
            return next(w(ex["events"]))
O = "\n".join(bloque(old)["inlineCode"]); b = bloque(p); t = "\n".join(b["inlineCode"])
def entre(s, a, z): i = s.index(a); return s[i:s.index(z, i)]
# 1) bloque de la lupa (cuenta atras en el mundo), igual que antes; al acabar abre el panel nuevo
lupa = entre(O, "  const B = runtimeScene.lsBusqueda;", "  // ---------- Saqueo contextual").replace("abrir(B.b);", "abrir(B.b, B.o);")
assert "abrir(B.b, B.o)" in lupa
ancla = "  runtimeScene.lsBuscando = false;\n  // ---------- Saqueo contextual"
assert t.count(ancla) == 1; t = t.replace(ancla, "  runtimeScene.lsBuscando = false;\n" + lupa + "  // ---------- Saqueo contextual")
# 2) prompt y accion de F
viejo = entre(t, "    return { nombre: b.def.Nombre, vacio: vacio, accion: tx(abierto", "\n  };") 
nuevo_ini = entre(O, "    const total = enExp", "    const vacio") if False else None
ini = entre(O, "    const total = enExp ?", "    const abierto")  # total + buscado
assert "const buscado" in ini
t = t.replace("    const abierto = !!r && r.hasChild(\"Contenido\");\n", ini + "    const abierto = !!r && r.hasChild(\"Contenido\");\n", 1) if ini.endswith("\n") else t
fin = "    const resto = r ? Math.max(0, total - r.getChild(\"Progreso\").getAsNumber()) : total;\n"
t = t.replace(viejo, fin + "    return { nombre: b.def.Nombre, vacio: vacio, accion: buscado ? tx(abierto ? \"Registrar\" : \"Abrir\") : tx(\"Buscar\") + \" (\" + resto.toFixed(1) + \"s)\",\n      usar: function () { dbg((buscado ? \"abrir \" : \"buscar \") + b.id); if (buscado) abrir(b, o); else runtimeScene.lsBusqueda = { o: o, b: b, total: total }; } };")
# 3) no seleccionar mientras se busca
assert t.count("  if (!runtimeScene.lsRecogida) FUENTES") == 1
t = t.replace("  if (!runtimeScene.lsRecogida) FUENTES", "  if (!runtimeScene.lsBusqueda && !runtimeScene.lsRecogida) FUENTES")
b["inlineCode"] = t.split("\n")
# 1b) lsInv.contenedor vuelve a devolver Busqueda (lo quito la fase 70)
for ex in p["externalEvents"]:
    def w(evs):
        for e in evs:
            if "inlineCode" in e: yield e
            yield from w(e.get("events", []))
    for e in w(ex["events"]):
        s = "\n".join(e["inlineCode"]); a = "w: c.Ancho, h: c.Alto, Almacen: c.Almacen === 1"
        if a in s: assert s.count(a) == 1; e["inlineCode"] = s.replace(a, "w: c.Ancho, h: c.Alto, Busqueda: c.Busqueda || 0, Almacen: c.Almacen === 1").split("\n")
# 4) mas rapida: segundos de la lupa (antes Caja 2,5, CajaArmas 4, CajaRica 6, Cuerpo 3)
C = child(gvar(p, "DatosGame"), "Contenedores")
for k, v in (("Caja", 0.6), ("CajaArmas", 1), ("CajaRica", 1.5), ("Cuerpo", 0.5)): child(child(C, k), "Busqueda")["value"] = v
guardar(p, ruta)
