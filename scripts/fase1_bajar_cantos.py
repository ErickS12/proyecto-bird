"""Fase 1 · Módulo 01: bajar 40 cantos por especie, grabados en México.

Para cada especie busca en este orden hasta juntar 40 grabaciones que se puedan leer:
  1. xeno-canto, calidad A, de 3 a 60 s
  2. xeno-canto, calidad B, de 3 a 60 s
  3. iNaturalist, grado investigación, con licencia CC (solo mp3 y wav)
  4. xeno-canto, calidad C, de 3 a 60 s
  5. xeno-canto, cualquier calidad, de 3 a 120 s
  6. Solo especies en PAISES_EXTRA: xeno-canto de esos países, de 3 a 60 s
Primero lo más limpio (xeno-canto A y B) y después lo de celular (iNaturalist).

Guarda:
  datos/audio/<especie>/<id>.<mp3|wav>
  datos/metadatos.csv   una fila por grabación, con autor y licencia (hay que citarlos)

Si se corta el internet, vuelve a correrlo: se salta lo que ya bajó.

Uso:  .venv\\Scripts\\python scripts/fase1_bajar_cantos.py
Necesita XC_KEY en el archivo .env.
"""
import csv
import json
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

import soundfile as sf

from fase0_conteo import ESPECIES, LICENCIAS_CC, MEXICO_INAT, AGENTE, leer_llave

POR_ESPECIE = 40
# Excepción: el momoto vive en el sur de México y Centroamérica (misma población).
# En México no alcanzaron las 40, así que se completa con estos países.
PAISES_EXTRA = {"Eumomota superciliosa": ["guatemala", "belize", "honduras"]}
RAIZ = Path(__file__).resolve().parent.parent
AUDIO = RAIZ / "datos" / "audio"
METADATOS = RAIZ / "datos" / "metadatos.csv"
COLUMNAS = ["id_grabacion", "especie", "cientifico", "fuente", "calidad", "duracion_s",
            "pais", "lugar", "autor", "licencia", "url", "otras_especies", "archivo", "particion"]


# ---------- utilidades ----------

def pedir(url, intentos=3):
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:
            if i == intentos - 1:
                raise
            print(f"    reintento ({e.__class__.__name__})")
            time.sleep(5)


