"""Módulo 09 · Página Gradio. Solo une funciones de src/; los modelos y la colección se cargan una vez."""
import json

import gradio as gr
import numpy as np
import pandas as pd

from src import clasificador, embeddings, fotos, fusion, knn, preproceso, rechazo, rocchio, vista

# elegida en validación con scripts/fase3_evaluar_b.py (resultados/w_validacion.csv)
W = 0.3

modelo_bn = sesion_bn = X = tabla = preparar = metadatos = FOTOS = XR = tabla_r = None


def cargar():
    """Carga modelo, colección, ruidos ESC-50 (colección), metadatos y fotos (una sola vez, antes de launch)."""
    global modelo_bn, sesion_bn, X, tabla, preparar, metadatos, FOTOS, XR, tabla_r
    modelo_bn = embeddings.cargar_birdnet()
    sesion_bn = embeddings.abrir_sesion_birdnet(modelo_bn)  # procesos de BirdNET una sola vez, no en cada consulta
    X, tabla, preparar = knn.cargar_coleccion("birdnet")
    XR, tabla_r = rechazo.cargar_ruidos()
    metadatos = pd.read_csv(fotos.RAIZ / "datos" / "metadatos.csv").set_index("id_grabacion")
    FOTOS = fotos.cargar_fotos()
    # calentar: la 1.ª consulta arranca los procesos de BirdNET y carga Keras (~20 s); mejor al iniciar que al usuario
    silencio = np.zeros(preproceso.SR * 3, dtype=np.float32)
    clasificador.clasificar(embeddings.vectores_birdnet(modelo_bn, [silencio], sesion=sesion_bn))


def _mostrar(Q, estado, nota=""):
    """Busca con Q (consulta ya preparada), fusiona y arma (HTML, estado, botón Buscar de nuevo)."""
    V = estado["V"]
    idx, cos = knn.buscar(Q, X)
    votos = knn.votar(tabla.especie.to_numpy()[idx], cos)
    probs = clasificador.clasificar(V)  # Rocchio solo ayuda al kNN; el clasificador no cambia
    puntaje = rechazo.puntaje_ave(Q, X, XR)
    r = fusion.resultado(votos, probs, W, puntaje, rechazo.UMBRAL_AVE)
    if not r["es_ave"]:
        cat = rechazo.se_parece_a(Q, XR, tabla_r)
        parecido = vista.RUIDOS.get(cat, cat.replace("_", " "))
        return (vista.aviso("No parece un canto de ave",
                            f"Se parece a: {parecido}. Prueba grabar más cerca o con menos ruido.", FOTOS),
                None, gr.Button(visible=False))
    puntos = fusion.fusionar(votos, probs, W)
    vistas = knn.grabaciones_parecidas(Q, X, tabla.id_grabacion).drop(estado["si"] + estado["no"], errors="ignore")
    evidencia = [(metadatos.loc[id_], sim) for id_, sim in vistas.head(3).items()]
    html = vista.pagina(r, puntos, votos, probs, fotos.fotos_para(puntos, fotos=FOTOS), evidencia, FOTOS, nota, marcas=True)
    return html, estado, gr.Button(visible=True)


def _aviso(titulo, texto):
    return vista.aviso(titulo, texto, FOTOS), None, gr.Button(visible=False)


def analizar(ruta):
    """Audio -> (HTML del resultado, estado de la sesión, botón Buscar de nuevo)."""
    if ruta is None:
        return _aviso("Falta el audio", "Sube o graba un audio y pulsa Identificar.")
    try:
        senal = preproceso.cargar(ruta)
    except Exception:  # archivo dañado o formato que librosa/soundfile no abren
        return _aviso("No se pudo leer el audio", "Prueba con otro archivo (mp3, wav, m4a u ogg).")
    vs = preproceso.ventanas_con_sonido(senal)
    if not vs:
        return _aviso("El audio es muy corto", "Debe durar al menos 3 s.")
    V = embeddings.vectores_birdnet(modelo_bn, [v for _, v in vs], sesion=sesion_bn)
    estado = {"V": V, "q": rocchio.consulta_promedio(V), "si": [], "no": []}
    return _mostrar(preparar(V), estado)


def reajustar(marcas, estado):
    """Marcas del DOM (JSON {"si": [ids], "no": [ids]}) -> Rocchio -> nuevo resultado."""
    if not estado:
        return gr.skip(), gr.skip(), gr.skip()
    m = json.loads(marcas or "{}")
    ids = tabla.id_grabacion.to_numpy()
    # solo ids que existen en la colección (vienen del navegador)
    vec = lambda lista: [rocchio.consulta_promedio(X[ids == i]) for i in lista if (ids == i).any()]
    R, N = vec(m.get("si", [])), vec(m.get("no", []))
    if not (R or N):
        gr.Warning("Marca al menos un canto como 'Se parece' o 'No se parece'.")
        return gr.skip(), gr.skip(), gr.skip()
    q2 = rocchio.rocchio(estado["q"], R, N)
    estado = {**estado, "q": q2, "si": estado["si"] + m.get("si", []), "no": estado["no"] + m.get("no", [])}
    nota = f"Ajustado con tus marcas: {len(estado['si'])} se parece, {len(estado['no'])} no se parece."
    return _mostrar(q2, estado, nota)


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
            resultado = gr.HTML(js_on_load=vista.VISOR_JS + vista.MARCAS_JS)
            de_nuevo = gr.Button("Buscar de nuevo con mis marcas", variant="secondary", visible=False,
                                 elem_id="qc-de-nuevo")  # oculto por CSS: lo pulsa el botón de la tarjeta
            marcas = gr.Textbox(visible=False)  # recibe del js las marcas leídas del DOM
            estado = gr.State()
    gr.HTML(vista.pie())
    # paso 1: aviso y botón apagado; paso 2: análisis; paso 3: botón activo y bajar al resultado
    boton.click(lambda: (vista.escuchando(), gr.Button(interactive=False), gr.Button(visible=False)), None,
                [resultado, boton, de_nuevo]).then(
        # sin el contador de Gradio: se encimaba sobre "Escuchando el canto…", que ya avisa
        analizar, audio, [resultado, estado, de_nuevo], show_progress="hidden").then(
        lambda: gr.Button(interactive=True), None, boton, js=vista.SCROLL_JS)
    de_nuevo.click(reajustar, [marcas, estado], [resultado, estado, de_nuevo], js=vista.LEER_MARCAS_JS)
    demo.load(lambda: vista.inicio(FOTOS), None, resultado)

if __name__ == "__main__":
    cargar()
    demo.launch(theme=vista.TEMA, css_paths=[vista.CSS], head=vista.CLARO,
                allowed_paths=[str(fotos.RAIZ / "datos" / d) for d in ("fotos", "audio")])
