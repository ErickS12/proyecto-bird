"""Fase 3 · E6: ¿funciona con grabaciones propias de celular? Resultados en resultados/e6_celular.csv.

Una carpeta por especie, con los nombres de datos/audio/, y una para lo que no es un ave:

    datos/prueba_campo/mosquero_cardenal/22nov.wav
    datos/prueba_campo/no_ave/ladrido.mp3

Sirven wav, mp3, ogg, opus y flac. Los m4a (notas de voz de iPhone) hay que convertirlos antes.

Uso:  .venv\\Scripts\\python -u scripts/fase3_e6_celular.py
"""
import sys
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src import fusion, knn, preproceso, rechazo

CAMPO = RAIZ / "datos" / "prueba_campo"
NO_AVE = "no_ave"
MINIMO = 10


def carpeta(especie):
    """'colibrí pico ancho' -> 'colibri_pico_ancho' (así se llaman las carpetas de datos/audio)."""
    sin_acentos = unicodedata.normalize("NFD", especie).encode("ascii", "ignore").decode()
    return sin_acentos.replace(" ", "_")


def listar(campo, especies):
    """[(ruta, especie o NO_AVE)]. Una carpeta mal escrita detiene todo: si no, sus audios se perderían."""
    real = {carpeta(e): e for e in especies} | {NO_AVE: NO_AVE}
    if not campo.is_dir():
        sys.exit(f"Falta {campo}. Ahí va una carpeta por especie con los audios del celular.")
    malas = [d.name for d in campo.iterdir() if d.is_dir() and d.name not in real]
    if malas:
        sys.exit(f"Carpetas que no son ninguna especie: {malas}. Sirven: {sorted(real)}")
    return [(f, real[d.name]) for d in sorted(campo.iterdir()) if d.is_dir() for f in sorted(d.iterdir()) if f.is_file()]


def evaluar(casos, vectorizar, clasificar, X, tabla, preparar, XR, w):
    """Los mismos pasos que app.analizar. Regresa una fila por audio; `error` si no se pudo analizar."""
    filas = []
    for ruta, real in casos:
        fila = {"archivo": f"{ruta.parent.name}/{ruta.name}", "real": real}
        try:
            vs = preproceso.ventanas_con_sonido(preproceso.cargar(ruta))
        except Exception as e:  # formato que librosa no abre: se reporta y se sigue con los demás
            filas.append({**fila, "error": f"no se pudo leer ({type(e).__name__})"})
            continue
        if not vs:
            filas.append({**fila, "error": "dura menos de 3 s"})
            continue
        V = vectorizar([v for _, v in vs])
        Q = preparar(V)
        idx, cos = knn.buscar(Q, X)
        votos, probs = knn.votar(tabla.especie.to_numpy()[idx], cos), clasificar(V)
        puntaje = rechazo.puntaje_ave(Q, X, XR)
        r = fusion.resultado(votos, probs, w, puntaje, rechazo.UMBRAL_AVE)
        filas.append({**fila, "error": "", "ventanas": len(vs), "puntaje_ave": puntaje, "es_ave": r["es_ave"],
                      "knn": votos.index[0], "clasificador": max(probs, key=probs.get), "fusion": r["especie"],
                      "porcentaje": r["porcentaje"],
                      "acierto": not r["es_ave"] if real == NO_AVE else r["es_ave"] and r["especie"] == real})
    return pd.DataFrame(filas)


def resumen(t):
    """Líneas de texto: aves identificadas y ruidos rechazados. Los audios con error no cuentan."""
    bien = t[t.error == ""]
    lineas = [f"{n}: {int(g.acierto.sum())} de {len(g)}" for n, g in
              (("Aves identificadas", bien[bien.real != NO_AVE]), ("Ruidos rechazados", bien[bien.real == NO_AVE])) if len(g)]
    lineas += [f"OJO, sin analizar: {r.archivo} ({r.error})" for r in t[t.error != ""].itertuples()]
    n = int((bien.real != NO_AVE).sum())
    if n < MINIMO:
        lineas.append(f"OJO: {n} aves; para el reporte se necesitan al menos {MINIMO}.")
    return lineas


def main():
    from app import W
    from src import clasificador, embeddings
    X, tabla, preparar = knn.cargar_coleccion("birdnet")
    casos = listar(CAMPO, sorted(tabla.especie.unique()))
    if not casos:
        sys.exit(f"No hay audios en {CAMPO}")
    XR, _ = rechazo.cargar_ruidos()
    modelo = embeddings.cargar_birdnet()
    t = evaluar(casos, lambda vs: embeddings.vectores_birdnet(modelo, vs), clasificador.clasificar, X, tabla, preparar, XR, W)
    t.to_csv(RAIZ / "resultados" / "e6_celular.csv", index=False)
    print(t.to_string(index=False))
    print("\n".join(resumen(t)))


if __name__ == "__main__":
    main()
