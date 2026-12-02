"""Pruebas del módulo 02 con señales inventadas (sin archivos de la colección).

Uso:  python -m unittest tests.test_preproceso     o     python tests/test_preproceso.py
"""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.preproceso import SR, cargar, cortar, medir, rms_db, ventanas_con_sonido


def tono(amplitudes):
    """Un tono de 1 kHz con una amplitud distinta en cada bloque de 3 s."""
    t = np.arange(3 * SR) / SR
    return np.concatenate([a * np.sin(2 * np.pi * 1000 * t) for a in amplitudes]).astype(np.float32)


class TestPreproceso(unittest.TestCase):
    def test_cortar_descarta_lo_incompleto(self):
        vs = cortar(np.zeros(10 * SR))
        self.assertEqual([len(v) for v in vs], [3 * SR] * 3)  # 10 s: tres ventanas y sobra 1 s

    def test_cortar_en_el_limite(self):
        self.assertEqual(len(cortar(np.zeros(3 * SR))), 1)
        self.assertEqual(cortar(np.zeros(3 * SR - 1)), [])

    def test_cortar_sin_traslape(self):
        y = np.arange(6 * SR)
        np.testing.assert_array_equal(np.concatenate(cortar(y)), y)

    def test_rms_db(self):
        self.assertAlmostEqual(rms_db(np.array([1.0, -1.0])), 0, places=4)
        self.assertAlmostEqual(rms_db(np.array([0.1, -0.1])), -20, places=4)

    def test_rms_db_silencio_es_finito(self):
        self.assertTrue(np.isfinite(rms_db(np.zeros(100))))

    def test_filtro_relativo(self):
        # 0.1 es -20 dB contra la más fuerte: fuera; 0.5 es -6 dB: se queda
        inicios = [s for s, _ in ventanas_con_sonido(tono([1, 0.1, 0.5]))]
        self.assertEqual(inicios, [0.0, 6.0])

    def test_filtro_no_depende_del_volumen(self):
        y = tono([1, 0.1, 0.5])
        self.assertEqual(len(ventanas_con_sonido(y)), len(ventanas_con_sonido(y * 0.01)))

    def test_audio_corto(self):
        self.assertEqual(ventanas_con_sonido(np.zeros(2 * SR)), [])

    def test_cargar_mono_48k_y_maximo(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "estereo.wav"
            soundfile.write(ruta, np.zeros((16000 * 7, 2)), 16000)  # 7 s, dos canales, 16 kHz
            self.assertEqual(cargar(ruta).shape, (7 * SR,))
            self.assertEqual(cargar(ruta, max_s=4).shape, (4 * SR,))
            self.assertEqual([s for s, _ in medir(ruta)], [0.0, 3.0])


if __name__ == "__main__":
    unittest.main()
