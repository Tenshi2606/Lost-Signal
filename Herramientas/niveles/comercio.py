"""Centro comercial: mapa de prueba de la plantilla (pestaña Pruebas del Santuario)."""
from plantillas import nivel
globals().update(nivel("Comercio", ID="Comercio", NOMBRE="Centro comercial", SEMILLA=41, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, EN={"Nombre": "Shopping mall", "Descripcion": "Everything on sale and nobody at the till.", "Categoria": "Tests"},
    EXTRACCION=[("Muelle de carga", 8, None, None), ("Escalera de incendios", 7, None, None), ("Aparcamiento", 6, None, None, "Tardia")]))
