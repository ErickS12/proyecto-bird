# 08 · Fotos (audio → imágenes)

**Responsable:** B · **Estado:** fotos descargadas ✅ (28 nov 2026) · lógica `src/fotos.py` y prueba `tests/test_fotos.py` hechas · **Fechas:** 27–29 nov (descarga) · 3–4 dic (lógica) · **Experimento:** E3

## Qué hace
Con la puntuación por especie del módulo 06, arma la galería: más fotos de la especie más probable.

## Qué queremos lograr
- `fotos_para(puntuaciones, n=9)`: con 70% mosquero y 20% bienteveo → 7 fotos de mosquero y 2 de bienteveo.
- Cada foto con autor y licencia visibles.

**Listo cuando:** la galería sale bien para cualquier puntuación y cita a los autores.

## Entradas y salidas
- **Entra:** puntuación por especie + `datos/fotos.csv`.
- **Sale:** lista de fotos para `gr.Gallery`.

## Cómo
- Repartir las n fotos en proporción a la puntuación (redondeando).
- Solo reciben fotos las especies con ≥15% (`minimo`); las demás se muestran como texto con su %.
- Dentro de cada especie, en el orden de iNaturalist (las más votadas primero).
- **Extra si sobra tiempo:** ordenar con CLIP para mostrar primero la foto "más típica".

## Decisiones
- **La entrada es solo el audio** (lo confirmó la profesora): el usuario no sube fotos, solo las recibe.
- No hace falta CBIR: las fotos ya vienen etiquetadas por especie.

## Limitaciones
- **E3 depende casi por completo de que la especie sea la correcta.** Las fotos de grado investigación casi siempre son de la especie que dicen. Medir P@5 de las fotos es, en el fondo, medir otra vez la clasificación. Hay que decirlo así en el reporte.
- Macho, hembra y juvenil pueden verse muy distintos (el mosquero hembra no es rojo).
- Las fotos son de cualquier parte de México, no del lugar del usuario.

## Pendientes
- [x] Contar fotos CC por especie (Fase 0). **Hecho:** de sobra; se bajaron 30 por especie (`scripts/fase1_bajar_fotos.py`), 360 en total, orden `order_by=votes`.
