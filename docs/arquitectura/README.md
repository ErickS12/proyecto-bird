# ¿Quién canta? — Arquitectura

Documento guía del proyecto. Integra la propuesta v2; la propuesta entregada está en `docs/Propuesta de proyecto final.pdf`. Aquí se define qué piezas hay, qué recibe y entrega cada una, y qué queremos lograr. Cada módulo tiene su propio documento en esta carpeta, que se va llenando conforme avanzamos.

Última actualización: 28 nov 2026.

## 1. Qué queremos conseguir

**Objetivo:** que alguien grabe el canto de un ave y el sistema le diga **qué especie es**, le muestre **fotos** de ella, un **% de confianza** y los **cantos parecidos** que usó como evidencia. Si no es un ave, que lo diga ("se parece a: perro").

**Preguntas que queremos responder** (se miden en `10-evaluacion.md`):

| # | Pregunta |
|---|---|
| E1 | ¿Los vectores de BirdNET recuperan mejor que MFCC? |
| E2 | ¿Qué decide mejor la especie: kNN, BirdNET directo, nuestro clasificador o la fusión? |
| E3 | ¿Las fotos que mostramos son de la especie correcta? |
| E4 | ¿Cuántos ruidos confunde con aves? |
| E5 | ¿Una ronda de Rocchio mejora el resultado? |
| E6 | ¿Funciona con audio grabado con el celular? |

**Principio:** si ya existe, se usa. Solo programamos lo que une las piezas y lo que pide el curso: coseno, votación, Rocchio y métricas.

## 2. Flujo general

```
            ┌──────────────┐
 audio ───▶ │ 02 Preproc.  │  ventanas de 3 s, quita silencios (RMS)
            └──────┬───────┘
                   ▼
            ┌──────────────┐
            │ 03 Embeddings│  BirdNET (principal) · MFCC (comparación)
            └──────┬───────┘
          ┌────────┴─────────┐
          ▼                  ▼
 ┌────────────────┐  ┌────────────────┐
 │ 04 kNN + votos │  │ 05 Clasificador│  segunda opinión: solo la bandera "coinciden"
 └───────┬────────┘  └───────┬────────┘
         └────────┬──────────┘
                  ▼
         ┌──────────────────┐
         │ 06 Rechazo (+    │  ¿es ave? → especie y % del kNN + coinciden
         │ fusión: solo E2) │  no → "se parece a: perro"
         └────────┬─────────┘
          ┌───────┴────────┐
          ▼                ▼
   ┌────────────┐   ┌────────────┐
   │ 08 Fotos   │   │ 07 Rocchio │  "se parece / no se parece" → nueva búsqueda
   └─────┬──────┘   └─────┬──────┘
         └───────┬────────┘
                 ▼
          ┌────────────┐
          │ 09 Página  │  Gradio
          └────────────┘

 01 Datos alimenta a todos · 10 Evaluación mide a todos
```

## 3. Módulos

| # | Módulo | Responsable | Entra | Sale | Experimento |
|---|---|---|---|---|---|
| 01 | [Datos](01-datos.md) | A cantos · B fotos y ESC-50 | APIs y ESC-50 | Archivos + `metadatos.csv` | — |
| 02 | [Preprocesamiento](02-preprocesamiento.md) | A | Audio | Ventanas de 3 s con sonido + separación en colección / validación / prueba | — |
| 03 | [Embeddings](03-embeddings.md) | A | Ventanas | Un vector por ventana (BirdNET y MFCC) | E1 |
| 04 | [Recuperación kNN](04-recuperacion-knn.md) | A | Vectores de las ventanas | Vecinos + puntuación por especie (decide la especie) | E1, E2 |
| 05 | [Clasificador](05-clasificador.md) | B | Vectores | Probabilidad por especie (segunda opinión) | E2 |
| 06 | [Fusión y rechazo](06-fusion-y-rechazo.md) | B fusión (solo E2) · A umbral | Puntuación kNN + probabilidades + similitud máxima | Especie kNN, %, `es_ave`, `coinciden` (la fusión solo va a E2/reporte) | E2, E4 |
| 07 | [Rocchio](07-rocchio.md) | A | Consulta + marcas del usuario | Consulta nueva | E5 |
| 08 | [Fotos](08-fotos.md) | B | Puntuación del kNN (después del rechazo) | Galería de fotos | E3 |
| 09 | [Página](09-pagina.md) | B | Audio del usuario | Resultado en pantalla | — |
| 10 | [Evaluación](10-evaluacion.md) | Juntos | Conjunto de prueba | Tablas y gráficas | E1–E6 |

