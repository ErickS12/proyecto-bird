"""Pruebas del módulo 04 con vectores de 2 números y una colección falsa en carpeta temporal.

Uso:  python -m unittest tests.test_knn     o     python tests/test_knn.py
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import knn

X = np.array([[1.0, 0.0], [0.8, 0.6], [0.0, 1.0]])  # ya miden 1


class TestBuscar(unittest.TestCase):
    def test_orden_y_coseno(self):
        idx, sims = knn.buscar(np.array([[1.0, 0.0]]), X, k=2)
        self.assertEqual(idx.tolist(), [[0, 1]])
        np.testing.assert_allclose(sims, [[1.0, 0.8]])

    def test_vector_suelto(self):
        idx, sims = knn.buscar(np.array([0.0, 1.0]), X, k=1)
        self.assertEqual((idx.shape, sims.shape, idx[0, 0]), ((1, 1), (1, 1), 2))

    def test_k_mayor_que_coleccion(self):
        self.assertEqual(knn.buscar(X, X, k=10)[0].shape, (3, 3))


class TestVotar(unittest.TestCase):
    def test_simple_junta_ventanas(self):
        v = knn.votar([["a", "a", "b", "a", "a"], ["a", "c", "b", "a", "a"]], np.ones((2, 5)))
        self.assertEqual(v.index[0], "a")
        self.assertAlmostEqual(v["a"], 0.7)
        self.assertAlmostEqual(v.sum(), 1)

    def test_simple_ignora_el_coseno(self):
        self.assertAlmostEqual(knn.votar(["a", "b", "b"], [0.9, 0.1, 0.1])["b"], 2 / 3)

    def test_ponderada(self):
        v = knn.votar(["a", "b", "b"], [0.9, 0.1, 0.1], ponderada=True)
        self.assertEqual(v.index[0], "a")
        self.assertAlmostEqual(v["a"], 0.9 / 1.1)


class TestEvidencia(unittest.TestCase):
    def test_maximo_por_grabacion(self):
        r = knn.grabaciones_parecidas(np.array([[1.0, 0.0], [0.0, 1.0]]), X, ["g1", "g2", "g1"])
        self.assertEqual(sorted(r.index), ["g1", "g2"])  # g1 sale una vez aunque tenga dos ventanas
        self.assertAlmostEqual(r["g1"], 1.0)
        self.assertAlmostEqual(r["g2"], 0.8)
        self.assertEqual(r.index[0], "g1")


class TestCargarColeccion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        datos = Path(tmp.name) / "datos"
        datos.mkdir()
        pd.DataFrame({"id_grabacion": ["g1", "g1", "g2", "g3"], "especie": list("aabb"),
                      "con_sonido": [True, False, True, True],
                      "particion": ["coleccion", "coleccion", "coleccion", "prueba"]}).to_csv(datos / "ventanas.csv", index=False)
        self.crudo = np.array([[3.0, 4.0], [9.0, 9.0], [5.0, 12.0], [1.0, 0.0]])
        for m in ("birdnet", "mfcc"):
            np.save(datos / f"emb_{m}.npy", self.crudo)
        p = mock.patch.object(knn, "RAIZ", Path(tmp.name))
        p.start()
        self.addCleanup(p.stop)

    def test_solo_coleccion_con_sonido_y_norma_1(self):
        col, tabla, preparar = knn.cargar_coleccion("birdnet")
        self.assertEqual(tabla.id_grabacion.tolist(), ["g1", "g2"])  # sin la silenciosa ni la de prueba
        np.testing.assert_allclose(col, [[0.6, 0.8], [5 / 13, 12 / 13]], rtol=1e-6)
        np.testing.assert_allclose(preparar([0.0, 2.0]), [[0.0, 1.0]], atol=1e-6)

    def test_mfcc_se_estandariza_con_la_coleccion(self):
        col, _, preparar = knn.cargar_coleccion("mfcc")
        s = 1 / np.sqrt(2)
        np.testing.assert_allclose(col, [[-s, -s], [s, s]], rtol=1e-5)
        np.testing.assert_allclose(preparar([4.0, 12.0]), [[0.0, 1.0]], atol=1e-5)  # media 4 y 8


if __name__ == "__main__":
    unittest.main()
