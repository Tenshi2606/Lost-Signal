"""Sectores de un plano (ADR-167, Docs/39): la parte de backrooms.py que reparte el mapa en regiones con papel propio. Solo actua si la ficha trae SECTORES; sin ellos, el plano sale como siempre.
SECTORES [{Id, Papeles [uno o mas de PAPELES; el primero manda en el plano, y el juego elige entre todos en cada expedicion], Parte (peso de su superficie) o Celdas (tamano exacto), Riesgo 1-3 (sin el, el de su papel), Reglas {...}}].
Reglas de un sector (las que falten salen de la ficha, y luego de aqui): HUECOS, PUERTAS, LUZ, TABIQUES y ESTILO, como en backrooms.py, y ademas
  PASOS {tipo: peso}: como se unen sus celdas. puerta = hueco de 2, paso = de 3, ancho = de 4, nada = sin pared;
  DESCENTRA 0-1: que parte de esos huecos no cae en el centro (corta las lineas de vista);
  ESPACIOS {forma de FORMAS: cuantos}: habitaciones de varias celdas, giradas al azar;
  RELLENO {nombre de RELLENOS (niveles/estructuras.py), "" = nada: peso}: esquinas, nichos y cobertura dentro de cada celda;
  CASAS, como la de la ficha pero dentro del sector; un tipo puede ser el nombre de una de ESTRUCTURAS. Obligatorias = cuantas tienen que caber si o si;
  BOCAS n: conexiones minimas con otros sectores; BOCA {tipo: peso}: como son; LINDE (como ESTILO): de que es la pared que lo separa de los demas;
  SUELO [tiles de Suelos];
  CORREDOR 0-1: que parte de sus celdas son pasillo (corredor()): pasillos que serpentean en vez de cuartos pegados.
Todo es determinista y con limite: INTENTOS formas de repartir el mapa, y si ninguna vale, un error que dice por que."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "niveles"))
from estructuras import PROPS, ELEVADO, UNE
P = 8; M = P // 2; INTENTOS = 60
# Riesgo de serie de cada papel. Que se pone en cada uno durante la expedicion: DatosGame.Papeles (lsReparto)
PAPELES = {"Entrada": 1, "Exploracion": 1, "Saqueo": 2, "Combate": 2, "Instalacion": 2, "Extraccion": 1, "AltoRiesgo": 3, "Secreto": 2}
FORMAS = {"2x1": ["##"], "3x1": ["###"], "4x1": ["####"], "2x2": ["##", "##"], "3x2": ["###", "###"], "3x3": ["###", "###", "###"], "L": ["#.", "##"], "L4": ["#..", "###"], "L5": ["#..", "#..", "###"], "T": ["###", ".#."], "S": ["##.", ".##"], "Cruz": [".#.", "###", ".#."], "U": ["#.#", "###"]}
REGLAS = {"CORREDOR": 0, "PASOS": {"puerta": 3, "paso": 1, "nada": 1}, "DESCENTRA": 0, "ESPACIOS": {}, "RELLENO": {}, "BOCAS": 2, "BOCA": {"paso": 2, "puerta": 1, "ancho": 1}, "LINDE": {}, "SUELO": [], "CASAS": {}, "TABIQUES": 0}
ANCHO = {"puerta": 2, "paso": 3, "ancho": 4}
class NoCabe(Exception): pass
def gira(filas, k):
    """Las 8 posturas de un dibujo (la misma cuenta que lsReparto.gira)."""
    l = [list(f) for f in filas]
    if k & 4: l = [list(f) for f in zip(*l)]
    if k & 1: l.reverse()
    return ["".join(reversed(f) if k & 2 else f) for f in l]
def corto(a, b, n): a = abs(a - b) % n; return min(a, n - a)
def celdas(d):
    """Las celdas que son mapa. MASCARA (una cadena por fila, "." = macizo) da alas, patios y siluetas que no son un rectangulo."""
    NX, NY = d["CELDAS"]; m = d.get("MASCARA")
    assert not m or len(m) == NY and all(len(f) == NX for f in m), "MASCARA no mide como CELDAS"
    return [(x, y) for y in range(NY) for x in range(NX) if not m or m[y][x] != "."]
def corredor(col, c, rnd, muro=8):
    """La celda c deja de ser un cuarto: queda macizo salvo un pasillo de 3 tiles de cada uno de sus huecos al centro, con un codo. El centro queda libre."""
    H, W = len(col), len(col[0]); x0, y0 = c[0] * P, c[1] * P; libre = lambda x, y: col[y % H][x % W] == -1
    lados = []  # (lado, primer tile del hueco a lo largo del borde)
    for lado, tiles in enumerate(([(x0, y0 + i) for i in range(1, P)], [(x0 + P, y0 + i) for i in range(1, P)], [(x0 + i, y0) for i in range(1, P)], [(x0 + i, y0 + P) for i in range(1, P)])):
        a = [i for i, q in enumerate(tiles, 1) if libre(*q)]
        if a: lados.append((lado, max(1, min(P - 3, a[len(a) // 2] - 1))))
    for y in range(y0 + 1, y0 + P):
        for x in range(x0 + 1, x0 + P): col[y][x] = muro
    def abre(u0, v0, u1, v1):
        for v in range(min(v0, v1), max(v0, v1) + 1):
            for u in range(min(u0, u1), max(u0, u1) + 1):
                if 1 <= u < P and 1 <= v < P: col[y0 + v][x0 + u] = -1
    abre(M - 1, M - 1, M + 1, M + 1)
    for lado, a in lados:  # se piensa como el lado izquierdo (u entra, v a lo largo) y se refleja o traspone
        c_ = rnd.randint(2, 3)
        for u0, v0, u1, v1 in ((1, a, c_ + 1, a + 2), (c_ - 1, min(a, M - 1), c_ + 1, max(a + 2, M + 1)), (c_ - 1, M - 1, M, M + 1)):
            if lado % 2: u0, u1 = P - u1, P - u0
            if lado < 2: abre(u0, v0, u1, v1)
            else: abre(v0, u0, v1, u1)
class Sectores:
    """de {celda: indice}, lista [sector], y lo que backrooms pregunta de una celda."""
    def __init__(self, d, intento):
        self.d = d; self.NX, self.NY = d["CELDAS"]; self.celdas = celdas(d); self.hay = set(self.celdas); self.intento = intento
        self.lista = [{**s, "Riesgo": s.get("Riesgo", max(PAPELES[q] for q in s["Papeles"])), "Reglas": {**REGLAS, **s.get("Reglas", {})}} for s in d["SECTORES"]]
        ids = [s["Id"] for s in self.lista]; assert len(set(ids)) == len(ids) <= 26, "Ids de sector repetidos, o mas de 26"
        assert not d.get("AVENIDAS") and not d.get("PASILLOS") and not d.get("SALAS"), "con SECTORES, las avenidas, pasillos y salas se piden en las Reglas de cada uno (ESPACIOS)"
        self.de = self.crece()
        seguros = [k for k in range(len(ids)) if self.seguro(k)]; visto, cola = {seguros[0]}, [seguros[0]]
        for a in cola:
            for b in self.vecinos(a):
                if b in seguros and b not in visto: visto.add(b); cola.append(b)
        if len(visto) < len(seguros): raise NoCabe("un sector peligroso parte el mapa en dos")
    def azar(self, que): return random.Random("%s|%s|%s" % (self.d["SEMILLA"], self.intento, que))
    def es(self, k, papel): return papel in self.lista[k]["Papeles"]
    def seguro(self, k): return not self.es(k, "AltoRiesgo") and not self.es(k, "Secreto")
    def regla(self, c, que): r = self.lista[self.de[c]]["Reglas"]; return r[que] if que in r else self.d.get(que)
    def junto(self, c): return [q for q in (((c[0] + a) % self.NX, (c[1] + b) % self.NY) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) if q in self.hay]
    def vecinos(self, k): return sorted({self.de[q] for c in self.celdas if self.de[c] == k for q in self.junto(c)} - {k})
    def lejos(self, a, b): return corto(a[0], b[0], self.NX) + corto(a[1], b[1], self.NY)
    def crece(self):
        """Cada sector nace en una celda, lejos de los demas, y crece de vecina en vecina hasta su superficie: sale irregular y da la vuelta al mapa como todo lo demas."""
        rnd = self.azar("sectores"); N = len(self.celdas); fijo = sum(s.get("Celdas", 0) for s in self.lista); total = sum(s.get("Parte", 0) for s in self.lista); assert total > 0 and fijo < N
        cupo = [s["Celdas"] if "Celdas" in s else max(3, s["Parte"] / total * (N - fijo)) for s in self.lista]; de, n = {}, [0] * len(cupo)
        def toma(c, k): de[c] = k; n[k] += 1
        for k in sorted(range(len(cupo)), key=lambda k: -cupo[k]): toma(max(rnd.sample([c for c in self.celdas if c not in de], min(12, N - len(de))), key=lambda c: min((self.lejos(c, q) for q in de), default=0)), k)
        borde = lambda k: sorted({q for c, z in de.items() if z == k for q in self.junto(c) if q not in de})
        while len(de) < N:
            for k in sorted(range(len(cupo)), key=lambda k: n[k] / cupo[k]):
                if "Celdas" in self.lista[k] and n[k] >= cupo[k]: continue
                b = borde(k)
                if b: toma(max(b, key=lambda c: sum(de.get(q) == k for q in self.junto(c)) + rnd.random() * 2.2), k); break
            else: raise NoCabe("un sector de tamano exacto encierra celdas de nadie")
        for k, s in enumerate(self.lista):
            if n[k] < cupo[k] * (1 if "Celdas" in s else .6): raise NoCabe("el sector %s se queda sin sitio" % s["Id"])
        return de
    def espacios(self, no):
        """{celda: numero de espacio}: las habitaciones de varias celdas de cada sector."""
        r, i = {}, 0
        for k, s in enumerate(self.lista):
            rnd = self.azar("espacios" + s["Id"]); mias = [c for c in self.celdas if self.de[c] == k and c not in no]
            for forma, cuantos in s["Reglas"]["ESPACIOS"].items():
                for _ in range(cuantos):
                    puede = []
                    for g in rnd.sample(range(8), 8):
                        f = gira(FORMAS[forma], g); q = [(a, b) for b, l in enumerate(f) for a, z in enumerate(l) if z == "#"]
                        puede = [l for l in ([((x + a) % self.NX, (y + b) % self.NY) for a, b in q] for x, y in mias) if len(set(l)) == len(q) and all(c in mias and c not in r for c in l)]
                        if puede: break
                    if puede: r.update({c: i for c in rnd.choice(puede)}); i += 1
        return r
    def clase(self, a, b):
        """En que orden se unen las celdas: dentro de un sector, entre sectores tranquilos, con los de riesgo y, al final, los secretos. Asi nunca hace falta cruzar uno peligroso."""
        ka, kb = self.de[a], self.de[b]
        return 0 if ka == kb else 3 if self.es(ka, "Secreto") or self.es(kb, "Secreto") else 2 if not (self.seguro(ka) and self.seguro(kb)) else 1
    def manda(self, a, b): return max(self.de[a], self.de[b], key=lambda k: (self.es(k, "Secreto"), self.lista[k]["Riesgo"]))  # de dos sectores vecinos, el que decide como es su frontera
    def tipo(self, a, b, rnd):
        r = self.lista[self.manda(a, b)]["Reglas"]; w = r["PASOS" if self.de[a] == self.de[b] else "BOCA"]; return rnd.choices(list(w), list(w.values()))[0]
    def bocas(self, paso, vale, rnd):
        """Abre las conexiones que le falten a cada sector, cada una lejos de las que ya tiene. Un secreto se queda con una."""
        tiene = lambda k: [a for (a, b), t in paso.items() if t and self.de[a] != self.de[b] and k in (self.de[a], self.de[b])]
        for k, s in enumerate(self.lista):
            if self.es(k, "Secreto"): continue
            puede = [q for q in paso if not paso[q] and self.clase(*q) in (1, 2) and k in (self.de[q[0]], self.de[q[1]]) and vale(*q)]; rnd.shuffle(puede)
            while puede and len(tiene(k)) < s["Reglas"]["BOCAS"]:
                ya = tiene(k); q = max(puede, key=lambda q: min((self.lejos(q[0], z) for z in ya), default=0)); puede.remove(q); paso[q] = self.tipo(*q, rnd)
def cabe(col, x, y):
    """Las cuatro casillas desde (x, y) libres: por ahi pasa el enemigo mas grande."""
    H, W = len(col), len(col[0]); return all(col[(y + b) % H][(x + a) % W] == -1 for a in (0, 1) for b in (0, 1))
def se_cruza(col, c, centro=False):
    """Por la celda c, un cuerpo de 2 x 2 va de cualquiera de sus huecos a cualquier otro (y a su centro, si tiene algo ahi)."""
    x0, y0 = c[0] * P, c[1] * P; ok = {(a, b) for a in range(P) for b in range(P) if cabe(col, x0 + a, y0 + b)}; grupo = {}
    for s in ok:
        if s in grupo: continue
        pila = [s]; grupo[s] = s
        while pila:
            a, b = pila.pop()
            for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if q in ok and q not in grupo: grupo[q] = s; pila.append(q)
    bocas = set()  # el grupo de cada tramo abierto de sus cuatro lados
    for lado in ([(0, i) for i in range(P)], [(P - 1, i) for i in range(P)], [(i, 0) for i in range(P)], [(i, P - 1) for i in range(P)]):
        tramo = [q for q in lado if q in ok]
        if not tramo:
            f = [(x0 + (q[0] if q[0] < P - 1 else P), y0 + q[1]) if lado[0][0] == lado[1][0] else (x0 + q[0], y0 + (q[1] if q[1] < P - 1 else P)) for q in lado]
            if any(col[y % len(col)][x % len(col[0])] == -1 for x, y in f[1:]): return False  # habia hueco y se ha tapado
        for n, q in enumerate(tramo):
            if not n or abs(q[0] - tramo[n - 1][0]) + abs(q[1] - tramo[n - 1][1]) > 1: bocas.add(grupo[q])
    if centro and bocas and not any(grupo.get((M - a, M - b)) in bocas for a in (0, 1) for b in (0, 1)): return False
    return len(bocas) <= 1 and (not bocas or sum(g in bocas for g in grupo.values()) >= len(grupo) * .8)
def rellena(col, c, dibujo, tiles, rnd, centro):
    """Pone un RELLENO en la celda c, en la primera postura que deja pasar. centro = la celda tiene algo en medio (una salida, una ronda) y ahi no puede ir nada."""
    H, W = len(col), len(col[0]); x0, y0 = c[0] * P + 1, c[1] * P + 1
    for k in rnd.sample(range(8), 8):
        f = gira(dibujo, k); pone = [(x0 + a, y0 + b, tiles[l]) for b, r in enumerate(f) for a, l in enumerate(r) if l in tiles]
        if centro and any(abs(x - x0 - 3) < 2 and abs(y - y0 - 3) < 2 for x, y, _ in pone) or any(col[y][x] != -1 for x, y, _ in pone): continue
        for x, y, t in pone: col[y][x] = t
        if se_cruza(col, c, centro): return True
        for x, y, t in pone: col[y][x] = -1
    return False
def estampa(col, deco, x0, y0, plano, tiles, suelo=None):
    """Dibuja una ESTRUCTURA por dentro. Devuelve donde van sus cajas (letra C)."""
    cajas = []
    for b, f in enumerate(plano):
        for a, l in enumerate(f):
            x, y = x0 + 1 + a, y0 + 1 + b; col[y][x] = tiles.get(l, -1); tile, clase = PROPS.get(l, (None, None, None))[:2]
            if clase == "deco": deco[y][x] = tile
            if clase in ("suelo", "escalera"): suelo[y][x] = tile
            if l == "L": deco[y][x] = 16
            if l == "C": cajas.append((x, y))
    for b, f in enumerate(plano):  # lo que esta rodeado de suelo elevado (una caja, unos sacos, una luz) tambien esta arriba
        for a, l in enumerate(f):
            if l in ELEVADO or l in UNE or l in "%|": continue
            q = [plano[j][i] for i, j in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)) if 0 <= j < len(plano) and 0 <= i < len(f) and plano[j][i] in ELEVADO]
            if len(q) >= 2: suelo[y0 + 1 + b][x0 + 1 + a] = PROPS[q[0]][0]
    return cajas
