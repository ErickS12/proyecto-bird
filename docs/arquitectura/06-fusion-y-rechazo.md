# 06 · Fusión y rechazo "no es un ave"

**Responsable:** B (fusión) · A (umbral de rechazo) · **Estado:** código ✅ (28 nov 2026): `src/fusion.py` (`es_ave`, `fusionar`, `resultado`, `elegir_w`, `elegir_umbral`), `tests/test_fusion.py` · `w = 0.3` elegida en validación ✅ (1 dic 2026) · **rechazo (A) ✅ (29 nov 2026):** `src/rechazo.py`, `notebooks/06_rechazo.ipynb` · **Fechas:** 3–4 dic · **Experimentos:** E2, E4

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

## Rechazo (parte A): cómo quedó

**Regla:** se meten los vectores de ESC-50 (folds 1–3, 1,104 sonidos) al mismo buscador que los cantos. Para cada ventana del usuario se buscan sus k = 5 vecinos y se cuenta:

`puntaje_ave = vecinos que son ave / todos los vecinos` → **es ave si puntaje_ave ≥ 0.5** (`UMBRAL_AVE`).

Si no es ave, `se_parece_a` da la clase de ESC-50 con más votos ("se parece a: dog").

- **Datos:** `scripts/fase2_embeddings_esc50.py` → `datos/emb_esc50.npy` (1,840 × 1024; una ventana de 3 s por audio). ESC-50 fold 4 = validación y fold 5 = prueba.
- **Para usarlo en `app.py`** (compatible con `fusion.es_ave`): `puntaje = rechazo.puntaje_ave(Q, X, XR)` y `fusion.resultado(votos, probs, W, puntaje, rechazo.UMBRAL_AVE)`, en lugar de `cos.max()` con umbral 0.5. Los votos por especie se siguen calculando solo con aves.

**Resultado (validación: 96 grabaciones de aves, 368 ruidos de ESC-50 fold 4):**

| Forma | Aves aceptadas | Ruidos rechazados |
|---|---|---|
| Umbral provisional 0.5 sobre `cos.max()` | 100% | **0%** |
| Máximo global, mejor umbral (0.72) | 74% | 81% |
| Promedio de máximos, mejor umbral (0.68) | 70% | 61% |
| **ESC-50 en el buscador** | **95.8%** | **99.5%** |

- El umbral de similitud no sirve con BirdNET: los cosenos de ruidos y aves se enciman (todo se parece "un poco", ver módulo 03). Entre las dos formas que preguntaba `app.py`, el máximo global es mejor que el promedio de máximos, pero ninguna basta.
- Ruidos **nunca vistos** (quitando su clase del índice): rechaza 98.1%. Se cuelan lluvia, tormenta, cepillo de dientes, grillos e insectos.
- Aves rechazadas (4): un carpintero que "se parece a" tocar una puerta (su tamborileo), una paloma a campanas, una tórtola a ronquidos y un carpintero con viento.
- "Se parece a": la clase exacta sale bien 68% de las veces (46 clases; al azar 2%).
- **E4 (preliminar):** 0.5% de los ruidos de ESC-50 pasan como ave.

## Decisiones
- **Rechazo con ESC-50 en el buscador, no con un umbral de similitud** (ver tabla de arriba).
- Elegir `w` y el umbral en validación corrige el error de nuestra práctica de GLCM, donde ajustamos los pesos con la misma colección que evaluamos.
- El rechazo va **antes** que la fusión: si no es un ave, no se muestran especies.

## Limitaciones
- **Aves que no están en las 12:** el sistema no las conoce. O las rechaza como "no ave" (mal) o las confunde con una de las 12. No tiene arreglo fácil; se reporta.
- ESC-50 no cubre todos los ruidos reales (gente platicando en el parque, música).
- Con pocos datos de validación, el `w` elegido puede ser inestable.
- Si kNN y clasificador se equivocan juntos (mismos vectores), la fusión mejora poco. También es un resultado válido.

## Pendientes
- [x] ¿Qué clases no-ave trae BirdNET? **11:** Dog, Engine, Environmental, Fireworks, Gun, Human non-vocal, Human vocal, Human whistle, Noise, Power tools, Siren (ver README, Fase 0).
- [x] Elegir umbral de rechazo → ESC-50 en el buscador, `UMBRAL_AVE = 0.5` (parte A).
- [x] Elegir `w` (parte B) → 0.3 (1 dic 2026, `resultados/w_validacion.csv`).
- [x] Cambiar `app.py` para usar `rechazo.puntaje_ave` y `se_parece_a` (parte B) (1 dic 2026).
- [ ] E4 con prueba (ESC-50 fold 5) y comparar con las clases no-ave de BirdNET (módulo 10).
