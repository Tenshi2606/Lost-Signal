"""Nivel 1: almacen de hormigon. Datos de backrooms.genera (alli se explica cada uno)."""
from backrooms import genera
globals().update(genera(dict(
    ID="Nivel1", ESCENA="Mapa_Nivel1", NOMBRE="Nivel 1", TEMA="Hormigon", SEMILLA=21, CELDAS=(15, 10), HUECOS=.5, LUZ=.5, SALAS=9,
    PUERTAS={"Madera": 1, "Metal": 4, "": 4}, PUERTA_BOTIN="Blindada",
    DESCRIPCION="Almacenes de hormigon a media luz. Hay mejor botin y robots armados.", PELIGRO=2, DESDE_SANTUARIO=0, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Level 1", "Descripcion": "Dim concrete warehouses. Better loot and armed robots."},
    BOTIN=[("Armeria", 12, 1, 2, 2, 4, ["CajaArmas", "CajaArmas", "Caja", "Caja"]), ("Taller", 3, 6, 3, 1, 6, ["Caja", "Caja", "Caja", "Caja"])],
    CAJAS=["Caja"] * 5 + ["CajaRica"] + ["Caja"] * 3 + ["CajaArmas"],
    PORTALES=[("Nivel1_Subida", "Nivel0", "Nivel0_Bajada", "Nivel 0", 0, 0)],
    EXTRACCION=[("Muelle", 9, 14, 9), ("Conducto", 14, 0, 9)], ENTRADAS=4,
    GUARDIAS=["RobotGuardia", "RobotEscopeta", "RobotAsalto", "SkornBruto", "SkornBruto", "SkornAcechador", "Vastago", "Skorn", "RobotGuardia", "Skorn", "SkornAcechador", "RobotGuardia"],
    EMBOSCADAS=[(1, 3, 10, 5, 2, 2, ["Skorn", "RobotGuardia", ""]), (2, 3, 7, 7, 2, 2, ["SkornAcechador", "Skorn", "SkornBruto"])], JEFES=[("SkornCapataz", .4, 8, 0)])))
