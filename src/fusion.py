"""Módulo 06 · Fusión y rechazo "no es un ave".

- Rechazo (va ANTES de la fusión): es_ave si `rechazo.puntaje_ave` (fracción de vecinos que son ave, con ESC-50 en el buscador) ≥ `rechazo.UMBRAL_AVE`.
- Fusión: puntuación(especie) = w · votos_kNN + (1 − w) · prob_clasificador.
- w (0 a 1, paso 0.1) y umbral se eligen en VALIDACIÓN, nunca en prueba.
- votos: lo que regresa knn.votar (pd.Series, suma 1); probs: lo que regresa clasificador.clasificar (dict, suma 1).
"""
import numpy as np

W_PASOS = [round(i / 10, 1) for i in range(11)]


def es_ave(similitud_max, umbral):
    return bool(similitud_max >= umbral)


def fusionar(votos, probs, w):
    """Regresa {especie: puntuación}, suma 1 si votos y probs suman 1."""
    votos, probs = dict(votos), dict(probs)
    return {e: w * votos.get(e, 0.0) + (1 - w) * probs.get(e, 0.0) for e in set(votos) | set(probs)}


def resultado(votos, probs, w, similitud_max, umbral):
    """Rechazo primero: si no es ave no hay especie. Si es ave: especie, porcentaje y coinciden."""
    if not es_ave(similitud_max, umbral):
        return {"es_ave": False, "especie": None, "porcentaje": None, "coinciden": None}
    puntos = fusionar(votos, probs, w)
    especie = max(puntos, key=puntos.get)
    coinciden = max(dict(votos), key=dict(votos).get) == max(probs, key=probs.get)
    return {"es_ave": True, "especie": especie, "porcentaje": 100 * puntos[especie], "coinciden": coinciden}


def elegir_w(casos, pasos=W_PASOS):
    """casos: [(votos, probs, especie_real)] de VALIDACIÓN. Regresa la w con más aciertos (empate: la menor)."""
    def aciertos(w):
        return sum(max(p := fusionar(v, c, w), key=p.get) == real for v, c, real in casos)
    return max(pasos, key=lambda w: (aciertos(w), -w))


def elegir_umbral(sim_aves, sim_no_aves):
    """Umbral de VALIDACIÓN que maximiza (TPR + TNR) / 2; es_ave = similitud >= umbral."""
    a, n = np.asarray(sim_aves), np.asarray(sim_no_aves)
    candidatos = np.unique(np.concatenate([a, n]))
    return float(max(candidatos, key=lambda t: ((a >= t).mean() + (n < t).mean()) / 2))
