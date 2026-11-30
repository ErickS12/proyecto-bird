"""Módulo 09 · Página Gradio. Solo une funciones de src/; los modelos y la colección se cargan una vez."""
import gradio as gr
import pandas as pd

from src import clasificador, embeddings, fotos, fusion, knn, preproceso, vista

# shortcut: provisional, elegir con validación (fusion.elegir_w / elegir_umbral) cuando haya datos reales
W = 0.5
UMBRAL = 0.5

modelo_bn = X = tabla = preparar = metadatos = FOTOS = None


def cargar():
    """Carga modelo, colección, metadatos y fotos (una sola vez, antes de launch)."""
    global modelo_bn, X, tabla, preparar, metadatos, FOTOS
    modelo_bn = embeddings.cargar_birdnet()
    X, tabla, preparar = knn.cargar_coleccion("birdnet")
    metadatos = pd.read_csv(fotos.RAIZ / "datos" / "metadatos.csv").set_index("id_grabacion")
    FOTOS = fotos.cargar_fotos()


def analizar(ruta):
    """Audio -> HTML del resultado."""
    if ruta is None:
        return vista.aviso("Falta el audio", "Sube o graba un audio y pulsa Identificar.", FOTOS)
    try:
        senal = preproceso.cargar(ruta)
    except Exception:  # archivo dañado o formato que librosa/soundfile no abren
        return vista.aviso("No se pudo leer el audio", "Prueba con otro archivo (mp3, wav, m4a u ogg).", FOTOS)
    vs = preproceso.ventanas_con_sonido(senal)
    if not vs:
        return vista.aviso("El audio es muy corto", "Debe durar al menos 3 s.", FOTOS)
    V = embeddings.vectores_birdnet(modelo_bn, [v for _, v in vs])
    Q = preparar(V)
    idx, cos = knn.buscar(Q, X)
    votos = knn.votar(tabla.especie.to_numpy()[idx], cos)
    probs = clasificador.clasificar(V)
    similitud_max = float(cos.max())  # pendiente acordar con A: máximo global vs promedio de máximos
    r = fusion.resultado(votos, probs, W, similitud_max, UMBRAL)
    if not r["es_ave"]:  # pendiente: "se parece a: perro" (necesita ESC-50 en el índice de A)
        return vista.aviso("No parece un canto de ave",
                           "No se parece lo suficiente a ninguna de las aves. Prueba grabar más cerca o con menos ruido.", FOTOS)
    puntos = fusion.fusionar(votos, probs, W)
    evidencia = [(metadatos.loc[id_], sim)
                 for id_, sim in knn.grabaciones_parecidas(Q, X, tabla.id_grabacion).head(3).items()]
    return vista.pagina(r, puntos, votos, probs, fotos.fotos_para(puntos, fotos=FOTOS), evidencia, FOTOS)


# ---------- Página ----------

with gr.Blocks(title="¿Quién canta?") as demo:
    gr.HTML('<div class="qc-titulo"><h1>¿Quién canta?</h1>'
            '<p>Identifica cuál de las aves de México canta en tu grabación.</p></div>')
    with gr.Row(equal_height=False, elem_classes="qc-fila"):
        with gr.Column(scale=2, min_width=300, elem_classes="qc-entrada"):
            audio = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Tu grabación")
            boton = gr.Button("Identificar", variant="primary", size="lg")
            gr.HTML('<p class="qc-nota-audio">Mínimo 3 s de canto.</p>')
        with gr.Column(scale=4, min_width=320):
            resultado = gr.HTML(js_on_load=vista.VISOR_JS)
    gr.HTML(vista.pie())
    # paso 1: aviso y botón apagado; paso 2: análisis; paso 3: botón activo y bajar al resultado
    boton.click(lambda: (vista.escuchando(), gr.Button(interactive=False)), None, [resultado, boton]).then(
        analizar, audio, resultado).then(
        lambda: gr.Button(interactive=True), None, boton, js=vista.SCROLL_JS)
    demo.load(lambda: vista.inicio(FOTOS), None, resultado)

if __name__ == "__main__":
    cargar()
    demo.launch(theme=vista.TEMA, css_paths=[vista.CSS], head=vista.CLARO,
                allowed_paths=[str(fotos.RAIZ / "datos" / d) for d in ("fotos", "audio")])
