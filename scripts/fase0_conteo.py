"""Fase 0: cuántos datos hay por especie.

Cuenta, para las 12 especies candidatas:
  - fotos con licencia CC en iNaturalist (México, grado investigación)
  - observaciones con sonido en iNaturalist (México, grado investigación)
  - grabaciones en xeno-canto (México y total), solo si hay llave en la variable XC_KEY

Uso:
    python scripts/fase0_conteo.py

Para contar xeno-canto hace falta su llave (API key). Dos formas, ninguna la pone en el código:
    1. Archivo .env en la raíz del proyecto con una línea:  XC_KEY=tu-llave
       (.env está en .gitignore: no se sube a GitHub)
    2. PowerShell:  $env:XC_KEY = "tu-llave"; python scripts/fase0_conteo.py

Escribe los resultados en docs/fase0-conteo.csv.
"""
import csv
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ESPECIES = [
    ("zanate mayor", "Quiscalus mexicanus"),
    ("gorrión doméstico", "Passer domesticus"),
    ("paloma huilota", "Zenaida macroura"),
    ("tórtola coquita", "Columbina passerina"),
    ("luis bienteveo", "Pitangus sulphuratus"),
    ("mosquero cardenal", "Pyrocephalus obscurus"),  # en México ya no es P. rubinus
    ("pinzón mexicano", "Haemorhous mexicanus"),
    ("chachalaca oriental", "Ortalis vetula"),
    ("carpintero cheje", "Melanerpes aurifrons"),
    ("urraca hermosa cara blanca", "Calocitta formosa"),
    ("momoto cejiazul", "Eumomota superciliosa"),
    ("colibrí pico ancho", "Cynanthus latirostris"),
]

MEXICO_INAT = 6793  # place_id de México en iNaturalist
LICENCIAS_CC = "cc0,cc-by,cc-by-sa,cc-by-nc,cc-by-nc-sa,cc-by-nd,cc-by-nc-nd"
AGENTE = "fase0-conteo/1.0 (proyecto escolar)"
SALIDA = Path(__file__).resolve().parent.parent / "docs" / "fase0-conteo.csv"


def pedir(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def inat_total(nombre, **filtros):
    params = {"taxon_name": nombre, "place_id": MEXICO_INAT,
              "quality_grade": "research", "per_page": 0, **filtros}
    url = "https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode(params)
    time.sleep(1)  # iNaturalist pide máximo ~1 consulta por segundo
    return pedir(url)["total_results"]


def xc_total(nombre, llave, pais=None):
    genero, especie = nombre.split()
    query = f"gen:{genero} sp:{especie}" + (f" cnt:{pais}" if pais else "")
    url = "https://xeno-canto.org/api/3/recordings?" + urllib.parse.urlencode(
        {"query": query, "key": llave})
    time.sleep(1)
    return int(pedir(url)["numRecordings"])


def leer_llave():
    """Busca XC_KEY en la terminal o en el archivo .env del proyecto."""
    if os.environ.get("XC_KEY"):
        return os.environ["XC_KEY"]
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8-sig").splitlines():
            if linea.strip().startswith("XC_KEY="):
                return linea.split("=", 1)[1].strip().strip('"')
    return None


def main():
    llave = leer_llave()
    filas = []
    for comun, cientifico in ESPECIES:
        fila = {
            "especie": comun,
            "cientifico": cientifico,
            "fotos_cc_mexico": inat_total(cientifico, photo_license=LICENCIAS_CC),
            "sonidos_inat_mexico": inat_total(cientifico, sounds="true"),
            "xc_mexico": xc_total(cientifico, llave, "mexico") if llave else "",
            "xc_total": xc_total(cientifico, llave) if llave else "",
        }
        filas.append(fila)
        print(fila)

    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"\nGuardado en {SALIDA}")
    if not llave:
        print("Sin XC_KEY: no se contó xeno-canto.")


if __name__ == "__main__":
    main()
