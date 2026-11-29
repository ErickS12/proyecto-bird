# 01 · Datos

**Responsable:** A (cantos) · B (fotos y ESC-50) · **Estado:** cantos ✅ (28 nov 2026) · fotos ✅ (28 nov 2026) · ESC-50 ✅ (28 nov 2026) · **Fechas:** 27–29 nov

**Notebook:** `notebooks/01_datos.ipynb` (cuántas hay, fuentes, calidad, duración, cómo suena cada especie, aves de fondo y créditos).

## Qué hace
Reúne todo lo que usan los demás módulos: cantos de las 12 especies, sonidos que no son aves y fotos. (La separación en colección, validación y prueba se hace en el **módulo 02**.)

## Qué queremos lograr
- Al menos **30 grabaciones por especie**, de preferencia hechas en México.
- Al menos **20 fotos CC por especie**, de México y con grado investigación.
- ESC-50 sin las clases que sí son aves: `chirping_birds`, `crow`, `rooster`, `hen`.
- `metadatos.csv` completo, con autor y licencia de cada archivo (la página los tiene que citar).

**Listo cuando:** cualquiera de los dos puede correr los scripts de descarga y obtener los mismos archivos.

## Entradas y salidas
- **Entra:** API de xeno-canto, iNatSounds, API de iNaturalist, ESC-50 (la copia de la práctica solo tenía 40 audios de 5 clases, por eso se bajó el completo).
- **Sale:** `datos/audio/`, `datos/fotos/`, `datos/esc50/audio/`, `datos/metadatos.csv`, `datos/fotos.csv`, `datos/esc50.csv`.

## Cómo
1. Contar cuántas grabaciones hay por especie (Fase 0) y cerrar la lista.
2. Descargar cantos con calidad A o B en xeno-canto, priorizando `cnt:Mexico`.
3. Descargar fotos con la API de iNaturalist: `place` = México, `quality_grade=research`, licencias CC.
4. Copiar ESC-50 sin las clases de aves.

## Decisiones
- **40 grabaciones por especie, todas de México** (480 en total). Con 60/20/20 quedan 24 para la colección, 8 para validación y 8 para prueba por especie (96 consultas de prueba). No usamos 60 porque las especies con menos datos (paloma huilota, tórtola coquita) no llegarían, y el desbalance haría que las especies con más grabaciones ganaran votos en el kNN solo por ser más.
- **Orden de las fuentes** (`scripts/fase1_bajar_cantos.py`): xeno-canto calidad A → B → iNaturalist (CC, grado investigación) → xeno-canto C → cualquier calidad hasta 120 s. Primero lo más limpio.
- **Duración de 3 a 60 s** (hasta 120 s solo para completar) para que la descarga no pese de más.
- **Excepción del momoto cejiazul:** en México solo hubo 27 grabaciones usables, así que se completó con xeno-canto de **Honduras (8) y Guatemala (3)**. Es la misma población (sur de México y Centroamérica), así que no debería cambiar el "dialecto". Está en `PAISES_EXTRA` del script.
- **Resultado (28 nov 2026):** 475 grabaciones, ~3.4 horas, ~710 MB. 9 especies con 40; paloma huilota y momoto con 38 y mosquero cardenal con 39 (no había más usables; la diferencia es mínima). Por calidad: 206 A, 144 B, 96 de iNaturalist (celular) y unas pocas C o peores.
- **Fotos (28 nov 2026):** `scripts/fase1_bajar_fotos.py` bajó **30 por especie** (12 × 30 = 360, tamaño medium, 1 por observación, las más votadas primero) en `datos/fotos/` y `datos/fotos.csv`. Licencias: 289 CC BY-NC, 30 CC BY, 17 CC BY-NC-ND, 8 CC BY-NC-SA, 8 CC BY-SA, 7 CC0, 1 CC BY-ND.
- **Resultado ESC-50 (28 nov 2026):** 1840 audios, 46 clases (40 c/u), sin las 4 de aves. Script `scripts/fase1_bajar_esc50.py` → `datos/esc50/audio/` (no se sube) y `datos/esc50.csv` (sí se sube). Licencia CC BY-NC; citar a Piczak (2015).
- **Solo mp3 y wav:** los `.m4a` de iNaturalist no se pueden leer sin instalar ffmpeg, así que se saltan.

## Limitaciones
- **Licencias:** de 98 autores distintos; casi todas son **NC** (sin uso comercial): 331 CC BY-NC-SA, 66 CC BY-NC, 60 CC BY-NC-ND. Bien para un proyecto escolar, no para un producto.
- **Las especies se completaron distinto:** unas solo con xeno-canto (más limpias) y otras con mucho iNaturalist (celular). Puede que unas sean más fáciles de reconocer por eso y no por el canto.
- **138 grabaciones (~29% del total) tienen otras aves de fondo**, según xeno-canto (columna `otras_especies` de `metadatos.csv`). Esas ventanas pueden "parecerse" a otra especie. Si el kNN se confunde mucho con ellas, podemos quitarlas de la colección.
- Algunas especies tienen pocas grabaciones mexicanas; puede que haya que usar grabaciones de EE. UU. o Centroamérica, con otro "dialecto".
- Muchas grabaciones de xeno-canto tienen licencia **NC** (sin uso comercial): bien para clase, no para un producto.
- Las grabaciones de xeno-canto suelen ser más limpias que las de un celular.
- Ojo con el nombre: el mosquero cardenal de México ahora es ***Pyrocephalus obscurus***. *P. rubinus* es la especie de Sudamérica. Buscar con el nombre correcto o se descargan aves equivocadas.

## Pendientes
- [ ] ¿La API de xeno-canto pide llave?
- [ ] Conteo por especie → lista final.
- [ ] Decidir dónde guardamos los audios (no subirlos a GitHub; Drive compartido).
