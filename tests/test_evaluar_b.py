"""Prueba de scripts/fase3_evaluar_b.py con datos falsos (3 especies, sin BirdNET)."""
import sys
import tempfile
import unittest
from pathlib import Path

import keras
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
from fase3_evaluar_b import evaluar
from src import fusion

ESPECIES = ["a", "b", "c"]
DIM = 16


def falso():
    rng = np.random.default_rng(0)
    filas, vecs = [], []
    for part, n_graba in [("coleccion", 20), ("validacion", 3), ("prueba", 3)]:
        for k, e in enumerate(ESPECIES):
            for g in range(n_graba):
                for v in range(4):
                    filas.append(dict(id_ventana=len(filas), id_grabacion=f"{part}-{e}-{g}", especie=e,
                                      inicio_s=3.0 * v, con_sonido=True, particion=part))
                    vecs.append(np.eye(DIM)[k] * 5 + rng.normal(0, 0.5, DIM))
    return np.array(vecs), pd.DataFrame(filas)


class TestEvaluarB(unittest.TestCase):
    def test_punta_a_punta(self):
        keras.utils.set_random_seed(0)
        emb, ventanas = falso()
        fotos = {e: [{"especie": e, "orden": str(i), "archivo": f"datos/fotos/{e}/{i}.jpg",
                      "autor": "x", "licencia": "cc"} for i in range(1, 8)] for e in ESPECIES}
        with tempfile.TemporaryDirectory() as tmp:
            r = evaluar(emb, ventanas, fotos, Path(tmp) / "res", Path(tmp) / "m" / "c.keras",
                        epocas_max=15, k_log=lambda *_: None)
            for f in ["e2_exactitud.csv", "e2_matriz_confusion.png", "w_validacion.csv", "e3_fotos.csv", "resumen_b.md"]:
                self.assertTrue((Path(tmp) / "res" / f).exists(), f)
        self.assertIn(r["w"], fusion.W_PASOS)
        self.assertGreaterEqual(float((r["pred"].fusion == r["pred"].real).mean()), 0.9)
        self.assertEqual(r["e2"].exactitud.iloc[-1], "no corrido")
        self.assertGreater(r["e3"].p_at_5.mean(), 0.6)


if __name__ == "__main__":
    unittest.main()
