"""Bosque: el mismo plano que los niveles, pintado con arboles (ESTILO, backrooms.py). Mapa de prueba del generador (fase 206): se abre desde el Santuario, pestaña Pruebas.
Su caracter: arboles que cierran el paso, claros, casi sin puertas, cabañas sueltas y mas Skorn que robots."""
from backrooms import genera
globals().update(genera(dict(
    ID="Bosque", ESCENA="Mapa_Bosque", NOMBRE="Bosque", TEMA="Bosque", SEMILLA=11, CELDAS=(14, 10), HUECOS=.7, LUZ=0, OSCURAS=0, SALAS=8,
    PALETA={"Suelo": [70, 88, 52], "Muro": [118, 92, 66], "Zona1": [126, 98, 66], "Zona2": [104, 92, 78], "Exterior": 1, "Cambios": {"Ambiente": "92;102;112", "Cono": {"Color": "96;96;86"}}},
    ESTILO={"Grosor": 3, "Muro": [15], "Ruido": .45, "Suelto": .5, "Columna": 15, "Abierto": .25, "Cobertura": [12, 12, 15], "Detalle": [20, 26, 27]},
    PUERTAS={"": 1}, PUERTA_BOTIN="Madera", DESCRIPCION="Los árboles se repiten. El camino, también.", PELIGRO=1, FIJA=1, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Forest", "Descripcion": "The trees repeat themselves. So does the path.", "Categoria": "Tests"},
    BOTIN=[], CASAS={"Separacion": 3, "Cantidad": 4, "Tipos": [("Enfermeria", 1, 1, 6, ["Caja", "Caja"]), ("Taller", 2, 1, 4, ["Caja", "Caja", "CajaRica"])]},
    CAJAS=["Caja"] * 7 + ["CajaArmas"] * 2 + ["CajaRica"], PORTALES=[], EXTRACCION=[("Sendero", 8, 0, 8), ("Torre", 6, 6, 3), ("Carretera", 6, 12, 2, "Tardia")], ENTRADAS=4, INTERIOR="Edificio",
    RUTAS={"Skorn_A": (6, 3, 0), "Skorn_B": (6, 3, 0), "Robots_A": (6, 3, 1)},
    PATRULLAS={"Inicio": 2, "Max": 4, "Cada": 60, "Distancia": 800, "Grupos": [{"Encuentro": "Ronda_Skorn", "Peso": 6, "Rutas": ["Skorn_A", "Skorn_B"]}, {"Encuentro": "Ronda_Robots", "Peso": 1, "Rutas": ["Robots_A"]}]},
    GUARDIAS=["Vastago", "Skorn", "SkornAcechador", "Skorn", "SkornBruto"], EMBOSCADAS=[(1, 3, 4, 5, 2, 2, ["Skorn", "", "Skorn"])], JEFES=[],
    AJUSTES={"RarezaMax": 2, "Excepciones": []}, EVENTOS={"Min": 0, "Max": 1, "Lista": [{"Evento": "Suministros", "Peso": 1}, {"Evento": "Pelea_Bandos", "Peso": 1}]}, CLIMAS=[{"Clima": "", "Peso": 2}, {"Clima": "Niebla", "Peso": 2}, {"Clima": "Lluvia", "Peso": 1}],
    REPARTO={"Sectores": [4, 3], "Salidas": {"Separacion": 1000, "Entrada": 600, "Rutas": 2, "Tile": 19, "Interruptor": {"Min": 500, "Max": 1300}}, "Terminales": {"Cantidad": 4, "Separacion": 1100, "Entrada": 600},
        "Interes": {"Presupuesto": 6, "Separacion": 700, "Entrada": 300, "Lista": [{"Id": "Nido", "Peso": 5}, {"Id": "Alijo", "Peso": 3}, {"Id": "Botiquin", "Peso": 2}, {"Id": "Banco", "Peso": 2}]},
        "Cajas": {"Separacion": 380},
        "Enemigos": {"Separacion": 420, "Entrada": 560, "Relleno": .6, "Encuentros": [{"Encuentro": "Par_Skorn", "Peso": 6}, {"Encuentro": "Solo_Bruto", "Peso": 2, "Lejos": .4}]}})))
