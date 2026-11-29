"""Fase 2 · Entrena el clasificador (módulo 05) con las ventanas de `coleccion`; valida con `validacion`.

No toca `prueba`. emb_birdnet.npy tiene una fila por ventana de ventanas.csv (módulo 03), así que
se filtra con una máscara (con_sonido) sin quitar filas: fila i del .npy = fila i del csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.clasificador import entrenar

if __name__ == "__main__":
    npy = RAIZ / "datos" / "emb_birdnet.npy"
    if not npy.exists():
        print(f"Falta {npy} (lo genera el módulo 03).")
        sys.exit(1)
    emb = np.load(npy)
    with open(RAIZ / "datos" / "ventanas.csv", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    if len(filas) != len(emb):
        print(f"ventanas.csv ({len(filas)}) y emb_birdnet.npy ({len(emb)}) no coinciden.")
        sys.exit(1)
    especies = sorted({f["especie"] for f in filas})

    def conjunto(particion):
        idx = [i for i, f in enumerate(filas) if f["particion"] == particion and f["con_sonido"] == "True"]
        return emb[idx], [filas[i]["especie"] for i in idx]

    X, y = conjunto("coleccion")
    X_val, y_val = conjunto("validacion")
    _, h = entrenar(X, y, X_val, y_val, especies)
    print(f"Accuracy validación (última época): {h.history['val_accuracy'][-1]:.3f}")
