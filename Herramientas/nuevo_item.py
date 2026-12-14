"""Crea un objeto (item) nuevo copiando uno existente del mismo tipo; solo cambias lo que pasas.
Uso:  python3 Herramientas/nuevo_item.py proyecto.json salida.json Id Base ['{"Nombre": "Cinta doble", "Repara": 40, "Valor": 30}'] [--loot Tabla=Peso ...]
- Se niega si Id ya existe o si cambias una clave que Base no tiene (erratas).
- Nombre/Corto por defecto = Id. Icono se hereda de Base (cambialo cuando tengas el sprite).
- --loot mete el objeto en esa tabla de botin (Min/Max 1; Peso por defecto 10).
- Solo guarda si val/datos.py no da errores. salida.json puede ser el mismo proyecto.json (cierra GDevelop antes)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
a, loot = args_loot()
if len(a) < 4: sys.exit(__doc__)
src, dst, nuevo, base = a[:4]
extra = json.loads(a[4]) if len(a) > 4 else {}
p = cargar(src)
it = child(gvar(p, "DatosGame"), "Items")
if child(it, nuevo): sys.exit("Ya existe Items.%s: no se sobrescribe." % nuevo)
if not child(it, base): sys.exit("No existe Items.%s." % base)
b = to_py(child(it, base))
datos = sobrescribe(b, {"Nombre": nuevo, "Corto": nuevo[:10], **extra}, "Items." + nuevo)
setchild(it, nuevo, datos)
anadir_loot(p, nuevo, loot)
guardar_validado(p, dst)
print("Items.%s (de %s, Tipo %s) creado%s" % (nuevo, base, datos.get("Tipo"), "; botin: " + ", ".join(loot) if loot else ""))
