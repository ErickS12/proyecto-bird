"""Pruebas del módulo 05 con vectores sintéticos (guardan en carpeta temporal).

Uso:  python -m unittest tests.test_clasificador     o     python tests/test_clasificador.py
"""
import sys
import tempfile
import unittest
from pathlib import Path

import keras
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.clasificador import entrenar, clasificar

ESPECIES = ["a", "b", "c"]
DIM = 16


def datos(n, semilla):
    rng = np.random.default_rng(semilla)
    centros = np.eye(DIM)[:3] * 5
    X = np.vstack([c + rng.normal(0, 0.5, (n, DIM)) for c in centros])
    return X, [e for e in ESPECIES for _ in range(n)]


class TestClasificador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.ruta = Path(cls.tmp.name) / "clasificador.keras"
        keras.utils.set_random_seed(0)  # pesos iniciales fijos: sin semilla el test fallaba a veces
        X, y = datos(40, 0)
        Xv, yv = datos(10, 1)
        cls.modelo, _ = entrenar(X, y, Xv, yv, ESPECIES, epocas=30, ruta=cls.ruta)
        cls.Xp, _ = datos(5, 2)  # 5 ventanas por especie, en orden a, b, c

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_archivos(self):
        for nombre in ["clasificador.keras", "clasificador_especies.json", "clasificador_curvas.png"]:
            self.assertTrue((self.ruta.parent / nombre).exists(), nombre)

    def test_dict_suma_uno_y_acierta(self):
        res = clasificar(self.Xp[5:10], self.modelo, ESPECIES)
        self.assertEqual(set(res), set(ESPECIES))
        self.assertAlmostEqual(sum(res.values()), 1.0, places=5)
        self.assertEqual(max(res, key=res.get), "b")

    def test_promedia_ventanas(self):
        mezcla = clasificar(self.Xp[[0, 1, 2, 10, 11]], self.modelo, ESPECIES)
        self.assertEqual(max(mezcla, key=mezcla.get), "a")
        self.assertGreater(mezcla["c"], 0.2)

    def test_vector_1d(self):
        res = clasificar(self.Xp[10], self.modelo, ESPECIES)
        self.assertEqual(max(res, key=res.get), "c")


if __name__ == "__main__":
    unittest.main()
