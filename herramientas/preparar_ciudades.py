#!/usr/bin/env python3
"""Prepara las 100 ciudades y 67 distritos del paquete maestro como datos nativos."""

import argparse
import json
import os
import re
import sys
import zipfile
from pathlib import Path

os.environ["PUERTOBRAVO_IDIOMA"] = "es"
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from juego.ciudades import adaptar_ciudad, adaptar_distrito  # noqa: E402


PATRON = re.compile(
    r"(?:^|/)data/mods/(?:ciudad_\d{3}|bozkirkent_distrito_\d{2}|kizilbogaz_distrito_\d{2})\.json$",
    re.IGNORECASE,
)


def escribir_json(ruta, datos, compacto=False):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(ruta.suffix + ".tmp")
    with temporal.open("w", encoding="utf-8", newline="\n") as f:
        if compacto:
            json.dump(datos, f, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(temporal, ruta)


def preparar(paquete, destino):
    with zipfile.ZipFile(paquete) as archivo:
        corrupto = archivo.testzip()
        if corrupto:
            raise ValueError(f"El ZIP tiene un archivo dañado: {corrupto}")
        nombres = sorted(n for n in archivo.namelist() if PATRON.search(n))
        if len(nombres) != 167:
            raise ValueError(f"Se esperaban 167 localidades (100 ciudades y 67 distritos) y se encontraron {len(nombres)}.")
        indice = []
        ids = set()
        ids_lugares = set()
        ids_misiones = set()
        ids_npc = set()
        nombres_ciudad = set()
        for nombre_archivo in nombres:
            datos = json.loads(archivo.read(nombre_archivo).decode("utf-8-sig"))
            base = Path(nombre_archivo).name.lower()
            if base.startswith("bozkirkent_"):
                convertido = adaptar_distrito(datos, "bozkirkent")
            elif base.startswith("kizilbogaz_"):
                convertido = adaptar_distrito(datos, "kizilbogaz")
            else:
                convertido = adaptar_ciudad(datos)
            mapa = convertido["mapa"]
            ident = mapa["id"]
            if ident in ids:
                raise ValueError(f"Identificador de ciudad repetido: {ident}")
            if mapa["nombre"] in nombres_ciudad:
                raise ValueError(f"Nombre de ciudad repetido: {mapa['nombre']}")
            ids.add(ident)
            nombres_ciudad.add(mapa["nombre"])
            for lugar in mapa["lugares"]:
                if lugar["id"] in ids_lugares:
                    raise ValueError(f"Identificador de lugar repetido entre ciudades: {lugar['id']}")
                ids_lugares.add(lugar["id"])
            for persona in convertido["vida"]["gente_ciudad"]:
                if persona["id"] in ids_npc:
                    raise ValueError(f"Identificador de NPC repetido entre localidades: {persona['id']}")
                ids_npc.add(persona["id"])
            for mision in convertido["vida"]["misiones"]:
                if mision["id"] in ids_misiones:
                    raise ValueError(f"Identificador de misión repetido entre ciudades: {mision['id']}")
                ids_misiones.add(mision["id"])
            ruta_mapa = f"mapas/{ident}.json"
            ruta_vida = f"vida/{ident}.json"
            escribir_json(destino / ruta_mapa, {"mapa": mapa})
            escribir_json(destino / ruta_vida, convertido["vida"], compacto=True)
            indice.append({
                "id": ident,
                "nombre": mapa["nombre"],
                "mapa": ruta_mapa,
                "vida": ruta_vida,
            })
    escribir_json(destino / "indice.json", {"version": 1, "ciudades": indice})
    print(f"Localidades preparadas: {len(indice)} (100 ciudades y 67 distritos)")
    print(f"Mapas nativos: {destino / 'mapas'}")
    print(f"Datos de población y misiones separados: {destino / 'vida'}")
    print(f"Índice: {destino / 'indice.json'}")
    print("No se ha escrito nada en data/mods.")


def main():
    parser = argparse.ArgumentParser(description="Convierte ciudades y distritos del paquete maestro al formato nativo.")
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
