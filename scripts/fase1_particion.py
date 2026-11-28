"""Fase 1 · Módulo 02: asigna a cada grabación su conjunto (colección / validación / prueba).

Llena la columna `particion` de datos/metadatos.csv y de datos/ventanas.csv.
Las reglas están en src/particion.py.

Uso:  .venv\\Scripts\\python scripts/fase1_particion.py
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.particion import separar  # noqa: E402

METADATOS = RAIZ / "datos" / "metadatos.csv"
VENTANAS = RAIZ / "datos" / "ventanas.csv"


def main():
    meta = pd.read_csv(METADATOS)
    meta["particion"] = separar(meta)
    meta.to_csv(METADATOS, index=False)

    ventanas = pd.read_csv(VENTANAS).drop(columns=["particion"], errors="ignore")
    ventanas = ventanas.merge(meta[["id_grabacion", "particion"]], on="id_grabacion", how="left")
    ventanas.to_csv(VENTANAS, index=False)

    print(meta.groupby(["especie", "particion"]).size().unstack(fill_value=0))
    print("\nTotal:", meta.particion.value_counts().to_dict())


if __name__ == "__main__":
    main()
