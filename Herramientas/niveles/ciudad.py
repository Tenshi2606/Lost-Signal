"""Plantilla de ciudad: el mismo plano que los niveles, con manzanas macizas y calles (ESTILO, backrooms.py). No esta en el juego: copiala, cambia ID, ESCENA, NOMBRE y TEMA y ponle un portal o DESDE_SANTUARIO.
Su caracter: calles largas de 5 tiles que siempre siguen, plazas, muchos edificios en los que se entra y robots."""
from backrooms import genera
globals().update(genera(dict(
    ID="Ciudad", ESCENA="Mapa_Ciudad", NOMBRE="Ciudad", TEMA="Hormigon", SEMILLA=5, CELDAS=(16, 10), HUECOS=.55, LUZ=.6, OSCURAS=3, SALAS=5,
    ESTILO={"Grosor": 3, "Muro": [8]},
    PUERTAS={"": 1}, PUERTA_BOTIN="Metal", DESCRIPCION="Calles que no llevan a las afueras, porque no hay afueras.", PELIGRO=2, FIJA=1, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "City", "Descripcion": "Streets that never reach the outskirts, because there are none."},
    BOTIN=[("Enfermeria", 1, 1, 2, 1, 6, ["Caja", "Caja"]), ("Oficinas", 6, 6, 2, 2, 4, ["Caja", "Caja", "CajaRica"]), ("Taller", 11, 2, 2, 1, 4, ["Caja", "Caja"]), ("Armeria", 13, 7, 1, 2, 6, ["CajaArmas", "CajaArmas"])],
    CAJAS=["Caja"] * 8 + ["CajaArmas"] * 2 + ["CajaRica"], PORTALES=[("Ciudad_Vuelta", "Nivel1", "Nivel1_Subida", "Nivel 1", 15, 9)],
    EXTRACCION=[("Metro", 8, 0, 9), ("Azotea", 6, 9, 0, "Ruidosa"), ("Aparcamiento", 6, 4, 4), ("Puente", 6, 14, 5, "Tardia")], ENTRADAS=4, INTERIOR="Edificio",
    RUTAS={"Robots_A": (6, 3, 1), "Robots_B": (6, 3, 1), "Skorn_A": (5, 3, 0)},
    PATRULLAS={"Inicio": 3, "Max": 5, "Cada": 50, "Distancia": 800, "Grupos": [{"Encuentro": "Ronda_Robots", "Peso": 5, "Rutas": ["Robots_A", "Robots_B"]}, {"Encuentro": "Ronda_Skorn", "Peso": 2, "Rutas": ["Skorn_A"]}]},
    GUARDIAS=["RobotGuardia", "RobotAsalto", "Skorn", "RobotEscopeta", "SkornAcechador", "RobotGuardia"], EMBOSCADAS=[(1, 3, 3, 7, 2, 1, ["RobotGuardia", "", "RobotGuardia"])], JEFES=[],
    REPARTO={"Sectores": [5, 3], "Salidas": {"Separacion": 1000, "Entrada": 600, "Rutas": 2, "Tile": 19, "Interruptor": {"Min": 500, "Max": 1300}}, "Terminales": {"Cantidad": 4, "Separacion": 1100, "Entrada": 600},
        "Interes": {"Presupuesto": 6, "Separacion": 640, "Entrada": 300, "Lista": [{"Id": "Puesto", "Peso": 4}, {"Id": "Banco", "Peso": 3}, {"Id": "Municion", "Peso": 3}, {"Id": "Botiquin", "Peso": 2}]},
        "Cajas": {"Separacion": 320},
        "Enemigos": {"Separacion": 380, "Entrada": 560, "Relleno": .55, "Encuentros": [{"Encuentro": "Par_Robots", "Peso": 5}, {"Encuentro": "Solo_Guardia", "Peso": 3}, {"Encuentro": "Par_Skorn", "Peso": 2, "Lejos": .3}]}})))
