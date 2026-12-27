"""Tema nuevo para los niveles (ADR-062, Docs/26): dibuja su imagen provisional y crea DatosGame.Temas.<Nombre>.
Uso:  python3 nuevo_tema.py proyecto.json salida.json Nombre '{"Suelo":[r,g,b],"Muro":[r,g,b],"Zona1":[r,g,b],"Zona2":[r,g,b],"Papel":1}'
Opciones de los datos, ademas de los cuatro colores: "Papel" 1 = paredes empapeladas, "Ladrillo" 1 = de ladrillo (sin ninguna, hormigon); "Agua" 1 = el suelo de zona 2 (6-7) es agua y toma su color la animada (32-55; suena y salpica al pisarla: Temas.<T>.Pisos);
  "Exterior" 1 = suelo con hierba, el 12 es una roca (sombra redonda) y el 15 un tronco sin maceta; "Camino" [r,g,b] = color del 31 (asfalto si no se pone; [120,98,66] = tierra);
  "Dia" 1 = se ve todo sin lamparas ni linterna; "Parpadea" 0-1 = que parte de las lamparas falla; "Cambios" {...} = lo que cambie de DatosGame.Temas.<Nombre> (por ejemplo {"Ambiente": "110;118;130"} para verse sin lamparas).
Imagen: assets/mundo/Nivel_<Nombre>_Tiles.png = 8 x 8 tiles de 32 px, el mismo orden en todos los temas. Para el arte definitivo se pinta encima con el mismo tamano. No pisa una imagen que ya exista.
  0-3 suelo normal | 4-5 suelo de zona 1 | 6-7 suelo de zona 2
  8 muro visto desde arriba | 9 cara del muro (el que tiene suelo debajo) | 10-11 cara con detalle | 12 columna | 13 mesa | 14 estanteria | 15 maceta con tronco (colision). Las mesas y estanterias son donde sale el botin (Temas.<T>.Sitios)
  16 lampara | 17 lampara vertical | 18 luz de emergencia | 19 luz de salida | 20-27 mancha, grieta, papel, cable, rejilla, flecha, charco, escombro | 28 sombra al pie de un muro | 29 pretil de una tarima (choca) | 30 escalera | 31 camino o asfalto (suelo)
  Animados (Temas.<T>.Animados): cada fila es un tile de 8 cuadros y en el editor se pinta el primero. 32 agua quieta | 40 agua que corre hacia la derecha | 48 hacia abajo (para el otro lado, voltear el tile) | 56 hierba que se mece (exterior) o charco con gotera (Decoraciones)
Ademas dibuja assets/mundo/altos/Columna_<Nombre>.png (lo que sobresale del tile 12) y la anade al objeto Alto (Temas.<Nombre>.Altos, Docs/30).
Necesita Pillow."""
import sys, os, random, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageDraw
T, COLS, FILAS = 32, 8, 8
HOJA = (96, 128, 62)
ANIMADOS = {"Fps": 8, "Tiles": [32, 40, 48, 56]}  # Temas.<T>.Animados: cada tile es el primero de su fila
def k(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)
def grano(im, rnd, n):
    q = im.load()
    for y in range(im.height):
        for x in range(im.width):
            d = rnd.randint(-n, n); q[x, y] = tuple(max(0, min(255, v + d)) for v in q[x, y][:3]) + q[x, y][3:]
    return im
def lisa(c, w=T, h=T): return Image.new("RGBA", (w, h), (*c, 255))
def suelo(c, i, rnd):
    im = grano(lisa(c), rnd, 7); d = ImageDraw.Draw(im)
    if i == 1: d.ellipse([6, 9, 23, 22], fill=(*k(c, .9), 255)); grano(im, rnd, 4)
    if i == 2: d.line([3, 28, 15, 20, 20, 21], fill=(*k(c, .82), 255))
    if i == 3: d.rectangle([20, 5, 25, 8], fill=(*k(c, 1.08), 255)); d.point([(7, 22), (9, 24)], fill=(*k(c, .7), 255))
    if i > 3:  # zonas: baldosa con junta, se distingue de lejos
        d.rectangle([0, 0, T - 1, T - 1], outline=(*k(c, .72), 255)); d.line([1, 1, T - 2, 1], fill=(*k(c, 1.14), 255))
        if i % 2: d.line([4, T - 6, T - 6, 4], fill=(*k(c, .84), 255), width=2)
    return im
