# 02 · Preprocesamiento

**Responsable:** A · **Estado:** ✅ listo (28 nov 2026) · **Fechas:** 27–29 nov

## Qué hace
1. Corta cada audio en **ventanas de 3 s** y descarta las que son mucho más bajitas que el resto de su grabación. Se usa igual para la colección y para el audio del usuario.
2. **Separa las grabaciones** en colección, validación y prueba (60/20/20). Esto solo aplica a nuestros datos, no al audio del usuario.

## Qué queremos lograr
- Una función que reciba cualquier audio de 3 s o más y regrese solo las ventanas con sonido: `ventanas_con_sonido(y)` en `src/preproceso.py`.
- Si el audio dura menos de 3 s, regresa una lista vacía → la página debe decir "vuelve a grabar".

**Listo cuando:** `datos/ventanas.csv` existe para toda la colección. ✅

## Entradas y salidas
- **Entra:** archivo de audio (mp3 o wav).
- **Sale:** `datos/ventanas.csv`, una fila por ventana:

| Columna | Qué es |
|---|---|
| `id_ventana` | `<id_grabacion>_<número>` |
| `inicio_s` | segundo donde empieza |
| `rms_db` | energía en dB |
| `rel_db` | dB por debajo de la ventana más fuerte de su grabación (0 = la más fuerte) |
| `conf_birdnet` | confianza de BirdNET en la especie correcta (solo para analizar, ver abajo) |
| `con_sonido` | `True` si pasa el filtro |

## Cómo
1. Cargar con `librosa.load` en mono, **48 kHz** (lo que espera BirdNET), solo el **primer minuto**.
2. Cortar en ventanas de 3 s sin traslape; la última, si queda incompleta, se descarta.
3. RMS de cada ventana: `RMS = sqrt(promedio(x²))`, en dB: `20·log10(RMS)`.
4. Se queda si `rel_db ≥ −15 dB`.

Scripts: `scripts/fase1_ventanas.py` (mide) y `scripts/fase1_juez_birdnet.py` (agrega `conf_birdnet`). Notebook: `notebooks/02_preprocesamiento.ipynb`.

## Decisiones
- **Umbral relativo, no fijo:** cada grabación tiene un volumen distinto (ave cerca o lejos). Así cada grabación conserva siempre al menos su mejor ventana. Con un mínimo fijo de −60 dB, 6 grabaciones muy bajitas se quedaban sin ninguna.
- **−15 dB, elegido con datos:** usamos a BirdNET como "juez" de qué ventanas tienen el ave (`conf_birdnet ≥ 0.5`) y cuáles no (`< 0.05`). Con −15 dB se conservan ~95% de las ventanas con ave y se quitan ~25% de las vacías. Más estricto tira demasiadas buenas; más suave casi no quita nada.
- **Máximo 60 s por grabación**, para que una grabación larga no aporte muchas más ventanas que las demás.

## Resultado
3,872 ventanas → **3,351 con sonido** (~87%), entre 209 (mosquero) y 358 (tórtola) por especie.

## Separación en colección, validación y prueba

`src/particion.py` y `scripts/fase1_particion.py` · gráficas en la sección 6 de `notebooks/02_preprocesamiento.ipynb`.

| Conjunto | Para qué | Grabaciones | Ventanas con sonido |
|---|---|---|---|
| colección (60%) | Donde busca el kNN; entrena el clasificador | 283 | ~1,930 |
| validación (20%) | Ajustar k, w, umbral de rechazo, épocas | 96 (8 por especie) | ~700 |
| prueba (20%) | Solo métricas finales, una vez | 96 (8 por especie) | ~740 |

Reglas:
- **Por grabación, no por ventana:** todas las ventanas de una grabación van al mismo conjunto. Si no, el kNN se encontraría "a sí mismo" y las métricas saldrían infladas (**fuga de datos**). Comprobado: 0 grabaciones repartidas.
- **Por especie:** 8 de validación y 8 de prueba cada una; la colección tiene entre 22 y 24.
- **Prueba 100% de México:** las 11 grabaciones de Honduras y Guatemala del momoto van solo a colección.
- **Misma mezcla de fuentes** (xeno-canto / iNaturalist) en los tres conjuntos.
- **Semilla 42:** siempre sale igual.
- El conjunto de **prueba no se toca** hasta la evaluación final (módulo 10).

## Limitaciones
- **Mismos autores en colección y prueba:** 79 de las 96 grabaciones de prueba son de un autor que también tiene grabaciones en la colección (hay pocos grabadores por especie en México). Pueden parecerse por el micrófono o el lugar, no solo por el ave, así que las métricas pueden salir algo optimistas. La prueba con celular (E6) no tiene este problema.
- **RMS mide volumen, no canto.** Viento, coches o gente hablando también pasan el filtro. Solo quita ~1 de cada 4 ventanas vacías.
- **Solo ~40% de las ventanas tienen el ave con mucha confianza** según BirdNET. Especies con cantos cortos y silencios largos (carpintero, zanate, paloma) tienen muchas ventanas sin canto aunque pasen el filtro.
- **Se pierde lo que cae en la última ventana incompleta** o justo en un corte entre dos ventanas (se vio en un zanate con un llamado fuerte al final).
- `conf_birdnet` es la opinión de BirdNET, no una etiqueta hecha por una persona.

## Pendientes
- [ ] Decidir en el módulo 04 si la **colección** se limpia con `conf_birdnet` (quedarse solo con ventanas donde BirdNET oye la especie). Ojo: podría favorecer a BirdNET frente a MFCC en E1.
- [ ] Ventanas con traslape de 1.5 s (solo si sobra tiempo).
