# Resumen parte A

## E1 (prueba)

| vectores | mismo_autor | consultas | p5_ventana | p5_grabacion | mAP | exactitud |
| --- | --- | --- | --- | --- | --- | --- |
| birdnet | True | 96 | 0.79 | 0.781 | 0.585 | 0.885 |
| birdnet | False | 96 | 0.665 | 0.646 | 0.523 | 0.802 |
| mfcc | True | 96 | 0.403 | 0.34 | 0.234 | 0.427 |
| mfcc | False | 96 | 0.247 | 0.179 | 0.176 | 0.26 |

## E4 (prueba)

| metodo | aves | ruidos | aves_aceptadas | ruidos_rechazados | ruidos_nunca_vistos | categoria_exacta |
| --- | --- | --- | --- | --- | --- | --- |
| ESC-50 en el índice | 96 | 368 | 0.948 | 0.986 | 0.978 | 0.682 |
| BirdNET, categorías que no son aves | 96 | 368 | 1.0 | 0.625 |  |  |
| BirdNET, umbral de confianza | 96 | 368 | 0.958 | 0.962 |  |  |

- Umbral de confianza de BirdNET, elegido en validación: 0.0067.
- Ruidos que se colaron: crickets, crickets, crickets, hand_saw, dog.

## E5 (prueba)

| valores | alfa | beta | gamma | consultas | p5_antes | p5_despues | mAP_antes | mAP_despues | exactitud_antes | exactitud_despues |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| usuales | 1.0 | 0.75 | 0.15 | 96 | 0.685 | 0.806 | 0.504 | 0.598 | 0.812 | 0.917 |
| elegidos | 1.0 | 0.75 | 0.5 | 96 | 0.685 | 0.85 | 0.504 | 0.63 | 0.812 | 0.938 |
| elegidos, 20 % de marcas al revés | 1.0 | 0.75 | 0.5 | 96 | 0.685 | 0.721 | 0.504 | 0.547 | 0.812 | 0.896 |

- P@5 y mAP sin las grabaciones marcadas; exactitud con toda la colección. Marcas al revés con semilla 42.
