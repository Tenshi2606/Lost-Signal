"""Nivel 1: almacen de hormigon. Datos de backrooms.genera (alli se explica cada uno).
OJO: el mapa del juego se ha retocado despues (salidas con tipo, interruptor, salas con llave): rehacerlo con --rehacer lo perderia."""
from backrooms import genera
globals().update(genera(dict(
    ID="Nivel1", ESCENA="Mapa_Nivel1", NOMBRE="Nivel 1", FIJA=1, TEMA="Hormigon", SEMILLA=21, CELDAS=(15, 10), HUECOS=.5, LUZ=.7, OSCURAS=7, SALAS=9,
    PUERTAS={"Madera": 1, "Metal": 4, "": 4}, PUERTA_BOTIN="Blindada",
    DESCRIPCION="Almacenes de hormigón a media luz. Hay mejor botín y robots armados.", PELIGRO=2, DESDE_SANTUARIO=0, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Level 1", "Descripcion": "Dim concrete warehouses. Better loot and armed robots."},
    BOTIN=[("Armeria", 12, 1, 2, 2, 4, ["CajaArmas", "CajaArmas", "Caja", "Caja"]), ("Taller", 3, 6, 3, 1, 6, ["Caja", "Caja", "Caja", "Caja"])],
    CAJAS=["Caja"] * 5 + ["CajaRica"] + ["Caja"] * 3 + ["CajaArmas"],
    PORTALES=[("Nivel1_Subida", "Nivel0", "Nivel0_Bajada", "Nivel 0", 0, 0, "EscaleraSube")],
    EXTRACCION=[("Muelle", 9, 14, 9), ("Conducto", 14, 0, 9)], ENTRADAS=4, INTERIOR="Edificio", SALAS_CAMBIAN=(51, "Almacen"),
    RUTAS={"Skorn_A": (5, 3, 0), "Skorn_B": (5, 3, 0), "Robots_A": (6, 3, 1), "Robots_B": (6, 3, 1), "Robots_C": (6, 3, 1), "Explora_A": (12, 4, 1), "Explora_B": (10, 4, 1)},
    PATRULLAS={"Inicio": 3, "Max": 5, "Cada": 45, "Distancia": 700, "Grupos": [
        {"Encuentro": "Ronda_Robots", "Peso": 5, "Rutas": ["Robots_A", "Robots_B", "Robots_C"]}, {"Encuentro": "Ronda_Pesada", "Peso": 2, "Rutas": ["Robots_A", "Robots_B", "Robots_C"]},
        {"Encuentro": "Ronda_Skorn", "Peso": 3, "Rutas": ["Skorn_A", "Skorn_B"]}, {"Encuentro": "Ronda_SkornBruto", "Peso": 2, "Rutas": ["Skorn_A", "Skorn_B"]}, {"Encuentro": "Ronda_Explorador", "Peso": 1, "Rutas": ["Explora_A", "Explora_B"]}]},
    GUARDIAS=[("Explorador", "Explora_A"), "UnidadPesada", "RobotEscopeta", "RobotAsalto", "SkornBruto", "SkornAcechador", "Vastago", "Skorn"],
    EMBOSCADAS=[(1, 3, 10, 5, 2, 2, ["Skorn", "RobotGuardia", ""]), (2, 3, 7, 7, 2, 2, ["SkornAcechador", "Skorn", "SkornBruto"])], JEFES=[("SkornCapataz", .4, 8, 0)])))
CATEGORIA = "Pruebas"
