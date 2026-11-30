"""Fase 1 · Módulo 03: convierte cada ventana de datos/ventanas.csv en dos vectores.

Escribe:
  datos/emb_birdnet.npy  matriz (N, 1024)  vectores de BirdNET
  datos/emb_mfcc.npy     matriz (N, 26)    media y desviación de 13 MFCC

La fila i de cada matriz es la ventana i de ventanas.csv (incluye también las
ventanas sin sonido, para que el orden sea el mismo; se filtran con con_sonido).
Se guardan SIN normalizar: la normalización se hace al buscar (módulo 04).

Uso:  .venv\\Scripts\\python scripts/fase1_embeddings.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.preproceso import cargar, cortar  # noqa: E402
from src.embeddings import cargar_birdnet, vectores_birdnet, vector_mfcc  # noqa: E402

METADATOS = RAIZ / "datos" / "metadatos.csv"
VENTANAS = RAIZ / "datos" / "ventanas.csv"


def main():
    meta = pd.read_csv(METADATOS)
    ventanas = pd.read_csv(VENTANAS)
    modelo = cargar_birdnet()

    archivo = dict(zip(meta.id_grabacion, meta.archivo))
    fila = {iv: i for i, iv in enumerate(ventanas.id_ventana)}
    B = np.zeros((len(ventanas), modelo.get_embeddings_dim()), dtype=np.float32)
    M = np.zeros((len(ventanas), 26), dtype=np.float32)
    listas = np.zeros(len(ventanas), dtype=bool)

    grabaciones = list(ventanas.id_grabacion.unique())
    grupo = 25  # grabaciones por lote (BirdNET es más rápido con muchas ventanas juntas)
    for k in range(0, len(grabaciones), grupo):
        ids, vs = [], []
        for g in grabaciones[k:k + grupo]:
            for i, v in enumerate(cortar(cargar(RAIZ / archivo[g]))):
                ids.append(fila[f"{g}_{i:02d}"])
                vs.append(v)
        B[ids] = vectores_birdnet(modelo, vs)
        M[ids] = np.array([vector_mfcc(v) for v in vs])
        listas[ids] = True
        print(f"{min(k + grupo, len(grabaciones))}/{len(grabaciones)} grabaciones")

    assert listas.all(), "faltan ventanas"
    np.save(RAIZ / "datos" / "emb_birdnet.npy", B)
    np.save(RAIZ / "datos" / "emb_mfcc.npy", M)
    print("BirdNET:", B.shape, " MFCC:", M.shape)


if __name__ == "__main__":
    main()
