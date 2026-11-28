# 02 · Preprocesamiento

**Responsable:** A · **Estado:** ✅ listo (28 nov 2026) · **Fechas:** 27–29 nov

## Qué hace
Corta cada audio en **ventanas de 3 s** y descarta las que son mucho más bajitas que el resto de su grabación. Se usa igual para la colección y para el audio del usuario.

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

## Limitaciones
- **RMS mide volumen, no canto.** Viento, coches o gente hablando también pasan el filtro. Solo quita ~1 de cada 4 ventanas vacías.
- **Solo ~40% de las ventanas tienen el ave con mucha confianza** según BirdNET. Especies con cantos cortos y silencios largos (carpintero, zanate, paloma) tienen muchas ventanas sin canto aunque pasen el filtro.
- **Se pierde lo que cae en la última ventana incompleta** o justo en un corte entre dos ventanas (se vio en un zanate con un llamado fuerte al final).
- `conf_birdnet` es la opinión de BirdNET, no una etiqueta hecha por una persona.

## Pendientes
- [ ] Decidir en el módulo 04 si la **colección** se limpia con `conf_birdnet` (quedarse solo con ventanas donde BirdNET oye la especie). Ojo: podría favorecer a BirdNET frente a MFCC en E1.
- [ ] Ventanas con traslape de 1.5 s (solo si sobra tiempo).
