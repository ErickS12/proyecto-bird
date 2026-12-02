"""Prueba de scripts/fase3_evaluar_a.py y fase3_e6_celular.py con datos falsos (3 especies, sin BirdNET).

Uso:  python -m unittest tests.test_evaluar_a     o     python tests/test_evaluar_a.py
"""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
import fase3_e6_celular as e6
import fase3_evaluar_a as ea
from src.embeddings import normalizar
from src.preproceso import SR

ESPECIES = ["a", "b", "c"]
DIM = 8


def preparar(V):
    return normalizar(np.atleast_2d(V))


class TestEvaluarA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(0)
        filas, vecs = [], []
        for part, n in [("coleccion", 8), ("prueba", 3)]:
            for k, e in enumerate(ESPECIES):
                for g in range(n):
                    for _ in range(3):
                        filas.append({"id_grabacion": f"{part}-{e}-{g}", "especie": e, "con_sonido": True, "particion": part})
                        vecs.append(np.eye(DIM)[k] * 5 + rng.normal(0, 0.3, DIM))
        cls.ventanas, cls.emb = pd.DataFrame(filas), np.array(vecs)
        # autor "x" = todas las de "a": sin mismo autor, "a" se queda sin grabaciones relevantes
        cls.meta = cls.ventanas.drop_duplicates("id_grabacion").set_index("id_grabacion")[["especie"]].copy()
        cls.meta["autor"] = ["x" if e == "a" else f"autor{i}" for i, e in enumerate(cls.meta.especie)]
        col = (cls.ventanas.particion == "coleccion").to_numpy()
        cls.X, cls.tabla = preparar(cls.emb[col]), cls.ventanas[col].reset_index(drop=True)

    def test_e1(self):
        t, curvas = ea.e1({"birdnet": (self.X, self.tabla, preparar)}, {"birdnet": self.emb}, self.ventanas, self.meta)
        con, sin = t.iloc[0], t.iloc[1]
        self.assertEqual(con[["p5_ventana", "p5_grabacion", "mAP", "exactitud"]].tolist(), [1, 1, 1, 1])
        self.assertAlmostEqual(sin.mAP, 2 / 3)        # las consultas de "a" cuentan como 0
        self.assertAlmostEqual(sin.exactitud, 2 / 3)
        np.testing.assert_allclose(curvas["birdnet", True], np.ones(11))

    def test_e4(self):
        ruido = lambda k, n: preparar(np.tile(np.eye(DIM)[k], (n, 1)))
        XR, tr = np.vstack([ruido(6, 6), ruido(7, 6)]), pd.DataFrame({"categoria": ["perro"] * 6 + ["lluvia"] * 6})
        XP, tp = np.vstack([ruido(6, 1), ruido(0, 1)]), pd.DataFrame({"categoria": ["perro", "lluvia"]})  # el 2.º suena a "a"
        m, colados = ea.e4_indice(self.X, preparar, self.emb, self.ventanas, XR, tr, XP, tp)
        self.assertEqual((m["aves_aceptadas"], m["ruidos_rechazados"], colados), (1, 0.5, ["lluvia"]))

    def test_e4_birdnet(self):
        t = pd.DataFrame([("ave", "g", .9, False), ("ave", "g", .1, True),     # la mitad: no alcanza para rechazar
                          ("ruido", "r", .01, True), ("ruido", "s", .6, False)], columns=["tipo", "id", "ave", "no"])
        self.assertEqual(ea.rechazos_birdnet(t, 0.5), {"categorias": (1, 0.5), "umbral": (1, 0.5)})

    def test_e5(self):
        t = ea.e5(self.X, self.tabla, preparar, self.emb, self.ventanas, self.meta)
        self.assertEqual(len(t), 3)
        self.assertEqual(t.exactitud_despues.iloc[1], 1)
        pd.testing.assert_frame_equal(t, ea.e5(self.X, self.tabla, preparar, self.emb, self.ventanas, self.meta))  # semilla fija


class TestE6(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.campo = Path(tmp.name)

    def audio(self, nombre, segundos):
        ruta = self.campo / nombre
        ruta.parent.mkdir(exist_ok=True)
        soundfile.write(ruta, 0.5 * np.sin(np.arange(segundos * SR) / 10), SR)

    def test_carpetas(self):
        self.assertEqual(e6.carpeta("colibrí pico ancho"), "colibri_pico_ancho")
        self.audio("colibri_pico_ancho/1.wav", 1)
        self.audio("no_ave/2.wav", 1)
        self.assertEqual([r for _, r in e6.listar(self.campo, ["colibrí pico ancho"])], ["colibrí pico ancho", "no_ave"])
        (self.campo / "colibri").mkdir()
        with self.assertRaises(SystemExit):
            e6.listar(self.campo, ["colibrí pico ancho"])

    def test_evaluar_y_resumen(self):
        self.audio("a/bien.wav", 4)
        self.audio("a/corto.wav", 1)
        (self.campo / "a" / "malo.m4a").write_text("no es audio")
        self.audio("no_ave/canto.wav", 4)  # suena a "a": debe contar como fallo
        X, tabla = np.eye(3)[[0] * 5 + [1] * 5], pd.DataFrame({"especie": ["a"] * 5 + ["b"] * 5})
        t = e6.evaluar(e6.listar(self.campo, ["a", "b"]), lambda vs: np.eye(3)[[0] * len(vs)], lambda V: {"a": .9, "b": .1},
                       X, tabla, preparar, np.eye(3)[[2] * 5], 0.3)
        self.assertEqual(t.acierto.tolist()[0], True)
        self.assertEqual(t.acierto.tolist()[-1], False)
        texto = "\n".join(e6.resumen(t))
        for s in ("Aves identificadas: 1 de 1", "Ruidos rechazados: 0 de 1", "corto.wav (dura menos de 3 s)", "malo.m4a (no se pudo leer"):
            self.assertIn(s, texto)


if __name__ == "__main__":
    unittest.main()
