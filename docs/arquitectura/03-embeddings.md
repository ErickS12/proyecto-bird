# 03 · Embeddings (canto → vector)

**Responsable:** A · **Estado:** ✅ listo (28 nov 2026) · **Fechas:** 27–29 nov · **Experimento:** E1

**Notebook:** `notebooks/03_embeddings.ipynb` (MFCC y BirdNET paso a paso, coseno entre especies, mapa PCA y buscador de prueba).

## Qué hace
Convierte cada ventana en un vector de números: la "huella" del canto. Dos opciones:
- **BirdNET** (principal): una CNN ya entrenada con millones de cantos.
- **MFCC** (comparación): el método de nuestra práctica.

## Qué queremos lograr
- `emb_birdnet.npy` y `emb_mfcc.npy`, con una fila por ventana en el mismo orden que `ventanas.csv`.
- Saber cuál recupera mejor (E1).

**Listo cuando:** los dos archivos existen y un kNN de prueba devuelve vecinos con sentido. ✅

## Entradas y salidas
- **Entra:** ventanas de 3 s a 48 kHz (las mismas de `src/preproceso.py`).
- **Sale:**

| Archivo | Tamaño | Qué es |
|---|---|---|
| `datos/emb_birdnet.npy` | 3,872 × 1024 (~16 MB) | vector de BirdNET de cada ventana |
| `datos/emb_mfcc.npy` | 3,872 × 26 | media y desviación de 13 MFCC |

Incluyen **todas** las ventanas (también las sin sonido) para que la fila *i* sea siempre la ventana *i* de `ventanas.csv`; se filtran con `con_sonido`. Se guardan **sin normalizar**.

## Cómo
Funciones en `src/embeddings.py`; cálculo en `scripts/fase1_embeddings.py` (~10 min).
- **MFCC** (`vector_mfcc`): `librosa.feature.mfcc` con 13 coeficientes, `n_fft=2048`, `hop_length=512`; media y desviación de cada coeficiente → 26 números. Igual que la práctica.
- **BirdNET** (`vectores_birdnet`): `modelo.encode_arrays`, cada ventana como un audio aparte → 1024 números. Da lo mismo que pasarle la grabación completa (diferencia < 0.00001).
- **Antes del coseno** (se hace al buscar, módulo 04):
  - MFCC: estandarizar con `StandardScaler` ajustado **solo con la colección**.
  - Los dos: normalizar a norma 1 (`normalizar`), así el coseno es un producto punto.

## Decisiones
- Usar BirdNET solo para sacar vectores; la decisión la tomamos nosotros (módulos 04–06).
- MFCC se queda como línea base, y es lo primero que se recorta si falta tiempo.
- Guardar los vectores crudos y normalizar después, para poder probar otras formas sin recalcular.

## Resultado (buscador de prueba, validación contra colección)

| | P@5 | P@5 sin vecinos del mismo autor |
|---|---|---|
| **BirdNET** | **0.78** | **0.68** |
| MFCC | 0.36 | 0.23 |
| azar | 0.08 | 0.08 |

- BirdNET gana en las 12 especies. Más fáciles: chachalaca, gorrión, luis bienteveo (≥ 0.94). Más difíciles: zanate, mosquero, carpintero (~0.5).
- Es un adelanto de E1; la medición formal (mAP, curvas PR, conjunto de prueba) va en los módulos 04 y 10.

## Limitaciones
- **El mismo grabador infla los resultados:** si la consulta y la colección son del mismo autor (mismo día, micrófono y lugar), el buscador los junta. Quitándolos, BirdNET baja de 0.78 a 0.68. Hay que reportar los dos números.
- **Los cosenos de BirdNET nunca son negativos** (sus números son ≥ 0; ~23% valen 0). Todo se parece "un poco": promedio 0.45 entre especies distintas y 0.54 en la misma. Para ordenar vecinos funciona bien, pero importa al elegir el **umbral de rechazo** (módulo 06).
- **Posible fuga:** BirdNET muy probablemente se entrenó con grabaciones de xeno-canto, quizá algunas de las mismas que usamos. Así sus resultados pueden salir optimistas. Hay que mencionarlo en el reporte.
- El MFCC promedio pierde el orden en el tiempo (no sabe si la nota sube o baja).
- No sabemos qué significa cada uno de los 1024 números de BirdNET; solo que pone cerca cantos parecidos.
- BirdNET tiene licencia CC BY-NC-SA: bien para uso escolar, hay que citarlo.
- Los `.npy` no se suben a GitHub (`.gitignore`); cada quien los genera con el script o se comparten por Drive.

## Pendientes
- [ ] Decidir en el módulo 04 si la evaluación principal excluye vecinos del mismo autor.
