# 05 · Clasificador (transfer learning)

**Responsable:** B · **Estado:** código ✅ (28 nov 2026): `src/clasificador.py`, `scripts/fase2_entrenar_clasificador.py`, `tests/test_clasificador.py` · entrenado ✅ (1 dic 2026): 20 épocas, 93.8 % en prueba (`resultados/resumen_b.md`) · **Fechas:** 30 nov – 2 dic · **Experimento:** E2

## Qué hace
Da una **segunda opinión**: una probabilidad por especie. Usa la parte final de la CNN de la práctica (`CNN/cnnmoda.py`) encima de los vectores de BirdNET.

## Qué queremos lograr
- `clasificar(vectores)` → probabilidad por especie (suma 1).
- Comparar tres opciones en E2:
  - **A.** BirdNET directo, limitado a las 12 especies (sin entrenar).
  - **B.** Nuestra cabeza Keras sobre los vectores de BirdNET.
  - **C.** kNN + votación (módulo 04).

**Listo cuando:** el modelo entrena, guarda `modelos/clasificador.keras` y tiene sus gráficas de accuracy y loss.

## Entradas y salidas
- **Entra:** `emb_birdnet.npy` + etiquetas (`coleccion` para entrenar, `validacion` para elegir épocas).
- **Sale:** modelo entrenado y probabilidades por especie.

## Cómo
A partir de `cnnmoda.py`:
- Quitar `Conv2D` y `MaxPooling` (eso ya lo hace BirdNET).
- Entrada del tamaño del vector de BirdNET.
- `Dense(128) + LeakyReLU + Dropout + Dense(12, softmax)`.
- `compile(Adam)`, `fit` con validación, mismas gráficas.
- Para un audio con varias ventanas: promediar las probabilidades.

## Decisiones
- No entrenar una CNN desde cero: con pocos datos saldría peor que BirdNET.
- Entrena en segundos, así que se puede reentrenar cuando cambie la lista de especies.

## Limitaciones
- **Siempre elige una de las 12 especies**: no sabe decir "no es un ave". Para eso está el módulo 06.
- Con pocos datos puede sobreajustar: vigilar la curva de validación y usar Dropout.
- Usa los mismos vectores que el kNN, así que la segunda opinión no es del todo independiente.

## Pendientes
- [x] Confirmar que BirdNET incluye las 12 especies (para la opción A). **Sí, las 12** (ver README, Fase 0).
- [x] Elegir número de épocas en validación → 20 (1 dic 2026).
