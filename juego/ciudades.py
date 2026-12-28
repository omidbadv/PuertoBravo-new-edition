"""Carga nativa de las localidades del paquete maestro.

El índice y la geometría ligera se leen al arrancar. La población y las misiones
se conservan en archivos separados y se leen solo cuando una localidad las pide.
"""
import json
import math
import os
import re
import unicodedata
import zipfile


_ZIP_REGIONAL = None
_RUTA_ZIP_REGIONAL = None


def _lista(valor):
    return valor if isinstance(valor, list) else []


def _nombre(valor, defecto=""):
    return str(valor or defecto).strip()


def _entradas_indices(carpeta, mundo):
    """Combina el índice principal y los índices adicionales de localidades."""
    entradas = []
    for nombre in ("indice.json", "indice_turquia.json"):
        try:
            indice = mundo._leer_json(os.path.join(carpeta, nombre))
        except (OSError, ValueError):
            continue
        if isinstance(indice, dict):
            entradas.extend(_lista(indice.get("ciudades")))
    return entradas


def _leer_archivo_ciudad(carpeta, archivo, mundo):
    """Lee primero el archivo suelto y, si falta, el miembro del paquete regional."""
    global _ZIP_REGIONAL, _RUTA_ZIP_REGIONAL
    ruta = os.path.join(carpeta, archivo)
    if os.path.isfile(ruta):
        return mundo._leer_json(ruta)
    relativo = archivo.replace("\\", "/")
    paquete = os.path.join(carpeta, "paquete_provincias_turcas.zip")
    try:
        if _ZIP_REGIONAL is None or _RUTA_ZIP_REGIONAL != paquete:
            if _ZIP_REGIONAL is not None:
                _ZIP_REGIONAL.close()
            _ZIP_REGIONAL = zipfile.ZipFile(paquete, "r")
            _RUTA_ZIP_REGIONAL = paquete
        contenido = _ZIP_REGIONAL.read(relativo)
    except (OSError, zipfile.BadZipFile, KeyError) as e:
        raise ValueError(f"No se pudo leer el archivo regional {archivo}: {e}") from e
    return json.loads(contenido.decode("utf-8-sig"))


def _normalizar(texto):
    base = unicodedata.normalize("NFD", str(texto or "").casefold())
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


def _nombre_via(nombre, ciudad):
    nombre = _nombre(nombre)
    if not nombre:
        return ""
    if _normalizar(ciudad) in _normalizar(nombre):
        return nombre
    return f"{nombre} de {ciudad}"


def _vias(mapa, ciudad, ciudad_fa, cantidad_avenidas, cantidad_calles):
    originales = []
    for entrada in _lista(mapa.get("calles")):
        if isinstance(entrada, dict):
            nombre = _nombre(entrada.get("nombre"))
            nombre_fa = _nombre(entrada.get("nombre_fa"), nombre)
        else:
            nombre = _nombre(entrada)
            nombre_fa = nombre
        if nombre and nombre not in [x[0] for x in originales]:
            originales.append((nombre, nombre_fa))
    avenidas = [x for x in originales if _normalizar(x[0]).startswith(("avenida", "bulevar"))]
    calles = [x for x in originales if x not in avenidas]
    calles_extra = calles[cantidad_calles:]
    while len(avenidas) < cantidad_avenidas:
        n = len(avenidas) + 1
        avenidas.append((f"Avenida de {ciudad}, tramo {n}", f"بلوار {ciudad_fa}، مسیر {n}"))
    while len(calles) < cantidad_calles:
        n = len(calles) + 1
        calles.append((f"Calle de {ciudad}, tramo {n}", f"خیابان {ciudad_fa}، مسیر {n}"))
    avenidas = avenidas[:cantidad_avenidas]
    calles = calles[:cantidad_calles]
    return (
        [_nombre_via(es, ciudad) for es, _ in avenidas],
        [_nombre_via(es, ciudad) for es, _ in calles],
        [_nombre_via(fa, ciudad_fa) for _, fa in avenidas],
        [_nombre_via(fa, ciudad_fa) for _, fa in calles],
        [_nombre_via(es, ciudad) for es, _ in calles_extra],
        [_nombre_via(fa, ciudad_fa) for _, fa in calles_extra],
    )


