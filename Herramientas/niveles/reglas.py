"""Maneras de construir un sector (ADR-167, Docs/39), para usarlas por su nombre en SECTORES. Que hace cada dato: sectores.py. Un sector parecido = {"Base": "Cuartos", "HUECOS": .6}."""
MURO = {"Muro": [8], "Grosor": 1}
REGLAS = {
    # Pasillos que se tuercen, pocas vueltas y nichos donde esperar: arma corta y oido
    "Laberinto": {"HUECOS": .14, "PASOS": {"puerta": 4, "paso": 3}, "DESCENTRA": .8, "ESPACIOS": {"L4": 1, "2x1": 2}, "RELLENO": {"Recodo": 4, "Nichos": 2, "Pilastra": 3, "Esquina": 3, "Chaflan": 1, "": 3}, "LUZ": .5, "PUERTAS": {"Madera": 1, "": 6}, "BOCAS": 3},
    # Habitaciones de tamanos distintos con puertas: se registra una a una
    "Cuartos": {"HUECOS": .22, "PASOS": {"puerta": 5, "paso": 2}, "DESCENTRA": .5, "ESPACIOS": {"L": 2, "2x1": 2, "T": 1, "3x2": 1, "2x2": 1}, "RELLENO": {"Bultos": 2, "Chaflan": 2, "Pilastra": 2, "Esquina": 1, "Isla": 1, "": 4}, "PUERTAS": {"Madera": 3, "Metal": 1, "": 3}, "BOCAS": 3},
    # Salas grandes y pasos anchos con pilares: se rodea
    "Naves": {"HUECOS": .4, "PASOS": {"paso": 3, "ancho": 3, "puerta": 1}, "DESCENTRA": .4, "ESPACIOS": {"3x2": 1, "Cruz": 1, "2x2": 1, "L5": 1}, "RELLENO": {"Pilares": 4, "Bultos": 3, "Barricada": 2, "Chaflan": 1, "": 3}, "SUELO": [0, 0, 1, 2], "BOCAS": 3, "BOCA": {"paso": 2, "ancho": 2}},
    # Un claro con cobertura, rodeado de pared: el sitio de las peleas
    "Patio": {"HUECOS": .8, "PASOS": {"nada": 1}, "ESPACIOS": {"3x3": 1, "3x2": 1}, "RELLENO": {"Barricada": 3, "Parapetos": 3, "Isla": 2, "Bultos": 1, "": 3}, "ESTILO": {"Columnas": 0, "Columna": 12}, "BOCAS": 4, "BOCA": {"paso": 2, "ancho": 3}, "LINDE": MURO, "LUZ": 1},
    # Todo abierto, cruzarlo es una decision
    "Explanada": {"HUECOS": 1, "PASOS": {"nada": 1}, "RELLENO": {"Barricada": 3, "Parapetos": 3, "Bultos": 2, "Isla": 1, "": 3}, "ESTILO": {"Columnas": .15, "Columna": 12}, "BOCAS": 5, "BOCA": {"ancho": 3, "paso": 1}, "LINDE": MURO, "LUZ": 1},
    # Al aire libre: sin paredes dentro ni fuera; el limite es un lindero de arboles y rocas con muchos pasos
    "Llanura": {"HUECOS": 1, "PASOS": {"nada": 1}, "RELLENO": {"Rocas": 2, "Tapia": 1, "Arboleda": 2, "Isla": 1, "": 6}, "BOCAS": 9, "BOCA": {"nada": 3, "ancho": 1}, "LINDE": {"Grosor": 3, "Muro": [15, 15, 12], "Ruido": .35}},
    "Arboleda": {"HUECOS": .7, "PASOS": {"nada": 3, "ancho": 1}, "RELLENO": {"Arboleda": 6, "Rocas": 1, "": 4}, "ESTILO": {"Grosor": 3, "Muro": [15, 15, 15, 12], "Ruido": .5, "Suelto": .3, "Columnas": .6}, "BOCAS": 9, "BOCA": {"nada": 2, "ancho": 1}, "LINDE": {"Grosor": 3, "Muro": [15, 15, 12], "Ruido": .4}},
    "Ruinas": {"HUECOS": .9, "PASOS": {"nada": 5, "ancho": 1}, "RELLENO": {"Ruina": 4, "Tapia": 3, "Rocas": 1, "": 3}, "ESTILO": MURO | {"Columna": 12, "Columnas": .4}, "SUELO": [0, 1, 2, 4], "BOCAS": 6, "BOCA": {"nada": 2, "ancho": 2}, "LINDE": {"Muro": [8, 8, 12], "Ruido": 0}},
    # Una entrada, sin luz: no se cruza para ir a ningun sitio
    "Escondite": {"HUECOS": 0, "RELLENO": {"Esquina": 2, "Chaflan": 2}, "LUZ": 0, "PUERTAS": {"": 1}, "BOCAS": 1, "BOCA": {"puerta": 1}, "LINDE": MURO},
}
