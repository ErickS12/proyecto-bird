# Mejoras y avances · 2 dic 2026

Resumen de lo que se escribió, midió y probó el 2 de diciembre. Los números salen de `resultados/`. No se cambió nada de `src/` ni de `app.py`.

## 1. Reporte y documentos (`docs/reporte/`)
| Archivo | Págs. | Qué es |
|---|---|---|
| `Reporte_Final_Quien_canta.docx` | 19 | El reporte, con la estructura de `ReportePractica (1).docx` y las reglas de redacción de Abarrotes (plural y pasado, palabras sencillas) |
| `Teoria_Quien_canta.docx` | 11 | Sonido, espectrograma, ventanas, MFCC, vectores, coseno, kNN, red, fusión, rechazo, Rocchio y métricas, con ejemplos numéricos |
| `Codigo_Quien_canta.docx` | 9 | Funciones clave copiadas del código, con sus líneas y por qué se hicieron así |
| `graficas.py` y `graficas/` | – | Rehacen las gráficas si cambia el código o los datos |

`Reporte_Quien_canta.docx` (avance) y la plantilla quedaron sin tocar.

**Qué se agregó al reporte:**
- **Merlin:** deja prender el micrófono y grabar, muestra el espectrograma y recomienda qué ave podría ser. Si la encuentra, pone un solo audio para verificar. El hueco: con un solo audio de referencia cuesta estar seguro y no deja marcar para volver a buscar.
- **Ventanas:** qué son, por qué de 3 s, traslape y cuántas salen.
- **Gráficas nuevas:** ventanas de una grabación real, k y w, confianza, rechazo y Rocchio. Se pusieron porque el código del sistema ya no va a cambiar.
- **Glosario** (Apéndice A) y tabla de reparto entre los dos.
- **IA:** solo se menciona donde se habla de las pruebas del código (tests), en el reporte y en el documento de código.
- La teoría larga y el código van en documentos aparte.

**Qué se corrigió del avance:**
- k = 5 no fue la mejor exactitud: k = 10 con peso acertó una grabación más. Se eligió k = 5 por ser más fácil de explicar.
- Las apps no "siempre responden un ave": en nuestras pruebas solo le pasó a Picture Bird.
- La exactitud de E5 usa toda la colección, incluidas las grabaciones marcadas.
- Son 3.5 h de audio, no 3.4.
- Bibliografía: 16 referencias numeradas por orden de aparición (el avance traía 3 y citaba hasta la [15]).

## 2. Scripts de evaluación
| Script | Qué hace | Tiempo |
|---|---|---|
| `scripts/fase3_evaluar_a.py` | E1, E4 y E5 en prueba → `resultados/` y `resumen_a.md` | unos 10 min; con `--sin-birdnet`, menos de 1 |
| `scripts/fase3_e6_celular.py` | E6 con audios propios → `resultados/e6_celular.csv` | depende de los audios |

Antes no había en git ningún script que repitiera E1, E4 y E5.

**Resultados en prueba (96 grabaciones): coinciden con las tablas 3, 5 y 6 del reporte.**

E1:

| Vectores | Mismo autor | P@5 por ventana | P@5 por grabación | mAP | Exactitud |
|---|---|---|---|---|---|
| BirdNET | Sí | 0.790 | 0.781 | 0.585 | 88.5 % |
| BirdNET | No | 0.665 | 0.646 | 0.523 | 80.2 % |
| MFCC | Sí | 0.403 | 0.340 | 0.234 | 42.7 % |
| MFCC | No | 0.247 | 0.179 | 0.176 | 26.0 % |

E4:

| Método | Aves aceptadas | Ruidos rechazados |
|---|---|---|
| ESC-50 en el índice (nuestro) | 94.8 % | 98.6 % (nunca vistos: 97.8 %) |
| BirdNET, categorías que no son aves | 100.0 % | 62.5 % |
| BirdNET, umbral de confianza (0.0067) | 95.8 % | 96.2 % |

- Categoría exacta del ruido: 68.2 %. Se colaron tres grillos, un serrucho y un perro.
- **Duda resuelta:** un primer recálculo de BirdNET no coincidía por la forma de juntar las ventanas. Categorías: se rechaza si más de la mitad de sus ventanas no son ave. Umbral: confianza promedio de las ventanas, elegido en validación.

E5:

| Valores (α, β, γ) | P@5 antes | P@5 después | mAP después | Exactitud después |
|---|---|---|---|---|
| Usuales (1, 0.75, 0.15) | 0.685 | 0.806 | 0.598 | 91.7 % |
| Elegidos (1, 0.75, 0.5) | 0.685 | 0.850 | 0.630 | 93.8 % |
| Elegidos, 20 % de marcas al revés | 0.685 | 0.721 | 0.547 | 89.6 % |

- La fila de 20 % sale igual con semilla 42; con otra semilla cambia un poco.

## 3. Tests
De 31 a **64, todos OK** (`.venv/Scripts/python.exe -m unittest discover tests`).

| Nuevo | Pruebas |
|---|---|
| `tests/test_preproceso.py` | 9 |
| `tests/test_knn.py` | 9 |
| `tests/test_rocchio.py` | 9 |
| `tests/test_evaluar_a.py` (E1, E4, E5 y E6 con datos falsos) | 6 |

## 4. Cómo correr E6
1. Crear `datos/prueba_campo/` con una carpeta por especie, con los nombres de `datos/audio/` (por ejemplo `mosquero_cardenal/`). Los ruidos van en `no_ave/`.
2. Meter al menos 10 aves en wav, mp3 u ogg.
3. `.venv\Scripts\python -u scripts/fase3_e6_celular.py`

Se probó con 3 cantos de la colección y un ladrido (4 de 4). Eso solo prueba el script; **no es un resultado de E6**.

> **Ojo:** en la laptop de B no se abre **m4a** (no hay ffmpeg) y las notas de voz de iPhone son m4a. El aviso de `app.py` todavía lo anuncia como formato válido.

## Pendiente
- **E6:** grabar los audios, correr el script y quitar del reporte la nota en cursiva.
- **Los dos:** confirmar segundos apellidos; revisar los tests nuevos antes del commit (el reporte dice que se revisaron).
- **Decidir:** quitar "m4a" del aviso de `app.py`.
- **B:** video de respaldo.
- **Sin comprobar en línea:** DOIs de ESC-50 y librosa, y la referencia de scikit-learn.
- **Merlin:** confirmar que por sonido solo pone un audio; `docs/referencias/merlin/5-ficha-sonidos.png` muestra 7 en la ficha que sale por foto.
