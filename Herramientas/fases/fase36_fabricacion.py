"""Fase 36 (B7): fabricacion minima. DatosGame.Recetas.<Id> = { Resultado, Cantidad, Coste {ItemId: n, Creditos: n}, Banco (Id de vendedor), Requiere [mejoras] }.
Un Banco es un vendedor: sus recetas se anaden a su Vende (lsComercio v3), se pagan con el mismo sistema (materiales alijo->mochila, creditos) e inmediatas.
Uso: python3 fase36_fabricacion.py Lost_Signal_Extraction.json"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, viejo, nuevo):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"]); assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo))
    cand[0]["inlineCode"] = t.replace(viejo, nuevo).split("\n")

# ---------- lsComercio v3: stock = Vende + recetas del banco ----------
COM = "// Sis_Comercio (Santuario)"
parchea(COM, "game.lsComercio.version !== 2", "game.lsComercio.version !== 3")
parchea(COM, "      version: 2,\n", "      version: 3,\n")
parchea(COM, "//   Coste = materiales que gasta la compra",
 "//   Fabricacion: DatosGame.Recetas.<Id> { Resultado, Cantidad, Coste { ItemId: n, Creditos: n }, Banco = Id de vendedor, Requiere [mejoras] }: se anaden a su Vende.\n"
 "//   Coste = materiales que gasta la compra")
parchea(COM, "        (v.Vende || []).forEach(function (o) {\n",
 "        const R = G().get(\"DatosGame\").getChild(\"Recetas\").toJSObject(); // fabricar = comprar con materiales (inmediato)\n"
 "        const recetas = Object.keys(R).filter(function (k) { return R[k].Banco === id; }).map(function (k) {\n"
 "          const c = Object.assign({}, R[k].Coste), cr = c.Creditos || 0; delete c.Creditos;\n"
 "          return { ItemId: R[k].Resultado, Cantidad: R[k].Cantidad || 1, Precio: cr, Coste: c, Requiere: R[k].Requiere };\n"
 "        });\n"
 "        (v.Vende || []).concat(recetas).forEach(function (o) {\n")

# ---------- datos ----------
dg = gvar(p, "DatosGame")
def receta(res, cant, coste, **extra): return {"Resultado": res, "Cantidad": cant, "Coste": coste, "Banco": "Fabricador", **extra}
assert not child(dg, "Recetas")
dg["children"].append(V("Recetas", {
    "Rec_Cinta": receta("Cinta", 2, {"Chatarra": 2}),
    "Rec_Bateria": receta("Bateria", 1, {"Componentes": 2}),
    "Rec_KitReparacion": receta("KitReparacion", 1, {"Chatarra": 4, "Componentes": 1}),
    "Rec_Municion9mm": receta("Municion_9mm", 15, {"Chatarra": 2, "Componentes": 1}),
    "Rec_ChalecoLigero": receta("ChalecoLigero", 1, {"Chatarra": 8, "Componentes": 2, "Creditos": 20}),
    "Rec_FiltroSellante": receta("FiltroSellante", 1, {"Componentes": 3, "Creditos": 15})}))
vd = child(dg, "Vendedores"); assert not child(vd, "Fabricador")
setchild(vd, "Fabricador", {"Nombre": "Banco de trabajo", "Color": "255;190;90", "FactorCompra": 0, "Ancho": 4, "Alto": 3, "Compra": [], "Vende": []})

# ---------- Banco en el Santuario (copia de una instancia de Vendedor) ----------
hub = escena(p, "Base_Hub")
base = next(i for i in hub["instances"] if i["name"] == "Vendedor")
n = copy.deepcopy(base); nuevos_uuid(n); n["x"] = 448
n["initialVariables"] = [{**v, "value": "Fabricador"} if v["name"] == "Id" else v for v in n["initialVariables"]]
hub["instances"].append(n)
guardar(p, ruta); print("fase 36 aplicada")
