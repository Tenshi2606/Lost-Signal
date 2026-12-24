"""Centro, region de prueba de la ciudad (P5.2, ADR-102): en gris y sin adornos, para comprobar en GDevelop la avenida, los interiores, los portales y el rendimiento (P5.3). El Centro completo (P5.4) sale de cambiar estos datos y rehacerla.
Todo es provisional menos su idea: en la calle robots, dentro Skorn. La comisaria usa la zona Seguridad y la tarjeta del Nivel 0 hasta tener las suyas."""
from backrooms import genera
globals().update(genera(dict(
    ID="Centro", ESCENA="Mapa_Centro", NOMBRE="Centro", TEMA="Hormigon", SEMILLA=1, CELDAS=(10, 8), HUECOS=.55, LUZ=.6, OSCURAS=1, SALAS=1, AVENIDAS=[3],
    ESTILO={"Grosor": 3, "Muro": [8]}, CATEGORIA="Ciudad",
    PUERTAS={"": 1}, PUERTA_BOTIN="Metal", LLAVES={"Seguridad": ("Acceso", "Tarjeta")}, DESCRIPCION="Una avenida que no termina. Fuera te ven de lejos; dentro, no los ves venir.", PELIGRO=3, SONIDO="AmbienteHormigon", TRANSICION="Glitch",
    EN={"Nombre": "Downtown", "Descripcion": "An avenue that never ends. Outside they see you from afar; inside, you never see them coming."},
    BOTIN=[("Vestuario", 2, 2, 2, 1, 6, ["Caja", "Caja"]), ("Seguridad", 7, 5, 1, 1, 4, ["CajaArmas", "CajaArmas", "CajaRica"])],
    CAJAS=["Caja"] * 4 + ["CajaArmas"], PORTALES=[("Centro_Vuelta", "Nivel1", "Nivel1_Ciudad", "Nivel 1", 0, 7, "Tunel")], ENLACES=[("Mapa_Nivel1", "Nivel1_Ciudad", "Centro_Vuelta", 17, 17, "Ventana")],
    EXTRACCION=[("Metro", 8, 5, 0)], ENTRADAS=2, INTERIOR="Edificio",
    RUTAS={"Robots_A": (5, 3, 1)}, PATRULLAS={"Inicio": 1, "Max": 2, "Cada": 60, "Distancia": 700, "Grupos": [{"Encuentro": "Ronda_Robots", "Peso": 1, "Rutas": ["Robots_A"]}]},
    GUARDIAS=["RobotGuardia", "RobotAsalto"], EMBOSCADAS=[(1, 2, 2, 2, 2, 1, ["Skorn", "SkornAcechador"])], JEFES=[],
    AJUSTES={"RarezaMax": 4, "Vida": 1.25, "Dano": 1.3, "Excepciones": []}, EVENTOS={"Min": 1, "Max": 1, "Lista": [{"Evento": "Suministros", "Peso": 1}, {"Evento": "Pelea_Bandos", "Peso": 1}]}, SUELTO={"Tabla": "Suelto_Almacen", "Min": 5, "Max": 8},
    REPARTO={"Sectores": [3, 2], "Salidas": {"Separacion": 900, "Entrada": 500, "Rutas": 1, "Tile": 19, "Interruptor": {"Min": 500, "Max": 1300}, "Libres": {"Entrada": 900, "Separacion": 900}}, "Terminales": {"Cantidad": 1, "Separacion": 900, "Entrada": 400},
        "Interes": {"Presupuesto": 3, "Separacion": 480, "Entrada": 280, "Lista": [{"Id": "Puesto", "Peso": 4}, {"Id": "Municion", "Peso": 3}, {"Id": "Tienda", "Peso": 3}, {"Id": "Vertedero", "Peso": 2}, {"Id": "Despacho", "Peso": 1}]},
        "Cajas": {"Separacion": 260},
        "Enemigos": {"Separacion": 380, "Entrada": 520, "Relleno": .4, "Encuentros": [{"Encuentro": "Par_Robots", "Peso": 4}, {"Encuentro": "Solo_Guardia", "Peso": 4}, {"Encuentro": "Par_Skorn", "Peso": 2}]}})))
