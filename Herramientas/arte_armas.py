"""Dibujos provisionales de las armas y sus proyectiles (fase 161, Docs/35). Cambiar uno o anadir otro no toca eventos ni JavaScript.
Uso:  python3 Herramientas/arte_armas.py proyecto.json [--rehacer [Id...]]      (necesita Pillow; cierra GDevelop antes)
- Un arma es ARMAS[<Id de DatosGame.Armas>] = (boca, [piezas]): rectangulos (x0, y0, x1, y1, color) en una cuadricula de 32x32, el canon a la derecha. boca = (x, y) por donde sale la bala.
- Por arma: assets/armas/<Id>.png (160x160) con su animacion en el objeto Arma, assets/iconos/<Id>.png con la suya en UI_Inv_Icono e ItemRecolectable, y escribe Items.Arma_<Id>.Icono y Armas.<Id>.Dibujo.
- PROYECTILES[<animacion>]: assets/armas/<nombre>.png y su animacion en el objeto Bala (DatosGame.Proyectiles.<X>.Animacion).
- Dibujo definitivo: pinta encima del PNG con el mismo nombre y tamano, y no uses --rehacer despues."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageFilter
K, G, L, W, T, O, B, P = "#2b2e35", "#555a64", "#8d94a1", "#8f5a2a", "#b89c6c", "#66724a", "#d2dae4", "#c9a040"  # negro, gris, claro, madera, arena, oliva, blanco, laton
CIAN, ROSA, VIOLETA, ROJO = "#3fd8ff", "#e45cff", "#b9a4ff", "#ff4a5c"
ARMAS = {
 # pistolas
 "Rata": ((23, 15.5), [(15, 14, 22, 16, G), (15, 17, 21, 17, K), (14, 18, 17, 21, K), (18, 18, 19, 18, K), (16, 14, 16, 15, K)]),
 "Aguila": ((25, 14.5), [(13, 13, 24, 13, G), (13, 14, 24, 16, L), (13, 17, 21, 17, G), (13, 18, 16, 22, K), (18, 18, 20, 18, G), (15, 14, 15, 16, G)]),
 "Revolver": ((25, 14.5), [(16, 14, 24, 15, L), (17, 16, 22, 16, G), (14, 14, 17, 17, G), (15, 15, 16, 15, K), (12, 14, 13, 17, K), (11, 13, 12, 13, K), (10, 18, 13, 21, W), (15, 18, 16, 18, K)]),
 "Zumbador": ((24, 15), [(12, 13, 21, 17, G), (22, 15, 23, 15, K), (15, 18, 17, 23, K), (7, 14, 11, 14, K), (7, 15, 7, 18, K), (14, 12, 15, 12, K), (18, 14, 20, 14, K)]),
 # escopetas
 "Recortada": ((27, 14.5), [(14, 14, 26, 14, L), (14, 15, 26, 15, G), (17, 16, 22, 16, W), (11, 14, 13, 16, K), (8, 16, 11, 17, W), (6, 18, 9, 20, W), (12, 17, 13, 17, K)]),
 "EscopetaAuto": ((30, 14.5), [(3, 14, 8, 17, K), (9, 13, 20, 17, G), (21, 14, 29, 15, K), (13, 18, 19, 22, K), (15, 19, 17, 21, G), (10, 18, 11, 21, K), (22, 16, 23, 18, G), (11, 12, 18, 12, K)]),
 # subfusiles
 "Avispa": ((28, 15), [(10, 14, 21, 16, K), (20, 14, 24, 16, G), (25, 15, 27, 15, L), (22, 13, 22, 13, K), (11, 13, 13, 13, K), (4, 14, 9, 15, K), (4, 16, 5, 18, K), (17, 17, 18, 19, G), (18, 20, 19, 22, G), (12, 17, 13, 20, K), (14, 15, 17, 15, P)]),
 "Vibora": ((25, 16), [(10, 12, 20, 16, K), (15, 17, 19, 18, G), (17, 19, 18, 24, K), (21, 16, 24, 16, L), (4, 13, 9, 13, G), (4, 14, 4, 17, G), (11, 17, 12, 21, K), (12, 13, 17, 13, "#6fd36b"), (13, 11, 18, 11, G)]),
 "Colmena": ((27, 15), [(6, 13, 22, 13, P), (5, 14, 23, 16, K), (5, 17, 9, 19, K), (12, 17, 14, 19, K), (17, 17, 20, 18, K), (24, 15, 26, 15, G), (13, 11, 18, 12, G), (8, 15, 10, 15, G)]),
 # fusiles de asalto
 "VK47": ((30, 15), [(2, 15, 9, 16, W), (2, 17, 5, 18, W), (10, 14, 18, 17, G), (11, 13, 17, 13, K), (19, 15, 23, 17, W), (19, 14, 23, 14, K), (24, 15, 29, 15, K), (28, 13, 28, 14, K), (16, 18, 18, 19, K), (17, 20, 19, 21, K), (19, 22, 21, 22, K), (11, 18, 12, 21, W)]),
 "Clarin": ((28, 15), [(3, 14, 20, 17, O), (3, 18, 6, 18, O), (8, 11, 21, 11, K), (8, 12, 9, 13, K), (21, 12, 21, 14, K), (21, 15, 27, 15, G), (9, 18, 11, 21, K), (15, 18, 16, 21, K), (12, 15, 17, 15, K)]),
 "Lince": ((31, 15), [(4, 14, 8, 17, K), (9, 15, 11, 15, G), (12, 14, 19, 16, G), (13, 12, 18, 12, K), (13, 13, 13, 13, K), (18, 13, 18, 13, K), (20, 14, 25, 16, K), (26, 15, 30, 15, G), (25, 12, 25, 13, K), (17, 17, 19, 21, K), (12, 17, 13, 20, K), (21, 15, 24, 15, G)]),
 "Carabina": ((30, 15), [(2, 15, 10, 16, W), (2, 17, 6, 18, W), (11, 14, 17, 16, K), (18, 15, 23, 16, W), (24, 15, 29, 15, G), (18, 14, 23, 14, G), (15, 17, 16, 19, K), (11, 17, 12, 18, W), (28, 14, 28, 14, K), (13, 13, 15, 13, G)]),
 "Cicatriz": ((31, 15), [(3, 14, 8, 17, T), (3, 18, 5, 18, T), (9, 13, 20, 16, T), (9, 12, 24, 12, K), (21, 13, 25, 16, T), (26, 15, 30, 15, K), (16, 17, 18, 22, K), (11, 17, 12, 21, K), (13, 14, 18, 14, K), (22, 11, 22, 11, K), (12, 10, 15, 11, K)]),
 # ametralladora
 "Martillo": ((31.5, 15), [(1, 14, 7, 17, K), (8, 13, 18, 17, G), (9, 12, 17, 12, K), (19, 14, 23, 17, K), (24, 15, 31, 15, G), (12, 18, 18, 23, O), (13, 17, 17, 17, P), (9, 18, 10, 21, K), (26, 16, 26, 20, K), (24, 13, 24, 14, K), (19, 11, 22, 11, G), (19, 12, 19, 13, G)]),
 # precision
 "Halcon": ((31.5, 15), [(1, 15, 9, 17, O), (1, 18, 5, 18, O), (10, 15, 20, 17, O), (21, 15, 31, 15, G), (12, 14, 16, 14, L), (10, 11, 19, 12, K), (20, 11, 20, 12, CIAN), (12, 13, 12, 13, K), (17, 13, 17, 13, K), (14, 18, 16, 19, K), (9, 18, 10, 20, O), (23, 16, 23, 20, K)]),
 "Behemot": ((31.5, 15.5), [(0, 14, 5, 18, K), (6, 14, 19, 17, G), (20, 15, 27, 16, G), (28, 13, 31, 18, K), (29, 15, 30, 16, G), (8, 10, 18, 11, K), (19, 9, 19, 12, CIAN), (10, 12, 10, 13, K), (16, 12, 16, 13, K), (12, 18, 15, 22, K), (7, 18, 8, 21, K), (22, 17, 22, 22, K), (8, 15, 17, 15, K)]),
 # energia
 "PulsoP1": ((25, 15.5), [(13, 14, 22, 17, B), (15, 15, 21, 15, CIAN), (13, 18, 16, 22, K), (23, 14, 23, 17, K), (24, 15, 24, 16, CIAN), (14, 13, 19, 13, G)]),
 "Prisma": ((29, 14), [(3, 13, 8, 16, B), (9, 12, 21, 16, B), (11, 14, 20, 14, CIAN), (22, 12, 28, 12, K), (22, 16, 28, 16, K), (22, 14, 28, 14, CIAN), (11, 17, 12, 21, K), (15, 17, 18, 20, "#2a8fb0"), (12, 11, 17, 11, K), (4, 17, 6, 17, G)]),
 "Arco": ((29, 16), [(3, 15, 7, 17, K), (8, 14, 18, 18, "#6e5c3c"), (19, 13, 19, 19, "#d08a3a"), (21, 13, 21, 19, "#d08a3a"), (23, 13, 23, 19, "#d08a3a"), (20, 16, 26, 16, L), (26, 14, 28, 18, VIOLETA), (10, 19, 11, 22, K), (11, 15, 15, 16, VIOLETA)]),
 "Nova": ((30, 15.5), [(4, 12, 20, 19, "#54436a"), (9, 13, 17, 18, ROSA), (11, 13, 11, 18, "#54436a"), (14, 13, 14, 18, "#54436a"), (21, 13, 27, 18, K), (28, 12, 29, 19, "#8a6aa8"), (10, 20, 11, 23, K), (22, 19, 23, 21, K), (6, 10, 18, 11, K)]),
 # originales
 "MandoCero": ((25, 15.5), [(9, 13, 23, 18, K), (11, 14, 11, 14, ROJO), (13, 14, 13, 14, "#6fd36b"), (15, 14, 15, 14, P), (17, 14, 17, 14, CIAN), (11, 16, 11, 17, B), (13, 16, 13, 17, B), (15, 16, 15, 17, B), (17, 16, 17, 17, B), (20, 14, 22, 17, G), (24, 15, 24, 16, ROJO), (24, 14, 24, 14, G), (24, 17, 24, 17, G)]),
 "Desgarrador": ((28, 15.5), [(2, 15, 7, 16, "#4a2438"), (2, 17, 3, 19, "#4a2438"), (8, 13, 18, 18, "#4a2438"), (19, 11, 26, 12, "#b02238"), (27, 12, 30, 13, "#b02238"), (19, 19, 26, 20, "#b02238"), (27, 18, 30, 19, "#b02238"), (17, 15, 25, 16, ROJO), (10, 14, 12, 14, ROJO), (21, 13, 21, 13, B), (24, 13, 24, 13, B), (21, 18, 21, 18, B), (24, 18, 24, 18, B), (10, 19, 11, 22, K)]),
}
PROYECTILES = {  # filas de caracteres, 1 = 1 px
 "Laser": ["." * 2 + "c" * 20 + "..", "c" * 23 + ".", "w" * 24, "c" * 23 + ".", "." * 2 + "c" * 20 + ".."],
 "Plasma": ["....mmmm....", "..mmmmmmmm..", ".mmmppppmmm.", ".mmppppppmm.", "mmppwwwwppmm", "mmppwwwwppmm", "mmppwwwwppmm", "mmppwwwwppmm", ".mmppppppmm.", ".mmmppppmmm.", "..mmmmmmmm..", "....mmmm...."],
 "Rayo": ["....v.....vv....", "...vwv...vwwv...", "..vwvwv.vwvvwv.v", "vvwv.vwvwv..vwvw", "wwv...vwv....vwv", "vv.....v......v."],
 "Estatica": ["w.kwk.ww", "kww.wkkw", ".wkkwww.", "wk.wwk.k", "kwwk.wkw", "w.kwwk.w", ".kww.wwk", "ww.kwk.w"],
 "Esquirla": ["....rrrrrr......", "rrrrpprrrrrrrr..", "rppppwwwwwwpprrr", "rrrrpprrrrrrrr..", "....rrrrrr......"],
}
TINTA = {"c": CIAN, "w": "#ffffff", "m": "#8a2ad0", "p": "#ff9cf4", "v": "#a890ff", "k": "#30343c", "r": "#e02848"}
def rgb(h, k=1.0): return tuple(max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (1, 3, 5)) + (255,)
def silueta(id):
    im = Image.new("RGBA", (32, 32)); q = im.load(); azar = random.Random(id)
    for x0, y0, x1, y1, c in ARMAS[id][1]:
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1): q[x, y] = rgb(c, azar.uniform(.95, 1.05))
    s = im.copy().load()
    for x in range(32):
        for y in range(32):
            if s[x, y][3]: k = 1.22 if not y or not s[x, y - 1][3] else .74 if y > 30 or not s[x, y + 1][3] else 1; q[x, y] = tuple(min(255, int(v * k)) for v in s[x, y][:3]) + (255,)  # luz arriba, sombra abajo
    return im
def icono(im, w, h):
    im = im.crop(im.getbbox()); k = max(1, min((32 * w - 4) // im.width, (32 * h - 4) // im.height)); im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    r = Image.new("RGBA", (32 * w, 32 * h)); r.paste(im, ((r.width - im.width) // 2, (r.height - im.height) // 2)); b = Image.new("RGBA", r.size, (12, 12, 16, 255)); b.putalpha(r.getchannel("A").filter(ImageFilter.MaxFilter(3))); b.alpha_composite(r); return b
def sprite(img, o=(0, 0), c=None, pts=(), masc=None):
    return {"hasCustomCollisionMask": bool(masc), "image": img, "points": [{"name": n, "x": x, "y": y} for n, x, y in pts], "originPoint": {"name": "origine", "x": o[0], "y": o[1]},
            "centerPoint": {"automatic": c is None, "name": "centre", "x": c[0] if c else 0, "y": c[1] if c else 0}, "customCollisionMask": [[{"x": x, "y": y} for x, y in masc]] if masc else []}
def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    ruta, raiz = a[0], os.path.dirname(os.path.abspath(a[0])); otra = a[a.index("--rehacer") + 1:] or list(ARMAS) + list(PROYECTILES) if "--rehacer" in a else (); p = cargar(ruta); dg = gvar(p, "DatosGame"); rec = p["resources"]["resources"]; n = 0
    def pon(f, im, k, objs, s):
        nonlocal n; real = os.path.join(raiz, f)
        if k in otra or not os.path.exists(real): im.save(real); n += 1
        if not any(r["name"] == f for r in rec): rec.append({"file": f, "kind": "image", "metadata": "", "name": f, "smoothed": False, "userAdded": False})
        for o in objs:
            an = next(x for x in p["objects"] if x["name"] == o)["animations"]
            if not any(q["name"] == k for q in an): an.append({"name": k, "useMultipleDirections": False, "directions": [{"looping": False, "timeBetweenFrames": 0.08, "sprites": [s]}]})
    for k, (boca, _) in ARMAS.items():
        ar, it = child(child(dg, "Armas"), k), child(child(dg, "Items"), "Arma_" + k)
        if ar is None or it is None: print("sin Armas.%s o Items.Arma_%s: se salta" % (k, k)); continue
        im = silueta(k); d = to_py(it); o = (80 if d["Ancho"] < 3 else 72, boca[1] * 5 + 2)
        pon("assets/armas/%s.png" % k, im.resize((160, 160), Image.NEAREST), k, ["Arma"], sprite("assets/armas/%s.png" % k, o, (o[0], o[1] + 8), [("Disparo", boca[0] * 5, boca[1] * 5 + 2.5)], [(40, 66), (147, 66), (147, 90), (40, 90)]))
        pon("assets/iconos/%s.png" % k, icono(im, d["Ancho"], d["Alto"]), k, ["UI_Inv_Icono", "ItemRecolectable"], sprite("assets/iconos/%s.png" % k)); setchild(it, "Icono", k)
        if (to_py(ar).get("Dibujo") or k) != k: setchild(ar, "Dibujo", k)
    for k, filas in PROYECTILES.items():
        im = Image.new("RGBA", (len(filas[0]), len(filas)))
        for y, f in enumerate(filas):
            for x, c in enumerate(f):
                if c != ".": im.putpixel((x, y), rgb(TINTA[c]))
        w, h = im.size; pon("assets/armas/%s.png" % k, im, k, ["Bala"], sprite("assets/armas/%s.png" % k, (w / 2, h / 2), (w / 2, h / 2), (), [(0, 0), (w, 0), (w, h), (0, h)]))
    guardar(p, ruta); print("%d dibujos hechos" % n)
if __name__ == "__main__": main()
