# 07 · Retroalimentación (Rocchio)

**Responsable:** A · **Estado:** ✅ listo (28 nov 2026) · **Fechas:** 3–4 dic · **Experimento:** E5

**Notebook:** `notebooks/07_rocchio.ipynb` (fórmula con ejemplo en 2D, un ejemplo real con audio, simulación de E5, elección de b y g, usuario que se equivoca y mejora por especie).

## Qué hace
El usuario marca cada grabación de evidencia como "se parece" o "no se parece" y el sistema vuelve a buscar con una consulta ajustada.

## Qué queremos lograr
- `rocchio(q, relevantes, no_relevantes, a, b, g)`:
  `q' = a·q + b·promedio(relevantes) − g·promedio(no_relevantes)`
- Medir si una ronda mejora P@5 y mAP (E5).

**Listo cuando:** la función existe y el experimento simulado está corrido. ✅

## Entradas y salidas
- **Entra:** vector de consulta (promedio de las ventanas del usuario) + vectores marcados (promedio de las ventanas de cada grabación marcada).
- **Sale:** consulta nueva → se vuelve a llamar a `buscar` / `grabaciones_parecidas` del módulo 04.

## Cómo
Funciones en `src/rocchio.py`:
- `consulta_promedio(V)`: un solo vector para un audio (promedio de sus ventanas, normalizado).
- `rocchio(q, R, N, a, b, g)`: la fórmula; si no hay marcas de un tipo, ese término no se suma. Regresa q' normalizada.

**Simulación (E5):** el "usuario" marca como "se parece" las grabaciones de evidencia de la especie correcta y como "no se parece" las demás. Las 5 que ya escuchó no cuentan ni antes ni después (se evalúa sobre el resto de la colección).

## Decisiones
- Aplicar Rocchio sobre el **promedio** de las ventanas del usuario, para tener una sola consulta.
- **a = 1, b = 0.75, g = 0.5**, elegidos en validación. Los valores de clase (1, 0.75, 0.15) dan casi lo mismo; alejarse más de lo que "no se parece" ayuda porque los errores suelen ser de una especie parecida (zanate ↔ gorrión, mosquero ↔ paloma).

## Resultado (validación: 96 grabaciones, una ronda)

| | P@5 | mAP | Exactitud |
|---|---|---|---|
| Antes | 0.69 | 0.51 | 87.5% |
| Después (1, 0.75, 0.15) | 0.84 | 0.60 | 93.8% |
| **Después (1, 0.75, 0.5)** | **0.88** | **0.63** | **95.8%** |

- Ayuda más a las especies difíciles: zanate 0.40 → 0.75, carpintero 0.45 → 0.85 (P@5).
- Usuario que marca mal 20% de las veces: P@5 0.69 → 0.80, todavía mejora. Con 40%: la exactitud empeora (87.5% → 85.4%).

## Limitaciones
- La simulación usa las etiquetas verdaderas: es el **mejor caso**. Un usuario real se equivoca o no sabe qué marcar.
- La consulta promedio, sin Rocchio, acierta menos (87.5%) que votar con todas las ventanas (92.7%, módulo 04).
- Solo una ronda; solo ayuda al kNN, no al clasificador.
- Es lo **primero que se recorta** de la página si falta tiempo (se queda en el reporte).

## Pendientes
- [x] Elegir a, b y g en validación.
- [ ] Medir E5 con el conjunto de prueba (módulo 10).
