"""Módulo 09 · Vista. Recibe datos y regresa HTML; sin lógica de ML."""
from html import escape
from pathlib import Path

import gradio as gr

from src import fotos as fotos_mod


def _src(ruta):
    return f"/gradio_api/file={Path(ruta).as_posix()}"


def _aves(fotos):
    """Las 12 aves que reconoce, con su primera foto: es el estado vacío y la referencia."""
    celdas = "".join(
        f'<figure><button type="button" class="qc-foto"><img src="{_src(fotos_mod.RAIZ / fs[0]["archivo"])}" alt="{escape(e)}"></button>'
        f'<figcaption>{escape(e)}<small>foto: {escape(fs[0]["autor"])}</small></figcaption></figure>'
        for e, fs in sorted((fotos or {}).items()) if fs)
    return f'<div class="qc-card qc-span"><h3>Las {len(fotos or {})} aves que reconoce</h3><div class="qc-aves">{celdas}</div></div>'


def aviso(titulo, texto, fotos):
    return (f'<div class="qc"><div class="qc-card qc-span qc-aviso"><h2>{titulo}</h2><p>{texto}</p></div>'
            f'{_aves(fotos)}</div>')


def inicio(fotos):
    return aviso("Aquí verás qué ave canta", "Graba o sube un canto y pulsa Identificar.", fotos)


def escuchando():
    return '<div class="qc"><div class="qc-card qc-span qc-aviso"><h2>Escuchando el canto…</h2></div></div>'


def _cancion(m):
    # mp3 local si existe (se baja del Drive, no está en el repo); si no, el link a la fuente
    if (fotos_mod.RAIZ / m.archivo).exists():
        return f'<audio controls preload="none" src="{_src(fotos_mod.RAIZ / m.archivo)}"></audio>'
    return f'<a href="{escape(m.url)}" target="_blank" rel="noopener">Escuchar en {escape(m.fuente)}</a>'


# Categorías de ESC-50 (las 46 que usamos) en español, para "Se parece a: …"
RUIDOS = {
    "airplane": "un avión", "breathing": "una respiración", "brushing_teeth": "alguien cepillándose los dientes",
    "can_opening": "una lata al abrirse", "car_horn": "un claxon", "cat": "un gato", "chainsaw": "una motosierra",
    "church_bells": "campanas de iglesia", "clapping": "aplausos", "clock_alarm": "un despertador",
    "clock_tick": "el tictac de un reloj", "coughing": "tos", "cow": "una vaca", "crackling_fire": "fuego crepitando",
    "crickets": "grillos", "crying_baby": "un bebé llorando", "dog": "un perro", "door_wood_creaks": "una puerta rechinando",
    "door_wood_knock": "golpes en una puerta", "drinking_sipping": "alguien bebiendo", "engine": "un motor",
    "fireworks": "fuegos artificiales", "footsteps": "pasos", "frog": "una rana", "glass_breaking": "un vidrio rompiéndose",
    "hand_saw": "un serrucho", "helicopter": "un helicóptero", "insects": "insectos", "keyboard_typing": "un teclado",
    "laughing": "risas", "mouse_click": "clics de ratón", "pig": "un cerdo", "pouring_water": "agua al servirse",
    "rain": "lluvia", "sea_waves": "olas del mar", "sheep": "una oveja", "siren": "una sirena", "sneezing": "un estornudo",
    "snoring": "ronquidos", "thunderstorm": "una tormenta", "toilet_flush": "un escusado", "train": "un tren",
    "vacuum_cleaner": "una aspiradora", "washing_machine": "una lavadora", "water_drops": "gotas de agua", "wind": "viento",
}

SIN_MARCAS ="Marca si cada canto se parece o no al tuyo y luego busca de nuevo."


