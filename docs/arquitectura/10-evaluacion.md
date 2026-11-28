# 10 · Evaluación

**Responsable:** juntos · **Estado:** por empezar · **Fechas:** se corre cada experimento al terminar su módulo; cierre 5–6 dic

## Qué hace
Mide si el sistema funciona, con las métricas de los Labs 6–7 y siempre sobre el conjunto de **prueba**.

## Experimentos

| # | Pregunta | Métrica | Módulos |
|---|---|---|---|
| E1 | ¿BirdNET recupera mejor que MFCC? | P@5, mAP, curvas PR | 03, 04 |
| E2 | ¿Qué decide mejor: kNN, BirdNET directo, clasificador o fusión? (la página usa kNN; la fusión es solo para el reporte) | Exactitud, matriz de confusión, % de desacuerdo | 04, 05, 06 |
| E3 | ¿Las fotos son de la especie correcta? | P@5, mAP | 08 |
| E4 | ¿Confunde ruidos con aves? Umbral kNN contra clases no-ave de BirdNET | Falsos positivos | 06 |
| E5 | ¿Una ronda de Rocchio mejora? (simulado) | P@5 y mAP antes y después | 07 |
| E6 | ¿Funciona con audio de celular? | Aciertos | Todo |

## Qué queremos lograr
- Una tabla y una gráfica por experimento, listas para el reporte.
- Responder cada pregunta aunque la respuesta sea "no mejora".

## Cómo
- Reutilizar el código de los Labs 6–7: `average_precision_score`, `confusion_matrix`.
- Una consulta = una grabación de prueba. Relevante = misma especie.
- E2: comparar en validación (y luego en prueba, una vez) BirdNET directo, clasificador, kNN y fusión w·kNN+(1−w)·clf.
- E6: cada integrante (A y B) graba al menos 5 audios con su celular antes del 5 dic (se vale grabar una bocina con un canto si no hay aves); total ≥ 10. Van en `datos/prueba_campo/` con `datos/prueba_campo/prueba_campo.csv`, columnas `archivo, especie_esperada, quien, fecha, dispositivo, lugar`. Ya hay uno: el mosquero cardenal del 22 nov.

## Reglas para no hacer trampa
- `w`, el umbral, k, las épocas y los valores de Rocchio se eligen en **validación**.
- El conjunto de prueba se usa **una sola vez**, al final.
- Las ventanas de una grabación nunca se reparten entre particiones.

## Limitaciones
- Con pocas grabaciones de prueba por especie, un solo acierto o error mueve mucho los números. Reportar cuántas consultas hay en cada tabla.
- Si BirdNET se entrenó con xeno-canto, E1 y E2 pueden salir optimistas para BirdNET. E6 es la prueba más honesta.
- E3 repite en buena parte lo que mide E2 (ver módulo 08).
- E5 simulado es el mejor caso posible.

## Recortes si falta tiempo
Rocchio en la página (queda en el reporte) → MFCC (solo BirdNET). Hugging Face ya está fuera: la demo es local + video.
