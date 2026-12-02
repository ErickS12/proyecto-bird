# 09 · Página web (Gradio)

**Responsable:** B · **Estado:** en curso · **Fechas:** 5–6 dic

## Qué hace
Une todo en una página: subes o grabas un canto y ves el resultado.

## Qué queremos lograr
- `gr.Audio` para subir o grabar.
- Resultado: especie, % de confianza, "kNN y clasificador coinciden / no coinciden".
- `gr.Gallery` con las fotos (módulo 08) y sus créditos.
- Lista de cantos de evidencia para escuchar, con autor.
- Si no es un ave: "se parece a: perro".
- [x] Botones "se parece / no se parece" (módulo 07) y "Buscar de nuevo con mis marcas".

**Listo cuando:** corre en local con `python app.py` y funciona con un audio grabado en el celular.

## Cómo
- `app.py` solo llama a las funciones de `src/`; nada de lógica nueva aquí.
- Cargar los índices y el modelo **una vez** al iniciar, no en cada consulta.
- Publicar en Hugging Face Spaces (gratis).

## Decisiones
- Gradio porque ya trae componentes de audio y galería.
- Color principal frambuesa `#b8336a` = rojo del macho del pinzón mexicano (una de las 12 aves, común en la ciudad de Puebla); contraste 5.7:1 con blanco.

## Limitaciones
- En el plan gratis de Hugging Face no hay GPU y TensorFlow pesa; la primera consulta puede tardar.
- Grabar desde el navegador del celular pide permiso del micrófono y depende del navegador.
- **Plan B:** demo local + video grabado. Hugging Face es lo segundo que se recorta.

## Pendientes
- [ ] Probar que BirdNET corre dentro del Space.
- [ ] Grabar el video de respaldo.

## Estado actual
`app.py` y `tests/test_app.py` listos (probados con datos falsos). El rechazo ya usa ESC-50 (`rechazo.puntaje_ave`, `UMBRAL_AVE`) y muestra "Se parece a". Falta: W real (hoy 0.5, provisional), Hugging Face Spaces y el video.

---

## Diseño de la interfaz (spec)

**Fecha**: 2026-11-29
**Estado**: In Progress

### Resumen
La página mantiene su forma actual: audio a la izquierda y resultado a la derecha, en modo claro, con letra DM Sans. El color principal es el rojo frambuesa del pinzón mexicano, una de nuestras 12 aves y de las más comunes en Puebla. Se agregan cuatro mejoras de uso: el mensaje "Escuchando el canto…", bajar solo al resultado en el celular, fotos que se amplían al tocarlas y un reproductor para los cantos parecidos. Además va un pie con créditos. El código se ordena en tres partes: `app.py` conecta, `src/vista.py` arma el HTML y `src/vista.css` guarda los estilos.

### Contexto
Hoy `app.py` (213 líneas) mezcla tres cosas: la lógica que llama a `src/`, el HTML del resultado y el CSS. Esto choca con la regla de este módulo ("`app.py` solo llama a las funciones de `src/`") y hace difícil cambiar el diseño sin tocar la lógica.

La página se va a usar en dos lugares: en el proyector durante la presentación (pantalla ancha, quizá sin internet) y en el celular, grabando un ave al aire libre. En el celular el resultado queda abajo del audio y hay que buscarlo. Mientras BirdNET analiza no se ve ningún aviso claro, y se puede pulsar Identificar dos veces. Las fotos son chicas y no se pueden ampliar. Los cantos parecidos solo tienen un link que saca al usuario de la página.

El color actual (frambuesa `#b8336a`) salió de una hoja de estilo genérica, sin relación con el proyecto, y hay que poder justificarlo.

### Requisitos

**Historias**:
- Como persona en la presentación, quiero ver en la misma pantalla el audio y qué ave es, para seguir la demo sin bajar.
- Como persona con el celular, quiero que después de identificar la página me lleve al resultado, para no buscarlo.
- Como persona que duda del resultado, quiero escuchar los cantos parecidos y ver las fotos en grande, para comparar con lo que grabé.

