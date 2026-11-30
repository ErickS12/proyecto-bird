"""Módulo 06 (umbral de rechazo): vectores de BirdNET de los sonidos de ESC-50.

Cada audio de ESC-50 dura 5 s, así que da UNA ventana de 3 s (la primera, igual que
cortaría la página el audio del usuario).

Escribe datos/emb_esc50.npy: matriz (1840, 1024); la fila i es la fila i de datos/esc50.csv.

Uso:  .venv\\Scripts\\python scripts/fase2_embeddings_esc50.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.preproceso import cargar, cortar  # noqa: E402
from src.embeddings import cargar_birdnet, vectores_birdnet  # noqa: E402


def main():
    esc = pd.read_csv(RAIZ / "datos" / "esc50.csv")
    modelo = cargar_birdnet()
    E = np.zeros((len(esc), modelo.get_embeddings_dim()), dtype=np.float32)
    grupo = 200
    for k in range(0, len(esc), grupo):
        vs = [cortar(cargar(RAIZ / a))[0] for a in esc.archivo[k:k + grupo]]
        E[k:k + len(vs)] = vectores_birdnet(modelo, vs)
        print(f"{min(k + grupo, len(esc))}/{len(esc)} audios")
    np.save(RAIZ / "datos" / "emb_esc50.npy", E)
    print("ESC-50:", E.shape)


if __name__ == "__main__":
    main()
