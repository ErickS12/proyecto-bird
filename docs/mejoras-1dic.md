# Mejoras y avances · 1 dic 2026 (parte B)

Resumen de lo que se revisó, corrigió y midió el 1 de diciembre. Los números salen de `resultados/` y de mediciones hechas en la laptop de B.

## 1. Rechazo "no es un ave" con ESC-50 en la página
- **Antes:** `app.py` decía "es ave" si el coseno máximo con alguna ave era ≥ 0.5. Con esa regla no se rechazaba ningún ruido (`docs/arquitectura/06-fusion-y-rechazo.md`).
- **Ahora:** se buscan los 5 vecinos entre aves y ruidos de ESC-50 juntos (`rechazo.puntaje_ave`). Es ave si al menos la mitad de los vecinos son aves (`rechazo.UMBRAL_AVE = 0.5`).
- Si no es ave, la página dice a qué se parece: *"No parece un canto de ave. Se parece a: una sirena"*.
- "Buscar de nuevo" (Rocchio) pasa por el mismo camino, así que también rechaza ruidos. Hay un test para eso.
- **Decisión:** se mantiene ESC-50. No es un modelo aparte: son 1104 vectores ya guardados que se buscan junto con los de aves, en milisegundos. Sin ellos no hay forma de rechazar ruidos, porque BirdNET siempre encuentra "el ave más parecida".

## 2. Datos generados en la laptop de B
| Archivo | Tamaño | Cómo |
|---|---|---|
| `datos/emb_esc50.npy` | 1840 × 1024 | `scripts/fase2_embeddings_esc50.py` |
| `datos/emb_birdnet.npy` | 3872 × 1024 | `scripts/fase1_embeddings.py` (con los audios de A) |
| `datos/emb_mfcc.npy` | 3872 × 26 | el mismo script |

Los `.npy` no van a git (`.gitignore`). Se generan con los mismos audios, así que salen iguales en las dos computadoras.

> **Ojo con BirdNET:** los scripts que lo usan se corren sin pipes (`python -u script.py > log.txt 2>&1`). Con `| tail` o `| grep` el proceso se colgó 25 min sin avanzar.

## 3. Evaluación parte B (`scripts/fase3_evaluar_b.py`)
Una corrida hace todo: entrena el clasificador, elige épocas y `w` en **validación** y usa **prueba una sola vez**. Una consulta = una grabación.

- **Épocas:** 20, la mejor `val_accuracy` (0.785 por ventana). Curvas en `modelos/clasificador_curvas.png`.
- **W de la fusión:** 0.3 (90 de 96 aciertos en validación, `resultados/w_validacion.csv`). Ya está en `app.py`.
- **E2 (prueba, 96 grabaciones):**

| Método | Exactitud |
|---|---|
| kNN | 88.5 % |
| Clasificador | 93.8 % |
| Fusión (w = 0.3) | 92.7 % |
| BirdNET directo (12 especies) | 92.7 % |

  - Desacuerdo kNN vs clasificador: 8.3 %.
  - En prueba la fusión quedó una grabación debajo del clasificador solo. Se reporta así, sin cambiar `w` después de ver prueba.
  - Matriz de confusión: `resultados/e2_matriz_confusion.png`. La especie que más se confunde es la paloma huilota (6 de 8).
- **E3 (fotos):** P@5 0.929 y mAP@5 0.927. Como dice `08-fotos.md`, esto casi vuelve a medir la clasificación.
- Resumen listo para el reporte en `resultados/resumen_b.md`.

## 4. Página más rápida
| | Antes | Ahora |
|---|---|---|
| Cada identificación | 35.4 s | 0.2–1.2 s |
| Primera identificación | ~35 s | ~4 s |
| Arranque de la página | rápido | ~21 s, una sola vez |

- **Causa:** en cada consulta BirdNET arrancaba procesos nuevos de Python. En Windows cada proceso vuelve a importar el script principal (`app.py`: Gradio + Keras), y eso tardaba decenas de segundos.
- **Arreglo:**
  - `embeddings.abrir_sesion_birdnet` abre una sesión de BirdNET al iniciar la página y la reutiliza en cada consulta (`vectores_birdnet(..., sesion=...)`).
  - Al iniciar, la página hace un análisis de prueba con silencio para que la espera no le toque al primer usuario.
- Sin sesión, `vectores_birdnet` funciona igual que antes, así que los scripts de A no cambian.

## 5. Ajustes de la interfaz
- **"Buscar de nuevo con mis marcas"** ahora está en la tarjeta de cantos parecidos, debajo de las marcas, y ya no debajo de las fotos. El `gr.Button` real queda oculto (`#qc-de-nuevo`) y lo pulsa el botón de la tarjeta.
- **Aviso al marcar:** el botón marcado muestra "✓", y un texto dice *"Registrado: 1 «se parece» y 0 «no se parece». Pulsa «Buscar de nuevo con mis marcas»"*.
- **Ruidos en español:** las 46 categorías de ESC-50 se muestran traducidas (`vista.RUIDOS`): "un perro", "una sirena", "una motosierra"…
- **Texto encimado:** se quitó el contador de Gradio ("processing | 66.9s") que se encimaba sobre "Escuchando el canto…".

> Si la página se reinicia, hay que recargar la pestaña (Ctrl + Shift + R). Si no, se mezclan el CSS/JS viejos con el HTML nuevo.

## 6. Pruebas con datos reales
- Cantos de prueba: 4 de 4 correctos.
- Ruidos de ESC-50 (fold 5): 3 de 3 rechazados.
  - Ladrido → "un perro".
  - Motosierra → "una motosierra".
  - Vaca → "un estornudo": rechazada, pero con la categoría equivocada.
- Tests: `.venv/Scripts/python.exe -m unittest discover tests`, 31 OK.

## 7. Documentación alineada
- `docs/plan-diapositivas.md`: se quitó lo que quedó fuera de alcance (fusión foto + canto, par tirano, color + HOG contra CLIP, "confirmar con foto"). E1–E6 ahora coinciden con `10-evaluacion.md`.
- `docs/arquitectura/05`, `06`, `09` y `10`: marcados épocas, `w`, página y E2/E3.

## Pendiente
- **B:**
  - demo local + video de respaldo;
  - probar en celular;
  - su parte del reporte y las diapositivas.
- **A:** E1 (MFCC vs BirdNET), E4 (rechazo con ESC-50) y E5 (Rocchio).
- **Juntos:** E6, con ≥ 10 audios propios grabados con el celular.
- **Decidir:**
  - Hugging Face o demo local (recomendado local, por el tiempo);
  - si `modelos/` se queda en git.