**Criterios de aceptación**:
- **AC-1**: El botón, las barras de probabilidad y los acentos usan el frambuesa `#b8336a` (contraste 5.7:1 con blanco). La justificación (pinzón mexicano) está escrita en Decisiones.
- **AC-2**: La página siempre se ve en modo claro, aunque el sistema esté en oscuro.
- **AC-3**: En pantallas de más de 1000 px, el audio va a la izquierda (fijo al bajar) y el resultado a la derecha. A 1000 px o menos, todo va en una columna: audio arriba y resultado abajo. A 390 px no hay scroll horizontal y todo el texto mide 12 px o más.
- **AC-4**: Al pulsar Identificar, el resultado muestra "Escuchando el canto…" y el botón queda desactivado hasta que termina; después se vuelve a activar.
- **AC-5**: Al terminar el análisis, si la tarjeta del resultado no está a la vista (el caso normal en el celular), la página baja sola hasta ella.
- **AC-6**: Al tocar o hacer clic en una foto, se abre grande con su crédito. Se cierra con Esc, con un botón Cerrar o tocando fuera. También funciona con el teclado (Tab y Enter).
- **AC-7**: Cada canto parecido trae un reproductor que toca el mp3 local de `datos/audio/`. Si el archivo no existe, en su lugar aparece el link "Escuchar en {fuente}".
- **AC-8**: Al final de la página hay un pie con el equipo (Alejandro Poblano y Erick Méndez) y las fuentes: cantos de xeno-canto e iNaturalist, fotos de iNaturalist (crédito en cada foto) y el modelo BirdNET.
- **AC-9**: Si el audio no se puede leer (archivo dañado o formato raro), la tarjeta dice "No se pudo leer el audio" en vez de mostrar un error de Gradio.
- **AC-10**: `app.py` solo tiene la carga (`cargar`), el análisis (`analizar`) y el armado de la página. Todo el HTML vive en `src/vista.py` y todo el CSS en `src/vista.css`.
- **AC-11**: Se conserva lo que ya existe: el estado vacío con las 12 aves, "El audio es muy corto", "No parece un canto de ave", la tarjeta principal, las 3 más probables, qué dijo cada método y las fotos con crédito.- **AC-12**: Cada canto parecido trae los botones "Se parece" y "No se parece" (toggle, excluyentes, `aria-pressed`, discretos). Debajo del resultado, un botón secundario "Buscar de nuevo con mis marcas" (visible solo con resultado de ave) recalcula con Rocchio (módulo 07) y muestra "Ajustado con tus marcas: N se parece, M no se parece."; la evidencia nueva no repite las grabaciones marcadas. Sin marcas avisa "Marca al menos un canto…" y no recalcula. Un audio nuevo reinicia el estado.

### Opciones consideradas

**Orden del código**
1. *Separar vista y estilos* (`app.py` + `src/vista.py` + `src/vista.css`). A favor: cumple la regla de 09, cada archivo hace una cosa y el HTML se puede probar sin Gradio. En contra: un archivo más que leer, y hay que pasar las fotos y metadatos como parámetros.
2. *Solo sacar el CSS*. A favor: cambio mínimo. En contra: `app.py` sigue mezclando lógica y HTML.
3. *Un archivo ordenado por secciones*. A favor: todo en un lugar. En contra: sigue rompiendo la regla de 09 y crece con cada mejora.

**Color** (detalle de las 12 aves en las notas privadas de B)
1. *Frambuesa del pinzón mexicano* `#b8336a`. A favor: es de nuestras 12, común en la ciudad de Puebla, ya está aplicado y le gusta al equipo. En contra: su presencia en Cholula no está confirmada con una fuente leída, y es un tono cercano al rojo de error (se distingue porque el error usa `#c4242a`).
2. *Zafiro del colibrí pico ancho* `#1d4e9e`. A favor: de nuestras 12, con registro en Cholula, el más legible (8:1). En contra: hay que rehacer los tintes, y el azul es el color por defecto de muchas apps.
3. *Turquesa del momoto cejiazul* `#1e6b78`. A favor: el más original. En contra: su presencia en Puebla es dudosa.

### Decisión
**Elegido**: separar vista y estilos, con el frambuesa del pinzón mexicano. Se mejora en el lugar (sin reescribir la página).

### Por qué
La regla de este módulo dice que `app.py` solo une funciones de `src/`, y el HTML del resultado es justo lo que más va a cambiar (reproductor, ampliar fotos, pie). Al moverlo a `src/vista.py` como funciones que reciben datos y regresan texto HTML, los cambios de diseño ya no tocan la lógica, y se pueden probar sin levantar Gradio. Sacar solo el CSS dejaría el problema principal sin resolver.

Del color, el equipo prefirió el frambuesa, y además tiene una justificación propia del proyecto: es el color del macho del pinzón mexicano, una de las 12 aves y de las más comunes en Puebla. El zafiro del colibrí tiene mejor respaldo en Cholula, pero cambiarlo no mejora la lectura (los dos pasan 4.5:1) y obliga a rehacer los tintes. El modo claro y DM Sans se quedan por decisión del equipo. Si en la presentación no hay internet, DM Sans no carga y el navegador pone otra letra; ese riesgo se acepta.

### Diseño

**Archivos**
| Archivo | Qué contiene |
|---|---|
| `app.py` | `cargar()`, `analizar(ruta)` (devuelve HTML llamando a `vista`), los `gr.Blocks` y `launch` |
| `src/vista.py` | `TEMA` (tema Gradio), `CLARO` (script de modo claro), `inicio(fotos)`, `aviso(titulo, texto, fotos)`, `escuchando()`, `pagina(...)`, `pie()`, y el JS del visor de fotos y del scroll |
| `src/vista.css` | Todo el CSS (hoy la constante `CSS`). Se carga con `launch(css_paths=[...])` |

