# Accesorios, armaduras, conjuntos de enemigos y filtro de tele (fases 162-163)

Nada de esto se ha probado en GDevelop: tabla de pruebas en `Docs/12`.

## 1. Filtro de tele (fase 162)
- **Causa:** en las escenas de juego el efecto `CRT` solo estaba en la capa `Pausa`, que está vacía hasta que pausas. La capa base (el mundo) no lo tenía. No era un problema de eventos, de cámara ni de actualización.
- **Arreglo:** el efecto `CRT` está también en la capa base de `Santuario`, `Mapa_Nivel0` y `Mapa_Nivel1`, y `lsOpciones` enciende y apaga los dos a la vez. El HUD (`UI_HUD`) sigue sin filtro para que se lea.
- `val/datos.py` falla si una escena jugable no lo lleva en las dos capas.
- **Rendimiento:** es una pasada más a pantalla completa. Si pesa, se apaga en Opciones.

## 2. Accesorios nuevos (complementos, huecos Acc1-3)
| Id | Calidad | Valor | Qué hace | A cambio |
|---|---|---|---|---|
| `RadarPulso` | 3 | 180 | cada 4 s pinta los enemigos a 420 px | hace ruido (240 px): también te oyen |
| `LocalizadorSalidas` | 2 | 95 | cada 8 s, rumbo y nombre de la salida más cercana, a cualquier distancia | ocupa un hueco y no dice si está abierta |
| `DetectorRecursos` | 2 | 90 | cada 5 s, cajas y materiales a 380 px | no ve enemigos |
| `InyectorEmergencia` | 3 | 150 | por debajo del 25 % repara 30 y corta las fugas | un uso; se repara en el Santuario |
| `SuelasGoma` | 1 | 55 | tus pasos suenan un 40 % menos | corres un 5 % menos |
| `Condensador` | 2 | 85 | +35 de energía máxima | se recupera un 15 % más despacio |
| `GuanteSaqueo` | 2 | 100 | registras y recoges un 50 % más rápido | recargas un 12 % más lento |
| `Decodificador` | 3 | 170 | abre puertas de llave hasta calidad 2 por 4 Componentes | 1,5 kg y mucho ruido (520 px) |

Un sensor nuevo es un objeto con `Sensor` {Busca [tipos], Alcance px (0 = sin límite), Cada s, Muestra s, Ruido px, Max, Nombre 1, Senal s}. `Senal` (solo si busca nada más que salidas) deja lo encontrado en el mapa ese tiempo. Los tipos que se pueden buscar y el dibujo del dial: `Config.Sensores`. Rescate: `Rescate` {Umbral 0-1, Repara, Quita [estados]}. Forzar puertas: `AbreLlaves` {Rareza, Coste, Ruido}.

## 3. Armaduras nuevas
| Id | Parte | Calidad | Valor | Bueno | Malo |
|---|---|---|---|---|---|
| `VisorTactico` | Cabeza | 2 | 95 | −20 % de dispersión, +10 % de alcance | −5 de integridad |
| `CascoSellado` | Cabeza | 2 | 90 | 60 % / 50 % de resistencia a fugas, +5 | energía un 10 % más lenta |
| `BrazosAsalto` | Brazos | 3 | 130 | disparas un 10 % más rápido | +20 % de dispersión |
| `PiernasCarrera` | Piernas | 3 | 130 | corres más y gastas menos | −10 de integridad |
| `PiernasBlindadas` | Piernas | 3 | 120 | +35 de integridad, 12 % menos daño | 6 % más lento |
| `ChalecoCarga` | Torso | 3 | 140 | +12 kg de carga, 20 % menos daño | protege menos que uno normal y se gasta |

**Cualquier atributo por datos:** `Items.<Id>.Mod.Stat {<Atributo>: {Suma, Mult}}`, con los mismos atributos que los módulos (`Config.Jugador.Base`). Hay dos nuevos: `Pasos` (cuánto suenas al andar) y `Saqueo` (rapidez al registrar y recoger); los dos valen 1 de base.

## 4. Conjuntos de equipo para enemigos (ADR-097)
`DatosGame.Conjuntos.<Id>` {<hueco>: ItemId} y `Enemigos.<X>.Conjuntos` [{Conjunto, Peso}] ("" = su equipo normal). Se sortea uno al prepararlo, encima de `Equipo`, y se recuerda con el mapa. Son los mismos objetos que usa el jugador: protegen igual y pueden soltarse. Hoy hay seis, repartidos entre guardia, asalto, escopeta y unidad pesada. Las armas al azar siguen en `Combate.Arma.Azar`.

## 5. Valores de balance de esta etapa
Todo son números provisionales y están en datos:

| Qué | Antes | Ahora | Dónde |
|---|---|---|---|
| Botín suelto del Nivel 0 | 11-16 | 10-14 | `Mapas.Nivel0.Suelto` |
| Botín suelto del Nivel 1 | 13-18 | 12-16 | `Mapas.Nivel1.Suelto` |
| Enemigos al empezar, Nivel 0 | 7 | ver `Docs/37` §6 | `Mapas.Nivel0.Reparto` |
| Enemigos al empezar, Nivel 1 | 8 | ver `Docs/37` §6 | `Mapas.Nivel1.Reparto` |
| Tablas de botín | sin los objetos nuevos | añadidos con peso 1 a 5 | `TablasLoot` |
| Mecánico | sin ellos | suelas 95, localizador 165, guante 175, casco sellado 150 | `Vendedores.Mecanico.Vende` |
| Recetas | — | radar, decodificador y piernas de carrera, con plano | `Recetas` |

No se ha tocado ningún arma, ningún precio anterior ni el Santuario. Fabricar cuesta al menos lo que vale el objeto.
