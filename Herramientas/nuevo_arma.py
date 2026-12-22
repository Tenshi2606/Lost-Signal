"""Crea un arma nueva copiando una existente: DatosGame.Armas.<Id> + su objeto Items.Arma_<Id> (Tipo arma).
Uso:  python3 Herramientas/nuevo_arma.py proyecto.json salida.json Id Base ['{"Arma": {"Dano": 28, "Cadencia": 0.4}, "Item": {"Valor": 90}}'] [--loot Tabla=Peso ...]
- Hereda calibre, ranuras, feedback e icono de Base; solo cambias lo que pasas en "Arma" (stats) e "Item" (inventario).
- Se niega si Armas.Id o Items.Arma_Id ya existen, o si cambias una clave que Base no tiene (erratas).
- Se ve con el dibujo de Base (Dibujo). Cuando tenga el suyo: animacion nueva en el objeto Arma y su nombre en Dibujo.
- Las armas son solo datos: no hace falta tocar eventos ni objetos.
- Solo guarda si val/datos.py no da errores (p. ej. un Calibre sin municion)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
a, loot = args_loot()
if len(a) < 4: sys.exit(__doc__)
src, dst, nuevo, base = a[:4]
extra = json.loads(a[4]) if len(a) > 4 else {}
if set(extra) - {"Arma", "Item"}: sys.exit('El JSON solo admite "Arma" e "Item".')
p = cargar(src); dg = gvar(p, "DatosGame")
ar, it = child(dg, "Armas"), child(dg, "Items")
if not child(ar, base): sys.exit("No existe Armas.%s. Hay: %s" % (base, ", ".join(c["name"] for c in ar["children"])))
idi = "Arma_" + nuevo
if child(ar, nuevo) or child(it, idi): sys.exit("Ya existe Armas.%s o Items.%s: no se sobrescribe." % (nuevo, idi))
bi = next((c for c in it["children"] if to_py(c).get("ArmaId") == base), None)
if not bi: sys.exit("Ningun item tiene ArmaId %s." % base)
b = to_py(child(ar, base)); b["Dibujo"] = b.get("Dibujo") or base  # el mismo dibujo hasta que tenga el suyo (animacion del objeto Arma)
setchild(ar, nuevo, sobrescribe(b, extra.get("Arma", {}), "Armas." + nuevo))
setchild(it, idi, sobrescribe(to_py(bi), {"Nombre": nuevo, "Corto": nuevo[:10], "ArmaId": nuevo, **extra.get("Item", {})}, "Items." + idi))
anadir_loot(p, idi, loot)
guardar_validado(p, dst)
print("Armas.%s + Items.%s (de %s) creados%s" % (nuevo, idi, base, "; botin: " + ", ".join(loot) if loot else ""))