def _rangos_barrios(barrios, nx, ny, ciudad, ciudad_fa):
    """Reparte los cuatro barrios sobre una cuadrícula completa de bloques."""
    if len(barrios) != 4 or nx < 2 or ny < 2:
        raise ValueError("La localidad necesita cuatro barrios y una cuadrícula de al menos 2 por 2.")
    mitad = nx // 2
    rangos = {
        "centro": (0, nx - 1, 1, ny - 2),
        "norte": (0, nx - 1, ny - 1, ny - 1),
        "puerto": (0, mitad - 1, 0, 0),
        "sur": (mitad, nx - 1, 0, 0),
    }
    salida = []
    usados = set()
    for n, barrio in enumerate(barrios):
        nombre = _nombre(barrio.get("nombre"), f"Barrio {n + 1}")
        nombre_fa = _nombre(barrio.get("nombre_fa"), nombre)
        clave = next((k for k in rangos if k in _normalizar(nombre)), None)
        if clave is None or clave in usados:
            clave = ("centro", "norte", "puerto", "sur")[n]
        usados.add(clave)
        i0, i1, j0, j1 = rangos[clave]
        salida.append({
            "id": _nombre(barrio.get("id"), f"barrio_{n + 1}"),
            "nombre": nombre,
            "nombre_fa": nombre_fa,
            "i": [i0, i1],
            "j": [j0, j1],
            "vehiculos": [],
            "descripcion": _nombre(barrio.get("descripcion"), f"Zona de {nombre} en {ciudad}."),
            "descripcion_fa": _nombre(barrio.get("descripcion_fa"), f"محله {nombre_fa} در {ciudad_fa}."),
        })
    return salida


