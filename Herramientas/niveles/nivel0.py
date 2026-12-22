"""Nivel 0: oficinas amarillas sin fin. Datos de backrooms.genera (alli se explica cada uno)."""
from backrooms import genera
globals().update(genera(dict(
    ID="Nivel0", ESCENA="Mapa_Nivel0", NOMBRE="Nivel 0", TEMA="Amarillo", SEMILLA=7, CELDAS=(10, 7), HUECOS=.45, LUZ=.7,
    DESCRIPCION="Pasillos amarillos que se repiten. El zumbido no para nunca.", PELIGRO=1, DESDE_SANTUARIO=1, SONIDO="AmbienteNivel", TRANSICION="Glitch",
    EN={"Nombre": "Level 0", "Descripcion": "Yellow corridors, over and over. The hum never stops."},
    BOTIN=[("Enfermeria", 1, 1, 2, 1, 6, ["Caja", "Caja", "Caja"]), ("Oficinas", 6, 3, 2, 2, 4, ["Caja", "Caja", "Caja", "CajaRica"])],
    CAJAS=["Caja"] * 5 + ["CajaArmas"],
    PORTALES=[("Nivel0_Bajada", "Nivel1", "Nivel1_Subida", "Nivel 1", 9, 6)],
    EXTRACCION=[("Escalera", 7, 0, 6), ("Montacargas", 11, 9, 0)], ENTRADAS=4,
    GUARDIAS=["Skorn", "Skorn", "Skorn", "SkornAcechador", "Vastago", "RobotGuardia"],
    EMBOSCADAS=[(1, 3, 3, 4, 2, 2, ["Skorn", "", "Skorn"])], JEFES=[])))
