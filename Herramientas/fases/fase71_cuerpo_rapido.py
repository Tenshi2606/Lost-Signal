"""Fase 71: inspeccionar un cuerpo es mucho mas rapido. Contenedores.<Tipo>.FactorBusqueda multiplica el tiempo de busqueda de cada objeto
(Cuerpo 0.25; falta = 1). lsInv v20: preparaBusqueda(lista, factor). Uso: python3 Herramientas/fases/fase71_cuerpo_rapido.py Lost_Signal_Extraction.json"""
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
    assert len(cand) == 1, (marca, len(cand)); b = cand[0]; t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:80], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")
CU = child(child(gvar(p, "DatosGame"), "Contenedores"), "Cuerpo"); assert child(CU, "FactorBusqueda") is None, "ya aplicada"
CU["children"].append(V("FactorBusqueda", 0.25))
parchea("preparaBusqueda: function (arrVar)",
  ("    preparaBusqueda: function (arrVar) {", "    preparaBusqueda: function (arrVar, factor) { // factor = Contenedores.<Tipo>.FactorBusqueda (falta = 1)"),
  ("const t = L.tiempoBusqueda(e.ItemId);", "const t = L.tiempoBusqueda(e.ItemId) * (factor > 0 ? factor : 1);"),
  ("    version: 19,", "    version: 20,"))
parchea("if (game.lsInv && game.lsInv.version === 19) return;", ("version === 19) return;", "version === 20) return;"))
parchea("if (enExp) L.preparaBusqueda(lista);", ("L.preparaBusqueda(lista);", "L.preparaBusqueda(lista, b.def.FactorBusqueda);"))
parchea("contenedor: function (tipo) {", ("Almacen: c.Almacen === 1 };", "Almacen: c.Almacen === 1, FactorBusqueda: c.FactorBusqueda };"))
guardar(p, ruta)
