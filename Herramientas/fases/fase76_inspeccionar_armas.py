"""Fase 76: Inspeccionar solo para armas; tocar otra cosa cierra el panel de accesorios; el panel ya no tapa el texto de carga.
- Menu de objeto: ["Inspeccionar" si es arma] + ["Soltar" si no es tienda]; sin opciones no se abre.
- Pulsar en vacio, o tocar un objeto (menu), pone U.armaSel = null; arrastrar un accesorio a su hueco sigue valiendo.
- Huecos de accesorios 46 -> 66 px bajo la mochila (la barra y el texto de carga ocupan hasta ~30 px).
Uso: python3 Herramientas/fases/fase76_inspeccionar_armas.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
cand = [b for ex in p["externalEvents"] for b in bloques(ex["events"]) if "const abreCtx" in "\n".join(b["inlineCode"])]
assert len(cand) == 1; t = "\n".join(cand[0]["inlineCode"])
for v, n in (
 ('const ks = f.p.tienda ? ["Inspeccionar"] : ["Inspeccionar", "Soltar"], w = 130,',
  'const ks = (L.armaId(f.r.e) ? ["Inspeccionar"] : []).concat(f.p.tienda ? [] : ["Soltar"]); if (!ks.length) return;\n    const w = 130,'),
 ('  if (pulsa) U.fijo = null;\n', '  if (pulsa) U.fijo = null;\n  if (pulsa && U.armaSel && !itemBajo && !(panelBajo && panelBajo.slot && panelBajo.armaId) && !(U.ctx && U.ctx.ops.some(function (o) { return dentro(o, o.w, o.h); }))) { U.armaSel = null; U.sucio = true; } // pulsar en vacio cierra el armado (tocar un objeto lo cierra al abrir su menu; arrastrar accesorios no)\n'),
 ('    const f = localiza(uid); if (!f) return;\n    const ks', '    const f = localiza(uid); if (!f) return;\n    U.armaSel = null; // tocar un objeto cierra el armado\n    const ks'),
 ('y: mochilaP.y + gm.h * C + 46, w: 2, h: 1', 'y: mochilaP.y + gm.h * C + 66, w: 2, h: 1')):
    assert t.count(v) == 1, v[:50]; t = t.replace(v, n)
cand[0]["inlineCode"] = t.split("\n")
guardar_validado(p, ruta); print("fase 76 aplicada")
