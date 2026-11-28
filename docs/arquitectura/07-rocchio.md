# 07 · Retroalimentación (Rocchio)

**Responsable:** A · **Estado:** por empezar · **Fechas:** 3–4 dic · **Experimento:** E5

## Qué hace
El usuario marca cada grabación de evidencia como "se parece" o "no se parece" y el sistema vuelve a buscar con una consulta ajustada.

## Qué queremos lograr
- `rocchio(q, relevantes, no_relevantes, a, b, g)`:
  `q' = a·q + b·promedio(relevantes) − g·promedio(no_relevantes)`
- Medir si una ronda mejora P@5 y mAP (E5).

**Listo cuando:** la función existe (unas 3 líneas de numpy) y el experimento simulado está corrido.

## Entradas y salidas
- **Entra:** vector de consulta (promedio de las ventanas del usuario) + vectores marcados.
- **Sale:** consulta nueva → se vuelve a llamar a `buscar` del módulo 04.

## Cómo
- Valores típicos de clase para empezar: a = 1, b = 0.75, g = 0.15.
- **Simulación para E5:** en lugar de un usuario real, marcar como "se parece" los vecinos de la especie correcta y como "no se parece" los demás.

## Decisiones
- Aplicar Rocchio sobre el **promedio** de las ventanas del usuario, para tener una sola consulta.

## Limitaciones
- La simulación usa las etiquetas verdaderas: es el mejor caso. Un usuario real se equivoca o no sabe qué marcar.
- Solo ayuda al kNN, no al clasificador.
- Es lo **primero que se recorta** de la página si falta tiempo (se queda en el reporte).

## Pendientes
- [ ] Elegir a, b y g en validación.
