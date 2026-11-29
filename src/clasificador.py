"""Módulo 05 · Clasificador: cabeza Keras sobre los vectores de BirdNET.

- Dense(128) + LeakyReLU + Dropout + Dense(n, softmax) (parte final de cnnmoda.py, sin Conv/MaxPool).
- Los vectores se normalizan L2 (igual que en el módulo 03), dentro de entrenar y clasificar.
- Para un audio con varias ventanas se promedian las probabilidades.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import keras
from keras import layers

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "modelos" / "clasificador.keras"

_cache = {}  # (modelo, especies) cargados de disco


def _l2(X):
    X = np.atleast_2d(np.asarray(X, dtype="float32"))
    return X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)


def construir(dim=1024, n_especies=12, dropout=0.3):
    modelo = keras.Sequential([
        layers.Input((dim,)),
        layers.Dense(128),
        layers.LeakyReLU(negative_slope=0.1),
        layers.Dropout(dropout),
        layers.Dense(n_especies, activation="softmax"),
    ])
    modelo.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    return modelo


def entrenar(X, y, X_val, y_val, especies, epocas=30, ruta=MODELO):
    """y, y_val: nombres de especie. Guarda .keras, _especies.json y _curvas.png junto a `ruta`."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    onehot = lambda nombres: np.eye(len(especies), dtype="float32")[[list(especies).index(n) for n in nombres]]
    X = _l2(X)
    modelo = construir(X.shape[1], len(especies))
    h = modelo.fit(X, onehot(y), validation_data=(_l2(X_val), onehot(y_val)),
                   epochs=epocas, batch_size=64, verbose=0)
    modelo.save(ruta)
    ruta.with_name(ruta.stem + "_especies.json").write_text(json.dumps(list(especies), ensure_ascii=False), encoding="utf-8")
    fig, ejes = plt.subplots(1, 2, figsize=(10, 4))
    for eje, m in zip(ejes, ["accuracy", "loss"]):
        eje.plot(h.history[m], label="train")
        eje.plot(h.history["val_" + m], label="val")
        eje.set_title(m)
        eje.set_xlabel("época")
        eje.legend()
    fig.savefig(ruta.with_name(ruta.stem + "_curvas.png"), dpi=100, bbox_inches="tight")
    plt.close(fig)
    return modelo, h


def clasificar(vectores, modelo=None, especies=None):
    """vectores: (n_ventanas, dim) de un audio (o un vector 1D). Regresa {especie: prob}, suma 1."""
    if modelo is None or especies is None:
        if not _cache:
            _cache["m"] = keras.models.load_model(MODELO)
            _cache["e"] = json.loads(MODELO.with_name(MODELO.stem + "_especies.json").read_text(encoding="utf-8"))
        modelo = _cache["m"] if modelo is None else modelo
        especies = _cache["e"] if especies is None else especies
    p = modelo.predict(_l2(vectores), verbose=0).mean(axis=0)
    return {e: float(x) for e, x in zip(especies, p / p.sum())}
