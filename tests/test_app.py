"""Pruebas del módulo 09 con datos inventados (sin BirdNET ni Keras reales).

Uso:  python -m unittest tests.test_app
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app
from src import vista
from src.preproceso import SR


def audio(segundos, carpeta):
    ruta = str(Path(carpeta) / f"{segundos}.wav")
    sf.write(ruta, np.random.default_rng(0).normal(size=int(SR * segundos)) * 0.1, SR)
    return ruta


class TestApp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        # 3 zanate contra 2 gorrión: con k=5 kNN vota zanate 3/5, igual que el clasificador falso
        app.X = np.array([[1.0, 0.0, 0.0]] * 3 + [[0.0, 1.0, 0.0]] * 2)
        app.tabla = pd.DataFrame({"especie": ["zanate"] * 3 + ["gorrion"] * 2,
                                  "id_grabacion": ["A"] * 3 + ["B"] * 2})
        app.metadatos = pd.DataFrame({"especie": ["zanate", "gorrion"], "autor": ["Ana", "Beto"],
                                      "fuente": ["xeno-canto", "xeno-canto"],
                                      "url": ["http://x/A", "http://x/B"],
                                      "archivo": ["datos/audio/A.mp3", "datos/audio/B.mp3"]}, index=["A", "B"])
        # 5 ruidos "dog" en el eje z
        app.XR = np.array([[0.0, 0.0, 1.0]] * 5)
        app.tabla_r = pd.DataFrame({"categoria": ["dog"] * 5})
        app.preparar = lambda V: V
        app.FOTOS = {}
        self.raiz = Path(self.tmp.name)  # RAIZ falsa: sin datos/audio/A.mp3 cae al link
        self.parches = [mock.patch.object(vista.fotos_mod, "RAIZ", self.raiz)]
        self.parches += [mock.patch.object(app.clasificador, "clasificar",
                                           return_value={"zanate": 0.9, "gorrion": 0.1}),
                         mock.patch.object(app.fotos, "fotos_para", return_value=[("f.jpg", "pie")])]
        for p in self.parches:
            p.start()

    def tearDown(self):
        mock.patch.stopall()
        self.tmp.cleanup()

    def analizar(self, segundos, vector):
        ventanas = lambda m, vs, **kw: np.tile(vector, (len(vs), 1))
        with mock.patch.object(app.embeddings, "vectores_birdnet", side_effect=ventanas):
            return app.analizar(audio(segundos, self.tmp.name))[0]

    def analizar_estado(self, vector):
        ventanas = lambda m, vs, **kw: np.tile(vector, (len(vs), 1))
        with mock.patch.object(app.embeddings, "vectores_birdnet", side_effect=ventanas):
            return app.analizar(audio(4, self.tmp.name))

    def test_ave(self):
        html = self.analizar(4, [1.0, 0.0, 0.0])
        self.assertIn("<h2>zanate</h2>", html)
        self.assertIn("kNN y clasificador coinciden", html)
        self.assertIn("Ana", html)
        self.assertIn("f.jpg", html)

    def test_cancion_sin_audio_local(self):
        html = self.analizar(4, [1.0, 0.0, 0.0])
        self.assertIn("Escuchar en xeno-canto", html)
        self.assertNotIn("<audio", html)

    def test_cancion_con_audio_local(self):
        (self.raiz / "datos" / "audio").mkdir(parents=True)
        (self.raiz / "datos" / "audio" / "A.mp3").touch()
        self.assertIn("<audio", self.analizar(4, [1.0, 0.0, 0.0]))

    def test_audio_ilegible(self):
        txt = Path(self.tmp.name) / "no_audio.txt"
        txt.write_text("esto no es audio")
        self.assertIn("No se pudo leer el audio", app.analizar(str(txt))[0])

    def test_pie(self):
        self.assertIn("Erick Méndez", vista.pie())
        self.assertIn("Alejandro Poblano", vista.pie())

    def test_no_ave(self):
        html = self.analizar(4, [0.0, 0.0, 1.0])
        self.assertIn("No parece", html)
        self.assertIn("Se parece a: un perro", html)
        self.assertNotIn("Ana", html)

    def test_audio_corto(self):
        self.assertIn("al menos 3 s", self.analizar(1, [1.0, 0.0, 0.0]))

    def test_botones_de_marca(self):
        html = self.analizar(4, [1.0, 0.0, 0.0])
        self.assertIn('data-id="A"', html)
        self.assertIn(">Se parece</button>", html)
        self.assertIn(">No se parece</button>", html)
        self.assertIn('aria-pressed="false"', html)
        self.assertIn('class="qc-de-nuevo"', html)  # Buscar de nuevo, junto a las marcas
        self.assertIn("qc-estado-marcas", html)

    def test_reajustar_con_marca(self):
        html, estado, boton = self.analizar_estado([1.0, 0.0, 0.0])
        self.assertTrue(boton.visible)
        html2, estado2, _ = app.reajustar('{"si": ["B"], "no": []}', estado)
        self.assertIn("Ajustado con tus marcas: 1 se parece, 0 no se parece.", html2)
        self.assertFalse(np.allclose(estado2["q"], estado["q"]))  # otra ronda parte de q2

    def test_reajustar_sin_marcas(self):
        _, estado, _ = self.analizar_estado([1.0, 0.0, 0.0])
        with mock.patch.object(app.gr, "Warning") as aviso:
            salida = app.reajustar('{"si": [], "no": []}', estado)
        aviso.assert_called_once()
        self.assertIn("Marca al menos un canto", aviso.call_args[0][0])
        self.assertEqual(len(salida), 3)  # gr.skip(): no toca el resultado

    def test_reajustar_a_ruido_rechaza(self):
        _, estado, _ = self.analizar_estado([1.0, 0.0, 0.0])
        estado = {**estado, "q": np.array([0.0, 0.0, 1.0])}  # consulta ya cerca del ruido
        html, _, boton = app.reajustar('{"si": [], "no": ["A"]}', estado)
        self.assertIn("No parece", html)
        self.assertIn("Se parece a: un perro", html)
        self.assertFalse(boton.visible)

    def test_marcadas_no_repiten_en_evidencia(self):
        _, estado, _ = self.analizar_estado([1.0, 0.0, 0.0])
        html, _, _ = app.reajustar('{"si": ["A"], "no": []}', estado)
        self.assertNotIn("Ana", html)
        self.assertIn("Beto", html)


if __name__ == "__main__":
    unittest.main()
