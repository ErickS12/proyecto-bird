"""Fase 3 · Parte B de la evaluación: épocas (05), W (06), E2 y E3. Resultados en resultados/.

Una consulta = una grabación (todas sus ventanas con sonido). W y épocas se eligen en
validación; prueba se usa una sola vez.

Uso:  .venv\\Scripts\\python scripts/fase3_evaluar_b.py [--sin-birdnet] > resultados_b.log
(BirdNET usa multiprocessing: sin pipes, redirigir a archivo.)
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
from src import clasificador, fotos as fotos_mod, fusion, knn
from src.embeddings import normalizar

EPOCAS_MAX = 60
K_FOTOS = 5
NOMBRE_EN_BIRDNET = {"Pyrocephalus obscurus": "Pyrocephalus rubinus"}


def entrenar_epocas(emb, ventanas, especies, epocas_max=EPOCAS_MAX, ruta=clasificador.MODELO):
    """Mejor época por val_accuracy; re-entrena con ella. Regresa (modelo, epocas, val_acc)."""
    def conj(p):
        m = (ventanas.con_sonido & (ventanas.particion == p)).to_numpy()
        return emb[m], ventanas.especie[m].tolist()
    X, y = conj("coleccion")
    Xv, yv = conj("validacion")
    _, h = clasificador.entrenar(X, y, Xv, yv, especies, epocas=epocas_max, ruta=ruta)
    mejor = int(np.argmax(h.history["val_accuracy"])) + 1
    modelo, h = clasificador.entrenar(X, y, Xv, yv, especies, epocas=mejor, ruta=ruta)
    return modelo, mejor, h.history["val_accuracy"][-1]


def consultas(emb, ventanas, particion, modelo, especies):
    """Una fila por grabación de `particion`: id, real, votos kNN, probs clasificador, filas de ventanas."""
    col = (ventanas.con_sonido & (ventanas.particion == "coleccion")).to_numpy()
    X = normalizar(emb[col])  # igual que knn.cargar_coleccion("birdnet")
    esp_col = ventanas.especie[col].to_numpy()
    sel = ventanas[ventanas.con_sonido & (ventanas.particion == particion)]
    casos = []
    for gid, g in sel.groupby("id_grabacion", sort=True):
        V = emb[g.index.to_numpy()]
        idx, cos = knn.buscar(normalizar(V), X)
        casos.append({"id": gid, "real": g.especie.iloc[0], "votos": knn.votar(esp_col[idx], cos),
                      "probs": clasificador.clasificar(V, modelo, especies), "inicios": g.inicio_s.tolist()})
    return casos


def tabla_w(casos):
    """w -> aciertos y exactitud (validación)."""
    filas = []
    for w in fusion.W_PASOS:
        a = sum(max(p := fusion.fusionar(c["votos"], c["probs"], w), key=p.get) == c["real"] for c in casos)
        filas.append({"w": w, "aciertos": a, "exactitud": a / len(casos)})
    return pd.DataFrame(filas)


def predicciones(casos, w):
    top = lambda d: max(d, key=d.get)
    return (pd.DataFrame({"id": [c["id"] for c in casos], "real": [c["real"] for c in casos],
                          "knn": [top(dict(c["votos"])) for c in casos],
                          "clasificador": [top(c["probs"]) for c in casos],
                          "fusion": [top(fusion.fusionar(c["votos"], c["probs"], w)) for c in casos]}))


def e3_fotos(casos, w, fotos):
    """Por consulta: P@5 y AP@5 de las fotos que mostraría la página (fotos_para sobre la fusión)."""
    especie_de = {str(fotos_mod.RAIZ / f["archivo"]): e for e, fs in fotos.items() for f in fs}
    filas = []
    for c in casos:
        puntos = fusion.fusionar(c["votos"], c["probs"], w)
        rel = [especie_de[r] == c["real"] for r, _ in fotos_mod.fotos_para(puntos, fotos=fotos)][:K_FOTOS]
        p_en = [sum(rel[:i + 1]) / (i + 1) for i in range(len(rel)) if rel[i]]
        n_rel = min(K_FOTOS, len(fotos.get(c["real"], [])))
        filas.append({"id": c["id"], "real": c["real"], "p_at_5": sum(rel) / K_FOTOS,
                      "ap_at_5": sum(p_en) / n_rel if n_rel else 0.0})
    return pd.DataFrame(filas)


def birdnet_directo(casos, metadatos):
    """{id_grabacion: especie común} con BirdNET sobre el audio (solo ventanas con sonido). Pesado."""
    import birdnet
    from fase0_conteo import ESPECIES
    from src.preproceso import cargar, SR
    modelo = birdnet.load("acoustic", "2.4", "tf", library="litert")
    cientifico = {n: c for n, c in ESPECIES}
    clase = {n: next(c for c in modelo.species_list if c.startswith(NOMBRE_EN_BIRDNET.get(ci, ci) + "_"))
             for n, ci in cientifico.items()}
    ruta = metadatos.set_index("id_grabacion").archivo
    pred = {}
    for i in range(0, len(casos), 25):
        lote = casos[i:i + 25]
        res = modelo.predict_arrays([(cargar(RAIZ / ruta[c["id"]]), SR) for c in lote], top_k=12,
                                    default_confidence_threshold=0.0, custom_species_list=list(clase.values()))
        df = res.to_arrow_table().to_pandas()
        df["input"] = df["input"].astype(int)
        for j, c in enumerate(lote):
            d = df[(df.input == j) & df.start_time.isin(c["inicios"])]
            conf = d.groupby("species_name").confidence.sum() / len(c["inicios"])  # ausente = 0
            pred[c["id"]] = max(clase, key=lambda n: conf.get(clase[n], 0.0))
    return pred


def evaluar(emb, ventanas, fotos, salida, ruta_modelo, epocas_max=EPOCAS_MAX, birdnet=None, k_log=print):
    """birdnet: None o función (casos_prueba) -> {id: especie}. Escribe en `salida` y regresa un dict."""
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    especies = sorted(ventanas.especie.unique())

    modelo, epocas, val_acc = entrenar_epocas(emb, ventanas, especies, epocas_max, ruta_modelo)
    k_log(f"Épocas elegidas: {epocas} (val_accuracy {val_acc:.3f})")

    val = consultas(emb, ventanas, "validacion", modelo, especies)
    tw = tabla_w(val)
    w = fusion.elegir_w(
        [(c["votos"], c["probs"], c["real"]) for c in val])
    tw.to_csv(salida / "w_validacion.csv", index=False)
    k_log(f"W elegida: {w}  ({len(val)} consultas de validación)\n{tw.to_string(index=False)}")

    prueba = consultas(emb, ventanas, "prueba", modelo, especies)  # única vez que se toca prueba
    pr = predicciones(prueba, w)
    filas = [{"metodo": m, "aciertos": int((pr[c] == pr.real).sum()), "consultas": len(pr),
              "exactitud": f"{(pr[c] == pr.real).mean():.3f}"}
             for m, c in [("kNN", "knn"), ("clasificador", "clasificador"), (f"fusión (w={w})", "fusion")]]
    if birdnet is None:
        filas.append({"metodo": "BirdNET directo", "aciertos": "no corrido", "consultas": len(pr), "exactitud": "no corrido"})
    else:
        pr["birdnet"] = pr.id.map(birdnet(prueba))
        filas.append({"metodo": "BirdNET directo", "aciertos": int((pr.birdnet == pr.real).sum()),
                      "consultas": len(pr), "exactitud": f"{(pr.birdnet == pr.real).mean():.3f}"})
    e2 = pd.DataFrame(filas)
    e2.to_csv(salida / "e2_exactitud.csv", index=False)
    desacuerdo = 100 * (pr.knn != pr.clasificador).mean()
    k_log(f"E2 (prueba)\n{e2.to_string(index=False)}\nDesacuerdo kNN vs clasificador: {desacuerdo:.1f}%")

    cm = confusion_matrix(pr.real, pr.fusion, labels=especies)
    fig, ax = plt.subplots(figsize=(9, 8))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(especies)), especies, rotation=60, ha="right")
    ax.set_yticks(range(len(especies)), especies)
    for (i, j), v in np.ndenumerate(cm):
        ax.text(j, i, v, ha="center", va="center")
    ax.set_xlabel("predicha (fusión)")
    ax.set_ylabel("real")
    fig.savefig(salida / "e2_matriz_confusion.png", dpi=100, bbox_inches="tight")
    plt.close(fig)

    e3 = e3_fotos(prueba, w, fotos)
    e3.to_csv(salida / "e3_fotos.csv", index=False)
    p5, mAP = e3.p_at_5.mean(), e3.ap_at_5.mean()
    k_log(f"E3 fotos (prueba, {len(e3)} consultas): P@5 {p5:.3f}  mAP@5 {mAP:.3f}\n"
          "Nota (08-fotos.md): esto casi mide de nuevo la clasificación.")

    tabla_md = chr(10).join(["| método | aciertos | consultas | exactitud |", "|---|---|---|---|"] + [
        f"| {r.metodo} | {r.aciertos} | {r.consultas} | {r.exactitud} |" for r in e2.itertuples()])
    (salida / "resumen_b.md").write_text(
        f"# Resumen parte B\n\n- Épocas: {epocas} (val_accuracy {val_acc:.3f}); W = {w}\n"
        f"- Consultas: {len(val)} validación, {len(pr)} prueba\n\n## E2 (prueba)\n\n{tabla_md}\n\n"
        f"- Desacuerdo kNN vs clasificador: {desacuerdo:.1f}%\n\n## E3 fotos (prueba)\n\n"
        f"- P@5 {p5:.3f}, mAP@5 {mAP:.3f}. Casi mide de nuevo la clasificación (08-fotos.md).\n",
        encoding="utf-8")
    return {"epocas": epocas, "w": w, "e2": e2, "e3": e3, "pred": pr}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-birdnet", action="store_true")
    args = ap.parse_args()
    npy = RAIZ / "datos" / "emb_birdnet.npy"
    if not npy.exists():
        print(f"Falta {npy} (lo genera el módulo 03).")
        sys.exit(1)
    emb = np.load(npy)
    ventanas = pd.read_csv(RAIZ / "datos" / "ventanas.csv")
    if len(ventanas) != len(emb):
        print(f"ventanas.csv ({len(ventanas)}) y emb_birdnet.npy ({len(emb)}) no coinciden.")
        sys.exit(1)
    birdnet = None
    if not args.sin_birdnet and (RAIZ / "datos" / "audio").exists():
        metadatos = pd.read_csv(RAIZ / "datos" / "metadatos.csv")
        birdnet = lambda casos: birdnet_directo(casos, metadatos)
    evaluar(emb, ventanas, fotos_mod.cargar_fotos(), RAIZ / "resultados", clasificador.MODELO, EPOCAS_MAX, birdnet)


if __name__ == "__main__":
    main()
