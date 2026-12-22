"""Nivel 0: oficinas amarillas sin fin. Datos de backrooms.genera (alli se explica cada uno)."""
from backrooms import genera
globals().update(genera(dict(
    ID="Nivel0", ESCENA="Mapa_Nivel0", NOMBRE="Nivel 0", TEMA="Amarillo", SEMILLA=7, CELDAS=(14, 9), HUECOS=.4, LUZ=.7, SALAS=6,
    PUERTAS={"Madera": 4, "Metal": 1, "": 4}, PUERTA_BOTIN="Madera",
    DESCRIPCION="Pasillos amarillos que se repiten. El zumbido no para nunca.", PELIGRO=1, DESDE_SANTUARIO=1, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Level 0", "Descripcion": "Yellow corridors, over and over. The hum never stops."},
    BOTIN=[("Enfermeria", 1, 1, 2, 1, 6, ["Caja", "Caja", "Caja"]), ("Oficinas", 9, 5, 2, 2, 4, ["Caja", "Caja", "Caja", "CajaRica"])],
    CAJAS=["Caja"] * 9 + ["CajaArmas"] * 2,
    PORTALES=[("Nivel0_Bajada", "Nivel1", "Nivel1_Subida", "Nivel 1", 13, 8)],
    EXTRACCION=[("Escalera", 7, 0, 8), ("Montacargas", 11, 13, 0)], ENTRADAS=5,
    GUARDIAS=["Vastago", "Skorn", "Vastago", "SkornAcechador", "RobotGuardia", "Vastago", "Skorn", "Skorn", "SkornAcechador", "SkornBruto", "Skorn"],
    EMBOSCADAS=[(1, 3, 5, 3, 2, 2, ["Skorn", "", "Skorn"]), (2, 2, 3, 6, 2, 2, ["Skorn", "SkornAcechador"])], JEFES=[])))
