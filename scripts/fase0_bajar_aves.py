"""Fase 0: baja 1 canto corto de xeno-canto por cada una de 5 especies, para probar.

Busca grabaciones de México, calidad A, de 5 a 30 s, y guarda:
  datos/prueba/aves/<especie>.mp3
  datos/prueba/aves/creditos.csv   (autor, licencia y enlace: hay que citarlos)

Uso:  .venv\\Scripts\\python scripts/fase0_bajar_aves.py
Necesita la llave XC_KEY en el archivo .env (ver fase0_conteo.py).
"""
import csv
import json
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

from fase0_conteo import leer_llave, AGENTE

AVES = {
    "zanate mayor": "Quiscalus mexicanus",
    "luis bienteveo": "Pitangus sulphuratus",
    "mosquero cardenal": "Pyrocephalus obscurus",
    "chachalaca oriental": "Ortalis vetula",
    "pinzón mexicano": "Haemorhous mexicanus",  # la paloma huilota no tenía grabaciones cortas calidad A
}
CARPETA = Path(__file__).resolve().parent.parent / "datos" / "prueba" / "aves"


def segundos(duracion):
    """'1:23' -> 83"""
    partes = [int(p) for p in duracion.split(":")]
    return partes[0] * 60 + partes[1] if len(partes) == 2 else partes[0]


def pedir(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def buscar(cientifico, llave):
    """La primera grabación de México, calidad A, entre 5 y 30 s."""
    genero, especie = cientifico.split()
    query = f"gen:{genero} sp:{especie} cnt:mexico q:A"
    url = "https://xeno-canto.org/api/3/recordings?" + urllib.parse.urlencode(
        {"query": query, "key": llave})
    grabaciones = json.loads(pedir(url))["recordings"]
    for g in grabaciones:
        if 5 <= segundos(g["length"]) <= 30:
            return g
    return None


def main():
    llave = leer_llave()
    if not llave:
        raise SystemExit("Falta XC_KEY en el archivo .env")
    CARPETA.mkdir(parents=True, exist_ok=True)
    creditos = []
    for comun, cientifico in AVES.items():
        g = buscar(cientifico, llave)
        time.sleep(1)
        if g is None:
            print(f"{comun}: no encontré una grabación corta de calidad A")
            continue
        sin_acentos = unicodedata.normalize("NFKD", comun).encode("ascii", "ignore").decode()
        archivo = CARPETA / f"{sin_acentos.replace(' ', '_')}.mp3"
        if not archivo.exists():
            archivo.write_bytes(pedir(g["file"]))
            time.sleep(1)
        creditos.append({
            "especie": comun, "cientifico": cientifico, "archivo": archivo.name,
            "xc_id": g["id"], "duracion": g["length"], "lugar": g["loc"],
            "autor": g["rec"], "licencia": g["lic"], "url": "https:" + g["url"] if g["url"].startswith("//") else g["url"],
        })
        print(f"{comun}: XC{g['id']}, {g['length']}, {g['loc']} — {g['rec']}")

    with open(CARPETA / "creditos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(creditos[0]))
        w.writeheader()
        w.writerows(creditos)


if __name__ == "__main__":
    main()
