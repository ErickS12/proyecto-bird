"""Módulo 06 · Rechazo "no es un ave" (parte A).

Idea: meter sonidos que NO son aves (ESC-50: perros, lluvia, motores…) en el mismo
buscador que los cantos. Si la mayoría de los vecinos de la consulta son ruidos,
no es un ave, y el ruido con más votos dice "a qué se parece".

    puntaje_ave = (vecinos que son ave) / (todos los vecinos)

    es_ave  si  puntaje_ave ≥ 0.5

Es compatible con fusion.es_ave(puntaje, umbral) del módulo 06 (parte B):
    fusion.es_ave(puntaje_ave(Q), UMBRAL_AVE)

ESC-50 viene dividido en 5 "folds"; usamos 1–3 como índice de ruidos,
4 para validación y 5 para prueba (igual que colección / validación / prueba de las aves).
"""
import numpy as np
import pandas as pd

from src.embeddings import normalizar
from src.knn import RAIZ, K, buscar

UMBRAL_AVE = 0.5   # mitad o más de los vecinos son ave → es ave (elegido en notebooks/06_rechazo.ipynb)
PARTICION_ESC50 = {1: "coleccion", 2: "coleccion", 3: "coleccion", 4: "validacion", 5: "prueba"}


def cargar_ruidos(particion="coleccion"):
    """Vectores normalizados de ESC-50 de una partición y su tabla (archivo, categoria, …)."""
    esc = pd.read_csv(RAIZ / "datos" / "esc50.csv")
    E = np.load(RAIZ / "datos" / "emb_esc50.npy")
    m = (esc.fold.map(PARTICION_ESC50) == particion).to_numpy()
    return normalizar(E[m]), esc[m].reset_index(drop=True)


def vecinos_con_ruidos(Q, X_aves, X_ruidos, k=K):
    """Busca en aves + ruidos juntos. Regresa (es_ruido, idx_ruido) de cada vecino, ambos (m, k).

    idx_ruido es la fila en X_ruidos (o -1 si el vecino es un ave).
    """
    idx, _ = buscar(Q, np.vstack([X_aves, X_ruidos]), k)
    es_ruido = idx >= len(X_aves)
    return es_ruido, np.where(es_ruido, idx - len(X_aves), -1)


def puntaje_ave(Q, X_aves, X_ruidos, k=K):
    """Fracción de vecinos que son ave (0 = puro ruido, 1 = puro canto)."""
    es_ruido, _ = vecinos_con_ruidos(Q, X_aves, X_ruidos, k)
    return float(1 - es_ruido.mean())


def se_parece_a(Q, X_ruidos, tabla_ruidos, k=K):
    """La categoría de ESC-50 con más votos entre los k vecinos de cada ventana (solo ruidos)."""
    idx, _ = buscar(Q, X_ruidos, k)
    votos = pd.Series(tabla_ruidos.categoria.to_numpy()[idx].ravel()).value_counts()
    return votos.index[0]
