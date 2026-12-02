"""Fase 3 · Parte A de la evaluación: E1, E4 y E5 en prueba. Resultados en resultados/.

Una consulta = una grabación (todas sus ventanas con sonido). k, los umbrales y los valores de
Rocchio ya se eligieron en validación; aquí solo se elige el umbral de BirdNET, también en validación.

Uso:  .venv\\Scripts\\python -u scripts/fase3_evaluar_a.py [--sin-birdnet] > resultados_a.log
(BirdNET usa multiprocessing: sin pipes, redirigir a archivo. Con él tarda unos 10 min; sin él, segundos.)
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, precision_recall_curve

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
from src import fusion, knn, rechazo, rocchio

NIVELES = np.linspace(0, 1, 11)   # recall de la curva PR interpolada
MARCADAS = 5                      # grabaciones que marca el usuario simulado
CONFIGS_E5 = [("usuales", 1, 0.75, 0.15, 0.0), ("elegidos", rocchio.A, rocchio.B, rocchio.G, 0.0),
              ("elegidos, 20 % de marcas al revés", rocchio.A, rocchio.B, rocchio.G, 0.2)]


def consultas(ventanas, particion):
    """{id_grabacion: filas de sus ventanas con sonido}."""
    sel = ventanas[ventanas.con_sonido & (ventanas.particion == particion)]
    return {g: ix.to_numpy() for g, ix in sel.groupby("id_grabacion").groups.items()}


def e1(colecciones, embs, ventanas, meta, particion="prueba"):
    """colecciones y embs: {metodo: ...}. Regresa (tabla, {(metodo, mismo_autor): precisión en NIVELES})."""
    filas, curvas = [], {}
    for metodo, (X, tabla, preparar) in colecciones.items():
        especie, grab = tabla.especie.to_numpy(), tabla.id_grabacion.to_numpy()
        autor = meta.autor[grab].to_numpy()
        for mismo in (True, False):
            p_v, p_g, ap, ok, pr = [], [], [], [], []
            for g, ix in consultas(ventanas, particion).items():
                real = meta.especie[g]
                m = np.ones(len(X), bool) if mismo else autor != meta.autor[g]
                Q = preparar(embs[metodo][ix])
                idx, sims = knn.buscar(Q, X[m])
                vecinas = especie[m][idx]
                p_v += list((vecinas == real).mean(axis=1))
                ok.append(knn.votar(vecinas, sims).index[0] == real)
                r = knn.grabaciones_parecidas(Q, X[m], grab[m])
                rel = (meta.especie[r.index] == real).to_numpy()
                p_g.append(rel[:5].mean())
                # sin grabaciones relevantes (todas del mismo autor) no hay curva: cuenta como 0
                ap.append(average_precision_score(rel, r.to_numpy()) if rel.any() else 0.0)
                p, rec, _ = precision_recall_curve(rel, r.to_numpy()) if rel.any() else ([0.0], np.array([1.0]), None)
                p = np.asarray(p)
                pr.append([p[rec >= n].max() for n in NIVELES])
            filas.append({"vectores": metodo, "mismo_autor": mismo, "consultas": len(ok), "p5_ventana": np.mean(p_v),
                          "p5_grabacion": np.mean(p_g), "mAP": np.mean(ap), "exactitud": np.mean(ok)})
            curvas[metodo, mismo] = np.mean(pr, axis=0)
    return pd.DataFrame(filas), curvas


def e4_indice(X, preparar, emb, ventanas, XR, tabla_r, XP, tabla_p, particion="prueba"):
    """ESC-50 en el índice. Regresa (dict de métricas, categorías de los ruidos que se colaron)."""
    es_ave = lambda Q, R: fusion.es_ave(rechazo.puntaje_ave(Q, X, R), rechazo.UMBRAL_AVE)
    aves = [es_ave(preparar(emb[ix]), XR) for ix in consultas(ventanas, particion).values()]
    colados = np.array([es_ave(z[None], XR) for z in XP])
    nuevos = [es_ave(z[None], XR[(tabla_r.categoria != c).to_numpy()]) for z, c in zip(XP, tabla_p.categoria)]
    categoria = [rechazo.se_parece_a(z[None], XR, tabla_r) == c for z, c in zip(XP, tabla_p.categoria)]
    return ({"metodo": "ESC-50 en el índice", "aves": len(aves), "ruidos": len(XP), "aves_aceptadas": np.mean(aves),
             "ruidos_rechazados": 1 - colados.mean(), "ruidos_nunca_vistos": 1 - np.mean(nuevos),
             "categoria_exacta": np.mean(categoria)}, tabla_p.categoria[colados].tolist())


def e5(X, tabla, preparar, emb, ventanas, meta, particion="prueba", semilla=42):
    """Una ronda de Rocchio simulada. P@5 y mAP sin las marcadas; exactitud con toda la colección."""
    grab, especie = tabla.id_grabacion.to_numpy(), tabla.especie.to_numpy()
    centro = {g: rocchio.consulta_promedio(X[grab == g]) for g in np.unique(grab)}

    def medir(q, real, vistas):
        r = knn.grabaciones_parecidas(q, X, grab).drop(vistas)
        rel = (meta.especie[r.index] == real).to_numpy()
        idx, sims = knn.buscar(q, X)
        return [rel[:5].mean(), average_precision_score(rel, r.to_numpy()) if rel.any() else 0.0,
                knn.votar(especie[idx], sims).index[0] == real]

    filas = []
    for nombre, a, b, c, error in CONFIGS_E5:
        rng, antes, despues = np.random.default_rng(semilla), [], []
        for g, ix in consultas(ventanas, particion).items():
            real, q = meta.especie[g], rocchio.consulta_promedio(preparar(emb[ix]))
            vistas = knn.grabaciones_parecidas(q, X, grab).index[:MARCADAS]
            si = (meta.especie[vistas] == real).to_numpy()
            si = np.where(rng.random(len(si)) < error, ~si, si)
            q2 = rocchio.rocchio(q, [centro[v] for v in vistas[si]], [centro[v] for v in vistas[~si]], a, b, c)
            antes.append(medir(q, real, vistas))
            despues.append(medir(q2, real, vistas))
        fila = {"valores": nombre, "alfa": a, "beta": b, "gamma": c, "consultas": len(antes)}
        for k, n in enumerate(("p5", "mAP", "exactitud")):
            fila[f"{n}_antes"], fila[f"{n}_despues"] = np.mean(antes, axis=0)[k], np.mean(despues, axis=0)[k]
        filas.append(fila)
    return pd.DataFrame(filas)


CATEGORIAS_NO_AVE = {"Dog", "Engine", "Environmental", "Fireworks", "Gun", "Human non-vocal", "Human vocal",
                     "Human whistle", "Noise", "Power tools", "Siren"}


def birdnet_por_ventana(ventanas, meta, esc, lote=200):
    """Una fila por ventana de validación y prueba: ave = mayor confianza en las 12 especies;
    no = True si la respuesta de BirdNET (todas sus categorías) no es un ave. Pesado."""
    from fase0_conteo import ESPECIES
    from fase3_evaluar_b import NOMBRE_EN_BIRDNET
    from src.embeddings import cargar_birdnet
    from src.preproceso import DURACION, SR, cargar, cortar
    modelo = cargar_birdnet()
    doce = [next(c for c in modelo.species_list if c.startswith(NOMBRE_EN_BIRDNET.get(ci, ci) + "_")) for _, ci in ESPECIES]
    sel = ventanas[ventanas.con_sonido & ventanas.particion.isin(["validacion", "prueba"])]
    filas = [(r.particion, "ave", r.id_grabacion, RAIZ / meta.archivo[r.id_grabacion], int(r.inicio_s // DURACION))
             for r in sel.itertuples()]
    filas += [(p, "ruido", a, RAIZ / a, 0) for a, p in zip(esc.archivo, esc.fold.map(rechazo.PARTICION_ESC50)) if p != "coleccion"]
    t = pd.DataFrame(filas, columns=["particion", "tipo", "id", "ruta", "n"])
    t["ave"], t["no"] = 0.0, False
    # una sesión por tipo de pregunta: sin sesión, BirdNET arranca procesos nuevos en cada lote
    for columna, opciones in (("ave", {"custom_species_list": doce, "top_k": 12}), ("no", {"top_k": 1})):
        with modelo.predict_session(default_confidence_threshold=0.0, batch_size=32, n_workers=1, **opciones) as sesion:
            ruta, vs = None, None
            for i in range(0, len(t), lote):
                audios = []
                for r in t.iloc[i:i + lote].itertuples():
                    if r.ruta != ruta:
                        ruta, vs = r.ruta, cortar(cargar(r.ruta))
                    audios.append((vs[r.n], SR))
                d = sesion.run_arrays(audios).to_arrow_table().to_pandas()
                d["input"] = d["input"].astype(int)
                mejor = d.loc[d.groupby("input").confidence.idxmax()].set_index("input").reindex(range(len(audios)))
                valores = mejor.confidence.fillna(0.0) if columna == "ave" else mejor.species_name.str.split("_").str[0].isin(CATEGORIAS_NO_AVE)
                t.loc[t.index[i:i + lote], columna] = valores.to_numpy()
                print(f"BirdNET {columna}: {min(i + lote, len(t))}/{len(t)} ventanas", flush=True)
    return t.drop(columns=["ruta", "n"])


def confianza_por_audio(t):
    """{tipo: confianza promedio de las ventanas de cada audio}."""
    c = t.groupby(["tipo", "id"]).ave.mean()
    return {tipo: c[tipo].to_numpy() for tipo in ("ave", "ruido")}


def rechazos_birdnet(t, umbral):
    """t: ventanas de una partición. Regresa {forma: (aves aceptadas, ruidos rechazados)}.

    categorias: no es ave si más de la mitad de sus ventanas reciben una categoría que no es ave.
    umbral:     no es ave si su confianza promedio en las 12 especies no llega al umbral.
    """
    no, c = t.groupby(["tipo", "id"]).no.mean() > 0.5, confianza_por_audio(t)
    return {"categorias": (float((~no["ave"]).mean()), float(no["ruido"].mean())),
            "umbral": (float((c["ave"] >= umbral).mean()), float((c["ruido"] < umbral).mean()))}


def md(t):
    t = t.round(3)
    return "\n".join("| " + " | ".join(map(str, f)) + " |" for f in [list(t.columns), ["---"] * t.shape[1], *t.astype(object).fillna("").values.tolist()])


def graficar_pr(curvas, ruta):
    fig, ax = plt.subplots(figsize=(6, 4))
    for (metodo, mismo), p in curvas.items():
        ax.plot(NIVELES, p, "-o" if mismo else "--o", ms=3, color="#257de0" if metodo == "birdnet" else "#f47230",
                label=f"{'BirdNET' if metodo == 'birdnet' else 'MFCC'}{'' if mismo else ' sin mismo autor'}")
    ax.axhline(1 / 12, color="gray", ls=":", label="al azar (1/12)")
    ax.set_xlabel("recall")
    ax.set_ylabel("precisión")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=8)
    fig.savefig(ruta, dpi=120, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-birdnet", action="store_true")
    args = ap.parse_args()
    ventanas = pd.read_csv(RAIZ / "datos" / "ventanas.csv")
    meta = pd.read_csv(RAIZ / "datos" / "metadatos.csv").set_index("id_grabacion")
    embs = {m: np.load(RAIZ / "datos" / f"emb_{m}.npy") for m in ("birdnet", "mfcc")}
    for m, e in embs.items():
        if len(e) != len(ventanas):
            sys.exit(f"ventanas.csv ({len(ventanas)}) y emb_{m}.npy ({len(e)}) no coinciden.")
    colecciones = {m: knn.cargar_coleccion(m) for m in embs}
    X, tabla, preparar = colecciones["birdnet"]
    salida = RAIZ / "resultados"
    salida.mkdir(exist_ok=True)

    t1, curvas = e1(colecciones, embs, ventanas, meta)
    t1.to_csv(salida / "e1_birdnet_mfcc.csv", index=False)
    graficar_pr(curvas, salida / "e1_curva_pr.png")
    print(t1.round(3).to_string(index=False), flush=True)

    metricas, colados = e4_indice(X, preparar, embs["birdnet"], ventanas, *rechazo.cargar_ruidos(), *rechazo.cargar_ruidos("prueba"))
    filas, nota = [metricas], "BirdNET no corrido (--sin-birdnet)."
    if not args.sin_birdnet:
        bn = birdnet_por_ventana(ventanas, meta, pd.read_csv(RAIZ / "datos" / "esc50.csv"))
        val = confianza_por_audio(bn[bn.particion == "validacion"])
        umbral = fusion.elegir_umbral(val["ave"], val["ruido"])
        r = rechazos_birdnet(bn[bn.particion == "prueba"], umbral)
        filas += [{"metodo": n, "aves": metricas["aves"], "ruidos": metricas["ruidos"], "aves_aceptadas": r[k][0], "ruidos_rechazados": r[k][1]}
                  for n, k in (("BirdNET, categorías que no son aves", "categorias"), ("BirdNET, umbral de confianza", "umbral"))]
        nota = f"Umbral de confianza de BirdNET, elegido en validación: {umbral:.4f}."
    t4 = pd.DataFrame(filas)
    t4.to_csv(salida / "e4_rechazo.csv", index=False)
    print(t4.round(3).to_string(index=False), "\nSe colaron:", colados, flush=True)

    t5 = e5(X, tabla, preparar, embs["birdnet"], ventanas, meta)
    t5.to_csv(salida / "e5_rocchio.csv", index=False)
    print(t5.round(3).to_string(index=False))

    (salida / "resumen_a.md").write_text(
        f"# Resumen parte A\n\n## E1 (prueba)\n\n{md(t1)}\n\n## E4 (prueba)\n\n{md(t4)}\n\n"
        f"- {nota}\n- Ruidos que se colaron: {', '.join(colados)}.\n\n## E5 (prueba)\n\n{md(t5)}\n\n"
        "- P@5 y mAP sin las grabaciones marcadas; exactitud con toda la colección. Marcas al revés con semilla 42.\n", encoding="utf-8")


if __name__ == "__main__":
    main()
