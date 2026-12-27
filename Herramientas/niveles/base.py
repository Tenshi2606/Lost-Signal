"""Base militar: demostracion del perfil hibrido (pestaña Pruebas; Docs/39)."""
from plantillas import nivel
globals().update(nivel("Base", ID="Base", NOMBRE="Base militar", SEMILLA=30, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, EN={"Nombre": "Military base", "Descripcion": "Half courtyard, half corridor. You are not safe in either.", "Categoria": "Tests"},
    EXTRACCION=[("Helipuerto", 8, None, None), ("Puerta sur", 7, None, None), ("Convoy", 6, None, None, "Tardia")]))
