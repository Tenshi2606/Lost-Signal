"""Bosque: mapa de prueba de la plantilla (pestaña Pruebas del Santuario)."""
from plantillas import nivel
globals().update(nivel("Bosque", ID="Bosque", NOMBRE="Bosque", SEMILLA=11, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, EN={"Nombre": "Forest", "Descripcion": "The trees repeat themselves. So does the path.", "Categoria": "Tests"},
    EXTRACCION=[("Sendero", 8, 0, 8), ("Torre", 6, 6, 3), ("Carretera", 6, 12, 2, "Tardia")], EMBOSCADAS=[(1, 3, 4, 5, 2, 2, ["Skorn", "", "Skorn"])]))
