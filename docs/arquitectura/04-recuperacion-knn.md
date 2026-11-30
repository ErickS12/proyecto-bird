# 04 · Recuperación kNN y votación

**Responsable:** A · **Estado:** ✅ listo (28 nov 2026) · **Fechas:** 30 nov – 2 dic · **Experimentos:** E1, E2

**Notebook:** `notebooks/04_recuperacion_knn.ipynb` (ejemplo de juguete, una consulta completa con evidencia, elección de k, matriz de confusión, E1 con P@5/mAP/curva PR y qué tan confiable es el %).

## Qué hace
Busca en la colección las **k ventanas más parecidas** al canto del usuario (similitud coseno) y **vota** por especie. Es la parte de RI y la que da la evidencia escuchable.

## Qué queremos lograr
- `buscar(Q, X, k)` → vecinos con su similitud.
- `votar(especies, sims)` → puntuación por especie entre 0 y 1.
- Un % de confianza fácil de explicar: "4 de los 5 más parecidos son mosquero cardenal → 80%".

**Listo cuando:** dada una grabación, devuelve especie, % y las grabaciones de evidencia con su autor. ✅

## Entradas y salidas
- **Entra:** vectores de las ventanas con sonido del usuario + colección (`particion = coleccion`, `con_sonido`).
- **Sale:** vecinos (índices y coseno), votos por especie y grabaciones de evidencia.

## Cómo
Funciones en `src/knn.py`:
- `cargar_coleccion(metodo)` → la colección ya normalizada (1,932 ventanas de 283 grabaciones) y una función `preparar` para dejar igual cualquier vector nuevo (MFCC se estandariza con la colección).
- `buscar(Q, X, k)`: producto punto (= coseno, porque todo está normalizado) y los k más altos. No hace falta `NearestNeighbors`: con 1,932 ventanas es instantáneo.
- `votar(...)`: junta los votos de **todas** las ventanas de la consulta y los divide entre el total.
- `grabaciones_parecidas(...)`: la evidencia por **grabación** (el coseno más alto entre sus ventanas y las de la consulta), para no mostrar 5 pedazos de la misma.

## Decisiones
- **k = 5, votación simple** (`K` y `PONDERADA` en `src/knn.py`). Con BirdNET, k de 3 a 10 da 91.7–93.8%; la diferencia entre 5 y 10 es una grabación de 96. Elegimos la más fácil de explicar. La ponderada por coseno no mejoró. k = 20 o 40 empeora.
- Se mide **por grabación** (una consulta = una grabación de validación), como lo usará la página.
- Agregar una especie nueva es solo agregar sus vectores, sin reentrenar.

## Resultado (validación: 96 grabaciones)

| | Exactitud (especie ganadora) | P@5 | mAP | P@5 sin mismo autor | mAP sin mismo autor |
|---|---|---|---|---|---|
| **BirdNET** | **92.7%** | **0.83** | **0.62** | **0.70** | **0.56** |
| MFCC | 42.7% | 0.29 | 0.22 | 0.19 | 0.18 |

- 7 errores: sobre todo zanate (3) y mosquero (2). Dos del zanate son grabaciones seguidas del mismo autor.
- **El % sirve como confianza:** con más de 80% de los votos acertó 61 de 61; entre 50 y 80%, 87%; con menos de 50%, 67%.

## Limitaciones
- **Desbalance:** la colección tiene de 117 a 214 ventanas por especie. No se vio que la especie con más ventanas "gane" de más (la matriz de confusión no muestra una columna cargada), así que no lo corregimos.
- **La evidencia puede incluir otras especies** aunque la votación acierte: la grabación más parecida no siempre es de la especie correcta.
- Depende de que haya cantos muy parecidos en la colección; con pocas grabaciones falla más.
- Grabaciones del mismo autor y lugar se parecen entre sí por el micrófono y el ambiente, no solo por el ave: P@5 baja de 0.83 a 0.70 sin ellas. Reportamos las dos.
- Todo esto es en **validación**; la medición final con prueba va en el módulo 10.

## Pendientes
- [x] Elegir k → 5.
- [x] Votación simple o ponderada → simple.
- [ ] En el reporte, presentar E1 con y sin mismo autor.
