"""Fase 91 (J0 de Docs/18): correcciones inmediatas del jugador.
- El sonido del golpe recibido usaba la vida como volumen (Player.Health): ahora ConfigGame.Audio.VolumenSFX como el resto.
- Aviso de golpe unico: flash + temblor + sonido + sangre salen de UN evento («Aviso de dano recibido», tras supervivencia.js) cuando Player.Dano.Fuente != "".
  Lo activan los golpes cuerpo a cuerpo, los proyectiles enemigos (ambos ya dejan Fuente) y cada tick de un estado (supervivencia.js pone Fuente = id del estado).
  supervivencia.js ya no borra Fuente (lo borra el aviso); rodar inmune la borra junto con el dano para que no avise.
- Recarga automatica (cargador a 0): ahora exige Pausa = 0 y Estado.Actual = 0 como la manual.
Uso: python3 Herramientas/fases/fase91_j0_jugador.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def cond(e, tipo): return [c for c in e.get("conditions", []) if c["type"]["value"] == tipo]

# --- 1) evento de colision cuerpo a cuerpo: quitar el aviso (pasa al evento comun)
golpe = [e for e in todos(ext("Sis_Enemigos")["events"]) if any(a["type"]["value"] == "PlaySound" and "Player.Health::Health()" in a["parameters"] for a in e.get("actions", []))]
assert len(golpe) == 1; golpe = golpe[0]
aviso = [a for a in golpe["actions"] if a["type"]["value"] in ("Flash::FlashEffect::Flash", "CameraShake::ShakeCamera", "PlaySound", "ResetObjectTimer")]
assert len(aviso) == 4
golpe["actions"] = [a for a in golpe["actions"] if a not in aviso]
sonido = next(a for a in aviso if a["type"]["value"] == "PlaySound"); sonido["parameters"][3] = "ConfigGame.Audio.VolumenSFX"; sonido["parameters"][4] = "1"

# --- 2) evento comun tras supervivencia.js
SUP = ext("Sis_Jugador_Mapa")["events"][0] if False else None
grupo = next(e for e in todos(ext("Sis_Jugador_Mapa")["events"]) if e.get("name") == "Supervivencia")
js = [e for e in grupo["events"] if "inlineCode" in e]; assert len(js) == 1
nuevo = {"type": "BuiltinCommonInstructions::Standard",
 "conditions": [{"type": {"value": "StringObjectVariable"}, "parameters": ["Player", "Dano.Fuente", "!=", "\"\""]},
                {"type": {"value": "NumberVariable"}, "parameters": ["EstadosGame.Muerte", "=", "0"]}],
 "actions": copy.deepcopy(aviso) + [{"type": {"value": "SetStringObjectVariable"}, "parameters": ["Player", "Dano.Fuente", "=", "\"\""]}],
 "events": []}
# comentario como primer evento del grupo ya existe; este va justo detras del JS (el JS borra Pendiente pero deja Fuente)
grupo["events"].insert(grupo["events"].index(js[0]) + 1, {"type": "BuiltinCommonInstructions::Comment", "comment": "Aviso de dano recibido (unico): flash, temblor, sonido y sangre cuando Player.Dano.Fuente != \"\". Lo deja un golpe cuerpo a cuerpo, un proyectil enemigo o un tick de estado (supervivencia.js pone el id del estado). El aviso borra Fuente.", "comment2": "", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0}, "disabled": False})
grupo["events"].insert(grupo["events"].index(js[0]) + 2, nuevo)

# --- 3) recarga automatica
rec = [e for e in todos(ext("Sis_Armas")["events"]) if len(e.get("conditions", [])) == 3 and e["conditions"][0]["parameters"] == ["Expedicion.ArmaActual.Cargador", "=", "0"] and e["conditions"][2]["parameters"][1:] == ["Armas.Recarga.Recargando", "=", "0"]]
assert len(rec) == 1
rec[0]["conditions"] += [{"type": {"value": "NumberVariable"}, "parameters": ["EstadosGame.Pausa", "=", "0"]}, {"type": {"value": "NumberObjectVariable"}, "parameters": ["Player", "Estado.Actual", "=", "0"]}]

# --- 4) supervivencia.js
def bloque(marca):
    c = [b for b in todos(ext("Sis_Jugador_Mapa")["events"]) if "inlineCode" in b and marca in "\n".join(b["inlineCode"])]; assert len(c) == 1; return c[0]
b = bloque("// Supervivencia en expedicion"); t = "\n".join(b["inlineCode"])
for viejo, nuevo_ in [
 ("=== 1) DP.setNumber(0); // rodar inmune (opcional, ADR-035)", "=== 1) { DP.setNumber(0); D.getChild(\"Fuente\").setString(\"\"); } // rodar inmune (opcional, ADR-035): sin dano ni aviso"),
 ("    DP.setNumber(0); D.getChild(\"Fuente\").setString(\"\");", "    DP.setNumber(0); // Fuente se queda: la borra el evento «Aviso de dano recibido»"),
 ("tick += c.Intervalo) A.setNumber(Math.max(0, A.getAsNumber() - c.DanoTick * v.getChild(\"Pilas\").getAsNumber()));", "tick += c.Intervalo) { A.setNumber(Math.max(0, A.getAsNumber() - c.DanoTick * v.getChild(\"Pilas\").getAsNumber())); if (c.DanoTick > 0) D.getChild(\"Fuente\").setString(id); }"),
 ("nunca por debajo de IntegridadMinima).", "nunca por debajo de IntegridadMinima).\n//    Aviso de golpe (flash, temblor, sonido): evento «Aviso de dano recibido» justo despues de este bloque; se activa con Dano.Fuente != \"\" (golpes, proyectiles y cada tick de un estado)."),
]:
    assert t.count(viejo) == 1, viejo[:60]; t = t.replace(viejo, nuevo_)
b["inlineCode"] = t.split("\n")
guardar_validado(p, ruta); print("fase 91 aplicada")
