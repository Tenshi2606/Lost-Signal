"""Alcantarillas: mapa de prueba de la plantilla (pestaña Pruebas del Santuario)."""
from plantillas import nivel
globals().update(nivel("Alcantarillas", ID="Alcantarillas", NOMBRE="Alcantarillas", SEMILLA=31, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, EN={"Nombre": "Sewers", "Descripcion": "The water always runs to the same place. So do you.", "Categoria": "Tests"},
    EXTRACCION=[("Rejilla", 8, 0, 7), ("Bomba", 7, 7, 2), ("Pozo", 6, 11, 5, "Ruidosa")], EMBOSCADAS=[(1, 3, 3, 5, 2, 1, ["Skorn", "SkornAcechador"])]))
