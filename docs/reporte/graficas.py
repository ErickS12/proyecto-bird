"""Hace las gráficas del reporte y de la teoría en docs/reporte/graficas/.

Si cambia el código o los datos, se vuelve a correr (tarda cerca de un minuto):
    .venv\\Scripts\\python docs/reporte/graficas.py
"""
import sys
from pathlib import Path

import librosa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.manifold import TSNE
from sklearn.metrics import average_precision_score

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src import knn, preproceso, rechazo, rocchio  # noqa: E402

SAL = Path(__file__).resolve().parent / "graficas"
SAL.mkdir(exist_ok=True)
AZUL, NARANJA, AQUA, MORADO, GRIS, TINTA = "#257de0", "#f47230", "#00b894", "#6a4ce2", "#c9c9c9", "#191919"
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#999999", "axes.labelcolor": "#444444", "xtick.color": "#444444",
                     "ytick.color": "#444444", "axes.titlesize": 9.5, "axes.titlecolor": TINTA,
                     "axes.axisbelow": True, "grid.color": "#e6e6e6", "legend.frameon": False})

EJEMPLO = "XC611112"   # luis bienteveo, 8 ventanas, 5 con sonido
Vt = pd.read_csv(RAIZ / "datos/ventanas.csv")
M = pd.read_csv(RAIZ / "datos/metadatos.csv").set_index("id_grabacion")
E = np.load(RAIZ / "datos/emb_birdnet.npy")
X, T, prep = knn.cargar_coleccion("birdnet")
XR, TR = rechazo.cargar_ruidos()
SP, GT = T.especie.to_numpy(), T.id_grabacion.to_numpy()


def guardar(fig, nombre):
    fig.savefig(SAL / f"{nombre}.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def ventanas_de(g):
    return E[(Vt.con_sonido & (Vt.id_grabacion == g)).to_numpy()]


def mel_db(y, sr, n_fft=2048):
    return librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=sr, n_fft=n_fft, hop_length=512, n_mels=96, fmax=12000), ref=np.max)


def ventanas():
    y = preproceso.cargar(RAIZ / M.archivo[EJEMPLO])
    vs = preproceso.cortar(y)
    db = np.array([preproceso.rms_db(v) for v in vs])
    queda = db - db.max() >= preproceso.UMBRAL_REL_DB
    assert queda.sum() == len(ventanas_de(EJEMPLO))
    fig, ax = plt.subplots(2, 1, figsize=(6.3, 3.7), sharex=True, gridspec_kw={"height_ratios": [1, 1.3], "hspace": 0.12})
    t = np.arange(len(y)) / preproceso.SR
    for i, ok in enumerate(queda):
        c = AZUL if ok else "#9a9a9a"
        s = (t >= 3 * i) & (t < 3 * i + 3)
        ax[0].plot(t[s][::40], y[s][::40], color=c, lw=0.5)
        ax[0].text(3 * i + 1.5, np.abs(y).max() * 1.12, f"{db[i] - db.max():.0f}".replace("-", "−") + f" dB\n{'se queda' if ok else 'se quita'}",
                   ha="center", va="bottom", fontsize=8, parse_math=False, color=TINTA if ok else "#666666")
    S = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=2048, hop_length=512)), ref=np.max)
    ax[1].imshow(S, origin="lower", aspect="auto", cmap="Blues", vmin=-60, vmax=0, extent=[0, len(y) / preproceso.SR, 0, 24])
    for i, ok in enumerate(queda):
        if not ok:
            ax[1].axvspan(3 * i, 3 * i + 3, color="white", alpha=0.65, lw=0)
    for a in ax:
        for i in range(len(vs) + 1):
            a.axvline(3 * i, color=NARANJA, lw=1, ls=(0, (3, 2)))
    ax[0].set_ylabel("Amplitud"); ax[0].set_yticks([])
    ax[1].set_ylabel("Frecuencia (kHz)"); ax[1].set_ylim(0, 10); ax[1].set_xlabel("Tiempo (segundos)")
    ax[1].set_xticks(range(0, 3 * len(vs) + 1, 3)); ax[1].set_xlim(0, 3 * len(vs))
    guardar(fig, "ventanas")
    print("ventanas:", M.loc[EJEMPLO, ["especie", "autor", "licencia", "lugar"]].to_dict(), np.round(db - db.max(), 1), queda)


