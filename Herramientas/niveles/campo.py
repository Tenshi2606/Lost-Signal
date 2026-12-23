"""Campo: llanura abierta sin fin con pocas casas, cada una a unas cuantas celdas de la siguiente (CASAS, backrooms.py). Mapa de prueba del generador (fase 206): se abre desde el Santuario, pestaña Pruebas.
Su caracter: no hay muros, se ve y te ven de lejos; las rocas y los arboles sueltos son la unica cobertura y el botin esta en las casas."""
from backrooms import genera
globals().update(genera(dict(
    ID="Campo", ESCENA="Mapa_Campo", NOMBRE="Campo", TEMA="Campo", SEMILLA=21, CELDAS=(16, 12), HUECOS=1, LUZ=0, OSCURAS=0, SALAS=0,
    PALETA={"Suelo": [134, 126, 70], "Muro": [150, 120, 92], "Zona1": [128, 98, 66], "Zona2": [120, 110, 96], "Exterior": 1, "Cambios": {"Ambiente": "138;134;122", "Cono": {"Color": "70;70;62"}}},
    ESTILO={"Grosor": 1, "Muro": [15, 12], "Suelto": .12, "Columna": 15, "Columnas": .1, "Abierto": 1, "Cobertura": [12, 12, 15], "Detalle": [20, 27]},
    PUERTAS={"": 1}, PUERTA_BOTIN="Madera", DESCRIPCION="Una casa, un buen trecho de hierba y otra casa igual.", PELIGRO=1, FIJA=1, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Field", "Descripcion": "A house, a long stretch of grass, and the same house again.", "Categoria": "Tests"},
    BOTIN=[], CASAS={"Separacion": 3, "Cantidad": 8, "Tipos": [("Oficinas", 2, 1, 4, ["Caja", "Caja", "CajaRica"]), ("Enfermeria", 1, 1, 6, ["Caja", "Caja"]), ("Taller", 1, 2, 4, ["Caja", "Caja"])]},
    CAJAS=["Caja"] * 3 + ["CajaArmas"] * 2, PORTALES=[], EXTRACCION=[("Molino", 8, 0, 0), ("Pozo", 7, 8, 6), ("Cruce", 6, 13, 10, "Tardia")], ENTRADAS=4, INTERIOR="Edificio",
    RUTAS={"Skorn_A": (6, 4, 0), "Robots_A": (7, 4, 0)},
    PATRULLAS={"Inicio": 2, "Max": 3, "Cada": 70, "Distancia": 900, "Grupos": [{"Encuentro": "Ronda_Robots", "Peso": 2, "Rutas": ["Robots_A"]}, {"Encuentro": "Ronda_Skorn", "Peso": 3, "Rutas": ["Skorn_A"]}]},
    GUARDIAS=["Skorn", "Vastago", "Skorn", "SkornAcechador"], EMBOSCADAS=[], JEFES=[],
    AJUSTES={"RarezaMax": 2, "Excepciones": []}, EVENTOS={"Min": 0, "Max": 1, "Lista": [{"Evento": "Suministros", "Peso": 1}, {"Evento": "Pelea_Bandos", "Peso": 1}]}, CLIMAS=[{"Clima": "", "Peso": 3}, {"Clima": "Lluvia", "Peso": 1}, {"Clima": "Niebla", "Peso": 1}],
    REPARTO={"Sectores": [4, 3], "Salidas": {"Separacion": 1200, "Entrada": 700, "Rutas": 2, "Tile": 19, "Interruptor": {"Min": 500, "Max": 1300}}, "Terminales": {"Cantidad": 3, "Separacion": 1200, "Entrada": 600},
        "Interes": {"Presupuesto": 5, "Separacion": 900, "Entrada": 400, "Lista": [{"Id": "Puesto", "Peso": 2}, {"Id": "Nido", "Peso": 3}, {"Id": "Alijo", "Peso": 3}, {"Id": "Municion", "Peso": 2}]},
        "Cajas": {"Separacion": 500},
        "Enemigos": {"Separacion": 600, "Entrada": 700, "Relleno": .5, "Encuentros": [{"Encuentro": "Par_Skorn", "Peso": 5}, {"Encuentro": "Solo_Guardia", "Peso": 2}]}})))