def fuera(c, i, rnd):  # 0-3 tierra con matas de hierba, sin juntas: no se nota la cuadricula
    im = grano(lisa(c), rnd, 9); d = ImageDraw.Draw(im)
    for _ in range((5, 11, 17, 8)[i]):
        x, y, f = rnd.randint(1, 29), rnd.randint(4, 30), rnd.uniform(.78, 1.3); d.line([x, y, x + rnd.choice([-1, 0, 1]), y - rnd.randint(2, 4)], fill=(*k(c, f), 255))
    if i == 3: [d.ellipse([x, y, x + 3, y + 2], fill=(*k((128, 124, 116), rnd.uniform(.8, 1.1)), 255)) for x, y in ((6, 9), (21, 18), (13, 25))]
    return im
def agua(c, i, rnd):
    im = grano(lisa(c), rnd, 4); d = ImageDraw.Draw(im)
    for y in ((6, 15, 25) if i == 6 else (3, 12, 21, 28)): x = rnd.randint(0, 18); d.line([x, y, x + rnd.randint(6, 13), y], fill=(*k(c, 1.35), 255)); d.line([x + 2, y + 1, x + 9, y + 1], fill=(*k(c, .8), 255))
    return im
def animados(col, rnd):
    """Filas 4-7 del atlas: cuatro tiles animados de 8 cuadros (una fila cada uno; lsNivel los mueve). El ultimo cuadro casa con el primero, y cada tile con el de al lado."""
    im = Image.new("RGBA", (COLS * T, 4 * T), (0, 0, 0, 0)); c = col["Zona2"] if col.get("Agua") else (58, 98, 118); base = grano(lisa(c), rnd, 3); w = 2 * math.pi / T
    rayas = [(rnd.randint(0, 31), (n * 32 // 11 + rnd.randint(0, 1)) % T, rnd.randint(5, 13), (4, .84) if n % 3 == 0 else (4, 1.22) if n % 3 == 1 else (8, 1.5)) for n in range(11)]  # x, y, largo, (px por cuadro, brillo)
    matas = [(rnd.randint(2, 28), rnd.randint(9, 31), rnd.randint(5, 9), rnd.uniform(.8, 1.35)) for _ in range(15)]; tierra = fuera(col["Suelo"], 1, rnd) if col.get("Exterior") else None; charco = deco(10, rnd)
    for f in range(8):
        t = 2 * math.pi * f / 8; q = base.copy(); p = q.load()  # 32 agua quieta: reflejos que se mecen
        for y in range(T):
            for x in range(T):
                v = abs(math.sin(w * (x + y) + t) + math.sin(w * (x - 2 * y) - t) + math.sin(w * (2 * x + y) + 2)); p[x, y] = (*k(p[x, y][:3], 1.38 if v < .1 else 1.16 if v < .28 else .9 if v > 1.9 else 1), 255)
        im.paste(q, (f * T, 0)); q = base.copy(); p = q.load()  # 40 agua que corre hacia la derecha; 48, hacia abajo
        for x, y, largo, (paso, brillo) in rayas:
            for i in range(largo): p[(x + i + paso * f) % T, (y + (i > largo // 2)) % T] = (*k(c, brillo if 0 < i < largo - 1 else (1 + brillo) / 2), 255)
        im.paste(q, (f * T, T)); im.paste(q.transpose(Image.Transpose.TRANSPOSE), (f * T, 2 * T))
        if tierra:  # 56 hierba que se mece
            q = tierra.copy(); d = ImageDraw.Draw(q)
            for x, y, h, b in matas: z = round(1.6 * math.sin(t + x * .2)); d.line([x, y, x, y - h // 2], fill=(*k(HOJA, b * .8), 255)); d.line([x, y - h // 2, x + z, y - h], fill=(*k(HOJA, b), 255))
        else:       # 56 gotera sobre un charco (de Decoraciones: el suelo se ve alrededor)
            q = charco.copy(); d = ImageDraw.Draw(q)
            if f < 2: d.line([16, 2 + f * 7, 16, 6 + f * 7], fill=(190, 215, 230, 210))
            else: R = (f - 1) * 1.8; d.ellipse([16 - R, 17 - R * .6, 16 + R, 17 + R * .6], outline=(190, 215, 230, 230 - f * 27))
        im.paste(q, (f * T, 3 * T))
    return im
def techo(c, rnd): return grano(lisa(k(c, .3)), rnd, 3)
def cara(c, pared, rnd, i=0):  # borde de arriba, pared y zocalo; i 1-2 = con detalle
    im = lisa(c); d = ImageDraw.Draw(im); a = lambda f: (*k(c, f), 255)
    if pared == "Papel":  # empapelado a rayas con espigas
        for x in range(0, T, 8):
            d.rectangle([x, 0, x + 3, T], fill=a(.94))
            for y in range(9, T - 7, 7): d.line([x + 5, y + 3, x + 6, y, x + 7, y + 3], fill=a(.84))
    elif pared == "Ladrillo":
        for y in range(8, T - 6, 5): d.line([0, y, T, y], fill=a(.72)); [d.line([x, y, x, y + 4], fill=a(.72)) for x in range((y // 5 % 2) * 5, T, 10)]
    else:      # hormigon: juntas y agujeros de encofrado
        d.line([0, 7, 0, T], fill=a(.82))
        for x, y in ((8, 13), (24, 13), (8, 21), (24, 21)): d.rectangle([x - 1, y - 1, x, y], fill=a(.66))
    if i == 1: d.line([20, 8, 18, 14, 21, 19, 19, 25], fill=a(.55)); d.line([18, 14, 13, 17], fill=a(.65))
    if i == 2: d.rectangle([9, 11, 22, 20], fill=a(.42)); [d.line([11, y, 20, y], fill=a(.7)) for y in (13, 15, 17, 19)]
    grano(im, rnd, 4)
    d.rectangle([0, 0, T, 5], fill=a(.3)); d.line([0, 6, T, 6], fill=a(1.2)); d.line([0, 7, T, 7], fill=a(.75))
    d.rectangle([0, T - 5, T, T], fill=a(.45)); d.line([0, T - 6, T, T - 6], fill=a(.68))
    return im
def mueble(c, i, rnd):  # 13 mesa (se une con la de al lado), 14 estanteria con cajas; madera tenida con el color del muro
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = tuple((2 * v + w) // 3 for v, w in zip((132, 92, 56), c)); a = lambda f, q=m: (*k(q, f), 255)
    if i == 1:
        d.rectangle([0, 5, 31, 22], fill=a(1.05)); d.line([0, 5, 31, 5], fill=a(1.4)); d.line([0, 11, 31, 11], fill=a(.93)); d.line([0, 17, 31, 17], fill=a(.93)); d.rectangle([0, 22, 31, 25], fill=a(.6)); [d.rectangle([x, 26, x + 3, 30], fill=a(.42)) for x in (1, 27)]
    else:
        d.rectangle([1, 0, 30, 30], fill=a(.36)); d.rectangle([1, 0, 30, 5], fill=a(1.1)); d.line([1, 0, 30, 0], fill=a(1.4)); d.rectangle([1, 6, 2, 30], fill=a(.8)); d.rectangle([29, 6, 30, 30], fill=a(.8))
        for y in (17, 28):  # dos baldas
            x = 4
            while x < 27:
                w, h = rnd.randint(3, 7), rnd.randint(5, 9); q = rnd.choice(((150, 70, 58), (70, 104, 140), (170, 150, 90), (92, 124, 84), (150, 150, 150)))
                if x + w <= 28: d.rectangle([x, y - h, x + w - 1, y - 1], fill=a(1, q)); d.line([x, y - h, x + w - 1, y - h], fill=a(1.3, q))
                x += w + rnd.randint(0, 2)
            d.rectangle([3, y, 28, y + 1], fill=a(.95))
    q = im.getchannel("A"); im = grano(im, rnd, 4); im.putalpha(q); return im
def bulto(c, i, rnd):  # 12 columna, 13-14 muebles, 15 maceta: el suelo se ve alrededor
    if i in (1, 2): return mueble(c, i, rnd)
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a = lambda f: (*k(c, f), 255)
    l, t, r, b, h = ((5, 1, 26, 30, 11), 0, 0, (2, 8, 29, 30, 13))[i]
    d.rectangle([l, t, r, b], fill=a(.9 if i == 0 else .7)); d.rectangle([l, t, r, t + h], fill=a(.36 if i == 0 else .9)); d.line([l, t + h + 1, r, t + h + 1], fill=a(1.1)); d.rectangle([l, b - 2, r, b], fill=a(.4))
    if i == 3: d.rectangle([l + 3, t + 3, r - 3, t + h - 3], fill=(58, 40, 26, 255)); d.rectangle([12, 0, 19, t + h - 5], fill=(84, 58, 36, 255)); d.line([13, 0, 13, t + h - 6], fill=(112, 80, 50, 255)); d.line([18, 0, 18, t + h - 6], fill=(58, 38, 24, 255))
    m = im.getchannel("A"); im = grano(im, rnd, 4); im.putalpha(m); return im
def natural(i, rnd):  # exterior: 12 roca, 15 tronco con raices (su copa es Alto "Arbol")
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if i == 12:
        g = lambda f: (*k((122, 120, 114), f), 255)
        d.polygon([(2, 22), (5, 10), (13, 4), (23, 6), (30, 16), (29, 27), (20, 30), (7, 29)], fill=g(.6)); d.polygon([(4, 18), (7, 10), (14, 5), (22, 7), (27, 15), (18, 19)], fill=g(1.05)); d.line([7, 10, 14, 5, 22, 7], fill=g(1.35)); d.line([18, 19, 20, 28], fill=g(.45))
    else:
        d.ellipse([3, 19, 28, 31], fill=(20, 24, 14, 90)); d.polygon([(11, 0), (20, 0), (21, 20), (28, 28), (19, 26), (16, 31), (12, 26), (4, 28), (10, 20)], fill=(84, 58, 36, 255)); d.line([13, 0, 13, 24], fill=(112, 80, 50, 255)); d.line([18, 0, 19, 24], fill=(58, 38, 24, 255))
    m = im.getchannel("A"); im = grano(im, rnd, 4); im.putalpha(m); return im
def columna(atlas):  # lo que sobresale de la columna: la tapa del tile 12, subida, y su cara repetida hasta casar con el
    t = atlas.crop((4 * T, T, 5 * T, 2 * T)); im = Image.new("RGBA", (T, 41), (0, 0, 0, 0)); im.paste(t.crop((0, 1, T, 14)), (0, 0)); [im.paste(t.crop((0, 14, T, 28)), (0, y)) for y in (13, 27)]
    return im
def copa(rnd):
    im = Image.new("RGBA", (72, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for f, n, m in ((.6, 26, 0), (.8, 24, 4), (1, 20, 8), (1.25, 12, 13)):  # de lo oscuro de abajo a lo claro de arriba
        for _ in range(n):
            a, q = rnd.uniform(0, 6.3), rnd.uniform(.3, 1); R = 11 - m // 3; x, y = 36 + (24 - m) * q * math.cos(a), 33 - m * .7 + (20 - m) * q * math.sin(a); d.ellipse([x - R, y - R, x + R, y + R], fill=(*k((62, 104, 58), f * rnd.uniform(.92, 1.08)), 255))
    m = im.getchannel("A"); im = grano(im, rnd, 7); im.putalpha(m); return im
def placa(rnd):  # techo: se repite y se tine con el color del interior
    im = grano(lisa((214, 214, 214), 64, 64), rnd, 6); d = ImageDraw.Draw(im)
    for q in (0, 32): d.line([q, 0, q, 63], fill=(140, 140, 140, 255)); d.line([0, q, 63, q], fill=(140, 140, 140, 255)); d.line([q + 1, 1, q + 1, 63], fill=(236, 236, 236, 255)); d.line([1, q + 1, 63, q + 1], fill=(236, 236, 236, 255))
    d.rectangle([40, 40, 55, 55], outline=(120, 120, 120, 255), fill=(172, 172, 172, 255)); [d.line([42, y, 53, y], fill=(110, 110, 110, 255)) for y in range(43, 54, 3)]
    return im
def deco(i, rnd):
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if i in (0, 1):  # el tubo reflejado en el suelo
        for m, a in ((9, 26), (11, 44), (13, 90)):
            r = [2 + m // 3, m, 29 - m // 3, 31 - m]; d.rectangle(r if i == 0 else [r[1], r[0], r[3], r[2]], fill=(255, 250, 215, a))
    elif i in (2, 3):
        c = (255, 60, 40) if i == 2 else (60, 255, 140)
        for r, a in ((13, 28), (9, 48), (4, 130)): d.ellipse([16 - r, 16 - r, 15 + r, 15 + r], fill=(*c, a))
    elif i == 4: d.ellipse([3, 7, 27, 25], fill=(40, 28, 12, 60)); d.ellipse([9, 11, 22, 22], fill=(40, 28, 12, 60))
    elif i == 5: d.line([2, 6, 11, 13, 14, 20, 24, 24, 29, 30], fill=(20, 18, 16, 150)); d.line([14, 20, 9, 28], fill=(20, 18, 16, 120))
    elif i == 6: d.polygon([(7, 9), (18, 6), (22, 20), (11, 23)], fill=(225, 222, 205, 235)); [d.line([10, y, 18, y - 2], fill=(120, 120, 120, 200)) for y in (12, 15, 18)]
    elif i == 7: d.line([0, 18, 8, 14, 16, 20, 24, 15, 32, 18], fill=(22, 22, 26, 230), width=2)
    elif i == 8: d.rectangle([4, 4, 27, 27], fill=(38, 40, 44, 255), outline=(90, 94, 100, 255)); [d.line([x, 6, x, 25], fill=(90, 94, 100, 255)) for x in range(8, 26, 4)]
    elif i == 9: d.polygon([(4, 13), (17, 13), (17, 7), (28, 16), (17, 25), (17, 19), (4, 19)], fill=(220, 190, 70, 150))
    elif i == 10: d.ellipse([2, 8, 29, 26], fill=(70, 90, 110, 110)); d.arc([7, 11, 20, 20], 180, 300, fill=(190, 210, 225, 160))
    elif i == 11: [d.rectangle([x, y, x + s, y + s], fill=(*k((120, 116, 108), rnd.uniform(.7, 1.1)), 255)) for x, y, s in ((5, 20, 5), (12, 12, 7), (20, 21, 4), (22, 9, 3), (9, 7, 3))]
    elif i == 12: [d.line([0, y, T, y], fill=(0, 0, 0, 92 - y * 8)) for y in range(11)]
    return im
def extra(i, col, rnd):  # 29 pretil, 30 escalera (se sube hacia arriba), 31 camino
    if i == 2:
        c = col.get("Camino", (72, 74, 78)); im = grano(lisa(c), rnd, 8); d = ImageDraw.Draw(im); [d.ellipse([x, y, x + 2, y + 1], fill=(*k(c, rnd.uniform(.75, 1.2)), 255)) for x, y in ((rnd.randint(1, 28), rnd.randint(1, 28)) for _ in range(9))]; return im
    m = col["Muro"] if i == 0 else col["Zona1"]; im = lisa(m); d = ImageDraw.Draw(im); a = lambda f: (*k(m, f), 255)
    if i == 0: d.rectangle([0, 0, 31, 31], fill=a(.62)); d.rectangle([3, 3, 28, 28], fill=a(.95)); d.rectangle([6, 6, 25, 25], fill=a(.8))
    else:
        for n in range(4): y = 24 - n * 8; d.rectangle([0, y, 31, y + 4], fill=a(.78 + n * .13)); d.line([0, y, 31, y], fill=a(1.05 + n * .13)); d.rectangle([0, y + 5, 31, y + 7], fill=a(.42 + n * .06))  # mas claro cuanto mas alto
        d.rectangle([0, 0, 1, 31], fill=a(.35)); d.rectangle([30, 0, 31, 31], fill=a(.35))
    return grano(im, rnd, 4)
def crear(carpeta, nombre, col):
    rnd = random.Random(nombre); props = col.get("Props"); alto = 12 if props else FILAS; at = Image.new("RGBA", (COLS * T, alto * T), (0, 0, 0, 0))
    for i in range(32):
        c = col["Suelo"] if i < 4 else col["Zona1"] if i < 6 else col["Zona2"]; m = col["Muro"]
        ext = col.get("Exterior"); im = agua(c, i, rnd) if i in (6, 7) and col.get("Agua") else fuera(c, i, rnd) if i < 4 and ext else natural(i, rnd) if i in (12, 15) and ext else suelo(c, i, rnd) if i < 8 else techo(m, rnd) if i == 8 else cara(m, next((q for q in ("Papel", "Ladrillo") if col.get(q)), ""), rnd, i - 9) if i < 12 else bulto(m, i - 12, rnd) if i < 16 else deco(i - 16, rnd) if i < 29 else extra(i - 29, col, rnd)
        at.paste(im, (i % COLS * T, i // COLS * T))
    at.paste(animados(col, random.Random(nombre + "agua")), (0, 4 * T))
    n = "Nivel_%s_Tiles.png" % nombre; f = os.path.join(carpeta, "assets", "mundo", n)
    c = os.path.join(carpeta, "assets", "mundo", "altos", "Columna_%s.png" % nombre); os.makedirs(os.path.dirname(c), exist_ok=True)
    if props:
        import arte_props; at.paste(arte_props.filas(), (0, 8 * T))
    if not os.path.exists(f) or Image.open(f).height < at.height: at.save(f)
    if not col.get("Exterior") and not os.path.exists(c): columna(Image.open(f).convert("RGBA")).save(c)
    return n
def recurso(p, archivo):
    n = os.path.basename(archivo); rs = p["resources"]["resources"]
    if not any(x["name"] == n for x in rs): rs.append({"file": archivo, "kind": "image", "metadata": "", "name": n, "smoothed": False, "userAdded": True})
    return n
def altos(p, nombre, exterior=0):
    """Temas.<nombre>.Altos y la animacion de su columna en el objeto Alto."""
    arbol = {"Tile": 15, "Animacion": "Arbol", "Base": 24, "Opacidad": 80}
    if exterior: return [arbol]
    o = next(x for x in p["objects"] if x["name"] == "Alto"); n = "Columna_" + nombre; img = recurso(p, "assets/mundo/altos/%s.png" % n)
    if not any(a["name"] == n for a in o["animations"]): a = copy.deepcopy(o["animations"][0]); a["name"] = n; a["directions"][0]["sprites"][0]["image"] = img; o["animations"].append(a)
    return [{"Tile": 12, "Animacion": n, "Base": 18, "Opacidad": 70}, arbol]
def con_props(d):
    """Lo que un tema sabe de las filas 8-11: lo bajo no tapa ni da sombra, y sobre que se apoya lo suelto."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "niveles")); from estructuras import PROPS
    d["SinSombra"] = sorted(set(d["SinSombra"]) | {t for t, k, _ in PROPS.values() if k in ("bajo", "pretil")})
    d["Sitios"] = {"Mesa": [13, 73, 78, 80], "Estanteria": [14, 64]}
def tema(p, nombre, col, img, cambios=None):
    """Da de alta los recursos y DatosGame.Temas.<nombre>."""
    recurso(p, "assets/mundo/" + img)
    luz = [round(178 * v / max(col["Suelo"])) for v in col["Suelo"]]; tubo = ";".join(map(str, luz))
    # Ambiente + lampara no pasan de 255: si se pasan, el color se quema
    d = {"Tiles": img, "Ambiente": ";".join(str(v * 3 // 7) for v in luz), "LuzJugador": {"Radio": 150, "Color": "50;54;60"}, "Cono": {"Radio": 330, "Color": "124;122;112"}, "SinSombra": [13, 14, 15, 29], "Sitios": {"Mesa": [13], "Estanteria": [14]}, "Animados": ANIMADOS, "Altos": altos(p, nombre, col.get("Exterior")),
         "Luces": [{"Tile": 16, "Radio": 240, "Color": tubo}, {"Tile": 17, "Radio": 240, "Color": tubo}, {"Tile": 18, "Radio": 130, "Color": "170;40;30"}, {"Tile": 19, "Radio": 130, "Color": "40;170;90"}]}
    if col.get("Exterior"): d["Redondos"] = [12]
    if col.get("Props"): con_props(d)
    d["Pisos"] = [{"Tiles": [32, 40, 48] + ([6, 7] if col.get("Agua") else []), "Paso": "PasosAgua", "Efecto": "Salpicadura", "Enemigos": 1}]  # Enemigos 1: a ellos tambien les suena, en vez de su paso
    if col.get("Exterior"): d["Pisos"] += [{"Tiles": [0, 1, 2, 3, 31, 56], "Paso": "PasosTierra"}, {"Tiles": [4, 5], "Paso": "PasosMadera"}]
    if col.get("Dia"): d.update(Ambiente="236;234;222", LuzJugador={"Radio": 0, "Color": "0;0;0"}, Cono={"Radio": 0, "Color": "0;0;0"})
    for q in d["Luces"][:2]: q.update(Parpadea=col.get("Parpadea", 0), **({"Color": "24;24;20"} if col.get("Dia") else {}))
    dg = gvar(p, "DatosGame")
    if not child(dg, "Temas"): setchild(dg, "Temas", {})
    setchild(child(dg, "Temas"), nombre, mezclar(d, cambios or col.get("Cambios") or {}))
if __name__ == "__main__":
    src, dst, nombre, datos = sys.argv[1:5]; p = cargar(src); datos = json.loads(datos)
    if child(gvar(p, "DatosGame"), "Temas") and child(child(gvar(p, "DatosGame"), "Temas"), nombre): sys.exit("El tema %s ya existe" % nombre)
    tema(p, nombre, datos, crear(os.path.dirname(os.path.abspath(dst)), nombre, datos)); guardar_validado(p, dst); print("Tema", nombre, "creado")
