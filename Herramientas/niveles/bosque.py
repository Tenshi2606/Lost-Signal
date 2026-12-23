"""Plantilla de bosque: el mismo plano que los niveles, pintado con arboles (ESTILO, backrooms.py). No esta en el juego: copiala, cambia ID, ESCENA, NOMBRE y TEMA (crea antes uno verde con nuevo_tema.py) y ponle un portal o DESDE_SANTUARIO.
Su caracter: claros grandes, pocas barreras, casi sin puertas, dos edificios sueltos y mas Skorn que robots."""
from backrooms import genera
globals().update(genera(dict(
    ID="Bosque", ESCENA="Mapa_Bosque", NOMBRE="Bosque", TEMA="Hormigon", SEMILLA=11, CELDAS=(14, 9), HUECOS=.7, LUZ=.15, OSCURAS=6, SALAS=8,
    ESTILO={"Grosor": 3, "Muro": [15], "Ruido": .4, "Suelto": .35, "Columna": 15},
    PUERTAS={"": 1}, PUERTA_BOTIN="Madera", DESCRIPCION="Los árboles se repiten. El camino, también.", PELIGRO=1, FIJA=1, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Forest", "Descripcion": "The trees repeat themselves. So does the path."},
    BOTIN=[("Enfermeria", 2, 2, 1, 1, 6, ["Caja", "Caja"]), ("Taller", 9, 5, 2, 1, 4, ["Caja", "Caja", "CajaRica"])],
    CAJAS=["Caja"] * 8 + ["CajaArmas"] * 2 + ["CajaRica"], PORTALES=[("Bosque_Vuelta", "Nivel0", "Nivel0_Bajada", "Nivel 0", 13, 8)],
    EXTRACCION=[("Sendero", 8, 0, 8), ("Torre", 6, 6, 3), ("Carretera", 6, 12, 2, "Tardia")], ENTRADAS=4, INTERIOR="Edificio",
    RUTAS={"Skorn_A": (6, 3, 0), "Skorn_B": (6, 3, 0), "Robots_A": (6, 3, 1)},
    PATRULLAS={"Inicio": 2, "Max": 4, "Cada": 60, "Distancia": 800, "Grupos": [{"Encuentro": "Ronda_Skorn", "Peso": 6, "Rutas": ["Skorn_A", "Skorn_B"]}, {"Encuentro": "Ronda_Robots", "Peso": 1, "Rutas": ["Robots_A"]}]},
    GUARDIAS=["Vastago", "Skorn", "SkornAcechador", "Skorn", "SkornBruto"], EMBOSCADAS=[(1, 3, 4, 5, 2, 2, ["Skorn", "", "Skorn"])], JEFES=[],
    REPARTO={"Sectores": [4, 3], "Salidas": {"Separacion": 1000, "Entrada": 600, "Rutas": 2, "Tile": 19, "Interruptor": {"Min": 500, "Max": 1300}}, "Terminales": {"Cantidad": 4, "Separacion": 1100, "Entrada": 600},
        "Interes": {"Presupuesto": 6, "Separacion": 700, "Entrada": 300, "Lista": [{"Id": "Nido", "Peso": 5}, {"Id": "Alijo", "Peso": 3}, {"Id": "Botiquin", "Peso": 2}, {"Id": "Banco", "Peso": 2}]},
        "Cajas": {"Separacion": 380},
        "Enemigos": {"Separacion": 420, "Entrada": 560, "Relleno": .6, "Encuentros": [{"Encuentro": "Par_Skorn", "Peso": 6}, {"Encuentro": "Solo_Bruto", "Peso": 2, "Lejos": .4}]}})))