def pagina(r, puntos, votos, probs, galeria, evidencia, fotos, nota="", marcas=False):
    e = r["especie"]
    cientifico = ((fotos or {}).get(e) or [{}])[0].get("cientifico", "")
    portada = f'<img class="qc-portada" src="{_src(galeria[0][0])}" alt="{escape(e)}">' if galeria else ""
    pill = ('<span class="qc-pill ok">kNN y clasificador coinciden</span>' if r["coinciden"] else
            '<span class="qc-pill duda">Resultado dudoso: kNN y clasificador no coinciden</span>')
    top = sorted(puntos.items(), key=lambda p: p[1], reverse=True)[:3]
    barras = "".join(
        f'<li><span>{escape(n)}</span><span class="qc-pista"><span style="width:{100 * p:.1f}%"></span></span>'
        f'<span class="num">{100 * p:.0f}%</span></li>' for n, p in top)
    metodos = "".join(
        f'<li><span>{m}</span><span>{escape(e_)}</span><span class="num">{100 * p:.0f}%</span></li>'
        for m, (e_, p) in (("kNN", max(dict(votos).items(), key=lambda x: x[1])),
                           ("Clasificador", max(probs.items(), key=lambda x: x[1]))))
    botones = ('<span class="qc-marcas"><button type="button" class="qc-marca" data-v="si" aria-pressed="false">Se parece</button>'
               '<button type="button" class="qc-marca" data-v="no" aria-pressed="false">No se parece</button></span>') if marcas else ""
    filas = "".join(
        f'<li data-id="{escape(str(m.name))}"><div><b>{escape(m.especie)}</b><small>{escape(m.autor)} · {escape(m.fuente)}</small></div>'
        f'<span class="num">{sim:.2f}</span>{botones}{_cancion(m)}</li>'
        for m, sim in evidencia)
    figuras = "".join(
        f'<figure><button type="button" class="qc-foto"><img src="{_src(ruta)}" alt="{escape(pie.split(" · ")[0])}"></button>'
        f'<figcaption>{escape(pie)}</figcaption></figure>' for ruta, pie in galeria)
    # el botón de aquí solo dispara el gr.Button oculto (#qc-de-nuevo), para que quede junto a las marcas
    rehacer = ('<p class="qc-estado-marcas" aria-live="polite">' + SIN_MARCAS + '</p>'
               '<button type="button" class="qc-de-nuevo">Buscar de nuevo con mis marcas</button>') if marcas else ""
    nota = f'<p class="qc-ajuste qc-span">{escape(nota)}</p>' if nota else ""
    return f"""<div class="qc">{nota}
<div class="qc-card qc-span qc-cabeza">{portada}<div>
  <p class="qc-etiqueta">El ave que canta es</p>
  <h2>{escape(e)}</h2><p class="qc-cientifico">{escape(cientifico)}</p>
  <p class="qc-confianza"><span class="num">{r["porcentaje"]:.0f}%</span> de confianza {pill}</p>
</div></div>
<div class="qc-card"><h3>Las 3 más probables</h3><ul class="qc-barras">{barras}</ul>
  <h4>Qué dijo cada método</h4><ul class="qc-metodos">{metodos}</ul></div>
<div class="qc-card"><h3>Cantos parecidos de la colección</h3><ul class="qc-evidencia">{filas}</ul>
  {rehacer}<p class="qc-nota">Similitud coseno de 0 a 1 con tu grabación.</p></div>
<div class="qc-card qc-span"><h3>Fotos</h3><div class="qc-fotos">{figuras}</div></div>
</div>"""


def pie():
    return ('<p class="qc-pie">Hecho por Alejandro Poblano y Erick Méndez.<br>'
            'Cantos: xeno-canto e iNaturalist · Fotos: iNaturalist (crédito en cada foto) · Modelo: BirdNET.</p>')


