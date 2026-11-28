# 06 · Rechazo "no es un ave" y fusión (experimento E2)

**Responsable:** B (fusión) · A (umbral de rechazo) · **Estado:** por empezar · **Fechas:** 3–4 dic · **Experimentos:** E2, E4

## Qué hace
1. **Rechazo:** decide si el audio es un ave. Si no, dice a qué ruido se parece ("perro").
2. **Coincidencia:** compara el top-1 del kNN con el top-1 del clasificador (`coinciden`).
3. **Fusión (solo experimento E2, no va en la página):** combina votos y probabilidades para el reporte.

## Qué queremos lograr
- `es_ave(similitud_max, umbral)` y la etiqueta del ruido más parecido de ESC-50.
- Mensaje de confianza: si el top-1 del clasificador = top-1 del kNN → confianza alta; si no → "resultado dudoso, escucha la evidencia".
- Para E2: `puntuación(especie) = w · votos_kNN + (1 − w) · prob_clasificador`, comparada con BirdNET directo, clasificador y kNN en validación.

**Listo cuando:** el umbral está elegido en validación, la salida a la página tiene especie (kNN), puntuación kNN, `es_ave` y `coinciden`, y `w` está probado para E2.

## Entradas y salidas
- **Entra:** puntuación kNN (04), probabilidades (05), similitud máxima y vecinos de ESC-50.
- **Sale a la página:** especie kNN, puntuación kNN, `es_ave`, `coinciden`. La fusión solo produce tablas para E2.

## Cómo
- **Rechazo:** poner los vectores de ESC-50 en el mismo índice. Si el vecino más cercano es un ruido, o la similitud con las aves no pasa el umbral, el resultado es "no es un ave". Comparar con las clases no-ave que ya trae BirdNET (E4).
- **Fusión (E2):** probar `w` de 0 a 1 en pasos de 0.1 y reportar el mejor en **validación, nunca en prueba**.

## Decisiones
- Elegir `w` y el umbral en validación corrige el error de nuestra práctica de GLCM, donde ajustamos los pesos con la misma colección que evaluamos.
- El rechazo va **antes que todo**: si no es un ave, no se muestran especies.
- **El kNN decide**; la fusión no cambia lo que ve el usuario.

## Limitaciones
- **Aves que no están en las 12:** el sistema no las conoce. O las rechaza como "no ave" (mal) o las confunde con una de las 12. No tiene arreglo fácil; se reporta.
- ESC-50 no cubre todos los ruidos reales (gente platicando en el parque, música).
- Con pocos datos de validación, el `w` elegido puede ser inestable.
- Si kNN y clasificador se equivocan juntos (mismos vectores), la fusión mejora poco. También es un resultado válido para el reporte.

## Pendientes
- [ ] ¿Qué clases no-ave trae BirdNET?
- [ ] Elegir umbral (y `w` para E2).
