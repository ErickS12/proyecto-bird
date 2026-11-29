"""Pruebas del módulo 08 con fotos falsas en memoria (no usan datos/fotos.csv).

Uso:  python -m unittest tests.test_fotos     o     python tests/test_fotos.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.fotos import fotos_para


def falsas(**cantidades):
    return {e: [{"orden": str(i), "archivo": f"datos/fotos/{e}/{i}.jpg", "autor": f"autor{i}",
                 "licencia": "cc-by"} for i in range(1, c + 1)] for e, c in cantidades.items()}


FOTOS = falsas(mosquero=30, bienteveo=30, zanate=30)


def conteo(res):
    out = {}
    for _, pie in res:
        e = pie.split(" · ")[0]
        out[e] = out.get(e, 0) + 1
    return out


class TestFotos(unittest.TestCase):
    def test_suma_exacta(self):
        for n in (1, 5, 9, 10):
            res = fotos_para({"mosquero": 0.5, "bienteveo": 0.3, "zanate": 0.2}, n, FOTOS)
            self.assertEqual(len(res), n)

    def test_70_20_y_resto(self):
        # Solo 0.7 y 0.2 (se normalizan): 7 y 2, el ejemplo del doc.
        res = conteo(fotos_para({"mosquero": 0.7, "bienteveo": 0.2}, 9, FOTOS))
        self.assertEqual(res, {"mosquero": 7, "bienteveo": 2})
        # La tercera (10% < minimo 15%) no aparece: se renormaliza 0.7/0.2 -> 7 y 2.
        res = conteo(fotos_para({"mosquero": 0.7, "bienteveo": 0.2, "zanate": 0.1}, 9, FOTOS))
        self.assertEqual(res, {"mosquero": 7, "bienteveo": 2})

    def test_ninguna_pasa_minimo(self):
        res = conteo(fotos_para({"a": 0.1, "b": 0.08, "c": 0.05}, 9, falsas(a=30, b=30, c=30), minimo=0.5))
        self.assertEqual(res, {"a": 9})

    def test_empate_05_04_01(self):
        res = conteo(fotos_para({"mosquero": 0.5, "bienteveo": 0.4, "zanate": 0.1}, 9, FOTOS))
        self.assertEqual(set(res), {"mosquero", "bienteveo"})
        self.assertEqual(sum(res.values()), 9)

    def test_cero_no_aparece(self):
        res = conteo(fotos_para({"mosquero": 1.0, "bienteveo": 0.0}, 9, FOTOS))
        self.assertEqual(res, {"mosquero": 9})

    def test_pocas_fotos_ceden_cuota(self):
        fotos = falsas(mosquero=3, bienteveo=30)
        res = conteo(fotos_para({"mosquero": 0.8, "bienteveo": 0.2}, 9, fotos))
        self.assertEqual(res, {"mosquero": 3, "bienteveo": 6})

    def test_orden_y_pie(self):
        res = fotos_para({"mosquero": 1.0}, 3, FOTOS)
        self.assertEqual([p for _, p in res], [f"mosquero · foto: autor{i} (cc-by)" for i in (1, 2, 3)])
        self.assertTrue(res[0][0].endswith("datos/fotos/mosquero/1.jpg") or res[0][0].endswith("datos\\fotos\\mosquero\\1.jpg"))


if __name__ == "__main__":
    unittest.main()
