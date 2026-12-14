"""Extrae los bloques JavaScript del proyecto a una carpeta (solo lectura: el JSON es la fuente de verdad).
Uso: python3 Herramientas/extraer_js.py Lost_Signal_Extraction.json salida_dir"""
import json, os, sys
p = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
n = 0
for x in p["externalEvents"] + p["layouts"]:
    for i, b in enumerate(bloques(x["events"])):
        open(os.path.join(out, "%s_%d.js" % (x["name"], i)), "w", encoding="utf-8").write("\n".join(b["inlineCode"])); n += 1
print(n, "bloques")
