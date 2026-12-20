"""Fase 88: arreglos de tienda y Santuario, fragmentos de orbes.
- Bug: «Salir» (y toda opcion de NPC que cierra el dialogo) dejaba textos y dibujo de la interfaz en pantalla: cerrar() seguia hasta la parte de dibujo y recreaba objetos que nadie borraba. Ahora se sale con return.
- Casillas Comprar/Vender mas amplias: 6 columnas y filas segun el espacio libre (3 a 6) en vez de 5x3 fijo.
- Escena Base_Hub renombrada a Santuario (nombre, mangledName, enlaces de eventos externos, comparaciones y JS).
- Fragmentos de orbes: objeto Tipo «moneda» (se ve en la mochila durante la expedicion); al extraer pasan solos a Perfil.Creditos (Valor por unidad) y salen en el resumen. En el botin de cajas, enemigos y jefes.
Uso: python3 Herramientas/fases/fase88_santuario_fragmentos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def bloque(marca):
    c = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]; assert len(c) == 1, (marca, len(c)); return c[0]
def edita(marca, reemplazos, lineas=(), bloques_=()):
    b = bloque(marca); t = "\n".join(b["inlineCode"])
    for viejo, nuevo in reemplazos:
        assert t.count(viejo) == 1, (viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    L = t.split("\n")
    for ini, fin, nuevo in bloques_:  # sustituye desde la linea que contiene `ini` hasta la que contiene `fin` (ambas unicas)
        a = [i for i, l in enumerate(L) if ini in l]; z = [i for i, l in enumerate(L) if fin in l]; assert len(a) == 1 and len(z) == 1 and a[0] <= z[0], (ini[:50], fin[:50])
        L[a[0]:z[0] + 1] = [nuevo]
    for sub, nuevo in lineas:  # reemplaza la linea entera que contiene `sub` (debe ser unica)
        k = [i for i, l in enumerate(L) if sub in l]; assert len(k) == 1, (sub[:70], len(k)); L[k[0]] = nuevo
    b["inlineCode"] = "\n".join(L).split("\n")



# ---------- tienda: casillas amplias y bug de Salir ----------
edita("fases 83 y 87", [
 ('if (msg === "@cerrar") cerrar(); else {', 'if (msg === "@cerrar") { cerrar(); return; } else {'),
 ("const zw = 5, zh = 3, zy = oy + 70 + otroP.h * C + 60,", "const zy = oy + 70 + otroP.h * C + 60, zw = 6, zh = Math.max(3, Math.min(6, Math.floor((oy + H - zy - 110) / C))), // 6 columnas; filas segun el espacio hasta la ayuda\n      "),
 ("x: zC.x - 12 - zw * C", "x: zC.x - 8 - zw * C"),
])
t = "\n".join(bloque("fases 83 y 87")["inlineCode"]); assert "zw = 6" in t and "return; } else" in t

# ---------- fragmentos al extraer ----------
edita("const terminar = function (tipo)", [
 ('      perfil.getChild("Mochila").fromJSObject(lista);\n      const rb',
  '      const cobrar = function (e) { const d = L.def(e.ItemId); return !!d && d.Tipo === "moneda"; }; // fragmentos de orbe (fase 88): pasan solos a creditos\n      fragmentos = lista.filter(cobrar).reduce(function (s, e) { return s + (e.Cantidad || 1) * (L.def(e.ItemId).Valor || 0); }, 0);\n      if (fragmentos > 0) perfil.getChild("Creditos").add(fragmentos);\n      perfil.getChild("Mochila").fromJSObject(lista.filter(function (e) { return !cobrar(e); }));\n      const rb'),
 ("    const est = perfil.getChild(\"Estadisticas\");\n    est.getChild(\"Expediciones\")", "    let fragmentos = 0;\n    const est = perfil.getChild(\"Estadisticas\");\n    est.getChild(\"Expediciones\")"),
 ("BotinValor: bt.Valor,\n", "BotinValor: bt.Valor, Fragmentos: fragmentos,\n"),
 ("Resultado: { Tipo: \"\", Objetos: 0, Valor: 0, Botin: 0, BotinValor: 0 }", "Resultado: { Tipo: \"\", Objetos: 0, Valor: 0, Botin: 0, BotinValor: 0, Fragmentos: 0 }"),
])
edita("filasResumen: function ()", [
 ("    version: 3,\n    partirA", "    version: 4,\n    partirA"),
 ("nv(T.Botin, R.Botin, R.BotinValor)], ok: false },", "nv(T.Botin, R.Botin, R.BotinValor)].concat(R.Fragmentos > 0 ? [T.Fragmentos.replace(\"{n}\", R.Fragmentos)] : []), ok: false },"),
])

# ---------- datos ----------
DG = gvar(p, "DatosGame"); IT = child(DG, "Items")
assert child(IT, "FragmentoOrbe") is None, "ya aplicada"
IT["children"].append(V("FragmentoOrbe", {"Alto": 1, "Ancho": 1, "Apilable": 1, "ArmaId": "", "Calibre": "", "Corto": "Orbe", "Descripcion": "Moneda: al extraer se cambia sola por creditos.", "Icono": "", "MaxPila": 500, "Nombre": "Fragmento de orbe", "Rareza": 2, "Tipo": "moneda", "Valor": 5}))
setchild(child(child(child(DG, "Config"), "Peso"), "PorTipo"), "moneda", 0.01)
setchild(child(child(child(DG, "Config"), "Inventario"), "ColorTipo"), "moneda", "150;130;50")
TL = child(DG, "TablasLoot")
for tabla, (mn, mx, pe) in {"Contenedor_Basico": (3, 12, 14), "Contenedor_Rico": (15, 40, 20), "Enemigo_Comun": (2, 6, 12), "Jefe_Alfa": (20, 40, 20)}.items():
    child(child(TL, tabla), "Entradas")["children"].append(V(None, {"ItemId": "FragmentoOrbe", "Max": mx, "Min": mn, "Peso": pe}))
for n in ("Enemigo_Fuerte", "Jefe_Capataz"):
    if child(TL, n): child(child(TL, n), "Entradas")["children"].append(V(None, {"ItemId": "FragmentoOrbe", "Max": 14, "Min": 4, "Peso": 15}))
for T, tx in ((child(child(DG, "Textos"), "Resumen"), "Fragmentos de orbe cobrados: +{n}"), (child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Resumen"), "Orb fragments cashed in: +{n}")):
    setchild(T, "Fragmentos", tx)

# ---------- Base_Hub -> Santuario ----------
n_ren = [0]
def ren(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(v, str):
                nv = "Santuario" if k == "mangledName" and v == "Base_95Hub" else v.replace("Base_Hub", "Santuario")
                if nv != v: x[k] = nv; n_ren[0] += 1
            else: ren(v)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            if isinstance(v, str):
                nv = v.replace("Base_Hub", "Santuario")
                if nv != v: x[i] = nv; n_ren[0] += 1
            else: ren(v)
assert not any(l["name"] == "Santuario" for l in p["layouts"]), "ya hay una escena Santuario"
ren(p); print("renombrados:", n_ren[0])
guardar_validado(p, ruta); print("fase 88 aplicada")
