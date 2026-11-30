"""Módulo 04 · Recuperación kNN y votación.

Una consulta es un audio (varias ventanas de 3 s con sonido). Para cada ventana:

1. Buscar las k ventanas de la colección con el coseno más alto:

       cos(q, x) = q · x        (los vectores ya vienen normalizados a norma 1)

2. Cada vecino vota por su especie. Juntamos los votos de todas las ventanas
   y los dividimos entre el total, así suman 1:

       votos(especie) = (votos que recibió la especie) / (k · número de ventanas)

   - simple:    cada vecino vale 1
   - ponderada: cada vecino vale su coseno (los más parecidos pesan más)

   Ejemplo: 4 de los 5 vecinos son mosquero cardenal → mosquero 0.8 (80%).

3. Como evidencia, las grabaciones de la colección más parecidas: para cada
   grabación, el coseno más alto entre alguna de sus ventanas y alguna de la consulta.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.preprocessing import StandardScaler

from src.embeddings import normalizar

RAIZ = Path(__file__).resolve().parent.parent
K = 5                  # elegido en validación (notebooks/04_recuperacion_knn.ipynb)
PONDERADA = False      # votación simple: cada vecino vale 1 (la ponderada no mejoró en validación)


def cargar_coleccion(metodo="birdnet"):
    """Vectores normalizados de la colección (solo ventanas con sonido) y su tabla.

    Regresa (X, tabla, preparar):
      X        matriz (n, D) de la colección, ya normalizada
      tabla    las filas de ventanas.csv que corresponden a X
      preparar función que deja cualquier vector crudo listo para comparar con X
    """
    ventanas = pd.read_csv(RAIZ / "datos" / "ventanas.csv")
    crudo = np.load(RAIZ / "datos" / f"emb_{metodo}.npy")
    col = (ventanas.con_sonido & (ventanas.particion == "coleccion")).to_numpy()

    if metodo == "mfcc":   # MFCC se estandariza (con la colección) antes de normalizar
        escalador = StandardScaler().fit(crudo[col])
        def preparar(V): return normalizar(escalador.transform(np.atleast_2d(V)))
    else:
        def preparar(V): return normalizar(np.atleast_2d(V))

    return preparar(crudo[col]), ventanas[col].reset_index(drop=True), preparar


def buscar(Q, X, k=K):
    """Para cada fila de Q, los índices de sus k vecinos en X y su coseno. Ambos (m, k)."""
    S = np.atleast_2d(Q) @ X.T
    idx = np.argsort(-S, axis=1)[:, :k]
    return idx, np.take_along_axis(S, idx, axis=1)


def votar(especies_vecinos, sims, ponderada=PONDERADA):
    """Puntuación por especie entre 0 y 1 (suman 1), de mayor a menor."""
    pesos = np.asarray(sims, dtype=float) if ponderada else np.ones(np.shape(sims))
    votos = pd.Series(np.ravel(pesos)).groupby(np.ravel(especies_vecinos)).sum()
    return (votos / votos.sum()).sort_values(ascending=False)


def grabaciones_parecidas(Q, X, grabacion_de_X):
    """Coseno más alto de cada grabación de la colección con la consulta, de mayor a menor."""
    S = np.atleast_2d(Q) @ X.T
    return pd.Series(S.max(axis=0)).groupby(np.asarray(grabacion_de_X)).max().sort_values(ascending=False)
