#!/usr/bin/env python3
"""Prepara las 100 ciudades del paquete maestro como datos nativos, nunca como mods."""

import argparse
import json
import os
import re
import sys
import zipfile
from pathlib import Path

os.environ.setdefault("PUERTOBRAVO_IDIOMA", "es")
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from juego.ciudades import adaptar_ciudad  # noqa: E402


PATRON = re.compile(r"(?:^|/)data/mods/ciudad_\d{3}\.json$", re.IGNORECASE)


def escribir_json(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(ruta.suffix + ".tmp")
    with temporal.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(temporal, ruta)


def preparar(paquete, destino):
    with zipfile.ZipFile(paquete) as archivo:
        corrupto = archivo.testzip()
        if corrupto:
            raise ValueError(f"El ZIP tiene un archivo dañado: {corrupto}")
        nombres = sorted(n for n in archivo.namelist() if PATRON.search(n))
        if len(nombres) != 100:
            raise ValueError(f"Se esperaban 100 ciudades y se encontraron {len(nombres)}.")
        indice = []
        ids = set()
        for nombre_archivo in nombres:
            datos = json.loads(archivo.read(nombre_archivo).decode("utf-8-sig"))
            convertido = adaptar_ciudad(datos)
            mapa = convertido["mapa"]
            ident = mapa["id"]
            if ident in ids:
                raise ValueError(f"Identificador de ciudad repetido: {ident}")
            ids.add(ident)
            ruta_mapa = f"mapas/{ident}.json"
            ruta_vida = f"vida/{ident}.json"
            escribir_json(destino / ruta_mapa, {"mapa": mapa})
            escribir_json(destino / ruta_vida, convertido["vida"])
            indice.append({
                "id": ident,
                "nombre": mapa["nombre"],
                "mapa": ruta_mapa,
                "vida": ruta_vida,
            })
    escribir_json(destino / "indice.json", {"version": 1, "ciudades": indice})
    print(f"Ciudades preparadas: {len(indice)}")
    print(f"Mapas nativos: {destino / 'mapas'}")
    print(f"Datos de población y misiones separados: {destino / 'vida'}")
    print(f"Índice: {destino / 'indice.json'}")
    print("No se ha escrito nada en data/mods.")


def main():
    parser = argparse.ArgumentParser(description="Convierte las ciudades del paquete maestro al formato nativo.")
    parser.add_argument("--paquete", required=True, help="Ruta del ZIP puerto_bravo_paquete_maestro_completo.zip")
    parser.add_argument("--destino", default=str(RAIZ / "data" / "datos" / "ciudades"),
                        help="Carpeta de salida (por defecto data/datos/ciudades)")
    args = parser.parse_args()
    paquete = Path(args.paquete).expanduser().resolve()
    destino = Path(args.destino).expanduser().resolve()
    if not paquete.is_file():
        parser.error(f"No existe el paquete: {paquete}")
    preparar(paquete, destino)


if __name__ == "__main__":
    main()
