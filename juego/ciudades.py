"""Carga nativa de las localidades del paquete maestro.

El índice y la geometría ligera se leen al arrancar. La población y las misiones
se conservan en archivos separados y se leen solo cuando una localidad las pide.
"""
import math
import os
import unicodedata


def _lista(valor):
    return valor if isinstance(valor, list) else []


def _nombre(valor, defecto=""):
    return str(valor or defecto).strip()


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


def _vias(mapa, ciudad, ciudad_fa, cantidad):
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
    while len(avenidas) < cantidad:
        n = len(avenidas) + 1
        avenidas.append((f"Avenida de {ciudad}, tramo {n}", f"بلوار {ciudad_fa}، مسیر {n}"))
    while len(calles) < cantidad:
        n = len(calles) + 1
        calles.append((f"Calle de {ciudad}, tramo {n}", f"خیابان {ciudad_fa}، مسیر {n}"))
    avenidas = avenidas[:cantidad]
    calles = calles[:cantidad]
    return (
        [_nombre_via(es, ciudad) for es, _ in avenidas],
        [_nombre_via(es, ciudad) for es, _ in calles],
        [_nombre_via(fa, ciudad_fa) for _, fa in avenidas],
        [_nombre_via(fa, ciudad_fa) for _, fa in calles],
        [_nombre_via(es, ciudad) for es, _ in [x for x in originales if x not in avenidas[:0] and x not in calles[:cantidad]]],
        [_nombre_via(fa, ciudad_fa) for _, fa in [x for x in originales if x not in avenidas[:0] and x not in calles[:cantidad]]],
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
    ancho = float(original.get("ancho", 0))
    alto = float(original.get("alto", 0))
    paso, acera = mundo.B, mundo.ACERA
    nx, ny = round(ancho / paso), round(alto / paso)
    if nx < 2 or ny < 2 or abs(nx * paso - ancho) > 1 or abs(ny * paso - alto) > 1:
        raise ValueError("El tamaño del mapa no coincide con la cuadrícula del motor.")
    avenidas, calles, avenidas_fa, calles_fa, calles_extra, calles_extra_fa = _vias(original, nombre, nombre_fa, nx + 1)
    barrios = _rangos_barrios(_lista(original.get("barrios")), nx, ny, nombre, nombre_fa)
    mapa_id = _nombre(original.get("id"), ident)
    if mapa_id != ident:
        raise ValueError(f"El id del mapa {mapa_id} no coincide con la ciudad {ident}.")
    lugares = []
    ids = set()
    orden_tranvia = 0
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
        bx, ox = _posicion(lugar.pop("x", None), nx, paso, acera)
        by, oy = _posicion(lugar.pop("y", None), ny, paso, acera)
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
        if lugar["tipo"] == "tranvia":
            orden_tranvia += 1
            lugar["orden"] = orden_tranvia
        lugares.append(lugar)
    eje = str(original.get("tren_eje", "")).strip().lower()
    eje = {"x": "V", "h": "H", "y": "H", "v": "V"}.get(eje, "")
    tren_n = original.get("tren_n", 0)
    try:
        tren_n = int(round(float(tren_n) / paso)) if float(tren_n) >= nx else int(tren_n)
    except (TypeError, ValueError):
        tren_n = 0
    tren_max = ny - 1 if eje == "H" else nx - 1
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
        "bloques": {},
        "lugares": lugares,
        "aparcados": False,
        "ciudad_paquete": True,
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


def _localizar_mapa(mapa):
    from . import i18n

    idioma = i18n.actual()
    if idioma == "es":
        return mapa
    if idioma == "fa":
        mapa["nombre"] = mapa.get("nombre_fa") or mapa["nombre"]
        mapa["avenidas"] = mapa.get("avenidas_fa") or mapa["avenidas"]
        mapa["calles"] = mapa.get("calles_fa") or mapa["calles"]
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
    ruta_indice = os.path.join(carpeta, "indice.json")
    try:
        indice = mundo._leer_json(ruta_indice)
    except (OSError, ValueError):
        return [], []
    if not isinstance(indice, dict):
        return [], ["Índice de ciudades: el contenido no es un objeto JSON."]
    mapas, errores = [], []
    entradas = _lista(indice.get("ciudades"))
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
            paquete = mundo._leer_json(ruta)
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
    try:
        indice = mundo._leer_json(os.path.join(carpeta, "indice.json"))
    except (OSError, ValueError):
        return None
    if not isinstance(indice, dict):
        return None
    entrada = next((x for x in _lista(indice.get("ciudades")) if isinstance(x, dict) and x.get("id") == ident), None)
    if not entrada:
        return None
    archivo = _nombre(entrada.get("vida"))
    ruta_relativa = archivo.replace("\\", "/")
    if not ruta_relativa.startswith("vida/") or os.path.isabs(archivo) or os.path.splitdrive(archivo)[0] or ".." in ruta_relativa.split("/"):
        return None
    try:
        datos = mundo._leer_json(os.path.join(carpeta, archivo))
        return _localizar_vida(datos) if isinstance(datos, dict) and datos.get("id") == ident else None
    except (OSError, ValueError):
        return None
