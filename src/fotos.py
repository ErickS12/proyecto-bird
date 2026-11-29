"""Módulo 08 · Galería de fotos según la puntuación por especie.

- Reparte las n fotos en proporción a la puntuación (método del mayor residuo: la suma es
  exactamente n; las especies con puntuación 0 no salen).
- Si una especie tiene menos fotos que su cuota, lo que sobra pasa a la siguiente más probable.
- Dentro de cada especie se respeta `orden` de datos/fotos.csv (las más votadas en iNaturalist primero).
- Cada foto lleva su pie con autor y licencia: es el formato (ruta, pie) de gr.Gallery.
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FOTOS_CSV = RAIZ / "datos" / "fotos.csv"


def cargar_fotos(ruta=FOTOS_CSV):
    """Regresa {especie: [fila, ...]} con las filas de fotos.csv ordenadas por `orden`."""
    fotos = {}
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            fotos.setdefault(fila["especie"], []).append(fila)
    for lista in fotos.values():
        lista.sort(key=lambda fila: int(fila["orden"]))
    return fotos


def _cuotas(puntuaciones, n):
    """Mayor residuo: parte entera de n*p/suma y las que faltan a los residuos más grandes."""
    activas = {e: p for e, p in puntuaciones.items() if p > 0}
    total = sum(activas.values())
    exactas = {e: n * p / total for e, p in activas.items()}
    cuotas = {e: int(x) for e, x in exactas.items()}
    faltan = n - sum(cuotas.values())
    for e in sorted(exactas, key=lambda e: (exactas[e] - cuotas[e], activas[e]), reverse=True)[:faltan]:
        cuotas[e] += 1
    return cuotas


def fotos_para(puntuaciones, n=9, fotos=None, minimo=0.15):
    """Regresa n fotos como [(ruta_absoluta, pie)], más fotos de la especie más probable."""
    fotos = cargar_fotos() if fotos is None else fotos
    # Una foto de una especie poco probable confunde; la duda se muestra con el % en texto.
    positivas = {e: p for e, p in puntuaciones.items() if p > 0}
    total = sum(positivas.values())
    pasan = {e: p for e, p in positivas.items() if p / total >= minimo}
    if positivas and not pasan:
        top = max(positivas, key=positivas.get)
        pasan = {top: positivas[top]}
    puntuaciones = pasan
    cuotas = _cuotas(puntuaciones, n)
    por_probabilidad = sorted(cuotas, key=lambda e: puntuaciones[e], reverse=True)
    elegidas = {e: fotos.get(e, [])[:cuotas[e]] for e in por_probabilidad}
    faltan = n - sum(len(v) for v in elegidas.values())
    for e in por_probabilidad:  # el sobrante pasa a la siguiente más probable que tenga fotos
        if faltan <= 0:
            break
        mas = fotos.get(e, [])[len(elegidas[e]):len(elegidas[e]) + faltan]
        elegidas[e] += mas
        faltan -= len(mas)
    return [(str(RAIZ / f["archivo"]), f"{e} · foto: {f['autor']} ({f['licencia']})")
            for e in por_probabilidad for f in elegidas[e]]
