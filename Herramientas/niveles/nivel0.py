"""Nivel 0: oficinas amarillas sin fin. Datos de backrooms.genera (alli se explica cada uno).
OJO: el mapa del juego se ha retocado despues (salidas con tipo, interruptor, salas con llave): rehacerlo con --rehacer lo perderia."""
from backrooms import genera
globals().update(genera(dict(
    ID="Nivel0", ESCENA="Mapa_Nivel0", NOMBRE="Nivel 0", FIJA=1, TEMA="Amarillo", SEMILLA=7, CELDAS=(14, 9), HUECOS=.4, LUZ=.8, OSCURAS=5, SALAS=6,
    PUERTAS={"Madera": 4, "Metal": 1, "": 4}, PUERTA_BOTIN="Madera",
    DESCRIPCION="Pasillos amarillos que se repiten. El zumbido no para nunca.", PELIGRO=1, DESDE_SANTUARIO=1, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Level 0", "Descripcion": "Yellow corridors, over and over. The hum never stops."},
    BOTIN=[("Cocina", 1, 1, 2, 1, 6, ["Caja", "Caja", "Caja"]), ("Oficinas", 9, 5, 2, 2, 4, ["Caja", "Caja", "Caja", "CajaRica"])],
    CAJAS=["Caja"] * 9 + ["CajaArmas"] * 2,
    PORTALES=[("Nivel0_Bajada", "Nivel1", "Nivel1_Subida", "Nivel 1", 13, 8, "EscaleraBaja")],
    EXTRACCION=[("Escalera", 7, 0, 8), ("Montacargas", 11, 13, 0)], ENTRADAS=5, INTERIOR="Edificio", SALAS_CAMBIAN=(44, "Oficina"),
    RUTAS={"Skorn_A": (5, 3, 0), "Skorn_B": (5, 3, 0), "Skorn_C": (4, 3, 0), "Robots_A": (6, 3, 1), "Robots_B": (6, 3, 1), "Explora": (12, 4, 1)},
    PATRULLAS={"Inicio": 3, "Max": 4, "Cada": 50, "Distancia": 700, "Grupos": [
        {"Encuentro": "Ronda_Skorn", "Peso": 6, "Rutas": ["Skorn_A", "Skorn_B", "Skorn_C"]}, {"Encuentro": "Ronda_SkornBruto", "Peso": 1, "Rutas": ["Skorn_A", "Skorn_B"]},
        {"Encuentro": "Ronda_Robots", "Peso": 2, "Rutas": ["Robots_A", "Robots_B"]}, {"Encuentro": "Ronda_Pesada", "Peso": 1, "Rutas": ["Robots_A", "Robots_B"]}]},
    GUARDIAS=[("Explorador", "Explora"), "Vastago", "Skorn", "SkornAcechador", "RobotGuardia", "Vastago", "SkornBruto"],
    EMBOSCADAS=[(1, 3, 5, 3, 2, 2, ["Skorn", "", "Skorn"]), (2, 2, 3, 6, 2, 2, ["Skorn", "SkornAcechador"])], JEFES=[])))
CATEGORIA = "Pruebas"