def _posicion(valor, bloques, paso, acera):
    try:
        v = float(valor)
    except (TypeError, ValueError):
        raise ValueError("Un lugar tiene una coordenada que no es numérica.") from None
    if not math.isfinite(v) or v < 0 or v > bloques * paso:
        raise ValueError(f"Coordenada fuera del mapa: {v}.")
    indice = min(int(v // paso), bloques - 1)
    return indice, round(v - indice * paso - acera, 3)


_TIPOS = {
    "restaurante": "comida",
    "estacion_tren": "tren",
    "estacion_bus": "estacion",
    # El motor aún no tiene una red de metro propia: se conserva el tipo de origen
    # para añadirla después, sin fingir que una estación de metro es interurbana.
    "metro": "monumento",
    "parque": "monumento",
}



_PERFILES_URBANOS = (
    ("compacta", 4, 4),
    ("costera_ancha", 6, 3),
    ("valle_lineal", 3, 6),
    ("portuaria", 6, 4),
    ("metropolitana", 6, 6),
    ("riberenia", 5, 3),
    ("industrial", 5, 5),
    ("montanosa", 4, 6),
    ("historica", 3, 4),
    ("periferica", 5, 4),
)


def _perfil_geografia(ident, paso=90.0):
    """Asigna una planta urbana reproducible y distinta a cada ciudad del paquete."""
    coincidencia = re.fullmatch(r"ciudad_(\d{3})", str(ident or ""))
    if not coincidencia:
        return None
    numero = int(coincidencia.group(1))
    indice = numero - 1
    perfil, bloques_x, bloques_y = _PERFILES_URBANOS[indice % len(_PERFILES_URBANOS)]
    ciclo = indice // len(_PERFILES_URBANOS)
    bloques_x = max(3, min(7, bloques_x + (ciclo + indice % 3) % 3 - 1))
    bloques_y = max(3, min(7, bloques_y + (ciclo * 2 + indice % 4) % 3 - 1))
    rotacion = (numero + ciclo * 3) % 4
    if rotacion % 2:
        bloques_x, bloques_y = bloques_y, bloques_x
    return {
        "perfil": perfil,
        "semilla": numero,
        "bloques_x": bloques_x,
        "bloques_y": bloques_y,
        "ancho": bloques_x * paso,
        "alto": bloques_y * paso,
        "rotacion": rotacion,
        "espejo": numero % 2 == 0,
        "fase": (numero * 0.618033988749895) % (2 * math.pi),
        "escala_x": 0.94 + (numero * 29 % 13) / 100.0,
        "escala_y": 0.94 + (numero * 31 % 13) / 100.0,
        "sesgo_x": ((numero * 37 % 23) - 11) / 150.0,
        "sesgo_y": ((numero * 53 % 19) - 9) / 150.0,
        "onda_x": ((numero * 17 % 9) - 4) / 180.0,
        "onda_y": ((numero * 23 % 9) - 4) / 180.0,
    }


def _transformar_coordenadas(x, y, ancho, alto, perfil):
    """Deforma suavemente los puntos de interés para que las ciudades no compartan plano."""
    u = float(x) / float(ancho)
    v = float(y) / float(alto)
    rotacion = perfil["rotacion"]
    if rotacion == 1:
        u, v = v, 1.0 - u
    elif rotacion == 2:
        u, v = 1.0 - u, 1.0 - v
    elif rotacion == 3:
        u, v = 1.0 - v, u
    if perfil["espejo"]:
        u = 1.0 - u
    u0, v0 = u, v
    fase = perfil["fase"]
    u = (0.5 + (u0 - 0.5) * perfil["escala_x"]
         + perfil["sesgo_x"] * (v0 - 0.5)
         + perfil["onda_x"] * math.sin(2 * math.pi * v0 + fase))
    v = (0.5 + (v0 - 0.5) * perfil["escala_y"]
         + perfil["sesgo_y"] * (u0 - 0.5)
         + perfil["onda_y"] * math.sin(2 * math.pi * u0 + fase * 0.73))
    u = max(0.08, min(0.92, u))
    v = max(0.08, min(0.92, v))
    return round(u * perfil["ancho"], 2), round(v * perfil["alto"], 2)



def _bloques_geograficos(geografia, lugares):
    """Crea superficies transitables coherentes con el perfil urbano de la ciudad."""
    if not geografia:
        return {}
    nx, ny = geografia["bloques_x"], geografia["bloques_y"]
    bloques = {}

    def poner(i, j, tipo, sustituir=False):
        if 0 <= i < nx and 0 <= j < ny:
            clave = f"{i},{j}"
            if sustituir or clave not in bloques:
                bloques[clave] = tipo

    for lugar in lugares:
        if lugar.get("tipo_paquete") == "parque":
            poner(*lugar["bloque"], "hierba", True)

    centro_x, centro_y = nx // 2, ny // 2
    poner(centro_x, centro_y, "plaza")
    if geografia["perfil"] in ("historica", "metropolitana", "compacta"):
        poner(max(0, centro_x - 1), centro_y, "plaza")

    perfil = geografia["perfil"]
    if perfil in ("costera_ancha", "portuaria", "riberenia"):
        borde = geografia["semilla"] % 4
        longitud = nx if borde in (0, 2) else ny
        mitad = longitud // 2
        for k in range(longitud):
            i, j = ((k, 0) if borde == 0 else
                    (nx - 1, k) if borde == 1 else
                    (k, ny - 1) if borde == 2 else
                    (0, k))
            poner(i, j, "arena")
        i, j = ((mitad, 0) if borde == 0 else
                (nx - 1, mitad) if borde == 1 else
                (mitad, ny - 1) if borde == 2 else
                (0, mitad))
        poner(i, j, "muelle", True)
    elif perfil == "montanosa":
        for k in range(1, max(nx, ny) - 1, 2):
            i = min(nx - 1, k)
            j = min(ny - 1, (k + geografia["semilla"]) % ny)
            poner(i, j, "hierba")
    elif perfil in ("valle_lineal", "periferica", "industrial"):
        for i, j in ((1, 1), (nx - 2, ny - 2)):
            poner(i, j, "hierba" if perfil != "industrial" else "plaza")

    return bloques


def adaptar_ciudad(datos):
    """Convierte una ciudad del paquete al formato de mapa que entiende Mundo."""
    from . import mundo

    if not isinstance(datos, dict) or not isinstance(datos.get("info"), dict):
        raise ValueError("Falta la ficha info de la ciudad.")
    info = datos["info"]
    ident = _nombre(info.get("id"))
    nombre = _nombre(info.get("nombre"))
    nombre_fa = _nombre(info.get("nombre_fa"), nombre)
    mapas = _lista(datos.get("mapas"))
    if not ident or not nombre or len(mapas) != 1 or not isinstance(mapas[0], dict):
        raise ValueError("La ciudad necesita id, nombre y exactamente un mapa.")
    original = mapas[0]
    ancho_origen = float(original.get("ancho", 0))
    alto_origen = float(original.get("alto", 0))
    paso, acera = mundo.B, mundo.ACERA
    nx_origen, ny_origen = round(ancho_origen / paso), round(alto_origen / paso)
    if nx_origen < 2 or ny_origen < 2 or abs(nx_origen * paso - ancho_origen) > 1 or abs(ny_origen * paso - alto_origen) > 1:
        raise ValueError("El tamaño del mapa no coincide con la cuadrícula del motor.")
    geografia = _perfil_geografia(ident, paso)
    nx = geografia["bloques_x"] if geografia else nx_origen
    ny = geografia["bloques_y"] if geografia else ny_origen
    avenidas, calles, avenidas_fa, calles_fa, calles_extra, calles_extra_fa = _vias(original, nombre, nombre_fa, nx + 1, ny + 1)
    barrios = _rangos_barrios(_lista(original.get("barrios")), nx, ny, nombre, nombre_fa)
    mapa_id = _nombre(original.get("id"), ident)
    if mapa_id != ident:
        raise ValueError(f"El id del mapa {mapa_id} no coincide con la ciudad {ident}.")
    lugares = []
    ids = set()
    for fuente in _lista(datos.get("lugares")):
        if not isinstance(fuente, dict):
            continue
        lugar = dict(fuente)
        lugar_id = _nombre(lugar.get("id"))
        if not lugar_id or lugar_id in ids:
            raise ValueError(f"Identificador de lugar vacío o repetido en {ident}: {lugar_id!r}.")
        ids.add(lugar_id)
        if lugar.get("mapa") not in (None, "", mapa_id):
            raise ValueError(f"El lugar {lugar_id} apunta a otro mapa.")
        x_origen = lugar.pop("x", None)
        y_origen = lugar.pop("y", None)
        if geografia:
            x_origen, y_origen = _transformar_coordenadas(
                x_origen, y_origen, ancho_origen, alto_origen, geografia
            )
        bx, ox = _posicion(x_origen, nx, paso, acera)
        by, oy = _posicion(y_origen, ny, paso, acera)
        lugar.pop("mapa", None)
        tipo_origen = _nombre(lugar.get("tipo"))
        lugar["tipo_paquete"] = tipo_origen
        lugar["nombre_fa"] = _nombre(lugar.get("nombre_fa"), lugar.get("nombre", lugar_id))
        lugar["desc_fa"] = _nombre(lugar.get("desc_fa") or lugar.get("descripcion_fa"), lugar["nombre_fa"])
        lugar["tipo"] = _TIPOS.get(tipo_origen, tipo_origen)
        lugar["bloque"] = [bx, by]
        lugar["xy"] = [ox, oy]
        lugar["desc"] = _nombre(lugar.get("desc") or lugar.get("descripcion"),
                                f"{lugar.get('nombre', lugar_id)}, en {nombre}.")
        lugares.append(lugar)
    paradas = [l for l in lugares if l.get("tipo") == "tranvia"]
    if len(paradas) > 1:
        centro_x, centro_y = nx * paso / 2, ny * paso / 2
        paradas.sort(key=lambda l: math.atan2(
            l["bloque"][1] * paso + acera + l["xy"][1] - centro_y,
            l["bloque"][0] * paso + acera + l["xy"][0] - centro_x,
        ))
        for orden, parada in enumerate(paradas, 1):
            parada["orden"] = orden
    eje = str(original.get("tren_eje", "")).strip().lower()
    eje = {"x": "V", "h": "H", "y": "H", "v": "V"}.get(eje, "")
    tren_n = original.get("tren_n", 0)
    if geografia:
        estacion = next((l for l in lugares if l.get("tipo_paquete") == "estacion_tren"), None)
        if estacion:
            x_estacion = estacion["bloque"][0] * paso + acera + estacion["xy"][0]
            y_estacion = estacion["bloque"][1] * paso + acera + estacion["xy"][1]
            indice_h = max(0, min(ny, int(round(y_estacion / paso))))
            indice_v = max(0, min(nx, int(round(x_estacion / paso))))
            distancia_h = abs(y_estacion - indice_h * paso)
            distancia_v = abs(x_estacion - indice_v * paso)
            if abs(distancia_h - distancia_v) < 4:
                eje = "H" if geografia["rotacion"] % 2 == 0 else "V"
            else:
                eje = "H" if distancia_h < distancia_v else "V"
            tren_n = indice_h if eje == "H" else indice_v
        else:
            eje = ""
            tren_n = 0
    else:
        try:
            tren_n = int(round(float(tren_n) / paso)) if float(tren_n) >= nx else int(tren_n)
        except (TypeError, ValueError):
            tren_n = 0
    tren_max = ny if eje == "H" else nx
    mapa = {
        "id": ident,
        "tipo": "ciudad",
        "nombre": nombre,
        "nombre_fa": _nombre(original.get("nombre_fa"), nombre_fa),
        "solo_sin_conexion": bool(info.get("sin_conexion", True)),
        "trafico": 4,
        "peatones": 5,
        "avenidas": avenidas,
        "avenidas_fa": avenidas_fa,
        "calles": calles,
        "calles_fa": calles_fa,
        "calles_extra": calles_extra,
        "calles_extra_fa": calles_extra_fa,
        "barrios": barrios,
        "bloques": _bloques_geograficos(geografia, lugares),
        "lugares": lugares,
        "aparcados": False,
        "ciudad_paquete": True,
    }
    if geografia:
        mapa["geografia_paquete"] = {
            "perfil": geografia["perfil"],
            "semilla": geografia["semilla"],
            "bloques_x": nx,
            "bloques_y": ny,
            "rotacion": geografia["rotacion"],
        }
    if eje and 0 <= tren_n <= tren_max and any(l["tipo"] == "tren" for l in lugares):
        mapa["tren_eje"] = eje
        mapa["tren_n"] = tren_n
    vida = {
        "id": ident,
        "solo_sin_conexion": bool(info.get("sin_conexion", True)),
        "gente_ciudad": _lista(datos.get("gente_ciudad")),
        "misiones": _lista(datos.get("misiones")),
    }
    tipos = sorted({l.get("tipo_paquete") for l in lugares if l.get("tipo_paquete") in _TIPOS})
    return {"mapa": mapa, "vida": vida, "tipos_origen": tipos}


def _id_regional(ident, anterior, nuevo):
    ident = _nombre(ident)
    prefijo = anterior + "_"
    sufijo = ident[len(prefijo):] if ident.startswith(prefijo) else ident
    return f"{nuevo}_{sufijo}"


def adaptar_distrito(datos, region):
    """Convierte un distrito regional y pone un espacio de nombres propio a todas sus referencias."""
    from . import mundo

    if region not in ("bozkirkent", "kizilbogaz"):
        raise ValueError(f"Región no admitida: {region}")
    if not isinstance(datos, dict) or not isinstance(datos.get("info"), dict):
        raise ValueError("Falta la ficha info del distrito.")
    info = datos["info"]
    mapas = _lista(datos.get("mapas"))
    if len(mapas) != 1 or not isinstance(mapas[0], dict):
        raise ValueError("El distrito necesita exactamente un mapa.")
    original = mapas[0]
    id_original = _nombre(info.get("id"))
    nombre = _nombre(original.get("nombre") or info.get("nombre"))
    nombre_fa = _nombre(original.get("nombre_fa") or info.get("nombre_fa"), nombre)
    if not id_original or not nombre:
        raise ValueError("El distrito necesita identificador y nombre.")
    ident = f"{region}_{id_original}"
    paso, acera = mundo.B, mundo.ACERA
    nx = round(float(original.get("ancho", 340)) / paso)
    ny = round(float(original.get("alto", 340)) / paso)
    if nx != 4 or ny != 4:
        raise ValueError("El distrito no tiene la cuadrícula urbana esperada de cuatro por cuatro bloques.")
    calles_originales = []
    for entrada in _lista(original.get("calles")):
        nombre_via = _nombre(entrada.get("nombre") if isinstance(entrada, dict) else entrada)
        if nombre_via and nombre_via not in calles_originales:
            calles_originales.append(nombre_via)
    avenidas = calles_originales[:4]
    calles = calles_originales[4:8]
    while len(avenidas) < 5:
        avenidas.append(f"Avenida principal de {nombre}, tramo {len(avenidas) + 1}")
    while len(calles) < 5:
        calles.append(f"Calle secundaria de {nombre}, tramo {len(calles) + 1}")
    avenidas = [_nombre_via(x, nombre) for x in avenidas[:5]]
    calles = [_nombre_via(x, nombre) for x in calles[:5]]
    barrio_id = ident + "_barrio"
    barrio = {
        "id": barrio_id,
        "nombre": nombre,
        "nombre_fa": nombre_fa,
        "i": [0, 3],
        "j": [0, 3],
        "vehiculos": [],
        "descripcion": f"Distrito de {nombre}.",
        "descripcion_fa": f"ناحیه {nombre_fa}.",
    }
    lugares = []
    ids_lugares = {}
    orden_tranvia = 0
    for fuente in _lista(datos.get("lugares")):
        if not isinstance(fuente, dict):
            continue
        lugar = dict(fuente)
        anterior = _nombre(lugar.get("id"))
        nuevo = _id_regional(anterior, id_original, ident)
        if not anterior or anterior in ids_lugares:
            raise ValueError(f"Identificador de lugar vacío o repetido en {id_original}.")
        ids_lugares[anterior] = nuevo
        bx, ox = _posicion(lugar.pop("x", None), nx, paso, acera)
        by, oy = _posicion(lugar.pop("y", None), ny, paso, acera)
        lugar["id"] = nuevo
        lugar["mapa"] = ident
        tipo_origen = _nombre(lugar.get("tipo"))
        tipo_nativo = dict(_TIPOS, ocio="club", cultura="monumento").get(tipo_origen, tipo_origen)
        lugar["tipo_paquete"] = tipo_origen
        lugar["tipo"] = tipo_nativo
        lugar["nombre_fa"] = _nombre(lugar.get("nombre_fa"), lugar.get("nombre", nuevo))
        lugar["desc_fa"] = _nombre(lugar.get("desc_fa") or lugar.get("descripcion_fa"), lugar["nombre_fa"])
        lugar["bloque"] = [bx, by]
        lugar["xy"] = [ox, oy]
        lugar["desc"] = _nombre(lugar.get("desc") or lugar.get("descripcion"), f"{lugar.get('nombre', nuevo)}, en {nombre}.")
        if tipo_nativo == "tranvia":
            orden_tranvia += 1
            lugar["orden"] = orden_tranvia
        lugares.append(lugar)
    npc = []
    for fuente in _lista(datos.get("gente_ciudad")):
        if not isinstance(fuente, dict):
            continue
        persona = dict(fuente)
        persona["id"] = _id_regional(persona.get("id"), id_original, ident)
        persona["mapa"] = ident
        persona["barrio"] = barrio_id
        npc.append(persona)
    misiones = []
    for fuente in _lista(datos.get("misiones")):
        if not isinstance(fuente, dict):
            continue
        mision = dict(fuente)
        mision["id"] = _id_regional(mision.get("id"), id_original, ident)
        mision["mapa"] = ident
        pasos = []
        for paso_origen in _lista(mision.get("pasos")):
            if not isinstance(paso_origen, dict):
                continue
            paso_mision = dict(paso_origen)
            if paso_mision.get("lugar") in ids_lugares:
                paso_mision["lugar"] = ids_lugares[paso_mision["lugar"]]
            pasos.append(paso_mision)
        mision["pasos"] = pasos
        misiones.append(mision)
    mapa = {
        "id": ident,
        "tipo": "ciudad",
        "nombre": nombre,
        "nombre_fa": nombre_fa,
        "solo_sin_conexion": bool(info.get("sin_conexion", True)),
        "trafico": 3,
        "peatones": 4,
        "avenidas": avenidas,
        "avenidas_fa": avenidas,
        "calles": calles,
        "calles_fa": calles,
        "calles_extra": calles_originales[8:],
        "calles_extra_fa": calles_originales[8:],
        "barrios": [barrio],
        "bloques": {},
        "lugares": lugares,
        "aparcados": False,
        "ciudad_paquete": True,
    }
    vida = {
        "id": ident,
        "solo_sin_conexion": bool(info.get("sin_conexion", True)),
        "gente_ciudad": npc,
        "misiones": misiones,
    }
    return {"mapa": mapa, "vida": vida}


def _localizar_mapa(mapa):
    from . import i18n

    idioma = i18n.actual()
    if idioma == "es":
        return mapa
    if idioma == "fa":
        mapa["nombre"] = mapa.get("nombre_fa") or mapa["nombre"]
        mapa["avenidas"] = mapa.get("avenidas_fa") or mapa["avenidas"]
        mapa["calles"] = mapa.get("calles_fa") or mapa["calles"]
        mapa["calles_extra"] = mapa.get("calles_extra_fa") or mapa.get("calles_extra", [])
        for barrio in mapa.get("barrios", []):
            barrio["nombre"] = barrio.get("nombre_fa") or barrio["nombre"]
            barrio["descripcion"] = barrio.get("descripcion_fa") or barrio.get("descripcion", "")
        for lugar in mapa.get("lugares", []):
            lugar["nombre"] = lugar.get("nombre_fa") or lugar["nombre"]
            lugar["desc"] = lugar.get("desc_fa") or lugar.get("desc", "")
        return mapa
    mapa["nombre"] = i18n.en_idioma(mapa["nombre"], idioma)
    mapa["avenidas"] = [i18n.en_idioma(x, idioma) for x in mapa["avenidas"]]
    mapa["calles"] = [i18n.en_idioma(x, idioma) for x in mapa["calles"]]
    return mapa


def _localizar_vida(datos):
    from . import i18n

    idioma = i18n.actual()
    if idioma == "es":
        return datos
    if idioma == "fa":
        for persona in _lista(datos.get("gente_ciudad")):
            if not isinstance(persona, dict):
                continue
            persona["nombre"] = persona.get("nombre_fa") or persona.get("nombre", "")
            persona["oficio"] = persona.get("oficio_fa") or persona.get("oficio", "")
            persona["caracter"] = persona.get("caracter_fa") or persona.get("caracter", "")
        for mision in _lista(datos.get("misiones")):
            if not isinstance(mision, dict):
                continue
            mision["titulo"] = mision.get("titulo_fa") or mision.get("titulo", "")
            for paso in _lista(mision.get("pasos")):
                if isinstance(paso, dict):
                    paso["texto"] = paso.get("texto_fa") or paso.get("texto", "")
        return datos
    for persona in _lista(datos.get("gente_ciudad")):
        if isinstance(persona, dict):
            persona["nombre"] = i18n.en_idioma(persona.get("nombre", ""), idioma)
            persona["oficio"] = i18n.en_idioma(persona.get("oficio", ""), idioma)
    for mision in _lista(datos.get("misiones")):
        if not isinstance(mision, dict):
            continue
        mision["titulo"] = i18n.en_idioma(mision.get("titulo", ""), idioma)
        for paso in _lista(mision.get("pasos")):
            if isinstance(paso, dict):
                paso["texto"] = i18n.en_idioma(paso.get("texto", ""), idioma)
    return datos


def adaptar_misiones(vida, mapa_id, ids_lugares):
    """Prepara los encargos sencillos del paquete para el sistema de misiones del juego."""
    salida = []
    for origen in _lista((vida or {}).get("misiones")):
        if not isinstance(origen, dict) or not origen.get("id") or not origen.get("titulo"):
            continue
        pasos = [dict(p) for p in _lista(origen.get("pasos")) if isinstance(p, dict)]
        paso_inicio = next((p for p in pasos if p.get("tipo") == "ir" and p.get("lugar") in ids_lugares), None)
        if paso_inicio is None:
            continue
        if any(p.get("lugar") and p["lugar"] not in ids_lugares for p in pasos):
            continue
        mision = dict(origen)
        mision["pasos"] = pasos
        mision["lugar"] = paso_inicio["lugar"]
        mision["mapas"] = [mapa_id]
        mision["solo_sin_conexion"] = bool((vida or {}).get("solo_sin_conexion", True))
        mision.setdefault("resumen", mision["titulo"])
        salida.append(mision)
    return salida


def cargar_mapas():
    """Carga el índice y los mapas ligeros; no abre los archivos de población y misiones."""
    from . import mundo, rutas

    carpeta = os.path.join(rutas.DATOS, "ciudades")
    entradas = _entradas_indices(carpeta, mundo)
    mapas, errores = [], []
    vistos = set()
    for entrada in entradas:
        if not isinstance(entrada, dict):
            continue
        ident = _nombre(entrada.get("id"))
        archivo = _nombre(entrada.get("mapa"))
        ruta_relativa = archivo.replace("\\", "/")
        if not ident or not ruta_relativa.startswith("mapas/") or os.path.isabs(archivo) or os.path.splitdrive(archivo)[0] or ".." in ruta_relativa.split("/"):
            errores.append(f"Índice de ciudades: ruta o id no válido ({ident or archivo}).")
            continue
        ruta = os.path.join(carpeta, archivo)
        try:
            paquete = _leer_archivo_ciudad(carpeta, archivo, mundo)
            if not isinstance(paquete, dict):
                raise ValueError("el archivo de mapa no contiene un objeto JSON")
            mapa = paquete.get("mapa")
            if not isinstance(mapa, dict) or mapa.get("id") != ident or ident in vistos:
                raise ValueError("identificador de mapa ausente, repetido o distinto del índice")
            vistos.add(ident)
            mapas.append(_localizar_mapa(mapa))
        except (OSError, ValueError, TypeError) as e:
            errores.append(f"Ciudad {ident}: {e}")
    return mapas, errores


def cargar_vida(ident):
    """Lee la población y las misiones de una sola ciudad, cuando se necesitan."""
    from . import mundo, rutas

    carpeta = os.path.join(rutas.DATOS, "ciudades")
    entradas = _entradas_indices(carpeta, mundo)
    entrada = next((x for x in entradas if isinstance(x, dict) and x.get("id") == ident), None)
    if not entrada:
        return None
    archivo = _nombre(entrada.get("vida"))
    ruta_relativa = archivo.replace("\\", "/")
    if not ruta_relativa.startswith("vida/") or os.path.isabs(archivo) or os.path.splitdrive(archivo)[0] or ".." in ruta_relativa.split("/"):
        return None
    try:
        datos = _leer_archivo_ciudad(carpeta, archivo, mundo)
        return _localizar_vida(datos) if isinstance(datos, dict) and datos.get("id") == ident else None
    except (OSError, ValueError):
        return None
