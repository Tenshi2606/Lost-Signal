"""Fase 57 (B2): un solo almacen fisico en el Santuario.
Las dos cajas Prueba_1/Prueba_2 (Contenedor, Tipo Almacen) ya abrian el mismo alijo que Tab. Se quita la instancia Prueba_2; Prueba_1 queda como
terminal del almacen. Partidas viejas: Config.Almacen.MigrarCajas sigue nombrando las dos, asi que su contenido guardado
(Perfil.Contenedores.Prueba_1/2) se pasa al alijo igual que antes (marca Migraciones.CajasSantuario, idempotente). No toca Perfil.
Uso: python3 Herramientas/fases/fase57_un_almacen.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
L = escena(p, "Base_Hub")
idv = lambda i: next((v.get("value") for v in i.get("initialVariables", []) if v["name"] == "Id"), None)
quitar = [i for i in L["instances"] if i["name"] == "Contenedor" and idv(i) == "Prueba_2"]
assert len(quitar) == 1, "ya aplicada"
assert any(i["name"] == "Contenedor" and idv(i) == "Prueba_1" for i in L["instances"])
L["instances"].remove(quitar[0])
assert "Prueba_2" in to_py(child(child(child(gvar(p, "DatosGame"), "Config"), "Almacen"), "MigrarCajas"))  # partidas viejas
guardar_validado(p, ruta)
