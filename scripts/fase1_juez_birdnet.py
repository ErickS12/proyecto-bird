"""Fase 1 · Módulo 02: agrega a datos/ventanas.csv la confianza de BirdNET en cada ventana.

conf_birdnet = qué tan seguro está BirdNET (de 0 a 1) de oír, en esa ventana,
               la especie de la grabación (limitado a nuestras 12 especies).

Lo usamos como "juez" para elegir el umbral de RMS con datos: una ventana con
conf_birdnet alta casi seguro tiene el canto; una con conf_birdnet ~0 probablemente
es silencio o ruido.

Uso:  .venv\\Scripts\\python scripts/fase1_juez_birdnet.py
"""
import csv
import sys
from pathlib import Path

import birdnet

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from fase0_conteo import ESPECIES  # noqa: E402
sys.path.insert(0, str(RAIZ))
from src.preproceso import cargar, SR  # noqa: E402

NOMBRE_EN_BIRDNET = {"Pyrocephalus obscurus": "Pyrocephalus rubinus"}
VENTANAS = RAIZ / "datos" / "ventanas.csv"
METADATOS = RAIZ / "datos" / "metadatos.csv"


def main():
    modelo = birdnet.load("acoustic", "2.4", "tf", library="litert")
    clase = {}
    for _, cientifico in ESPECIES:
        nombre = NOMBRE_EN_BIRDNET.get(cientifico, cientifico)
        clase[cientifico] = next(c for c in modelo.species_list if c.startswith(nombre + "_"))

    grabaciones = list(csv.DictReader(open(METADATOS, encoding="utf-8")))
    conf = {}  # (id_grabacion, inicio_s) -> confianza de la especie correcta
    grupo = 25
    for k in range(0, len(grabaciones), grupo):
        lote = grabaciones[k:k + grupo]
        # el mismo audio que cortamos en el módulo 02: primer minuto, mono, 48 kHz
        arreglos = [(cargar(RAIZ / g["archivo"]), SR) for g in lote]
        res = modelo.predict_arrays(arreglos, top_k=12, default_confidence_threshold=0.0,
                                    custom_species_list=list(clase.values()))
        df = res.to_arrow_table().to_pandas()
        df["input"] = df["input"].astype(int)  # con arreglos, input = posición en el lote
        for i, g in enumerate(lote):
            sub = df[(df["input"] == i) & (df["species_name"] == clase[g["cientifico"]])]
            for r in sub.itertuples():
                conf[(g["id_grabacion"], float(r.start_time))] = float(r.confidence)
        print(f"{min(k + grupo, len(grabaciones))}/{len(grabaciones)} grabaciones")

    filas = list(csv.DictReader(open(VENTANAS, encoding="utf-8")))
    for f in filas:
        f["conf_birdnet"] = round(conf.get((f["id_grabacion"], float(f["inicio_s"])), 0.0), 4)
    with open(VENTANAS, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print("ventanas con confianza:", sum(1 for f in filas if float(f["conf_birdnet"]) > 0), "de", len(filas))


if __name__ == "__main__":
    main()
