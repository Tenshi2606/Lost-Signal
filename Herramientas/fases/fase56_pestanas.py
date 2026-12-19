"""Fase 56 (B3): las pestanas del almacen refrescan al momento.
Causa: el panel del alijo (seccion, tamano) se construye al principio del fotograma y el clic en la pestana llega despues; ese fotograma
redibujaba los textos con la seccion vieja y la firma no veia el cambio, asi que hacia falta otra pulsacion. Ahora el clic recoloca el panel
en el mismo fotograma (antes de dibujar) y las pestanas son mas altas (20 px, texto 11) con el titulo del alijo encima.
La pestana solo lleva el nombre centrado (con numeros no cabia en 72 px); celdas usadas/total de la seccion = titulo del panel.
Uso: python3 Herramientas/fases/fase56_pestanas.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, *pares):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
parchea("U.pest = [];",
  ("U.pest.push({ x: ox + W - 40 - (cats.length - i) * w, y: pAl.y - 15, w: w - 2, h: 14, cat: c, ok: L.catAbierta(c) });",
   "U.pest.push({ x: ox + W - 40 - (cats.length - i) * w, y: pAl.y - 26, w: w - 2, h: 20, cat: c, ok: L.catAbierta(c) });"),
  ("if (t && t.ok && U.cat !== t.cat) { U.cat = t.cat; U.sucio = true; }",
   "if (t && t.ok && U.cat !== t.cat) { U.cat = t.cat; const go = L.gridAlijo(U.cat); pAl.sec = U.cat; pAl.w = go.w; pAl.h = go.h; pAl.x = ox + W - 40 - go.w * C; U.sucio = true; }"),
  ("texto(p.titulo + (p.slot ? \"\" : \"   \" + lista.reduce(function (s, r) { return s + (r.w / C) * (r.h / C); }, 0) + \"/\" + p.w * p.h), p.x, p.y - 28, 16);",
   "texto(p.titulo + (p.slot ? \"\" : \"   \" + lista.reduce(function (s, r) { return s + (r.w / C) * (r.h / C); }, 0) + \"/\" + p.w * p.h), p.x, p.y - (p.sec ? 50 : 28), 16);"),
  ("texto(tx(\"Cat\" + k.cat) + \" \" + L.usado(A, k.cat) + \"/\" + L.cupo(k.cat), k.x + 3, k.y + 1, 10);",
   "const t = texto(tx(\"Cat\" + k.cat), 0, 0, 11); t.setPosition(k.x + (k.w - t.getWidth()) / 2, k.y + (k.h - t.getHeight()) / 2);"))
guardar_validado(p, ruta)
