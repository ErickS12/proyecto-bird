"""Pruebas del módulo 07 con vectores de 2 números.

Uso:  python -m unittest tests.test_rocchio     o     python tests/test_rocchio.py
"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.rocchio import A, B, G, consulta_promedio, rocchio

Q = np.array([0.6, 0.8])
ESTE, NORTE = np.array([1.0, 0.0]), np.array([0.0, 1.0])


class TestRocchio(unittest.TestCase):
    def test_valores_elegidos(self):
        self.assertEqual((A, B, G), (1.0, 0.75, 0.5))

    def test_formula(self):
        # 1·(0.6, 0.8) + 0.75·(0, 1) − 0.5·(1, 0) = (0.1, 1.55)
        esperado = np.array([0.1, 1.55]) / np.hypot(0.1, 1.55)
        np.testing.assert_allclose(rocchio(Q, [NORTE], [ESTE]), esperado, rtol=1e-5)

    def test_promedia_las_marcas(self):
        np.testing.assert_allclose(rocchio(Q, [NORTE, NORTE, NORTE], []), rocchio(Q, [NORTE], []), rtol=1e-6)

    def test_sin_marcas_no_cambia(self):
        np.testing.assert_allclose(rocchio(Q, [], []), Q, rtol=1e-5)

    def test_solo_se_parece_acerca(self):
        self.assertGreater(rocchio(Q, [NORTE], []) @ NORTE, Q @ NORTE)

    def test_solo_no_se_parece_aleja(self):
        self.assertLess(rocchio(Q, [], [ESTE]) @ ESTE, Q @ ESTE)

    def test_mide_1_y_no_modifica_la_consulta(self):
        q = Q.copy()
        self.assertAlmostEqual(float(np.linalg.norm(rocchio(q, [NORTE], [ESTE]))), 1, places=5)
        np.testing.assert_array_equal(q, Q)


class TestConsultaPromedio(unittest.TestCase):
    def test_todas_las_ventanas_pesan_igual(self):
        # la segunda ventana es 10 veces más larga, pero se normaliza antes de promediar
        np.testing.assert_allclose(consulta_promedio([[1.0, 0.0], [0.0, 10.0]]), [np.sqrt(0.5)] * 2, rtol=1e-5)

    def test_una_ventana(self):
        np.testing.assert_allclose(consulta_promedio([[3.0, 4.0]]), Q, rtol=1e-5)


if __name__ == "__main__":
    unittest.main()
