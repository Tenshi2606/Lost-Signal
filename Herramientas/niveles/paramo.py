"""Paramo: demostracion del perfil exterior abierto (pestaña Pruebas; Docs/39)."""
from plantillas import nivel
globals().update(nivel("Paramo", ID="Paramo", NOMBRE="Páramo", SEMILLA=48, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, EN={"Nombre": "Moor", "Descripcion": "You can see everything from everywhere. That includes you.", "Categoria": "Tests"},
    EXTRACCION=[("Cruce", 8, None, None), ("Vado", 7, None, None), ("Bengala", 6, None, None, "Tardia")]))
