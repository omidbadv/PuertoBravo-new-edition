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


def _vias(mapa, ciudad, cantidad):
    originales = []
    for entrada in _lista(mapa.get("calles")):
        if isinstance(entrada, dict):
            nombre = _nombre(entrada.get("nombre"))
        else:
            nombre = _nombre(entrada)
        if nombre and nombre not in originales:
            originales.append(nombre)
    avenidas = [n for n in originales if _normalizar(n).startswith(("avenida", "bulevar"))]
    calles = [n for n in originales if n not in avenidas]
    while len(avenidas) < cantidad:
        avenidas.append(f"Avenida de {ciudad}, tramo {len(avenidas) + 1}")
    while len(calles) < cantidad:
        calles.append(f"Calle de {ciudad}, tramo {len(calles) + 1}")
    return ([_nombre_via(n, ciudad) for n in avenidas[:cantidad]],
            [_nombre_via(n, ciudad) for n in calles[:cantidad]])


def _rangos_barrios(barrios, nx, ny, ciudad):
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
        clave = next((k for k in rangos if k in _normalizar(nombre)), None)
        if clave is None or clave in usados:
            clave = ("centro", "norte", "puerto", "sur")[n]
        usados.add(clave)
        i0, i1, j0, j1 = rangos[clave]
        salida.append({
            "id": _nombre(barrio.get("id"), f"barrio_{n + 1}"),
            "nombre": nombre,
            "i": [i0, i1],
            "j": [j0, j1],
            "vehiculos": [],
            "descripcion": _nombre(barrio.get("descripcion"), f"Zona de {nombre} en {ciudad}."),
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
    avenidas, calles = _vias(original, nombre, nx + 1)
    barrios = _rangos_barrios(_lista(original.get("barrios")), nx, ny, nombre)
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
        "trafico": 4,
        "peatones": 5,
        "avenidas": avenidas,
        "calles": calles,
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
        "gente_ciudad": _lista(datos.get("gente_ciudad")),
        "misiones": _lista(datos.get("misiones")),
    }
    tipos = sorted({l.get("tipo_paquete") for l in lugares if l.get("tipo_paquete") in _TIPOS})
    return {"mapa": mapa, "vida": vida, "tipos_origen": tipos}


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
            mapas.append(mapa)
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
        return datos if isinstance(datos, dict) and datos.get("id") == ident else None
    except (OSError, ValueError):
        return None
