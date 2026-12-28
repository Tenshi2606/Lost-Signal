"""Centro, la ciudad (P5.2 y fase 266, ADR-102 y 150): la plantilla Ciudad con lo suyo. Dos avenidas que dan la vuelta, manzanas y edificios de hasta tres plantas unidas por escaleras.
Sigue siendo de prueba: lo definitivo sale de cambiar estos datos y rehacerla. En la calle robots; dentro, quien se haya quedado cada planta. La comisaria usa la zona Seguridad y la tarjeta del Nivel 0 hasta tener las suyas."""
from plantillas import nivel, interes
globals().update(nivel("Ciudad", ID="Centro", NOMBRE="Centro", SEMILLA=5, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, PELIGRO=3, FIJA=1,
    DESCRIPCION="Una avenida que no termina. Fuera te ven de lejos; dentro, no sabes qué hay en la planta de arriba.",
    EN={"Nombre": "Downtown", "Descripcion": "An avenue that never ends. Outside they see you from afar; inside, you never know what is waiting upstairs."},
    LLAVES={"Seguridad": ("Acceso", "Tarjeta")}, BOTIN=[("Seguridad", 14, 6, 2, 1, 4, ["CajaArmas", "CajaArmas", "CajaRica"])],
    PORTALES=[("Centro_Vuelta", "Nivel1", "Nivel1_Ciudad", "Nivel 1", None, None, "Tunel")], ENLACES=[("Mapa_Nivel1", "Nivel1_Ciudad", "Centro_Vuelta", 17, 17, "Ventana")],
    EXTRACCION=[("Metro", 8, None, None), ("Azotea", 7, None, None), ("Aparcamiento", 6, None, None, "Tardia")],
    GUARDIAS=["RobotGuardia", "RobotAsalto", "RobotGuardia", "RobotEscopeta", "SkornAcechador", "RobotVeloz", "RobotCazador", "RobotTirador", "SkornBruto"],
    CLIMAS=[{"Clima": "", "Peso": 2}, {"Clima": "Lluvia", "Peso": 3}, {"Clima": "Niebla", "Peso": 2}, {"Clima": "Tormenta", "Peso": 1}],
    AJUSTES={"RarezaMax": 4, "Vida": 1.25, "Dano": 1.3, "Excepciones": []}, EVENTOS={"Min": 1, "Max": 2},
    REPARTO={"Pasos": {"Entrada": 900, "Salida": 700, "Separacion": 900}, "Enemigos": {"Encuentros": [{"Encuentro": "Par_Robots", "Peso": 4}, {"Encuentro": "Solo_Guardia", "Peso": 3}, {"Encuentro": "Par_Skorn", "Peso": 2}, {"Encuentro": "Solo_Veloz", "Peso": 3}, {"Encuentro": "Caza", "Peso": 2, "Lejos": .4}, {"Encuentro": "Solo_Tirador", "Peso": 2, "Lejos": .3}]}}))
