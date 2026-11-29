"""Módulo 03 · Embeddings: convertir cada ventana de 3 s en un vector de números (su "huella").

Dos formas, para compararlas en el experimento E1:

1. MFCC (la de la práctica de sonidos). De la matriz MFCC (13 coeficientes × tiempo)
   se saca la media y la desviación estándar de cada coeficiente:

       v = [μ_1, …, μ_13, σ_1, …, σ_13]   → 26 números

2. BirdNET: una red neuronal ya entrenada con millones de cantos. Su penúltima capa
   da un vector de 1024 números por ventana de 3 s.

Para comparar vectores con coseno conviene que todos midan 1 (norma L2):

       v_norm = v / ||v||        con ||v|| = sqrt(v_1² + v_2² + … + v_D²)
"""
import numpy as np
import librosa

from src.preproceso import SR

N_MFCC = 13


def vector_mfcc(ventana, sr=SR, n_mfcc=N_MFCC):
    """Media y desviación de cada coeficiente MFCC → vector de 2·n_mfcc (26)."""
    mfcc = librosa.feature.mfcc(y=ventana, sr=sr, n_mfcc=n_mfcc, n_fft=2048, hop_length=512)
    return np.concatenate([mfcc.mean(axis=1), mfcc.std(axis=1)])


def cargar_birdnet():
    """Carga BirdNET 2.4 (sin TensorFlow, con LiteRT)."""
    import birdnet
    return birdnet.load("acoustic", "2.4", "tf", library="litert")


def vectores_birdnet(modelo, ventanas, sr=SR):
    """Un vector de 1024 por ventana de 3 s → matriz (n_ventanas, 1024).

    Cada ventana se le pasa a BirdNET como un audio aparte, así la fila i
    corresponde exactamente a la ventana i.
    """
    res = modelo.encode_arrays([(v, sr) for v in ventanas], batch_size=32)
    return np.asarray(res.embeddings[:, 0, :], dtype=np.float32)


def normalizar(X):
    """Divide cada fila entre su norma para que mida 1 (norma L2)."""
    X = np.asarray(X, dtype=np.float32)
    return X / (np.linalg.norm(X, axis=-1, keepdims=True) + 1e-10)
