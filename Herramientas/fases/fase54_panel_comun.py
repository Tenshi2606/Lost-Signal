"""Fase 54 (S7): panel de lista comun dirigido por datos (tema + proveedores de filas).
- DatosGame.Config.UI.Lista {Ancho, Alto, Separacion, Fondo, Opacidad, Borde, FondoFila, BordeFila}: el aspecto de las filas ya no esta escrito en el inventario.
- DatosGame.Config.UI.Paneles.<tipo> {Lib, Filas, Vacio}: quien da las filas de cada tipo de panel (menu.tipo). Un proveedor nuevo = una libreria con `Filas(id)` que devuelva
  filas { id, titulo, lineas[], boton, ok, hacer() } + una entrada aqui + `lsInvUI.pedir = { menu: { tipo, id } }`; no se toca Sis_Inventario. Vacio = "Pantalla.Clave" de DatosGame.Textos.
Uso: python3 Herramientas/fases/fase54_panel_comun.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, *pares):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
DG = gvar(p, "DatosGame"); cfg = child(DG, "Config")
assert child(cfg, "UI") is None, "ya aplicada"
cfg["children"].insert(next(n for n, c in enumerate(cfg["children"]) if c["name"] == "FeedbackArma"), V("UI", {
  "Lista": {"Ancho": 470, "Alto": 68, "Separacion": 6, "Fondo": "16;16;20", "Opacidad": 225, "Borde": "90;90;100", "FondoFila": "34;34;40", "BordeFila": "60;60;70"},
  "Paneles": {"fabricar": {"Lib": "lsComercio", "Filas": "filasMesa", "Vacio": "Fabricar.Vacia"},
              "modulos": {"Lib": "lsModulos", "Filas": "filas", "Vacio": "Misiones.SinEncargos"},
              "misiones": {"Lib": "lsMisiones", "Filas": "filas", "Vacio": "Misiones.SinEncargos"},
              "expediciones": {"Lib": "lsExpediciones", "Filas": "filas", "Vacio": "Misiones.SinEncargos"}}}))
parchea('const MN = U.menu ? (U.menu.tipo === "fabricar"',
  ('  const MN = U.menu ? (U.menu.tipo === "fabricar" ? game.lsComercio : U.menu.tipo === "modulos" ? game.lsModulos : U.menu.tipo === "expediciones" ? game.lsExpediciones : game.lsMisiones) : null;\n  const filas = MN ? (U.menu.tipo === "fabricar" ? MN.filasMesa(U.menu.id) : MN.filas(U.menu.id)) : null;\n',
   '  // Panel de lista dirigido por datos (Config.UI): quien da las filas de cada tipo sale de Config.UI.Paneles.<tipo> {Lib, Filas, Vacio}\n  const UIc = g.get("DatosGame").getChild("Config").getChild("UI"), PNL = U.menu && UIc.getChild("Paneles").hasChild(U.menu.tipo) ? UIc.getChild("Paneles").getChild(U.menu.tipo).toJSObject() : null;\n  const MN = PNL ? game[PNL.Lib] : null;\n  const filas = MN && typeof MN[PNL.Filas] === "function" ? MN[PNL.Filas](U.menu.id) : null;\n'),
  ('  const LP = { w: 470, h: 68, gap: 6 }; // panel de lista: filas grandes (raton y dedo)', '  const TL = UIc.getChild("Lista").toJSObject(), LP = { w: TL.Ancho, h: TL.Alto, gap: TL.Separacion }; // panel de lista: filas grandes (raton y dedo)'),
  ('rect(LP.x - 6, LP.y - 6, LP.w + 12, LP.n * (LP.h + LP.gap) + 4, "16;16;20", 225, "90;90;100");', 'rect(LP.x - 6, LP.y - 6, LP.w + 12, LP.n * (LP.h + LP.gap) + 4, TL.Fondo, TL.Opacidad, TL.Borde);'),
  ('rect(LP.x, y, LP.w, LP.h, "34;34;40", 255, "60;60;70");', 'rect(LP.x, y, LP.w, LP.h, TL.FondoFila, 255, TL.BordeFila);'),
  ('if (!filas.length) texto(U.menu.tipo === "fabricar" ? TF.getChild("Vacia").getAsString() : g.get("DatosGame").getChild("Textos").getChild("Misiones").getChild("SinEncargos").getAsString(), LP.x + 10, LP.y + 10, 14);',
   'if (!filas.length) { const vc = String(PNL.Vacio).split("."); texto(g.get("DatosGame").getChild("Textos").getChild(vc[0]).getChild(vc[1]).getAsString(), LP.x + 10, LP.y + 10, 14); }'))
guardar_validado(p, ruta)