def sin_acentos(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().replace(" ", "_")


def segundos(duracion):
    """'1:23' -> 83"""
    p = [int(x) for x in duracion.split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0]


def https(url):
    return "https:" + url if url.startswith("//") else url


# ---------- fuentes ----------

def candidatos_xc(cientifico, llave, calidad, max_s, pais="mexico"):
    """Grabaciones de xeno-canto de un país y una calidad, de 3 a max_s segundos."""
    genero, especie = cientifico.split()
    query = f"gen:{genero} sp:{especie} cnt:{pais}" + (f" q:{calidad}" if calidad else "")
    pagina, salida = 1, []
    while True:
        url = "https://xeno-canto.org/api/3/recordings?" + urllib.parse.urlencode(
            {"query": query, "key": llave, "page": pagina})
        datos = json.loads(pedir(url))
        time.sleep(1)
        for g in datos["recordings"]:
            if 3 <= segundos(g["length"]) <= max_s:
                salida.append({
                    "id_grabacion": f"XC{g['id']}", "fuente": "xeno-canto", "calidad": g["q"],
                    "pais": g["cnt"], "lugar": g["loc"], "autor": g["rec"],
                    "licencia": https(g["lic"]), "url": https(g["url"]),
                    "otras_especies": "; ".join(g.get("also") or []),
                    "descarga": g["file"], "ext": "mp3",
                })
        if pagina >= int(datos["numPages"]):
            return salida
        pagina += 1


def candidatos_inat(cientifico):
    """Sonidos de iNaturalist en México, grado investigación, licencia CC, mp3 o wav."""
    pagina, salida = 1, []
    while True:
        params = {"taxon_name": cientifico, "place_id": MEXICO_INAT, "quality_grade": "research",
                  "sounds": "true", "sound_license": LICENCIAS_CC, "per_page": 100, "page": pagina}
        datos = json.loads(pedir("https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode(params)))
        time.sleep(1)
        for obs in datos["results"]:
            for s in obs.get("sounds", []):
                ext = (s.get("file_url") or "").split("?")[0].rsplit(".", 1)[-1].lower()
                if ext not in ("mp3", "wav") or not s.get("license_code"):
                    continue
                salida.append({
                    "id_grabacion": f"INAT{s['id']}", "fuente": "iNaturalist", "calidad": "investigacion",
                    "pais": "Mexico", "lugar": obs.get("place_guess") or "", "autor": s.get("attribution", ""),
                    "licencia": s["license_code"], "url": obs.get("uri", ""), "otras_especies": "",
                    "descarga": s["file_url"], "ext": ext,
                })
        if pagina * 100 >= datos["total_results"]:
            return salida
        pagina += 1


# ---------- descarga ----------

def bajar(cand, carpeta):
    """Descarga un candidato; regresa su duración en segundos o None si no se puede leer."""
    archivo = carpeta / f"{cand['id_grabacion']}.{cand['ext']}"
    if not archivo.exists():
        archivo.write_bytes(pedir(cand["descarga"]))
        time.sleep(0.5)
    try:
        dur = sf.info(str(archivo)).duration
    except Exception:
        archivo.unlink(missing_ok=True)
        return None, None
    if dur < 3:
        archivo.unlink(missing_ok=True)
        return None, None
    return round(dur, 1), archivo


def leer_metadatos():
    if not METADATOS.exists():
        return []
    with open(METADATOS, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def guardar_metadatos(filas):
    METADATOS.parent.mkdir(parents=True, exist_ok=True)
    with open(METADATOS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        w.writerows(filas)


def main():
    llave = leer_llave()
    if not llave:
        raise SystemExit("Falta XC_KEY en el archivo .env")
    filas = leer_metadatos()

    for comun, cientifico in ESPECIES:
        ya = [f for f in filas if f["cientifico"] == cientifico]
        if len(ya) >= POR_ESPECIE:
            print(f"{comun}: ya tiene {len(ya)}")
            continue
        print(f"{comun}: buscando…")
        carpeta = AUDIO / sin_acentos(comun)
        carpeta.mkdir(parents=True, exist_ok=True)
        vistos = {f["id_grabacion"] for f in ya}

        fuentes = [
            lambda: candidatos_xc(cientifico, llave, "A", 60),
            lambda: candidatos_xc(cientifico, llave, "B", 60),
            lambda: candidatos_inat(cientifico),
            lambda: candidatos_xc(cientifico, llave, "C", 60),
            lambda: candidatos_xc(cientifico, llave, None, 120),
        ]
        for pais in PAISES_EXTRA.get(cientifico, []):
            fuentes.append(lambda p=pais: candidatos_xc(cientifico, llave, None, 60, p))
        for fuente in fuentes:
            if len(ya) >= POR_ESPECIE:
                break
            for cand in fuente():
                if len(ya) >= POR_ESPECIE:
                    break
                if cand["id_grabacion"] in vistos:
                    continue
                vistos.add(cand["id_grabacion"])
                try:
                    dur, archivo = bajar(cand, carpeta)
                except Exception as e:
                    print(f"    no se pudo bajar {cand['id_grabacion']}: {e.__class__.__name__}")
                    continue
                if dur is None:
                    continue
                fila = {k: cand.get(k, "") for k in COLUMNAS}
                fila.update(especie=comun, cientifico=cientifico, duracion_s=dur,
                            archivo=archivo.relative_to(RAIZ).as_posix(), particion="")
                ya.append(fila)
                filas.append(fila)
            guardar_metadatos(filas)  # se guarda tras cada fuente, por si se corta

        por_fuente = {}
        for f in ya:
            por_fuente[f["fuente"]] = por_fuente.get(f["fuente"], 0) + 1
        aviso = "" if len(ya) >= POR_ESPECIE else f"  ⚠️ faltan {POR_ESPECIE - len(ya)}"
        print(f"  {comun}: {len(ya)} {por_fuente}{aviso}")

    guardar_metadatos(filas)
    print(f"\nTotal: {len(filas)} grabaciones en {METADATOS.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