# Hoja "accent-ladder" (.taste-skill/direction.json): el tono completo solo en marcas pequeñas, sus tintes en áreas.
TEMA = gr.themes.Base(font=[gr.themes.GoogleFont("DM Sans"), "system-ui", "sans-serif"]).set(
    body_background_fill="#f9fafb", body_text_color="#111827", body_text_color_subdued="#5f6672",
    background_fill_secondary="#f3f4f6", border_color_primary="#e5e7eb",
    block_background_fill="#ffffff", block_border_color="#e5e7eb", block_radius="8px", block_shadow="none",
    block_label_background_fill="#ffffff", block_label_text_color="#5f6672", block_label_border_color="#e5e7eb",
    block_title_text_color="#111827", input_background_fill="#ffffff", layout_gap="24px",
    color_accent="#b8336a", color_accent_soft="#fdf2f7",
    button_primary_background_fill="#b8336a", button_primary_background_fill_hover="#9c2a59",
    button_primary_border_color="#b8336a", button_primary_text_color="#ffffff",
    button_large_radius="6px", button_medium_radius="6px",
)

# La hoja es solo clara: si el sistema está en oscuro, Gradio mezclaría su tema oscuro con estas tarjetas blancas.
CLARO = "<script>if (!location.search.includes('__theme')) location.replace('?__theme=light' + location.hash)</script>"

CSS = Path(__file__).with_name("vista.css")

# Delegación sobre el elemento: el HTML interno cambia en cada análisis. El <dialog> vive en body para que no se borre al re-pintar.
VISOR_JS = """
const d = document.querySelector('.qc-visor') || document.body.appendChild(Object.assign(document.createElement('dialog'), {
  className: 'qc-visor',
  innerHTML: '<div class="qc-visor-caja"><img alt=""><p></p><button type="button">Cerrar</button></div>'}));
d.onclick = e => { if (e.target === d || e.target.tagName === 'BUTTON') d.close(); };  // clic fuera o botón; Esc ya lo cierra
element.addEventListener('click', e => {
  const b = e.target.closest('.qc-foto');
  if (!b) return;
  const img = b.querySelector('img');
  d.querySelector('img').src = img.src;
  d.querySelector('img').alt = img.alt;
  d.querySelector('p').innerText = b.closest('figure').querySelector('figcaption').innerText;
  d.showModal();
});
"""

# Marcas "se parece"/"no se parece": un botón activo se desmarca al tocarlo y el otro del par se apaga.
# Cada clic actualiza el aviso con el conteo; "Buscar de nuevo" de la tarjeta pulsa el gr.Button oculto.
MARCAS_JS = """
element.addEventListener('click', e => {
  if (e.target.closest('.qc-de-nuevo')) {
    const g = document.getElementById('qc-de-nuevo');
    (g && g.tagName !== 'BUTTON' ? g.querySelector('button') : g)?.click();
    return;
  }
  const b = e.target.closest('.qc-marca');
  if (!b) return;
  const on = b.getAttribute('aria-pressed') !== 'true';
  b.parentElement.querySelectorAll('.qc-marca').forEach(o => o.setAttribute('aria-pressed', 'false'));
  b.setAttribute('aria-pressed', String(on));
  const n = v => element.querySelectorAll(`.qc-marca[data-v=${v}][aria-pressed=true]`).length;
  const s = element.querySelector('.qc-estado-marcas');
  if (s) s.textContent = n('si') + n('no')
    ? `Registrado: ${n('si')} «se parece» y ${n('no')} «no se parece». Pulsa «Buscar de nuevo con mis marcas».`
    : '""" + SIN_MARCAS + """';
});
"""

# Lee las marcas del DOM y las manda a Python como texto JSON (el valor devuelto por js reemplaza a las entradas).
LEER_MARCAS_JS = """(m, e) => {
  const por = v => [...document.querySelectorAll(`.qc-evidencia li[data-id]:has(.qc-marca[data-v=${v}][aria-pressed=true])`)].map(li => li.dataset.id);
  return [JSON.stringify({si: por('si'), no: por('no')}), e];
}"""

# Corre tras pintar el resultado; solo baja si el borde superior de la tarjeta no se ve.
SCROLL_JS = """() => { setTimeout(() => {
  const q = document.querySelector('.qc');
  if (!q || q.getBoundingClientRect().top >= 0 && q.getBoundingClientRect().top < innerHeight) return;
  q.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'});
}, 300); }"""
