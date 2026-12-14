"""Fase 32 (B3, roadmap 3.4): encuentros como datos. ZonaTrigger.Encuentro = Id de DatosGame.Encuentros
({Cantidad, Tipos:[{Tipo, Peso}]}). Aditivo: zona sin Encuentro se comporta igual que antes.
Uso: python3 fase32_encuentros.py Lost_Signal_Extraction.json"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
b = [b for ex in p["externalEvents"] for b in bloques(ex["events"]) if "\n".join(b["inlineCode"]).startswith("// Spawn por zona")]
assert len(b) == 1
t = "\n".join(b[0]["inlineCode"])
for a, n in [
 ("// repartidos entre los EnemySpawner con ZonaPertenece = IDZona. Tipo del spawner = objeto enemigo (\"\" = uno al azar).",
  "// repartidos entre los EnemySpawner con ZonaPertenece = IDZona. Tipo del spawner = objeto enemigo (\"\" = uno al azar).\n"
  "// Encuentro (opcional) = Id de DatosGame.Encuentros {Cantidad, Tipos:[{Tipo, Peso}]}: da la Cantidad si la zona tiene 0 y elige por peso\n"
  "// el tipo de los spawners sin Tipo. Los Id de los enemigos siguen siendo Zona<IDZona>_<n>."),
 ("    if (n <= 0 || v.get(\"Disparada\").getAsNumber() === 1) return;",
  "    const enc = v.get(\"Encuentro\").getAsString();\n"
  "    if ((n <= 0 && !enc) || v.get(\"Disparada\").getAsNumber() === 1) return;"),
 ("    const tipos = E.nombres();\n    for (let i = 0; i < n; i++) {",
  "    const tipos = E.nombres();\n"
  "    const ED = enc ? runtimeScene.getGame().getVariables().get(\"DatosGame\").getChild(\"Encuentros\").getChild(enc).toJSObject() : null;\n"
  "    if (enc && !(ED && ED.Tipos && ED.Tipos.length)) console.warn(\"[Enemigos] zona \" + id + \": encuentro inexistente o vacio: \" + enc);\n"
  "    const lista = ED && ED.Tipos && ED.Tipos.length ? ED.Tipos : tipos.map(function (t) { return { Tipo: t, Peso: 1 }; });\n"
  "    const total = lista.reduce(function (s, x) { return s + (x.Peso || 0); }, 0);\n"
  "    const alAzar = function () { let r = Math.random() * total; for (const x of lista) { r -= x.Peso || 0; if (r < 0) return x.Tipo; } return lista[0].Tipo; };\n"
  "    const cuantos = n > 0 ? n : (ED && ED.Cantidad) || 0;\n"
  "    for (let i = 0; i < cuantos; i++) {"),
 ("|| tipos[Math.floor(Math.random() * tipos.length)];", "|| alAzar();"),
]:
    assert t.count(a) == 1, a; t = t.replace(a, n)
b[0]["inlineCode"] = t.split("\n")
z = next(o for o in p["objects"] if o["name"] == "ZonaTrigger")
assert not any(v["name"] == "Encuentro" for v in z["variables"])
z["variables"].append({k: v for k, v in V("Encuentro", "").items() if k != "persistentUuid"})
dg = gvar(p, "DatosGame")
assert child(dg, "Encuentros") is None
setchild(dg, "Encuentros", {"Patrulla_Skorn": {"Cantidad": 3, "Tipos": [{"Tipo": "Skorn", "Peso": 3}, {"Tipo": "SkornTirador", "Peso": 1}]}})
guardar(p, ruta); print("fase 32 aplicada")
