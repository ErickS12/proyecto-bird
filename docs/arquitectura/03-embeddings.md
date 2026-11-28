# 03 · Embeddings (canto → vector)

**Responsable:** A · **Estado:** por empezar · **Fechas:** 27–29 nov · **Experimento:** E1

## Qué hace
Convierte cada ventana en un vector de números: la "huella" del canto. Dos opciones:
- **BirdNET** (principal): una CNN ya entrenada con millones de cantos.
- **MFCC** (comparación): el método de nuestra práctica.

## Qué queremos lograr
- `emb_birdnet.npy` y `emb_mfcc.npy`, con una fila por ventana en el mismo orden que `ventanas.csv`.
- Saber cuál recupera mejor (E1).

**Listo cuando:** los dos archivos existen y un kNN de prueba devuelve vecinos con sentido.

## Entradas y salidas
- **Entra:** ventanas de 3 s a 48 kHz.
- **Sale:** matriz N × D para cada método.

## Cómo
- **BirdNET:** paquete `birdnet` 1.6.0, `birdnet.load("acoustic", "2.4", "tf", library="litert")` (resuelto en Fase 0, funciona en Windows). Plan B si fallara: Google Colab, luego Perch v2.
- **MFCC:** `librosa.feature.mfcc`, promedio y desviación por coeficiente, como en la práctica.
- Normalizar cada vector (norma L2) para que el coseno funcione bien.

## Decisiones
- Usar BirdNET solo para sacar vectores; la decisión la tomamos nosotros (módulos 04–06).
- MFCC se queda como línea base, y es lo primero que se recorta si falta tiempo.

## Limitaciones
- **Posible fuga:** BirdNET muy probablemente se entrenó con grabaciones de xeno-canto, quizá algunas de las mismas que usamos. Así sus resultados pueden salir optimistas. Hay que mencionarlo en el reporte.
- El MFCC promedio pierde el orden en el tiempo (no sabe si la nota sube o baja).
- BirdNET tiene licencia CC BY-NC-SA: bien para uso escolar, hay que citarlo.

## Pendientes
- [x] Probar BirdNET (Fase 0): resuelto.
- [x] Tamaño D del vector de BirdNET: **1024** (ver README, Fase 0).
