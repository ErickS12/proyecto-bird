"""Fase 1 · Módulo 01: bajar ESC-50 (sonidos que no son aves) sin las clases de aves.

Baja el zip oficial (~600 MB) a un archivo temporal, excluye CLASES_AVES y extrae el resto.
Guarda:
  datos/esc50/audio/<filename>.wav
  datos/esc50.csv   archivo, categoria, fold, esc10, src_file, take

Si datos/esc50/audio/ ya tiene los wav esperados, no vuelve a descargar.

Licencia: ESC-50 es CC BY-NC. Citar: Piczak, K. J. (2015). ESC: Dataset for Environmental
Sound Classification. Proc. 23rd ACM Int. Conf. on Multimedia, 1015-1018.

Uso:  .venv\\Scripts\\python scripts/fase1_bajar_esc50.py
"""
import csv
import io
import time
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

from fase0_conteo import AGENTE

URL = "https://github.com/karolpiczak/ESC-50/archive/refs/heads/master.zip"
CLASES_AVES = {"chirping_birds", "crow", "rooster", "hen"}
RAIZ = Path(__file__).resolve().parent.parent
AUDIO = RAIZ / "datos" / "esc50" / "audio"
CSV = RAIZ / "datos" / "esc50.csv"
TEMP = RAIZ / "datos" / "esc50_tmp.zip"
COLUMNAS = ["archivo", "categoria", "fold", "esc10", "src_file", "take"]
ESPERADOS = 1840  # 46 clases x 40


def bajar_zip(intentos=3):
    TEMP.parent.mkdir(parents=True, exist_ok=True)
    for i in range(intentos):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(req, timeout=120) as r, open(TEMP, "wb") as f:
                total = int(r.headers.get("Content-Length") or 0)
                bajado, ultimo = 0, -1
                while True:
                    trozo = r.read(1 << 20)
                    if not trozo:
                        break
                    f.write(trozo)
                    bajado += len(trozo)
                    pct = bajado * 100 // total if total else bajado >> 20
                    if pct != ultimo and (not total or pct % 5 == 0):
                        ultimo = pct
                        print(f"  {pct}%" if total else f"  {pct} MB")
            return
        except Exception as e:
            if i == intentos - 1:
                raise
            print(f"    reintento ({e.__class__.__name__})")
            time.sleep(5)


def main():
    if CSV.exists() and len(list(AUDIO.glob("*.wav"))) == ESPERADOS:
        print("ESC-50 ya está completo, no se vuelve a bajar")
    else:
        print("Bajando ESC-50…")
        bajar_zip()
        AUDIO.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(TEMP) as z:
            nombres = {n.split("/", 1)[1]: n for n in z.namelist() if "/" in n}
            meta = csv.DictReader(io.StringIO(z.read(nombres["meta/esc50.csv"]).decode("utf-8")))
            filas = [m for m in meta if m["category"] not in CLASES_AVES]
            for m in filas:
                (AUDIO / m["filename"]).write_bytes(z.read(nombres["audio/" + m["filename"]]))
        with open(CSV, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(COLUMNAS)
            for m in filas:
                w.writerow([(AUDIO / m["filename"]).relative_to(RAIZ).as_posix(), m["category"],
                            m["fold"], m["esc10"], m["src_file"], m["take"]])
        TEMP.unlink(missing_ok=True)

    with open(CSV, encoding="utf-8") as f:
        por_clase = Counter(r["categoria"] for r in csv.DictReader(f))
    print(f"\nTotal: {sum(por_clase.values())} audios, {len(por_clase)} clases")
    print("Por clase:", dict(sorted(por_clase.items())))


if __name__ == "__main__":
    main()