def parametros_y_confianza():
    val = M.index[M.particion == "validacion"]
    Q = {g: prep(ventanas_de(g)) for g in val}
    ks = [1, 3, 5, 10, 20, 40]
    ex = {p: [] for p in (False, True)}
    for k in ks:
        for p in ex:
            ok = []
            for g in val:
                i, s = knn.buscar(Q[g], X, k)
                ok.append(knn.votar(SP[i], s, p).index[0] == M.especie[g])
            ex[p].append(100 * np.mean(ok))
    print("k:", ks, np.round(ex[False], 1), np.round(ex[True], 1))
    fig, ax = plt.subplots(1, 2, figsize=(6.3, 2.5), sharey=True, gridspec_kw={"wspace": 0.1})
    x = range(len(ks))
    ax[0].plot(x, ex[False], color=AZUL, lw=2, marker="o", ms=5, label="Votos iguales")
    ax[0].plot(x, ex[True], color=NARANJA, lw=2, marker="s", ms=5, ls="--", label="Votos con peso")
    ax[0].set_xticks(x, ks); ax[0].set_xlabel("Vecinos k"); ax[0].set_title("Buscador"); ax[0].set_ylabel("Exactitud en validación (%)")
    ax[0].annotate("k = 5, la elegida", (2, ex[False][2]), (1.2, 96.3), fontsize=8, arrowprops={"arrowstyle": "-", "color": "#666666", "lw": .8})
    ax[0].legend(loc="lower left", fontsize=8)
    w = pd.read_csv(RAIZ / "resultados/w_validacion.csv")
    ax[1].plot(w.w, 100 * w.exactitud, color=AZUL, lw=2, marker="o", ms=5)
    ax[1].annotate("w = 0.3, la elegida", (0.3, 93.75), (0.36, 96.3), fontsize=8, arrowprops={"arrowstyle": "-", "color": "#666666", "lw": .8})
    ax[1].set_xlabel("Peso w del buscador"); ax[1].set_title("Fusión"); ax[1].set_xticks(np.arange(0, 1.01, .2))
    ax[0].set_ylim(84, 98)
    for a in ax: a.grid(axis="y")
    guardar(fig, "parametros")

    v = []
    for g in val:
        i, s = knn.buscar(Q[g], X); p = knn.votar(SP[i], s)
        v.append((p.iloc[0], p.index[0] == M.especie[g]))
    v = pd.DataFrame(v, columns=["voto", "ok"])
    gr = v.groupby(pd.cut(v.voto, [0, .5, .8, 1.01], labels=["Menos de 50 %", "De 50 a 80 %", "Más de 80 %"]), observed=False).ok.agg(["sum", "size"])
    print(gr)
    fig, ax = plt.subplots(figsize=(4.6, 2.3))
    b = ax.bar(gr.index.astype(str), 100 * gr["sum"] / gr["size"], color=AZUL, width=0.5)
    for r, (s, n) in zip(b, gr.to_numpy()):
        ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 2, f"{s} de {n}", ha="center", fontsize=8.5, color=TINTA)
    ax.set_ylim(0, 112); ax.set_yticks([0, 25, 50, 75, 100]); ax.grid(axis="y"); ax.set_ylabel("Aciertos (%)"); ax.set_xlabel("Votos de la especie ganadora")
    guardar(fig, "confianza")


