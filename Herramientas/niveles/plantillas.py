"""Plantillas de nivel (fase 210, ADR-113, Docs/37): todo lo que un nivel generado necesita, en un solo sitio. Un nivel nuevo es un archivo de tres lineas:
    from plantillas import nivel
    globals().update(nivel("Oficinas", ID="MiNivel", NOMBRE="Mi nivel", SEMILLA=8))
y luego  python3 Herramientas/nuevo_mapa.py proyecto.json proyecto.json Herramientas/niveles/mi_nivel.py  (con GDevelop cerrado).
Lo que se escribe en nivel(...) manda sobre la plantilla, y la plantilla sobre COMUN; los {} se mezclan, las listas se cambian enteras. Que hace cada dato: backrooms.py (el plano) y nuevo_tema.py (PALETA).
SEMILLA cambia el plano entero; CELDAS, el tamano (salidas, portales y edificios se recolocan solos). Las plantillas no son niveles del juego: val/herramientas.py crea uno de cada en una carpeta temporal y lo pasa por los validadores."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from backrooms import genera
from gd import mezclar
from reglas import REGLAS
SKORN = {"Encuentro": "Par_Skorn", "Peso": 5}; ROBOTS = {"Encuentro": "Par_Robots", "Peso": 5}; GUARDIA = {"Encuentro": "Solo_Guardia", "Peso": 2}; BRUTO = {"Encuentro": "Solo_Bruto", "Peso": 1, "Lejos": .4}
def ronda(**pesos): return [{"Encuentro": "Ronda_" + k, "Peso": v, "Rutas": ["Robots_A"] if k == "Robots" else ["Skorn_A", "Skorn_B"]} for k, v in pesos.items()]
def muebles(n, **pesos): return {"Cantidad": n, "Separacion": 190, "Lista": [{"Tipo": k, "Peso": v} for k, v in pesos.items()]}
def interes(**pesos): return [{"Id": k, "Peso": v} for k, v in pesos.items()]
M_OFICINA = muebles(16, Escritorio=4, Archivador=4, Cajonera=3, Papelera=3, Taquilla=2, Expendedora=2, ArmarioPared=2, CuadroElectrico=2, BotiquinPared=2)
M_FABRICA = muebles(12, Barril=5, CajaHerramientas=4, CuadroElectrico=4, Taquilla=2, ContenedorBasura=2, ArmarioPared=2, BotiquinPared=1)
M_TIENDA = muebles(16, Carrito=5, CajaRegistradora=4, Congelador=4, Expendedora=4, Papelera=3, Nevera=2, Taquilla=2, ArmarioPared=2, BotiquinPared=1)
M_MONTE = muebles(12, TroncoHueco=6, Petate=5, Barril=3, CajaHerramientas=2, Cajonera=1, Nevera=1, ArmarioPared=1, BotiquinPared=1)
M_CASAS = muebles(12, Barril=4, Petate=4, Buzon=4, TroncoHueco=3, CajaHerramientas=2, Congelador=1, ArmarioPared=1, BotiquinPared=1)
M_CALLE = muebles(16, ContenedorBasura=4, Buzon=3, Expendedora=3, CuadroElectrico=3, Papelera=2, Carrito=2, Taquilla=2, BotiquinPared=1)
COMUN = dict(
    CELDAS=(14, 10), HUECOS=.5, LUZ=.7, OSCURAS=3, SALAS=6, PUERTAS={"": 1}, PUERTA_BOTIN="Madera", PELIGRO=1, FIJA=1, CATEGORIA="Estratos", SONIDO="AmbienteNivel", TRANSICION="Glitch", INTERIOR="Edificio",
    BOTIN=[], CAJAS=["Caja"] * 7 + ["CajaArmas"] * 2 + ["CajaRica"], PORTALES=[], EXTRACCION=[("Salida norte", 8, None, None), ("Salida sur", 7, None, None), ("Salida vieja", 6, None, None, "Tardia")], ENTRADAS=4, EMBOSCADAS=[], JEFES=[],
    RUTAS={"Skorn_A": (5, 3, 0), "Skorn_B": (5, 3, 0), "Robots_A": (6, 3, 1)}, PATRULLAS={"Inicio": 2, "Max": 3, "Cada": 60, "Distancia": 800, "Grupos": ronda(Skorn=3, Robots=2)},
    GUARDIAS=["Vastago", "Skorn", "SkornAcechador", "RobotGuardia", "Skorn"],
    AJUSTES={"RarezaMax": 2, "Excepciones": []}, EVENTOS={"Min": 0, "Max": 1, "Lista": [{"Evento": "Suministros", "Peso": 1}, {"Evento": "Pelea_Bandos", "Peso": 1}]}, SUELTO={"Tabla": "Suelto_Pasillos", "Min": 10, "Max": 14}, CLIMAS=[],
    REPARTO={"Sectores": [4, 3], "Salidas": {"Separacion": 1000, "Entrada": 600, "Rutas": 2, "Tile": 19, "Interruptor": {"Min": 500, "Max": 1300}, "Libres": {"Entrada": 1300, "Separacion": 1200}}, "Terminales": {"Cantidad": 3, "Separacion": 1100, "Entrada": 600},
        "Interes": {"Presupuesto": 5, "Separacion": 700, "Entrada": 300, "Lista": interes(Puesto=2, Banco=3, Municion=2, Despacho=3, Comedor=3)}, "Cajas": {"Separacion": 360}, "Muebles": M_OFICINA,
        "Enemigos": {"Separacion": 420, "Entrada": 560, "Relleno": .5, "Encuentros": [SKORN, GUARDIA]}})
AIRE = dict(LUZ=0, OSCURAS=0, CLIMAS=[{"Clima": "", "Peso": 3}, {"Clima": "Lluvia", "Peso": 1}, {"Clima": "Niebla", "Peso": 1}])  # al aire libre
HIERBA = {"Suelo": [134, 126, 70], "Muro": [150, 120, 92], "Zona1": [128, 98, 66], "Zona2": [120, 110, 96], "Exterior": 1, "Camino": [122, 100, 68]}
CASA = [("Oficinas", 2, 1, 4, ["Caja", "Caja", "CajaRica"]), ("Cocina", 1, 1, 6, ["Caja", "Caja"]), ("Taller", 1, 2, 4, ["Caja", "Caja"])]
# Edificios de ciudad: (planta baja: zona, ancho, alto, suelo, cajas, [plantas altas: (zona, cajas, quien te espera)]). Cuanto mas arriba, mejor lo que hay y peor la salida.
EDIFICIOS = [("Oficinas", 3, 2, 4, ["Caja", "Caja"], [("Oficinas", ["Caja", "Caja"], ["RobotGuardia", "RobotGuardia"]), ("Armeria", ["CajaArmas", "CajaRica"], ["RobotAsalto", "RobotGuardia"])]),
    ("Cocina", 2, 2, 6, ["Caja"], [("Vestuario", ["Caja"], ["Skorn", "SkornAcechador"]), ("Vestuario", ["Caja", "CajaRica"], ["SkornBruto", "Skorn"])]),
    ("Taller", 2, 2, 4, ["Caja", "Caja"], [("Oficinas", ["Caja", "CajaArmas"], ["RobotEscopeta", "RobotGuardia"])]),
    ("Cocina", 2, 1, 6, ["Caja", "Caja"])]
GRUPOS = ["Custodia_Almacen", "Nido_Almacen", "Equipo_Terminal", "Ronda_Instalacion", "Ronda_Bichos", "Emboscada", "Escuadra_Premio", "Elite_Camara", "Tirador"]  # DatosGame.Grupos (lsReparto, pieza Grupos)
PLANTILLAS = {
    # ---------- Interiores ----------
    "Pasillos": dict(  # corredores rectos que no acaban, con cuartos a los lados
        TEMA="Pasillos", CELDAS=(15, 10), HUECOS=.25, SALAS=2, PASILLOS={"Filas": [2, 7], "Columnas": [4, 11]}, PUERTAS={"Madera": 3, "": 2}, LUZ=.9, DESCRIPCION="Un pasillo recto. Luego otro. Luego el mismo.",
        PALETA={"Suelo": [118, 110, 98], "Muro": [176, 170, 150], "Zona1": [104, 98, 118], "Zona2": [98, 116, 108], "Parpadea": .25}, ESTILO={"Grosor": 1, "Cobertura": [13, 14, 14]},
        CASAS={"Separacion": 1, "Cantidad": 4, "Tipos": [("Oficinas", 2, 1, 4, ["Caja", "Caja", "CajaRica"]), ("Cocina", 1, 1, 6, ["Caja", "Caja"])]}),
    "Oficinas": dict(  # muchos cuartos pequenos con mesas, puertas y un vestibulo en alto
        TEMA="Oficinas", HUECOS=.35, SALAS=5, TARIMAS=1, PUERTAS={"Madera": 4, "Metal": 1, "": 3}, SALAS_CAMBIAN=(20, "Oficina"), DESCRIPCION="Mesas vacías, teléfonos que no suenan.",
        PALETA={"Suelo": [104, 112, 118], "Muro": [170, 174, 168], "Zona1": [120, 104, 88], "Zona2": [96, 116, 122], "Papel": 1, "Parpadea": .12}, ESTILO={"Cobertura": [13, 13, 13, 14]},
        CASAS={"Separacion": 2, "Cantidad": 4, "Tipos": [("Oficinas", 2, 2, 4, ["Caja", "Caja", "Caja", "CajaRica"]), ("Cocina", 2, 1, 6, ["Caja", "Caja"])]}, SUELTO={"Tabla": "Suelto_Oficinas", "Min": 10, "Max": 14}),
    "Piscinas": dict(  # salas alicatadas con agua en medio
        TEMA="Piscinas", HUECOS=.6, SALAS=9, PISCINAS=8, LUZ=.8, OSCURAS=1, DESCRIPCION="Agua templada, azulejos y ningún eco que no sea tuyo.",
        PALETA={"Suelo": [168, 186, 186], "Muro": [196, 210, 206], "Zona1": [140, 168, 172], "Zona2": [64, 132, 150], "Agua": 1, "Parpadea": .06, "Cambios": {"Ambiente": "108;124;128"}},
        ESTILO={"Muro": [8], "Cobertura": [13], "Detalle": [26, 26, 24]}, CASAS={"Separacion": 2, "Cantidad": 3, "Tipos": [("Vestuario", 2, 1, 4, ["Caja", "Caja"]), ("Taller", 1, 1, 4, ["Caja", "Caja"])]}, GUARDIAS=["Vastago", "SkornAcechador", "Skorn"],
        REPARTO={"Muebles": muebles(12, Taquilla=6, Petate=3, Expendedora=3, Papelera=2, BotiquinPared=2, ArmarioPared=1)}),
    "Comercio": dict(  # galeria central, tiendas con estanterias llenas y una planta alta a la que se sube
        TEMA="Comercio", CELDAS=(16, 11), HUECOS=.75, SALAS=11, TARIMAS=3, GONDOLAS=.6, AVENIDAS=[5], LUZ=.85, OSCURAS=2, PUERTA_BOTIN="Metal", DESCRIPCION="Todo de oferta y nadie en la caja.",
        PALETA={"Suelo": [150, 146, 138], "Muro": [128, 134, 148], "Zona1": [150, 116, 84], "Zona2": [96, 124, 128], "Parpadea": .15, "Cambios": {"Ambiente": "84;84;88"}}, ESTILO={"Abierto": .35, "Columnas": .5, "Cobertura": [13, 13, 14], "Detalle": [20, 22, 22, 26, 27]},
        CASAS={"Separacion": 2, "Cantidad": 5, "Tipos": [("Cocina", 2, 1, 6, ["Caja", "Caja"]), ("Taller", 2, 1, 4, ["Caja", "Caja", "CajaRica"]), ("Armeria", 1, 1, 4, ["Caja", "CajaArmas"])]}, SUELTO={"Tabla": "Suelto_Comercio", "Min": 45, "Max": 60},
        REPARTO={"Muebles": M_TIENDA, "Interes": {"Lista": interes(Tienda=6, Comedor=4, Puesto=2, Banco=2, Municion=2)}}),
    "Alcantarillas": dict(  # tuneles con un canal por el medio
        TEMA="Alcantarilla", CELDAS=(13, 9), HUECOS=.3, LUZ=.5, OSCURAS=4, SALAS=5, PUERTA_BOTIN="Metal", PELIGRO=2, SONIDO="AmbienteAlcantarilla", DESCRIPCION="El agua corre siempre hacia el mismo sitio. Tú también.",
        PALETA={"Suelo": [96, 94, 84], "Muro": [122, 92, 74], "Zona1": [104, 104, 96], "Zona2": [58, 84, 70], "Ladrillo": 1, "Agua": 1, "Parpadea": .22, "Cambios": {"Ambiente": "44;52;50"}},
        ESTILO={"Grosor": 3, "Muro": [8], "Canal": 6, "Cobertura": [12], "Detalle": [20, 21, 24, 26, 27]}, CASAS={"Separacion": 3, "Cantidad": 4, "Tipos": [("Taller", 1, 1, 4, ["Caja", "Caja"]), ("Armeria", 2, 1, 4, ["Caja", "CajaArmas", "CajaRica"])]},
        GUARDIAS=["Vastago", "Skorn", "SkornAcechador", "SkornBruto", "Skorn"], PATRULLAS={"Distancia": 700, "Grupos": ronda(Skorn=4, SkornBruto=1)}, RUTAS={"Robots_A": None},
        REPARTO={"Salidas": {"Separacion": 900, "Entrada": 500}, "Interes": {"Separacion": 640, "Entrada": 250, "Lista": interes(Nido=4, Vertedero=4, Banco=3, Municion=2)}, "Cajas": {"Separacion": 320}, "Muebles": M_FABRICA, "Enemigos": {"Separacion": 400, "Entrada": 520, "Relleno": .4, "Encuentros": [SKORN, BRUTO]}}),
    # ---------- Al aire libre ----------
    "Bosque": dict(AIRE,  # arboles por los que se pasa: tapan la vista, no el paso; cubren las rocas
        TEMA="Bosque", HUECOS=.7, SALAS=8, DESCRIPCION="Los árboles se repiten. El camino, también.", SENDA={"Tile": 31, "Ancho": 2},
        PALETA={"Suelo": [70, 88, 52], "Muro": [118, 92, 66], "Zona1": [126, 98, 66], "Zona2": [104, 92, 78], "Exterior": 1, "Camino": [104, 86, 58], "Cambios": {"Ambiente": "92;102;112", "Cono": {"Color": "96;96;86"}}},
        ESTILO={"Grosor": 3, "Muro": [15, 15, 15, 15, 12], "Ruido": .5, "Suelto": .5, "Columna": 15, "Abierto": .25, "Cobertura": [12, 12, 15], "Detalle": [20, 26, 27], "Atraviesa": [15]},
        CASAS={"Separacion": 3, "Cantidad": 4, "Tipos": [("Cocina", 1, 1, 6, ["Caja", "Caja"]), ("Taller", 2, 1, 4, ["Caja", "Caja", "CajaRica"])]}, CLIMAS=[{"Clima": "", "Peso": 2}, {"Clima": "Niebla", "Peso": 2}, {"Clima": "Lluvia", "Peso": 1}],
        GUARDIAS=["Vastago", "Skorn", "SkornAcechador", "Skorn", "SkornBruto"], PATRULLAS={"Max": 4, "Grupos": ronda(Skorn=6, Robots=1)},
        REPARTO={"Terminales": {"Cantidad": 4}, "Interes": {"Presupuesto": 6, "Lista": interes(Nido=5, Campamento=5, Alijo=3, Banco=2)}, "Cajas": {"Separacion": 380}, "Muebles": M_MONTE, "Enemigos": {"Relleno": .6, "Encuentros": [SKORN, BRUTO]}}),
    "Campo": dict(AIRE,  # llanura de dia con pocas casas unidas por caminos
        TEMA="Campo", CELDAS=(16, 12), HUECOS=1, SALAS=0, DESCRIPCION="Una casa, un buen trecho de hierba y otra casa igual.", SENDA={"Tile": 31, "Ancho": 2}, PALETA={**HIERBA, "Dia": 1},
        ESTILO={"Grosor": 1, "Muro": [15, 12], "Suelto": .12, "Columna": 15, "Columnas": .1, "Abierto": 1, "Cobertura": [12, 12, 15], "Detalle": [20, 27], "Atraviesa": [15]}, CASAS={"Separacion": 3, "Cantidad": 8, "Tipos": CASA},
        CAJAS=["Caja"] * 3 + ["CajaArmas"] * 2, GUARDIAS=["Skorn", "Vastago", "Skorn", "SkornAcechador"], PATRULLAS={"Cada": 70, "Distancia": 900},
        REPARTO={"Salidas": {"Separacion": 1200, "Entrada": 700}, "Terminales": {"Separacion": 1200}, "Interes": {"Separacion": 900, "Entrada": 400, "Lista": interes(Puesto=2, Nido=3, Alijo=3, Municion=2, Campamento=4)}, "Cajas": {"Separacion": 500}, "Muebles": M_CASAS, "Enemigos": {"Separacion": 600, "Entrada": 700}}),
    "Carretera": dict(AIRE,  # una carretera que no se acaba, con casas y campo a los lados
        TEMA="Carretera", CELDAS=(18, 10), HUECOS=1, SALAS=0, AVENIDAS=[4], CALZADA=31, DESCRIPCION="La carretera sigue. No hay pueblo al final.", PALETA={**HIERBA, "Suelo": [120, 122, 74], "Camino": [78, 80, 84], "Dia": 1},
        ESTILO={"Grosor": 1, "Muro": [15, 12], "Suelto": .25, "Columna": 15, "Columnas": .15, "Abierto": 1, "Cobertura": [12, 15], "Detalle": [20, 27], "Atraviesa": [15]}, CASAS={"Separacion": 2, "Cantidad": 8, "Tipos": CASA}, GUARDIAS=["RobotGuardia", "Skorn", "RobotGuardia", "Vastago"],
        REPARTO={"Enemigos": {"Separacion": 600, "Entrada": 700, "Encuentros": [ROBOTS, SKORN]}, "Cajas": {"Separacion": 500}, "Muebles": M_CASAS}),
    "Ciudad": dict(AIRE,  # manzanas macizas, calles de 5, dos avenidas con calzada y edificios de hasta tres plantas en los que se entra
        TEMA="Ciudad", CELDAS=(18, 14), HUECOS=.55, SALAS=5, AVENIDAS=[3, 10], CALZADA=31, PUERTA_BOTIN="Metal", PELIGRO=2, DESCRIPCION="Calles que no llevan a las afueras, porque no hay afueras.",
        PALETA={"Suelo": [120, 120, 116], "Muro": [140, 134, 126], "Zona1": [120, 106, 90], "Zona2": [104, 116, 120], "Camino": [70, 72, 76], "Dia": 1}, ESTILO={"Grosor": 3, "Muro": [8], "Cobertura": [12], "Detalle": [20, 21, 24, 26, 27]},
        CASAS={"Separacion": 1, "Cantidad": 8, "Tipos": EDIFICIOS}, TABIQUES=.7, CAJAS=["Caja"] * 6 + ["CajaArmas"] * 2, GUARDIAS=["RobotGuardia", "RobotAsalto", "Skorn", "RobotEscopeta", "SkornAcechador", "RobotGuardia"], PATRULLAS={"Inicio": 3, "Max": 5, "Cada": 50, "Grupos": ronda(Robots=5, Skorn=2)},
        REPARTO={"Sectores": [5, 4], "PorZona": .5, "Enemigos": {"Encuentros": [ROBOTS, GUARDIA, {**SKORN, "Peso": 2, "Lejos": .3}]}, "Interes": {"Presupuesto": 7, "Lista": interes(Puesto=3, Tienda=3, Vertedero=2, Municion=2, Despacho=2)}, "Muebles": {**M_CALLE, "Cantidad": 24}}),
    # ---------- Por sectores (ADR-167, Docs/39): cada parte del mapa se construye y se juega de otra manera ----------
    "Bunker": dict(  # laberintico y cerrado: tuneles, cuartos, dos instalaciones y un solo patio
        TEMA="Bunker", PERFIL="Laberintico", CELDAS=(17, 11), MASCARA=["....xxxxx........", "....xxxxx...xxxx.", "xxxxxxxxxxxxxxxxx", "xxxxxxx..xxxxxxxx", "xxxxxx....xxxxxxx", "xxxxxx....xxxx...", "xxxxxxx..xxxxx...", "xxxxxxxxxxxxxxxxx", ".xxxxxxxxxxxxxxxx", ".xxxx...xxxxxxxxx", ".xxxx......xxxxx."],
        HUECOS=.2, SALAS=0, PUERTAS={"Madera": 1, "Metal": 2, "": 3}, PUERTA_BOTIN="Metal", LUZ=.7, OSCURAS=3, PELIGRO=2, DESCRIPCION="Lo construyeron para que nadie entrara. O para que nadie saliera.",
        PALETA={"Props": 1, "Suelo": [92, 98, 94], "Muro": [136, 142, 132], "Zona1": [112, 98, 78], "Zona2": [84, 104, 112], "Parpadea": .2, "Cambios": {"Ambiente": "62;66;66"}}, ESTILO={"Columnas": .3, "Cobertura": [13, 14]}, CAJAS=["Caja"] * 7 + ["CajaArmas"] * 2 + ["CajaRica"] * 2,
        SECTORES=[{"Id": "Acceso", "Papeles": ["Entrada"], "Parte": 22, "Reglas": "Cuartos"}, {"Id": "Tuneles", "Papeles": ["Exploracion"], "Parte": 30, "Reglas": {"Base": "Laberinto", "CORREDOR": .55, "CASAS": {"Separacion": 0, "Cantidad": 2, "Obligatorias": 1, "Tipos": ["@Mantenimiento", "@Mantenimiento"]}}}, {"Id": "Dormitorios", "Papeles": ["Saqueo", "Exploracion"], "Parte": 24, "Reglas": {"Base": "Cuartos", "CORREDOR": .25, "CASAS": {"Separacion": 0, "Cantidad": 3, "Obligatorias": 1, "Tipos": ["Dormitorio", "@Residencial", "@Medica"]}}},
            {"Id": "Maquinas", "Papeles": ["Instalacion"], "Parte": 18, "Reglas": {"Base": "Naves", "CASAS": {"Separacion": 0, "Cantidad": 2, "Obligatorias": 1, "Tipos": ["SalaMaquinas", "@Electrica"]}}}, {"Id": "Arsenal", "Papeles": ["AltoRiesgo"], "Parte": 20, "Reglas": {"Base": "Naves", "CASAS": {"Separacion": 0, "Cantidad": 2, "Obligatorias": 1, "Tipos": ["Armeria", "@Militar"]}}},
            {"Id": "Patio", "Papeles": ["Combate"], "Parte": 14, "Reglas": "Patio"}, {"Id": "Muelle", "Papeles": ["Extraccion"], "Parte": 22, "Reglas": {"Base": "Naves", "CASAS": {"Separacion": 0, "Cantidad": 2, "Obligatorias": 0, "Tipos": ["@Almacenes", "@Almacenes"]}}}, {"Id": "Cripta", "Papeles": ["Secreto"], "Celdas": 1, "Reglas": "Escondite"}],
        RUTAS={"Skorn_A": (5, 3, 1), "Skorn_B": (5, 3, 1), "Robots_A": (7, 3, 1)}, GUARDIAS=["Vastago", "RobotGuardia"], AJUSTES={"RarezaMax": 2},
        REPARTO={"Terminales": {"Cantidad": 4}, "Salidas": {"Separacion": 900}, "Interes": {"Presupuesto": 7, "Separacion": 620, "Lista": interes(Banco=3, Municion=3, Comedor=3, Despacho=2, Alijo=2, Nido=3, Botiquin=2)}, "Muebles": M_FABRICA, "Enemigos": {"Grupos": GRUPOS, "Relleno": .8, "Encuentros": [SKORN, ROBOTS, GUARDIA, BRUTO]}}),
    "Paramo": dict(AIRE,  # exterior abierto: se ve de lejos; manda el arma larga y saber de donde a donde cruzar
        TEMA="Paramo", PERFIL="Exterior", CELDAS=(18, 10), HUECOS=1, SALAS=0, DESCRIPCION="Se ve todo desde todas partes. Eso incluye verte a ti.", PALETA={"Props": 1, **HIERBA, "Suelo": [126, 122, 84], "Dia": 1}, PELIGRO=2,
        ESTILO={"Grosor": 1, "Muro": [15, 12], "Suelto": .1, "Columna": 15, "Columnas": .1, "Cobertura": [12, 15], "Detalle": [20, 27]}, CAJAS=["Caja"] * 5 + ["CajaArmas"] * 2 + ["CajaRica"],
        SECTORES=[{"Id": "Lindero", "Papeles": ["Entrada"], "Parte": 30, "Reglas": "Llanura"}, {"Id": "Bosque", "Papeles": ["Exploracion"], "Parte": 45, "Reglas": "Arboleda"}, {"Id": "Aldea", "Papeles": ["Saqueo", "AltoRiesgo"], "Parte": 40, "Reglas": {"Base": "Llanura", "CASAS": {"Separacion": 1, "Cantidad": 4, "Obligatorias": 3, "Tipos": ["Granja", "Almacen", "Refugio", "Granja"]}}},
            {"Id": "Ruinas", "Papeles": ["Combate"], "Parte": 30, "Reglas": {"Base": "Ruinas", "CASAS": {"Separacion": 1, "Cantidad": 3, "Obligatorias": 1, "Tipos": ["Derrumbe", "Refugio", "PuestoControl"]}}}, {"Id": "Colina", "Papeles": ["AltoRiesgo"], "Parte": 52, "Reglas": {"Base": "Ruinas", "BOCAS": 3, "CASAS": {"Separacion": 0, "Cantidad": 4, "Obligatorias": 2, "Tipos": ["Meseta", "Cresta", "Loma", "Torre"]}}},
            {"Id": "Camino", "Papeles": ["Extraccion"], "Parte": 40, "Reglas": "Llanura"}, {"Id": "Cueva", "Papeles": ["Secreto"], "Celdas": 1, "Reglas": "Escondite"}],
        GUARDIAS=["RobotGuardia", "Skorn"], PATRULLAS={"Cada": 70, "Distancia": 900}, AJUSTES={"RarezaMax": 2},
        REPARTO={"Salidas": {"Separacion": 1100, "Entrada": 700}, "Terminales": {"Separacion": 1100}, "Interes": {"Presupuesto": 8, "Separacion": 800, "Entrada": 400, "Lista": interes(Puesto=3, Nido=3, Alijo=2, Municion=2, Campamento=4, Vertedero=2, Banco=1)}, "Cajas": {"Separacion": 500}, "Muebles": M_CASAS, "Enemigos": {"Grupos": GRUPOS, "Separacion": 560, "Entrada": 700, "Relleno": .7, "Encuentros": [ROBOTS, SKORN, GUARDIA]}}),
    "Base": dict(  # hibrido: explanadas y patios entre edificios, oficinas y un tunel; cada sector pide otra arma
        TEMA="Base", PERFIL="Hibrido", CELDAS=(18, 12), MASCARA=["xxxxx.....xxxxxx..", "xxxxxx....xxxxxx..", "xxxxxxxxxxxxxxxx..", "xxxxxxxxxxxxxxxxxx", "..xxxxxxxxxxxxxxxx", "..xxxxxxxxxxx.xxxx", "xxxxxxxxxxxxx.xxxx", "xxxxx.xxxxxxxxxxxx", "xxxxx.xxxxxxxxxxx.", "xxxxxxxxxxxxxxxxx.", "...xxxxxxxx..xxxx.", "...xxxxxxxx..xxxx."],
        HUECOS=.45, SALAS=0, PUERTAS={"Metal": 2, "": 3}, PUERTA_BOTIN="Metal", LUZ=.75, OSCURAS=2, PELIGRO=2, DESCRIPCION="Mitad patio, mitad pasillo. En ninguna de las dos estás a salvo.",
        PALETA={"Props": 1, "Suelo": [118, 118, 110], "Muro": [140, 140, 128], "Zona1": [108, 100, 82], "Zona2": [92, 110, 118], "Parpadea": .15, "Cambios": {"Ambiente": "80;82;84"}}, ESTILO={"Columnas": .3, "Cobertura": [13, 14, 12]}, CAJAS=["Caja"] * 7 + ["CajaArmas"] * 2 + ["CajaRica"] * 2,
        SECTORES=[{"Id": "Porton", "Papeles": ["Entrada"], "Parte": 30, "Reglas": "Patio"}, {"Id": "Oficinas", "Papeles": ["Saqueo", "Exploracion"], "Parte": 32, "Reglas": {"Base": "Cuartos", "CORREDOR": .2, "CASAS": {"Separacion": 0, "Cantidad": 3, "Obligatorias": 2, "Tipos": ["@Oficinas", "@Oficinas", "@Medica"]}}}, {"Id": "Explanada", "Papeles": ["Combate"], "Parte": 34, "Reglas": "Explanada"},
            {"Id": "Galerias", "Papeles": ["Exploracion", "Saqueo"], "Parte": 26, "Reglas": {"Base": "Laberinto", "CORREDOR": .5, "CASAS": {"Separacion": 0, "Cantidad": 2, "Obligatorias": 1, "Tipos": ["@Mantenimiento", "@Almacenes"]}}}, {"Id": "Central", "Papeles": ["Instalacion"], "Parte": 24, "Reglas": {"Base": "Patio", "CASAS": {"Separacion": 1, "Cantidad": 2, "Obligatorias": 1, "Tipos": ["@Industrial", "@Electrica"]}}},
            {"Id": "Mando", "Papeles": ["AltoRiesgo"], "Parte": 26, "Reglas": {"Base": "Naves", "CASAS": {"Separacion": 0, "Cantidad": 2, "Obligatorias": 1, "Tipos": ["@Laboratorio", "@Militar"]}}}, {"Id": "Pista", "Papeles": ["Extraccion"], "Parte": 30, "Reglas": "Explanada"}, {"Id": "Almacenillo", "Papeles": ["Secreto"], "Celdas": 1, "Reglas": "Escondite"}],
        RUTAS={"Skorn_A": (5, 3, 1), "Skorn_B": (5, 3, 1), "Robots_A": (7, 3, 1)}, GUARDIAS=["RobotGuardia", "Skorn"], AJUSTES={"RarezaMax": 2},
        REPARTO={"Terminales": {"Cantidad": 4}, "Interes": {"Presupuesto": 8, "Separacion": 660, "Lista": interes(Puesto=3, Banco=2, Municion=3, Comedor=2, Despacho=2, Alijo=2, Vertedero=2, Nido=2)}, "Muebles": {**M_FABRICA, "Cantidad": 16}, "Enemigos": {"Grupos": GRUPOS, "Relleno": .8, "Encuentros": [ROBOTS, GUARDIA, SKORN]}}),
}
def reglas(r):
    """Las Reglas de un sector: el nombre de unas de REGLAS, o {"Base": nombre, lo que cambia}."""
    return REGLAS[r] if isinstance(r, str) else mezclar(REGLAS[r["Base"]] if "Base" in r else {}, {k: v for k, v in r.items() if k != "Base"})
SEMILLA = None  # la cambia quien quiera otro plano de la misma ficha (planos.py --semillas, nuevo_mapa.py con PLANOS)
def nivel(plantilla, **cambios):
    d = mezclar(mezclar(COMUN, PLANTILLAS[plantilla]), {"ESCENA": "Mapa_" + cambios["ID"], **cambios}); d["RUTAS"] = {k: v for k, v in d["RUTAS"].items() if v}
    if d.get("SECTORES"): d["SECTORES"] = [{**s, "Reglas": reglas(s["Reglas"])} for s in d["SECTORES"]]
    if SEMILLA is not None: d["SEMILLA"] = SEMILLA
    if "EN" not in d: d["EN"] = {"Nombre": d["NOMBRE"], "Descripcion": d["DESCRIPCION"]}
    return genera(d)
