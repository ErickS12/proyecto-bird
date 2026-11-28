"""Fase 0: prueba rápida de BirdNET (lo mismo que notebooks/fase0_birdnet.ipynb, en script).

Uso:  .venv\\Scripts\\python scripts/fase0_birdnet.py
"""
from pathlib import Path

import numpy as np
import birdnet

PRUEBA = Path(__file__).resolve().parent.parent / "datos" / "prueba"
ESPECIES = {
    "zanate mayor": "Quiscalus mexicanus",
    "gorrión doméstico": "Passer domesticus",
    "paloma huilota": "Zenaida macroura",
    "tórtola coquita": "Columbina passerina",
    "luis bienteveo": "Pitangus sulphuratus",
    "mosquero cardenal": "Pyrocephalus obscurus",
    "pinzón mexicano": "Haemorhous mexicanus",
    "chachalaca oriental": "Ortalis vetula",
    "carpintero cheje": "Melanerpes aurifrons",
    "urraca hermosa cara blanca": "Calocitta formosa",
    "momoto cejiazul": "Eumomota superciliosa",
    "colibrí pico ancho": "Cynanthus latirostris",
}
AUDIOS = {
    "perro 1": "1-100032-A-0.wav",
    "perro 2": "1-110389-A-0.wav",
    "lluvia": "1-17367-A-10.wav",
    "helicóptero": "1-172649-A-40.wav",
}


# BirdNET 2.4 usa la taxonomía de antes de 2023: el mosquero cardenal sigue como P. rubinus.
NOMBRE_EN_BIRDNET = {"Pyrocephalus obscurus": "Pyrocephalus rubinus"}


def buscar_especie(modelo, cientifico):
    cientifico = NOMBRE_EN_BIRDNET.get(cientifico, cientifico)
    for clase in modelo.species_list:
        if clase.startswith(cientifico + "_"):
            return clase
    return None


def embedding(modelo, ruta):
    """Vector promedio (1024 números) de las ventanas de un audio."""
    res = modelo.encode(str(ruta))
    vectores = res.embeddings[0]
    validas = ~res.embeddings_masked[0][:, 0]
    return vectores[validas].mean(axis=0)


def coseno(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def main():
    modelo = birdnet.load("acoustic", "2.4", "tf", library="litert")
    print("Clases:", len(modelo.species_list), "| vector:", modelo.get_embeddings_dim())

    print("\n¿Están nuestras especies?")
    for comun, cientifico in ESPECIES.items():
        print(f"  {comun:28s} {buscar_especie(modelo, cientifico)}")

    print("\nPredicción del perro 1:")
    pred = modelo.predict(str(PRUEBA / AUDIOS["perro 1"]), top_k=3,
                          default_confidence_threshold=0.0)
    print(pred.to_arrow_table().to_pandas().to_string())

    V = {n: embedding(modelo, PRUEBA / f) for n, f in AUDIOS.items()}
    print("\nSimilitud coseno:")
    for b in ["perro 2", "lluvia", "helicóptero"]:
        print(f"  perro 1 vs {b:12s} {coseno(V['perro 1'], V[b]):.3f}")


if __name__ == "__main__":
    main()