def rechazo_validacion():
    val = M.index[M.particion == "validacion"]
    Z, _ = rechazo.cargar_ruidos("validacion")
    qa = [prep(ventanas_de(g)) for g in val]
    ca, cr = [float((q @ X.T).max()) for q in qa], (Z @ X.T).max(1)
    pa = [rechazo.puntaje_ave(q, X, XR) for q in qa]
    pr = [rechazo.puntaje_ave(z[None], X, XR) for z in Z]
    fig, ax = plt.subplots(1, 2, figsize=(6.3, 2.5), gridspec_kw={"wspace": 0.2})
    for a, (da, dr, tit, xl, rango, lim) in zip(ax, [
            (ca, cr, "Primera idea: umbral de similitud", "Mayor coseno con las aves", np.linspace(.25, 1, 26), .72),
            (pa, pr, "La que usamos: ESC-50 en el índice", "Vecinos que son ave (%)", np.linspace(0, 100, 11), 50)]):
        f = 100 if lim == 50 else 1
        for d, c, n in ((dr, NARANJA, "Ruidos (368)"), (da, AZUL, "Aves (96)")):
            d = f * np.asarray(d)
            a.hist(d, rango, weights=np.full(len(d), 100 / len(d)), color=c, alpha=.6, label=n, edgecolor="white", lw=.6)
        a.axvline(lim, color=TINTA, lw=1, ls="--"); a.set_title(tit); a.set_xlabel(xl); a.grid(axis="y")
    ax[0].set_ylabel("Parte de los audios (%)"); ax[0].set_ylim(0, 22)
    fig.legend(*ax[0].get_legend_handles_labels(), fontsize=8, ncol=2, loc="lower center", bbox_to_anchor=(.5, -.16))
    ax[0].text(.71, 20, "0.72", ha="right", fontsize=8); ax[1].text(52, 44, "50 %", fontsize=8)
    guardar(fig, "rechazo")
    print("rechazo: aves", np.mean(np.array(pa) >= .5), "ruidos", np.mean(np.array(pr) < .5),
          "mejor umbral:", max(ca + list(cr), key=lambda u: np.mean(np.array(ca) >= u) + np.mean(cr < u)), "0.72:", np.mean(np.array(ca) >= .72), np.mean(cr < .72), "min", min(cr), min(ca))


def rocchio_prueba():
    G = np.array(sorted(set(GT)))
    C = np.vstack([rocchio.consulta_promedio(X[GT == g]) for g in G])

    def medir(q, y, fuera):
        m = ~np.isin(GT, fuera)
        rk = knn.grabaciones_parecidas(q[None], X[m], GT[m])
        rel = (M.especie[rk.index] == y).to_numpy()
        i, s = knn.buscar(q[None], X, 5)
        return rel[:5].mean(), average_precision_score(rel, rk.values), knn.votar(SP[i], s).index[0] == y

    R = {"antes": [], "usuales": [], "elegidos": []}
    for g, r in M[M.particion == "prueba"].iterrows():
        q = rocchio.consulta_promedio(prep(ventanas_de(g)))
        top = knn.grabaciones_parecidas(q[None], X, GT).index[:5].to_numpy()
        mk = (M.especie[top] == r.especie).to_numpy()
        R["antes"].append(medir(q, r.especie, top))
        for n, gam in (("usuales", .15), ("elegidos", .5)):
            R[n].append(medir(rocchio.rocchio(q, C[np.isin(G, top[mk])], C[np.isin(G, top[~mk])], 1, .75, gam), r.especie, top))
    R = {n: np.mean(v, 0) for n, v in R.items()}
    print("rocchio:", {n: np.round(v, 3) for n, v in R.items()})
    fig, ax = plt.subplots(figsize=(5.6, 2.5))
    for j, (n, c, et) in enumerate((("antes", "#9dc8f7", "Antes"), ("usuales", AZUL, "Después, γ = 0.15"), ("elegidos", "#0e3d7e", "Después, γ = 0.5"))):
        b = ax.bar(np.arange(3) + (j - 1) * .26, R[n], .24, color=c, label=et)
        for x in b:
            ax.text(x.get_x() + x.get_width() / 2, x.get_height() + .015, f"{x.get_height():.2f}", ha="center", fontsize=8, color=TINTA)
    ax.set_xticks(range(3), ["P@5", "mAP", "Exactitud"]); ax.set_ylim(0, 1.05); ax.grid(axis="y")
    ax.legend(fontsize=8, ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0))
    guardar(fig, "rocchio")