## 4. Cómo se pasan los datos entre módulos

Acordar estos formatos evita que el código de A y el de B choquen.

| Archivo | Lo crea | Contenido |
|---|---|---|
| `datos/metadatos.csv` | 01 (la columna `particion` la llena el 02) | `id_grabacion, especie, cientifico, fuente, calidad, duracion_s, pais, lugar, autor, licencia, url, otras_especies, archivo, particion` |
| `datos/ventanas.csv` | 02 | `id_ventana, id_grabacion, especie, inicio_s, rms_db, rel_db, conf_birdnet, con_sonido, particion` |
| `datos/emb_birdnet.npy` | 03 | Matriz N × D; la fila *i* es la ventana *i* de `ventanas.csv` |
| `datos/emb_mfcc.npy` | 03 | Igual, con MFCC |
| `modelos/clasificador.keras` | 05 | La cabeza densa entrenada |
| `datos/fotos.csv` | 08 | `especie, archivo, autor, licencia, url` |

`particion` vale `coleccion`, `validacion` o `prueba` (60/20/20) y se asigna **por grabación**, nunca por ventana.

Funciones que cada módulo expone (nombres sugeridos):

```python
ventanas(audio, sr) -> list[np.ndarray]                      # 02
embedding(ventana) -> np.ndarray                             # 03
buscar(q, k) -> list[tuple[id_ventana, similitud]]           # 04
votar(vecinos) -> dict[especie, float]                       # 04
clasificar(vectores) -> dict[especie, float]                 # 05
fusionar(votos, probs, w) -> dict[especie, float]            # 06 (solo experimento E2)
es_ave(similitud_max, umbral) -> bool                        # 06
rocchio(q, relevantes, no_relevantes, a, b, g) -> np.ndarray # 07
fotos_para(puntuaciones, n) -> list[foto]                    # 08
```

## 5. Estructura propuesta del repo

```
datos/            # no se sube a GitHub (pesado); solo metadatos.csv
modelos/
src/
  datos.py            # 01
  preproceso.py       # 02
  embeddings.py       # 03
  knn.py              # 04
  clasificador.py     # 05
  fusion.py           # 06
  rocchio.py          # 07
  fotos.py            # 08
app.py                # 09 (Gradio)
notebooks/
  evaluacion.ipynb    # 10
docs/arquitectura/
```

## 6. Limitaciones generales

- **Pocas especies:** 12 de más de 1100 en México. Un ave fuera de la lista se va a confundir con alguna de las 12 o se va a rechazar como "no ave".
- **Pocos datos:** con unas 30 grabaciones por especie, las métricas van a variar mucho. Hay que reportar cuántos ejemplos hay en cada prueba.
- **Etiquetas por grabación, no por ventana:** una ventana puede tener otra ave o puro ruido y aun así llevar la etiqueta de la grabación.
- **BirdNET probablemente se entrenó con grabaciones de xeno-canto.** Si probamos con xeno-canto, BirdNET puede verse mejor de lo que es. La prueba con celular (E6) es la más honesta.
- **kNN y clasificador usan los mismos vectores**, así que tienden a equivocarse en lo mismo.
- **Celular contra xeno-canto:** las grabaciones de referencia son de buena calidad; las del usuario tienen viento, gente y otros sonidos.

## 7. Fuera del proyecto

Hugging Face (la demo es Gradio local en la laptop + video de respaldo) · fusión kNN + clasificador en la página (queda como experimento E2) · subir una foto y fusionarla con el audio · el par tirano cuír contra tirano tropical · color + HOG contra CLIP · CNN desde cero · búsqueda audio → imagen con ImageBind · alerta de motosierra y línea de tiempo · app móvil.

## 8. Cómo preparar tu computadora

Lo que **no** está en GitHub (es pesado o es privado) y cada quien crea en su máquina: el entorno `.venv`, la llave de xeno-canto (`.env`) y los audios.

**1. Traer lo último del repo**

```powershell
cd proyecto-bird
git pull
```

