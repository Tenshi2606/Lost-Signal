"""Bunker: demostracion del perfil laberintico y de los varios planos por mapa (pestaña Pruebas; Docs/39)."""
from plantillas import nivel
globals().update(nivel("Bunker", ID="Bunker", NOMBRE="Búnker", SEMILLA=3, CATEGORIA="Pruebas", DESDE_SANTUARIO=1, PLANOS=[33, 32], EN={"Nombre": "Bunker", "Descripcion": "They built it so nobody could get in. Or so nobody could get out.", "Categoria": "Tests"},
    EXTRACCION=[("Compuerta", 8, None, None), ("Montacargas", 7, None, None), ("Respiradero", 6, None, None, "Tardia")]))