def del_sonido_al_vector():
    y = preproceso.cargar(RAIZ / M.archivo[EJEMPLO])
    f = Vt[(Vt.id_grabacion == EJEMPLO) & Vt.con_sonido].sort_values("rel_db").index[-1]
    i = int(Vt.inicio_s[f] / 3)
    v = preproceso.cortar(y)[i]
    mf = librosa.feature.mfcc(y=v, sr=preproceso.SR, n_mfcc=13, n_fft=2048, hop_length=512)
    fig, ax = plt.subplots(2, 2, figsize=(6.3, 4.2), gridspec_kw={"hspace": .6, "wspace": .28})
    ax = ax.ravel()
    ax[0].plot(np.arange(len(v))[::10] / preproceso.SR, v[::10], color=AZUL, lw=.5); ax[0].set_title("1. Onda: 144,000 muestras"); ax[0].set_yticks([])
    ax[1].imshow(mel_db(v, preproceso.SR), origin="lower", aspect="auto", cmap="Blues", extent=[0, 3, 0, 96], vmin=-60)
    ax[1].set_title("2. Espectrograma Mel"); ax[1].set_ylabel("Banda Mel")
    ax[2].imshow((mf - mf.mean(1, keepdims=True)) / mf.std(1, keepdims=True), origin="lower", aspect="auto", cmap="Blues", extent=[0, 3, .5, 13.5])
    ax[2].set_title("3. MFCC: 13 coeficientes"); ax[2].set_ylabel("Coeficiente"); ax[2].set_yticks([1, 5, 9, 13])
    ax[3].bar(range(1024), E[f], color=AZUL, width=1.6); ax[3].set_title("4. BirdNET: 1,024 números"); ax[3].set_xlabel("Posición en el vector"); ax[3].set_xlim(0, 1024)
    for a in ax[:3]: a.set_xlabel("Tiempo (segundos)"); a.set_xlim(0, 3)
    guardar(fig, "vector")


def mapa():
    elegidas = ["luis bienteveo", "paloma huilota", "chachalaca oriental", "gorrión doméstico"]
    fig, ax = plt.subplots(1, 2, figsize=(6.3, 3.0), gridspec_kw={"wspace": .06})
    for a, met, tit in zip(ax, ("mfcc", "birdnet"), ("MFCC", "BirdNET")):
        Xm, t, _ = knn.cargar_coleccion(met)
        m = t.especie.isin(elegidas).to_numpy()
        P = TSNE(2, metric="cosine", init="random", random_state=0, perplexity=30).fit_transform(Xm[m])
        for e, c, mk in zip(elegidas, (AZUL, NARANJA, AQUA, MORADO), "os^D"):
            s = (t.especie[m] == e).to_numpy(); a.scatter(P[s, 0], P[s, 1], s=9, color=c, marker=mk, alpha=.75, lw=0, label=e)
        a.set_title(tit); a.set_xticks([]); a.set_yticks([])
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, ncol=4, loc="lower center", fontsize=8, bbox_to_anchor=(.5, -.03), handletextpad=.2, columnspacing=1)
    guardar(fig, "mapa")


def rocchio_dibujo():
    q, si, no = np.array([.60, .50]), np.array([[.22, .86], [.32, .92], [.28, .76]]), np.array([[.92, .28], [.90, .16]])
    n = q + .75 * si.mean(0) - .5 * no.mean(0)
    u = lambda v: v / np.linalg.norm(v)
    fig, ax = plt.subplots(figsize=(3.9, 3.6))
    g = np.linspace(0, np.pi / 2, 100); ax.plot(np.cos(g), np.sin(g), color=GRIS, lw=1)
    for S, c, mk, et in ((si, AZUL, "o", "Se parece"), (no, NARANJA, "s", "No se parece")):
        P = np.array([u(s) for s in S]); ax.scatter(*P.T, color=c, marker=mk, s=45, label=et, zorder=3, edgecolor="white")
    for v, c, et, d in ((u(q), "#8a8a8a", "consulta q", (.02, -.02)), (u(n), TINTA, "consulta nueva q′", (.02, .02))):
        ax.annotate("", v, (0, 0), arrowprops={"arrowstyle": "-|>", "color": c, "lw": 1.6}); ax.text(v[0] + d[0], v[1] + d[1], et, fontsize=8.5, color=TINTA)
    ax.set_xlim(0, 1.25); ax.set_ylim(0, 1.15); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.legend(fontsize=8, loc="upper right")
    guardar(fig, "rocchio_dibujo")


if __name__ == "__main__":
    for f in (ventanas, parametros_y_confianza, rechazo_validacion, rocchio_prueba, del_sonido_al_vector, mapa, rocchio_dibujo):
        f()
