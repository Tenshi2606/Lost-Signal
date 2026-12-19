"""Fase 68 (bloque G): revision del movimiento en conjunto.
Revisado (datos actuales): andar 160 px/s gratis; correr x1.6 = 256 gratis fuera de combate (CosteCorrerFuera 0) y 20/s en combate (100 de
energia = 5 s); recupera 20/s tras 1,2 s (vacio a lleno ~6 s; agotado hasta 25); agachado x0.5 = 80 px/s, ruido 10, correr lo quita; rodar
470 px/s, coste 30 (3 seguidas como mucho), recuperacion 0,8 s, sin invulnerabilidad, mismas colisiones (paso < 32 px a 20 FPS).
Enemigos: melee alcance 30-36 px con 0,3 s de preparacion; disparo 260 px/s, radio 14.
Cambios:
- Rodar.Duracion 0,18 -> 0,22 s: 85 -> 103 px (~3 celdas). Con 85 px una rodada en diagonal apenas sacaba del alcance de un melee
  (30-36 px + cuerpos); 103 px lo saca de sobra dentro de los 0,3 s de preparacion y aparta de una bala (radio 14 + cuerpo). Sigue < 1 celda por fotograma.
- Ruido al rodar: Config.Ruido.Rodar (70 = correr). Antes rodar sonaba como andar o, agachado, como sigilo (rodar en silencio).
Uso: python3 Herramientas/fases/fase68_movimiento.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def bloque(marca):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand)); return cand[0]
def parchea(marca, *pares):
    b = bloque(marca); t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")
CF = child(gvar(p, "DatosGame"), "Config"); RU = child(CF, "Ruido"); assert child(RU, "Rodar") is None, "ya aplicada"
RU["children"].append(V("Rodar", 70))
d = child(child(child(CF, "Jugador"), "Rodar"), "Duracion"); assert d["value"] == 0.18; d["value"] = 0.22
parchea("// Ruido del jugador (Sis_Jugador_Mapa",
  ("// Niveles en DatosGame.Config.Ruido: Andar, Correr, Sigilo (paso lento, Input.Sigilo), Buscar (cajas/cuerpos).",
   "// Niveles en DatosGame.Config.Ruido: Andar, Correr, Sigilo (paso lento, Input.Sigilo), Buscar (cajas/cuerpos), Rodar (fase 68: rodar no es sigiloso)."),
  ("  if (runtimeScene.lsBuscando) objetivo = Math.max(objetivo, R.Buscar);",
   "  if (pv.get(\"Rodar\").getChild(\"Activo\").getAsNumber() === 1) objetivo = Math.max(objetivo, R.Rodar);\n  if (runtimeScene.lsBuscando) objetivo = Math.max(objetivo, R.Buscar);"))
guardar(p, ruta)
print("fase 68 aplicada")
