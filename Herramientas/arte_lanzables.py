"""Dibujos provisionales de las granadas en vuelo (fase 193): dos fotogramas, con la luz de la mecha apagada y encendida.
Uso:  python3 Herramientas/arte_lanzables.py proyecto.json [--rehacer]      (necesita Pillow; cierra GDevelop antes)
- Pinta assets/armas/Lanzable_<Id>_1.png y _2.png (24 x 24) si faltan y pone su animacion <Id> en Arrojadizo e Items.<Id>.Lanzar.Animacion.
- Granada nueva: una entrada en DIBUJO. Dibujo definitivo: pinta encima de los PNG y no uses --rehacer despues."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageDraw
B = "#14141a"
def fragmentacion(d, on):  # piña de acero con espoleta, palanca y anilla
    d.ellipse([5, 7, 18, 21], fill="#4d6b3a", outline=B); d.ellipse([7, 9, 13, 15], fill="#6f9152"); d.arc([5, 7, 18, 21], 20, 130, fill="#2f4525")
    for y in (12, 16): d.line([7, y, 16, y], fill="#34492a")
    for x in (9, 14): d.line([x, 9, x, 19], fill="#34492a")
    d.rectangle([8, 3, 15, 7], fill="#8f97a3", outline=B); d.line([16, 4, 20, 8, 20, 14], fill="#c9d0da", width=2); d.arc([2, 2, 8, 8], 0, 360, fill="#d8b04a")
    luz(d, 12, 5, "#ff5a3c", on)
def pulso(d, on):  # cilindro con anillos y nucleo azul
    d.rounded_rectangle([6, 2, 17, 21], 3, fill="#3c4656", outline=B); d.line([8, 4, 8, 19], fill="#6b7a92")
    d.rectangle([6, 5, 17, 6], fill="#9fb0c4"); d.rectangle([6, 17, 17, 18], fill="#9fb0c4")
    d.ellipse([7, 7, 16, 16], fill="#1c3b52", outline=B); luz(d, 11, 11, "#5ad8ff", on, 3)
def luz(d, x, y, c, on, r=1):
    if on: d.ellipse([x - r - 1, y - r - 1, x + r + 2, y + r + 2], fill=c); d.ellipse([x - r + 1, y - r + 1, x + r, y + r], fill="#ffffff")
    else: d.ellipse([x - r, y - r, x + r + 1, y + r + 1], fill=tuple(int(c[i:i + 2], 16) // 2 for i in (1, 3, 5)))
DIBUJO = {"Granada": fragmentacion, "GranadaPulso": pulso}
def todo(p, ruta, rehacer=False):
    rs = p["resources"]["resources"]; o = next(x for x in p["objects"] if x["name"] == "Arrojadizo"); items = child(gvar(p, "DatosGame"), "Items")
    for k, f in DIBUJO.items():
        fr = []
        for i in (1, 2):
            rec = "Lanzable_%s_%d.png" % (k, i); real = os.path.join(os.path.dirname(os.path.abspath(ruta)), "assets/armas", rec)
            if rehacer or not os.path.exists(real): im = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); f(ImageDraw.Draw(im), i == 2); im.save(real)
            if not any(x["name"] == rec for x in rs): rs.append({"file": "assets/armas/" + rec, "kind": "image", "metadata": "", "name": rec, "smoothed": False, "userAdded": True})
            fr.append({"hasCustomCollisionMask": False, "image": rec, "points": [], "originPoint": {"name": "origine", "x": 0, "y": 0}, "centerPoint": {"automatic": True, "name": "centre", "x": 0, "y": 0}, "customCollisionMask": []})
        an = {"name": k, "useMultipleDirections": False, "directions": [{"looping": True, "metadata": "", "timeBetweenFrames": 0.12, "sprites": fr}]}
        i = next((i for i, a in enumerate(o["animations"]) if a["name"] == k), None)
        if i is None: o["animations"].append(an)
        else: o["animations"][i] = an
        setchild(child(child(items, k), "Lanzar"), "Animacion", k)
if __name__ == "__main__":
    ruta = sys.argv[1]; p = cargar(ruta); todo(p, ruta, "--rehacer" in sys.argv); guardar_validado(p, ruta); print("dibujos puestos")
