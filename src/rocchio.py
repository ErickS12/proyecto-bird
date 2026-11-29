"""Módulo 07 · Retroalimentación de relevancia (Rocchio).

El usuario escucha la evidencia y marca cada grabación como "se parece" (relevante)
o "no se parece" (no relevante). Con eso movemos la consulta:

    q' = a·q + b·promedio(relevantes) − g·promedio(no_relevantes)

    q   consulta original (promedio de las ventanas del usuario)
    a   cuánto conservamos de la consulta original
    b   cuánto nos acercamos a lo que SÍ se parece
    g   cuánto nos alejamos de lo que NO se parece

Luego se normaliza q' y se vuelve a buscar con el módulo 04.
"""
import numpy as np

from src.embeddings import normalizar

A, B, G = 1.0, 0.75, 0.5    # elegidos en validación (notebooks/07_rocchio.ipynb); los de clase son 1, 0.75, 0.15


def consulta_promedio(V):
    """Un solo vector para toda la consulta: el promedio de sus ventanas, normalizado."""
    return normalizar(np.mean(normalizar(V), axis=0))


def rocchio(q, relevantes, no_relevantes, a=A, b=B, g=G):
    """Consulta nueva a partir de los vectores marcados (listas o matrices, pueden estar vacías)."""
    nueva = a * np.asarray(q, dtype=float)
    if len(relevantes):
        nueva = nueva + b * np.mean(relevantes, axis=0)
    if len(no_relevantes):
        nueva = nueva - g * np.mean(no_relevantes, axis=0)
    return normalizar(nueva)
