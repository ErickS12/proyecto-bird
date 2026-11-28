"""Módulo 02 · Preprocesamiento: cortar el audio en ventanas de 3 s y medir su energía (RMS).

Se usa igual para la colección y para el audio que sube el usuario.

RMS (raíz cuadrática media) de una ventana con N muestras x_1 … x_N:

    RMS = sqrt( (x_1² + x_2² + … + x_N²) / N )

En decibeles (dB), que es como lo escucha el oído:

    RMS_dB = 20 · log10(RMS)

    0 dB   = la señal más fuerte posible
    -60 dB = casi silencio
"""
import numpy as np
import librosa

SR = 48_000        # BirdNET trabaja a 48 kHz
DURACION = 3.0     # segundos por ventana, igual que BirdNET
MAX_SEGUNDOS = 60  # de cada grabación usamos como máximo el primer minuto
UMBRAL_REL_DB = -15  # una ventana se queda si está a 15 dB o menos de la más fuerte de su grabación
                     # (elegido con datos en notebooks/02_preprocesamiento.ipynb)


def cargar(ruta, max_s=MAX_SEGUNDOS):
    """Lee el audio en mono a 48 kHz (solo los primeros max_s segundos)."""
    y, _ = librosa.load(ruta, sr=SR, mono=True, duration=max_s)
    return y


def cortar(y, sr=SR, dur=DURACION):
    """Lista de ventanas completas de `dur` segundos (la última, si queda incompleta, se descarta)."""
    n = int(sr * dur)
    return [y[i:i + n] for i in range(0, len(y) - n + 1, n)]


def rms_db(ventana):
    """Energía de la ventana en decibeles."""
    rms = np.sqrt(np.mean(ventana ** 2))
    return 20 * np.log10(rms + 1e-10)   # +1e-10 para no sacar log(0) en silencio total


def medir(ruta):
    """Para una grabación: lista de (inicio_s, rms_db) de cada ventana."""
    y = cargar(ruta)
    return [(i * DURACION, rms_db(v)) for i, v in enumerate(cortar(y))]


def ventanas_con_sonido(y, sr=SR, umbral=UMBRAL_REL_DB):
    """Las ventanas que pasan el filtro: a `umbral` dB o menos de la más fuerte.

    Regresa una lista de (inicio_s, ventana). Si el audio dura menos de 3 s, regresa [].
    """
    vs = cortar(y, sr)
    if not vs:
        return []
    dbs = [rms_db(v) for v in vs]
    maximo = max(dbs)
    return [(i * DURACION, v) for i, (v, db) in enumerate(zip(vs, dbs)) if db - maximo >= umbral]