**Eventos de la página** (Gradio)
| Evento | Hace | Sale |
|---|---|---|
| Cargar la página (`demo.load`) | `vista.inicio(FOTOS)` | HTML del estado vacío |
| Pulsar Identificar, paso 1 | `vista.escuchando()` y desactivar el botón | HTML "Escuchando el canto…", botón desactivado |
| Paso 2 (`.then`) | `analizar(ruta)` | HTML del resultado o del aviso |
| Paso 3 (`.then`) | reactivar el botón; JS que baja a `.qc` si no está a la vista | botón activo |

**De dónde sale cada dato**
| Dato que se muestra | Fuente |
|---|---|
| Especie, % y "coinciden" | `fusion.resultado(...)` |
| Las 3 más probables | `fusion.fusionar(votos, probs, W)` |
| Qué dijo cada método | `knn.votar(...)` (kNN) y `clasificador.clasificar(...)` (clasificador) |
| Nombre científico | `datos/fotos.csv`, columna `cientifico` (vía `FOTOS`) |
| Portada y fotos con crédito | `fotos.fotos_para(puntos, fotos=FOTOS)` |
| Canto parecido: especie, autor, fuente, link | `datos/metadatos.csv` (`especie`, `autor`, `fuente`, `url`) |
| Canto parecido: audio | `datos/metadatos.csv`, columna `archivo` (ruta relativa a la raíz). Si `(RAIZ / archivo)` no existe, se usa el link |
| Similitud | `knn.grabaciones_parecidas(...)` |
| Pie | texto fijo en `vista.pie()` |

**Reglas que siempre se cumplen**
- Todo texto que viene de datos pasa por `html.escape` antes de entrar al HTML.
- `launch(allowed_paths=...)` solo abre `datos/fotos` y `datos/audio`; nada más del disco queda servido.
- Una sola acción con color lleno (Identificar). Verde = coinciden, ámbar = dudoso, rojo `#c4242a` = error.
- Nada de lógica de ML en `src/vista.py`: solo recibe datos y regresa HTML.

**Pruebas clave**
- Caso normal: audio de 4 s, sale la especie y "coinciden" (**AC-11**).
- Audio local presente: sale `<audio`; ausente: sale "Escuchar en" (**AC-7**).
- Archivo que no es audio: sale "No se pudo leer el audio" (**AC-9**).
- `vista.pie()` contiene los dos nombres (**AC-8**).
- Revisión visual con el inspector de taste-skill a 1440, 768 y 390 px, en los estados vacío y con resultado (**AC-2**, **AC-3**).

### Plan de construcción
Primero se reordena sin cambiar nada visible; luego se agrega una mejora a la vez, cada una probada.
1. Crear `src/vista.py` y `src/vista.css` moviendo el HTML, el tema y el CSS tal cual; `app.py` queda solo con carga, análisis y página. Los 3 tests siguen pasando y la página se ve igual. Cumple **AC-10**, **AC-11**.
2. Manejar el audio ilegible en `analizar` (try alrededor de `preproceso.cargar`) y agregar su test. Cumple **AC-9**.
3. Botón en tres pasos (escuchando, analizar, reactivar) y el JS que baja al resultado. Cumple **AC-4**, **AC-5**.
4. Reproductor de cantos parecidos con respaldo de link; agregar `datos/audio` a `allowed_paths`; tests de los dos casos. Cumple **AC-7**.
5. Visor de fotos: un `<dialog>` con la foto grande y su crédito, abierto con un script en `gr.HTML(js_on_load=...)` que escucha los clics. Cumple **AC-6**.
6. Pie con créditos y test. Cumple **AC-8**.
7. Escribir la justificación del color en Decisiones y revisar responsivo y modo claro con el inspector. Cumple **AC-1**, **AC-2**, **AC-3**.
8. Botones de marca en `vista.pagina` (`data-id` por fila), `reajustar(marcas, estado)` en `app.py` y un `js=` que lee el DOM y pasa un JSON a un `gr.Textbox` oculto; `analizar` guarda `{V, q, si, no}` en un `gr.State`. Cumple **AC-12**.

### Consecuencias
**Mejora**: el diseño se cambia sin tocar la lógica; la demo funciona mejor en el celular; la evidencia se escucha sin salir de la página y sin internet.
**Cuesta**: un archivo más; el visor y el scroll dependen de JS dentro de Gradio, que puede cambiar entre versiones (se probó con Gradio 6.32); sin internet, DM Sans no carga; el reproductor necesita los mp3 en `datos/audio/` (vienen del Drive, no del repo).
**Neutral**: `tests/test_app.py` sigue probando a través de `analizar`; los tests del HTML puro pueden ir después en `tests/test_vista.py`.

### Pendientes del diseño
- [x] Nombres del pie: Alejandro Poblano y Erick Méndez (confirmado).
- [ ] Confirmar con eBird o el libro "Las aves de Cholula" (UDLAP) que el pinzón mexicano está en Cholula, para la justificación.
- [ ] Si se quiere funcionar sin internet al 100 %, guardar DM Sans en el proyecto.
