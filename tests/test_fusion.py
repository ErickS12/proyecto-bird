"""Pruebas del módulo 06 con datos sintéticos.

Uso:  python -m unittest tests.test_fusion     o     python tests/test_fusion.py
"""
import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.fusion import es_ave, fusionar, resultado, elegir_w, elegir_umbral

VOTOS = pd.Series({"a": 0.8, "b": 0.2})  # formato de knn.votar
PROBS = {"a": 0.1, "b": 0.7, "c": 0.2}   # formato de clasificador.clasificar


class TestFusion(unittest.TestCase):
    def test_extremos(self):
        self.assertAlmostEqual(fusionar(VOTOS, PROBS, 1)["a"], 0.8)
        self.assertAlmostEqual(fusionar(VOTOS, PROBS, 1)["c"], 0.0)
        self.assertAlmostEqual(fusionar(VOTOS, PROBS, 0)["b"], 0.7)

    def test_suma_uno(self):
        for w in (0, 0.3, 1):
            self.assertAlmostEqual(sum(fusionar(VOTOS, PROBS, w).values()), 1)

    def test_es_ave(self):
        self.assertTrue(es_ave(0.6, 0.5))
        self.assertTrue(es_ave(0.5, 0.5))
        self.assertFalse(es_ave(0.4, 0.5))

    def test_coinciden(self):
        r = resultado(VOTOS, PROBS, 0.5, 0.9, 0.5)
        self.assertFalse(r["coinciden"])
        r = resultado(VOTOS, {"a": 0.6, "b": 0.4}, 0.5, 0.9, 0.5)
        self.assertTrue(r["coinciden"])
        self.assertEqual(r["especie"], "a")
        self.assertAlmostEqual(r["porcentaje"], 70)

    def test_rechazo_antes_de_fusion(self):
        r = resultado(VOTOS, PROBS, 0.5, 0.1, 0.5)
        self.assertEqual(r, {"es_ave": False, "especie": None, "porcentaje": None, "coinciden": None})

    def test_elegir_w(self):
        # kNN acierta siempre, clasificador falla: desde w=0.5 ya acierta todo (empate: la menor w)
        casos = [({"a": 0.9, "b": 0.1}, {"a": 0.2, "b": 0.8}, "a"),
                 ({"a": 0.1, "b": 0.9}, {"a": 0.8, "b": 0.2}, "b")]
        self.assertEqual(elegir_w(casos), 0.5)
        casos_clf = [(v, c, "b" if real == "a" else "a") for v, c, real in casos]
        self.assertEqual(elegir_w(casos_clf), 0.0)

    def test_elegir_umbral(self):
        t = elegir_umbral([0.7, 0.8, 0.9], [0.1, 0.2, 0.3])
        self.assertTrue(0.3 < t <= 0.7)


if __name__ == "__main__":
    unittest.main()
