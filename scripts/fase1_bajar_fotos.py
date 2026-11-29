"""Fase 1 · Módulo 01 (parte de B): bajar 30 fotos por especie de iNaturalist.

Para cada especie pide observaciones en México, grado investigación, con foto de licencia CC,
las más votadas primero (order_by=votes). Una foto por observación (la primera con licencia CC),
tamaño medium.

Guarda:
  datos/fotos/<especie>/<id_foto>.jpg
  datos/fotos.csv   una fila por foto, con autor y licencia (hay que citarlos)

Si se corta el internet, vuelve a correrlo: no baja de nuevo lo que ya existe.

Uso:  python scripts/fase1_bajar_fotos.py
"""
import csv
import json
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

from fase0_conteo import ESPECIES, LICENCIAS_CC, MEXICO_INAT, AGENTE

POR_ESPECIE = 30
MINIMO = 20
RAIZ = Path(__file__).resolve().parent.parent
FOTOS = RAIZ / "datos" / "fotos"
SALIDA = RAIZ / "datos" / "fotos.csv"
COLUMNAS = ["id_foto", "especie", "cientifico", "orden", "autor", "licencia",
            "url_foto", "url_observacion", "archivo"]


def pedir(url, intentos=3):
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            if i == intentos - 1:
                raise
            print(f"    reintento ({e.__class__.__name__})")
            time.sleep(5)


def sin_acentos(texto):  # igual que en fase1_bajar_cantos (ese módulo necesita soundfile)
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().replace(" ", "_")


def candidatas(cientifico):
    """Hasta POR_ESPECIE fotos (1 por observación), en el orden de iNaturalist."""
    pagina, salida = 1, []
    while len(salida) < POR_ESPECIE:
        params = {"taxon_name": cientifico, "place_id": MEXICO_INAT, "quality_grade": "research",
                  "photos": "true", "photo_license": LICENCIAS_CC, "order_by": "votes",
                  "order": "desc", "per_page": 50, "page": pagina}
        datos = json.loads(pedir("https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode(params)))
        time.sleep(1)
        for obs in datos["results"]:
            foto = next((p for p in obs.get("photos", []) if p.get("license_code")), None)
            if not foto or len(salida) >= POR_ESPECIE:
                continue
            usuario = obs.get("user") or {}
            salida.append({
                "id_foto": str(foto["id"]), "orden": len(salida) + 1,
                "autor": usuario.get("name") or usuario.get("login", ""),
                "licencia": foto["license_code"],
                "url_foto": foto["url"].replace("square", "medium"),
                "url_observacion": obs.get("uri", ""),
            })
        if pagina * 50 >= datos["total_results"]:
            break
        pagina += 1
    return salida


def guardar(filas):
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        w.writerows(filas)


def main():
    filas, cuentas = [], {}
    for comun, cientifico in ESPECIES:
        print(f"{comun}: buscando…")
        carpeta = FOTOS / sin_acentos(comun)
        carpeta.mkdir(parents=True, exist_ok=True)
        for cand in candidatas(cientifico):
            archivo = carpeta / f"{cand['id_foto']}.jpg"
            if not archivo.exists():
                try:
                    archivo.write_bytes(pedir(cand["url_foto"]))
                except Exception as e:
                    print(f"    no se pudo bajar {cand['id_foto']}: {e.__class__.__name__}")
                    continue
                time.sleep(0.5)
            fila = {**cand, "especie": comun, "cientifico": cientifico,
                    "archivo": archivo.relative_to(RAIZ).as_posix()}
            filas.append(fila)
        guardar(filas)  # tras cada especie, por si se corta
        cuentas[comun] = sum(1 for f in filas if f["especie"] == comun)

    # orden = 1..N sin huecos si alguna descarga falló
    for comun in cuentas:
        for i, f in enumerate([f for f in filas if f["especie"] == comun], 1):
            f["orden"] = i
    guardar(filas)

    for comun, n in cuentas.items():
        print(f"  {comun}: {n}" + (f"  ⚠️ solo {n}, mínimo {MINIMO}" if n < MINIMO else ""))
    print(f"\nTotal: {len(filas)} fotos en {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
