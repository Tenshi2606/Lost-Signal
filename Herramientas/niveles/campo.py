"""Campo: mapa de prueba de la plantilla (pestaña Pruebas del Santuario)."""
from plantillas import nivel
globals().update(nivel("Campo", ID="Campo", NOMBRE="Campo", SEMILLA=21, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, EN={"Nombre": "Field", "Descripcion": "A house, a long stretch of grass, and the same house again.", "Categoria": "Tests"},
    EXTRACCION=[("Molino", 8, 0, 0), ("Pozo", 7, 8, 6), ("Cruce", 6, 13, 10, "Tardia")]))
