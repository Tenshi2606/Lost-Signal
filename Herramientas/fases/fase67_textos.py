"""Fase 67 (bloque F): textos largos sin salirse, con un solo patron en el inventario (Sis_Inventario).
- texto(s, x, y, tam, ancho, alto): con ancho envuelve por palabras (Text: setWrapping/setWrappingWidth de gdjs); con alto, si no cabe,
  quita palabras del final y pone "…" (no reduce la letra). Sin ancho = como antes.
- apila(lineas, x, y, tam, ancho, yMax): pone lineas una bajo otra segun su altura real; la que no cabe se corta con "…" y se para.
- Se usa en: filas del panel de lista (titulo + lineas, dejando sitio al boton), ficha (titulo, texto junto a la imagen, lineas),
  botones (centrado, hasta 2 lineas), aviso de ayuda, mensaje de lista vacia, nombre corto en la cuadricula y la ficha flotante
  (ancho Config.UI.Texto.AnchoTip; alto adaptable). Fuera los cortes por numero de letras (62/70) y el reparto a mano de fichaNPC (lsComercio v10).
Uso: python3 Herramientas/fases/fase67_textos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand)); return cand[0]
def parchea(marca, *pares):
    b = bloque(marca); t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")
DG = gvar(p, "DatosGame"); UIc = child(child(DG, "Config"), "UI"); assert child(UIc, "Texto") is None, "ya aplicada"
UIc["children"].append(V("Texto", {"AnchoTip": 320}))

parchea("  const texto = function (s, x, y, tam) {",
  ("  const texto = function (s, x, y, tam) {\n"
   "    const t = runtimeScene.createObject(\"UI_Inv_Texto\");\n"
   "    t.setLayer(\"Interfaz\"); t.setZOrder(1002); t.setCharacterSize(tam); t.setText(s); t.setPosition(x, y);\n"
   "    U.objs.push(t);\n"
   "    return t;\n"
   "  };",
   "  // Textos (fase 67): con ancho se envuelven por palabras; con alto, lo que no cabe se corta con \"...\" (no se reduce la letra; la fuente puede no tener el caracter de puntos suspensivos)\n"
   "  const texto = function (s, x, y, tam, ancho, alto) {\n"
   "    const t = runtimeScene.createObject(\"UI_Inv_Texto\");\n"
   "    t.setLayer(\"Interfaz\"); t.setZOrder(1002); t.setCharacterSize(tam);\n"
   "    if (ancho) { t.setWrapping(true); t.setWrappingWidth(ancho); }\n"
   "    t.setText(s);\n"
   "    if (ancho && alto && t.getHeight() > alto) { const p = String(s).split(\" \"); while (p.length > 1 && t.getHeight() > alto) { p.pop(); t.setText(p.join(\" \") + \"...\"); } }\n"
   "    t.setPosition(x, y);\n"
   "    U.objs.push(t);\n"
   "    return t;\n"
   "  };\n"
   "  // Lineas una bajo otra segun su altura real, hasta yMax (la que no cabe se corta y se para); devuelve la y siguiente\n"
   "  const apila = function (lineas, x, y, tam, ancho, yMax) {\n"
   "    (lineas || []).some(function (l) { if (!l) return false; if (yMax - y < tam) return true; const t = texto(l, x, y, tam, ancho, yMax - y); y += t.getHeight() + 2; return false; });\n"
   "    return y;\n"
   "  };"),
  ("    } else creados.push(texto(def.Corto || def.Nombre, r.x + 3, r.y + 2, 11));",
   "    } else creados.push(texto(def.Corto || def.Nombre, r.x + 3, r.y + 2, 11, r.w - 6, r.h - 16));"),
  ("      if (!lista.length) { const vc = String(PNL.Vacio).split(\".\"); texto(g.get(\"DatosGame\").getChild(\"Textos\").getChild(vc[0]).getChild(vc[1]).getAsString(), LP.x + 10, LP.y + 10, 14); }",
   "      if (!lista.length) { const vc = String(PNL.Vacio).split(\".\"); texto(g.get(\"DatosGame\").getChild(\"Textos\").getChild(vc[0]).getChild(vc[1]).getAsString(), LP.x + 10, LP.y + 10, 14, LP.w - 20); }"),
  ("        texto(f.titulo, LP.x + 10, y + 6, 15);\n"
   "        f.lineas.forEach(function (l, j) { if (l) texto(l.length > 62 ? l.slice(0, 60) + \"...\" : l, LP.x + 10, y + 28 + j * 18, 12); });",
   "        const an = LP.w - (f.boton ? 164 : 20); // deja sitio al boton\n"
   "        texto(f.titulo, LP.x + 10, y + 6, 15, an, 20);\n"
   "        apila(f.lineas, LP.x + 10, y + 28, 12, an, y + LP.h - 2);"),
  ("        texto(fi.titulo, LP.x + 178, LP.fy + 12, 16);\n"
   "        (fi.lado || []).forEach(function (l, j) { texto(l, LP.x + 178, LP.fy + 38 + j * 16, 13); }); // texto corto junto a la imagen (fase 64: saludo del NPC)\n"
   "        fi.lineas.forEach(function (l, j) { const y = LP.fy + 112 + j * 18; if (y < LP.fy + LP.fh - 16) texto(l.length > 70 ? l.slice(0, 68) + \"...\" : l, LP.x + 6, y, 13); });",
   "        texto(fi.titulo, LP.x + 178, LP.fy + 12, 16, LP.w - 178, 20);\n"
   "        apila(fi.lado, LP.x + 178, LP.fy + 38, 13, LP.w - 178, LP.fy + 106); // texto junto a la imagen (fase 64: saludo del NPC)\n"
   "        apila(fi.lineas, LP.x + 6, LP.fy + 112, 13, LP.w - 12, LP.fy + LP.fh - 6);"),
  ("      U.botones.forEach(function (k) { const t = texto(k.pagina ? (k.pagina < 0 ? \"<\" : \">\") : k.fila.boton, 0, 0, 14); t.setPosition(",
   "      U.botones.forEach(function (k) { const t = texto(k.pagina ? (k.pagina < 0 ? \"<\" : \">\") : k.fila.boton, 0, 0, 14, k.w - 8, k.h - 4); t.setTextAlignment(\"center\"); t.setPosition("),
  ("    texto(U.menu && U.menu.tipo === \"equipo\" ? tx(\"AyudaEquipo\") : U.menu ? TF.getChild(\"Ayuda\").getAsString() : U.tienda ? tc(\"Ayuda\") : tx(\"Ayuda\"), ox + 40, oy + H - 44, 13);",
   "    texto(U.menu && U.menu.tipo === \"equipo\" ? tx(\"AyudaEquipo\") : U.menu ? TF.getChild(\"Ayuda\").getAsString() : U.tienda ? tc(\"Ayuda\") : tx(\"Ayuda\"), ox + 40, oy + H - 44, 13, W - 80, 38);"),
  ("    U.tip = texto(\"\", 0, 0, 13); U.tip.setZOrder(1010);",
   "    U.tip = texto(\"\", 0, 0, 13, UIc.getChild(\"Texto\").getChild(\"AnchoTip\").getAsNumber()); U.tip.setZOrder(1010); // alto adaptable, ancho fijo"))

# lsComercio v10: la ficha del NPC pasa el texto entero (el panel lo envuelve)
parchea("      fichaNPC: function (sel) {",
  ("  if (!game.lsComercio || game.lsComercio.version !== 9) {", "  if (!game.lsComercio || game.lsComercio.version !== 10) {"),
  ("      version: 9,", "      version: 10,"),
  ("        const D = v.Dialogo || {}, parte = function (s, n) { const out = []; let l = \"\"; String(s || \"\").split(\" \").forEach(function (w) { if ((l + \" \" + w).trim().length > n) { out.push(l); l = w; } else l = (l + \" \" + w).trim(); }); if (l) out.push(l); return out; };\n"
   "        return { titulo: v.Nombre, lado: parte(\"«\" + (C.npcResp[id] || D.Saludo || \"\") + \"»\", 40).slice(0, 4), lineas: parte(D.Descripcion, 66), imagen: D.Retrato || \"\", sinImagen: v.Nombre };",
   "        const D = v.Dialogo || {};\n"
   "        return { titulo: v.Nombre, lado: [\"«\" + (C.npcResp[id] || D.Saludo || \"\") + \"»\"], lineas: [D.Descripcion || \"\"], imagen: D.Retrato || \"\", sinImagen: v.Nombre };"))
guardar(p, ruta)
print("fase 67 aplicada")
