"""Fase 1 · Módulo 02: mide la energía (RMS) de cada ventana de 3 s de todas las grabaciones.

Lee datos/metadatos.csv y escribe datos/ventanas.csv con una fila por ventana:
  id_ventana, id_grabacion, especie, inicio_s, rms_db, rel_db

  rms_db : energía de la ventana en dB
  rel_db : qué tan por debajo está de la ventana más fuerte de SU grabación (0 = la más fuerte)

Todavía no decide cuáles se quedan: eso lo hace el umbral que elegimos en
notebooks/02_preprocesamiento.ipynb, y se guarda en la columna con_sonido.

Uso:  .venv\\Scripts\\python scripts/fase1_ventanas.py
"""
import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.preproceso import medir  # noqa: E402

METADATOS = RAIZ / "datos" / "metadatos.csv"
VENTANAS = RAIZ / "datos" / "ventanas.csv"


def main():
    grabaciones = list(csv.DictReader(open(METADATOS, encoding="utf-8")))
    filas = []
    for k, g in enumerate(grabaciones, 1):
        medidas = medir(RAIZ / g["archivo"])
        maximo = max(db for _, db in medidas)
        for i, (inicio, db) in enumerate(medidas):
            filas.append({
                "id_ventana": f"{g['id_grabacion']}_{i:02d}",
                "id_grabacion": g["id_grabacion"],
                "especie": g["especie"],
                "inicio_s": inicio,
                "rms_db": round(db, 2),
                "rel_db": round(db - maximo, 2),
            })
        if k % 50 == 0:
            print(f"{k}/{len(grabaciones)} grabaciones")

    with open(VENTANAS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} ventanas en {VENTANAS.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
