"""Alcantarillas: tuneles de ladrillo con un canal de agua por el medio (ESTILO Canal, backrooms.py). Mapa de prueba del generador (fase 206): se abre desde el Santuario, pestaña Pruebas.
Su caracter: pasillos estrechos y largos a media luz, pocas camaras grandes, salas de mantenimiento con puerta de metal. El agua es solo aspecto: ni frena ni hace ruido."""
from backrooms import genera
globals().update(genera(dict(
    ID="Alcantarillas", ESCENA="Mapa_Alcantarillas", NOMBRE="Alcantarillas", TEMA="Alcantarilla", SEMILLA=31, CELDAS=(13, 9), HUECOS=.3, LUZ=.5, OSCURAS=4, SALAS=5,
    PALETA={"Suelo": [96, 94, 84], "Muro": [122, 92, 74], "Zona1": [104, 104, 96], "Zona2": [58, 84, 70], "Ladrillo": 1, "Agua": 1, "Cambios": {"Ambiente": "44;52;50"}},
    ESTILO={"Grosor": 3, "Muro": [8], "Canal": 6, "Cobertura": [12], "Detalle": [20, 21, 24, 26, 27]},
    PUERTAS={"": 1}, PUERTA_BOTIN="Metal", DESCRIPCION="El agua corre siempre hacia el mismo sitio. Tú también.", PELIGRO=2, FIJA=1, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, SONIDO="AmbienteHormigon", TRANSICION="Glitch",
    EN={"Nombre": "Sewers", "Descripcion": "The water always runs to the same place. So do you.", "Categoria": "Tests"},
    BOTIN=[], CASAS={"Separacion": 3, "Cantidad": 4, "Tipos": [("Taller", 1, 1, 4, ["Caja", "Caja"]), ("Armeria", 2, 1, 4, ["Caja", "CajaArmas", "CajaRica"])]},
    CAJAS=["Caja"] * 7 + ["CajaArmas"] * 2, PORTALES=[], EXTRACCION=[("Rejilla", 8, 0, 7), ("Bomba", 7, 7, 2), ("Pozo", 6, 11, 5, "Ruidosa")], ENTRADAS=4, INTERIOR="Edificio",
    RUTAS={"Skorn_A": (5, 3, 0), "Skorn_B": (5, 3, 0)},
    PATRULLAS={"Inicio": 2, "Max": 3, "Cada": 60, "Distancia": 700, "Grupos": [{"Encuentro": "Ronda_Skorn", "Peso": 4, "Rutas": ["Skorn_A", "Skorn_B"]}, {"Encuentro": "Ronda_SkornBruto", "Peso": 1, "Rutas": ["Skorn_A", "Skorn_B"]}]},
    GUARDIAS=["Vastago", "Skorn", "SkornAcechador", "SkornBruto", "Skorn"], EMBOSCADAS=[(1, 3, 3, 5, 2, 1, ["Skorn", "SkornAcechador"])], JEFES=[],
    AJUSTES={"RarezaMax": 2, "Excepciones": []}, EVENTOS={"Min": 0, "Max": 1, "Lista": [{"Evento": "Suministros", "Peso": 1}, {"Evento": "Pelea_Bandos", "Peso": 1}]}, CLIMAS=[],
    REPARTO={"Sectores": [4, 3], "Salidas": {"Separacion": 900, "Entrada": 500, "Rutas": 2, "Tile": 19, "Interruptor": {"Min": 500, "Max": 1300}}, "Terminales": {"Cantidad": 3, "Separacion": 1100, "Entrada": 500},
        "Interes": {"Presupuesto": 5, "Separacion": 640, "Entrada": 250, "Lista": [{"Id": "Nido", "Peso": 4}, {"Id": "Banco", "Peso": 3}, {"Id": "Municion", "Peso": 2}, {"Id": "Botiquin", "Peso": 2}]},
        "Cajas": {"Separacion": 320},
        "Enemigos": {"Separacion": 400, "Entrada": 520, "Relleno": .4, "Encuentros": [{"Encuentro": "Par_Skorn", "Peso": 5}, {"Encuentro": "Solo_Bruto", "Peso": 1, "Lejos": .4}]}})))
