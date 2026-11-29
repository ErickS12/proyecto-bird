# 06 · Fusión y rechazo "no es un ave"

**Responsable:** B (fusión) · A (umbral de rechazo) · **Estado:** código ✅ (28 nov 2026): `src/fusion.py` (`es_ave`, `fusionar`, `resultado`, `elegir_w`, `elegir_umbral`), `tests/test_fusion.py` · falta elegir `w` y umbral con validación real y el rechazo por vecino ESC-50 · **Fechas:** 3–4 dic · **Experimentos:** E2, E4

## Qué hace
1. **Rechazo:** decide si el audio es un ave. Si no, dice a qué ruido se parece ("perro").
2. **Fusión:** combina los votos del kNN y las probabilidades del clasificador en una sola puntuación.

## Qué queremos lograr
- `es_ave(similitud_max, umbral)` y la etiqueta del ruido más parecido de ESC-50.
- `puntuación(especie) = w · votos_kNN + (1 − w) · prob_clasificador`.
- Mensaje de confianza: si kNN y clasificador coinciden → confianza alta; si no → "resultado dudoso, escucha la evidencia".

**Listo cuando:** `w` y el umbral están elegidos en validación y la salida tiene especie, % y la bandera de coincidencia.

## Entradas y salidas
- **Entra:** votos (04), probabilidades (05), similitud máxima y vecinos de ESC-50.
- **Sale:** especie, puntuación por especie, `es_ave`, `coinciden`.

## Cómo
- **Rechazo:** poner los vectores de ESC-50 en el mismo índice. Si el vecino más cercano es un ruido, o la similitud con las aves no pasa el umbral, el resultado es "no es un ave". Comparar con las clases no-ave que ya trae BirdNET (E4).
- **Fusión:** probar `w` de 0 a 1 en pasos de 0.1 y quedarse con el mejor en **validación, nunca en prueba**.

## Decisiones
- Elegir `w` y el umbral en validación corrige el error de nuestra práctica de GLCM, donde ajustamos los pesos con la misma colección que evaluamos.
- El rechazo va **antes** que la fusión: si no es un ave, no se muestran especies.

## Limitaciones
- **Aves que no están en las 12:** el sistema no las conoce. O las rechaza como "no ave" (mal) o las confunde con una de las 12. No tiene arreglo fácil; se reporta.
- ESC-50 no cubre todos los ruidos reales (gente platicando en el parque, música).
- Con pocos datos de validación, el `w` elegido puede ser inestable.
- Si kNN y clasificador se equivocan juntos (mismos vectores), la fusión mejora poco. También es un resultado válido.

## Pendientes
- [x] ¿Qué clases no-ave trae BirdNET? **11:** Dog, Engine, Environmental, Fireworks, Gun, Human non-vocal, Human vocal, Human whistle, Noise, Power tools, Siren (ver README, Fase 0).
- [ ] Elegir umbral y `w`.
