"""Módulo 02 · Separar las grabaciones en colección, validación y prueba (60 / 20 / 20).

- colección  (60%): los cantos donde el buscador busca, y con los que se entrena el clasificador.
- validación (20%): para elegir k, el peso w, el umbral de rechazo, etc.
- prueba     (20%): solo para las métricas finales. Se usa UNA vez, al final.

Reglas:
1. Se separa por GRABACIÓN, no por ventana: todas las ventanas de una grabación quedan en el
   mismo conjunto. Si no, el buscador encontraría "a sí misma" otra ventana de la misma grabación
   y las métricas saldrían infladas (fuga de datos).
2. Por especie: cada especie queda con la misma proporción en los tres conjuntos.
3. Las grabaciones de fuera de México (momoto de Honduras y Guatemala) van solo a la colección,
   para que la prueba sea 100% de México.
4. Se respeta la mezcla de fuentes (xeno-canto / iNaturalist) en cada conjunto.
5. Semilla fija: siempre sale la misma separación, en cualquier computadora.
"""
import pandas as pd
from sklearn.model_selection import train_test_split

SEMILLA = 42
FRACCION_VALIDACION = 0.2
FRACCION_PRUEBA = 0.2


def _partir(indices, fuentes, n, semilla):
    """Separa n elementos de `indices`, manteniendo la mezcla de fuentes si se puede."""
    estratos = fuentes if fuentes.value_counts().min() >= 2 else None
    resto, elegidos = train_test_split(indices, test_size=n, stratify=estratos, random_state=semilla)
    return list(resto), list(elegidos)


def separar(meta, semilla=SEMILLA):
    """Regresa una Serie con 'coleccion', 'validacion' o 'prueba' para cada grabación de `meta`."""
    conjunto = pd.Series("coleccion", index=meta.index)
    for especie, grupo in meta.groupby("especie"):
        n_prueba = round(FRACCION_PRUEBA * len(grupo))
        n_validacion = round(FRACCION_VALIDACION * len(grupo))
        mexico = grupo[grupo["pais"] == "Mexico"]   # las de otros países se quedan en colección

        resto, prueba = _partir(mexico.index, mexico["fuente"], n_prueba, semilla)
        _, validacion = _partir(pd.Index(resto), mexico.loc[resto, "fuente"], n_validacion, semilla)

        conjunto[prueba] = "prueba"
        conjunto[validacion] = "validacion"
    return conjunto