**2. Crear el entorno e instalar las librerías** (una sola vez; ocupa ~870 MB)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install birdnet librosa scikit-learn matplotlib ipykernel
```

Necesita Python 3.11 o más nuevo. La primera vez que se usa BirdNET descarga su modelo (~77 MB) desde Zenodo; si tu internet está lento, puede tardar o fallar, y basta con volver a intentar.

**3. Poner tu llave de xeno-canto**

1. Crea una cuenta en xeno-canto.org y verifica tu correo.
2. En xeno-canto.org/account copia tu **API key**.
3. Guárdala en el archivo `.env` (te la pide sin mostrarla; **no la compartas ni la subas**):

```powershell
Set-Content -Path ".env" -Value ("XC_KEY=" + (Read-Host "Pega tu llave de xeno-canto")) -Encoding utf8
```

**4. Bajar los 5 cantos de prueba**

```powershell
.venv\Scripts\python scripts/fase0_bajar_aves.py
```

**5. Abrir el notebook**

Abre la carpeta `proyecto-bird` en VS Code, entra a `notebooks/fase0_birdnet.ipynb`, en **Select Kernel** elige `.venv` y dale **Run All**.

> En scripts que usan BirdNET hay que poner el código dentro de `if __name__ == "__main__":`, porque la librería abre varios procesos y en Windows truena sin eso. En los notebooks no hace falta.

## 9. Fase 0: ¿es viable el proyecto?

**Propósito:** antes de construir los módulos, comprobar que el proyecto **se puede hacer**. Si algo fundamental fallara (no hay datos, BirdNET no corre o no conoce nuestras especies), era mejor saberlo al principio y cambiar el plan. Esta fase no construye ningún módulo; junta la evidencia que **justifica** seguir adelante.

**Veredicto: sí es viable ✅.** Hay datos suficientes de las 12 especies, BirdNET corre en nuestras laptops y las conoce todas, y sus vectores se pueden comparar con coseno (con los ajustes de los módulos 02 y 04). El detalle y las gráficas están en `notebooks/fase0_birdnet.ipynb`.

Resultados del 28 nov 2026 (`scripts/fase0_conteo.py`, `scripts/fase0_birdnet.py`, `notebooks/fase0_birdnet.ipynb`):

- [x] ¿BirdNET incluye las 12 especies? **Sí, las 12.** Ojo: BirdNET 2.4 tiene al mosquero cardenal como *Pyrocephalus rubinus* (taxonomía vieja); para bajar datos se usa *P. obscurus*. Trae **11 clases no-ave**: Dog, Engine, Environmental, Fireworks, Gun, Human non-vocal, Human vocal, Human whistle, Noise, Power tools, Siren.
- [x] ¿Da embeddings por ventana en nuestras laptops? **Sí**, con el paquete `birdnet` 1.6.0 en Windows, sin TensorFlow: `birdnet.load("acoustic", "2.4", "tf", library="litert")`. Vector de **1024** por ventana de 3 s. En scripts hay que usar `if __name__ == "__main__":` porque abre varios procesos.
- [x] ¿La API de xeno-canto pide llave? **Sí.** La v2 ya no existe y la v3 pide llave (cuenta con correo verificado → xeno-canto.org/account). Va en el archivo `.env` como `XC_KEY=...` (no se sube a GitHub).
- [x] ¿Hay al menos 20 fotos CC por especie? **Sí, de sobra** (mínimo ~2,500 en México).
- [x] ¿Hay al menos 30 grabaciones por especie? **Sí, juntando fuentes.** Las más justas solo con México: momoto 17 en xeno-canto + 64 en iNaturalist, paloma huilota 18 + 41, mosquero 28 + 48. Ver `docs/fase0-conteo.csv`.
- [x] Confirmar con la profesora que "audio → fotos" es lo que pidió. **Sí:** la entrada es **solo el audio**. Buscar con foto queda fuera porque no da tiempo de tener todo.

## 10. Las 12 especies

| Nombre común | Científico |
|---|---|
| Zanate mayor | *Quiscalus mexicanus* |
| Gorrión doméstico | *Passer domesticus* |
| Paloma huilota | *Zenaida macroura* |
| Tórtola coquita | *Columbina passerina* |
| Luis bienteveo | *Pitangus sulphuratus* |
| Mosquero cardenal | *Pyrocephalus obscurus* |
| Pinzón mexicano | *Haemorhous mexicanus* |
| Chachalaca oriental | *Ortalis vetula* |
| Carpintero cheje | *Melanerpes aurifrons* |
| Urraca hermosa cara blanca | *Calocitta formosa* |
| Momoto cejiazul | *Eumomota superciliosa* |
| Colibrí pico ancho | *Cynanthus latirostris* |

## 11. Cierre del cronograma

- **5 dic:** cada integrante ya grabó sus audios de celular para E6 (ver `10-evaluacion.md`).
- **5–6 dic:** evaluación final y página Gradio local.
- **7–8 dic (juntos):** reporte, diapositivas, ensayo y video de respaldo de la demo.
