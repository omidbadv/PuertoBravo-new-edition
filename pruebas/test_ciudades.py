"""Pruebas de conversión de ciudades del paquete maestro al formato nativo."""

import pytest

from juego import ciudades, mundo


def ciudad_de_prueba():
    ident = "ciudad_prueba"
    nombre = "Ciudad Prueba"
    calles = [
        "Avenida del Faro", "Avenida Central", "Avenida del Puerto",
        "Bulevar del Río", "Bulevar de la Luna", "Calle del Olivo",
        "Calle del Mercado", "Calle Mayor", "Calle de la Estación",
        "Paseo del Parque", "Paseo de la Brisa", "Calle de los Artesanos",
    ]
    return {
        "info": {"id": ident, "nombre": nombre},
        "mapas": [{
            "id": ident, "nombre": nombre, "ancho": 360, "alto": 360,
            "tren_eje": "y", "tren_n": 200,
            "barrios": [
                {"id": ident + "_b1", "nombre": "Centro Ciudad Prueba"},
                {"id": ident + "_b2", "nombre": "Norte Ciudad Prueba"},
                {"id": ident + "_b3", "nombre": "Puerto Ciudad Prueba"},
                {"id": ident + "_b4", "nombre": "Sur Ciudad Prueba"},
            ],
            "calles": [{"nombre": n} for n in calles],
        }],
        "lugares": [
            {"id": ident + "_metro", "mapa": ident, "tipo": "metro", "nombre": "Metro Central", "x": 100, "y": 100},
            {"id": ident + "_tranvia_1", "mapa": ident, "tipo": "tranvia", "nombre": "Tranvía Norte", "x": 100, "y": 100},
            {"id": ident + "_tranvia_2", "mapa": ident, "tipo": "tranvia", "nombre": "Tranvía Sur", "x": 100, "y": 260},
            {"id": ident + "_tren", "mapa": ident, "tipo": "estacion_tren", "nombre": "Estación", "x": 60, "y": 200},
            {"id": ident + "_bus", "mapa": ident, "tipo": "estacion_bus", "nombre": "Terminal", "x": 260, "y": 200},
            {"id": ident + "_restaurante", "mapa": ident, "tipo": "restaurante", "nombre": "Restaurante", "x": 220, "y": 140},
        ],
        "gente_ciudad": [{"id": ident + "_npc_001", "nombre": "Ana", "barrio": ident + "_b1"}],
        "misiones": [{"id": ident + "_m001", "mapa": ident, "pasos": []}],
    }


def test_adapta_la_geometria_al_formato_de_mundo():
    convertido = ciudades.adaptar_ciudad(ciudad_de_prueba())
    mapa = convertido["mapa"]

    assert mapa["id"] == "ciudad_prueba"
    assert mapa["tipo"] == "ciudad"
    assert len(mapa["avenidas"]) == 5
    assert len(mapa["calles"]) == 5
    assert all(isinstance(n, str) for n in mapa["avenidas"] + mapa["calles"])
    assert len({n.casefold() for n in mapa["avenidas"] + mapa["calles"]}) == 10
    assert all("i" in b and "j" in b for b in mapa["barrios"])
    assert mapa["tren_eje"] == "H"
    assert mapa["tren_n"] == 2


def test_conserva_las_coordenadas_de_los_lugares():
    convertido = ciudades.adaptar_ciudad(ciudad_de_prueba())
    mapa = convertido["mapa"]
    lugar = next(x for x in mapa["lugares"] if x["id"] == "ciudad_prueba_metro")
    x = lugar["bloque"][0] * mundo.B + mundo.ACERA + lugar["xy"][0]
    y = lugar["bloque"][1] * mundo.B + mundo.ACERA + lugar["xy"][1]
    assert x == pytest.approx(100)
    assert y == pytest.approx(100)
    assert lugar["tipo"] == "monumento"
    assert lugar["tipo_paquete"] == "metro"


def test_mundo_puede_construirse_con_el_mapa_convertido():
    mapa = ciudades.adaptar_ciudad(ciudad_de_prueba())["mapa"]
    construido = mundo.Mundo(mapa)
    assert construido.id == "ciudad_prueba"
    assert construido.ancho == 360
    assert construido.alto == 360
    assert construido.tren_eje == "H"
    assert construido.via_largo > 0
    assert construido.aparcados == []
    assert construido.aparcados_diferidos


def test_aparcamientos_se_activan_y_liberan_por_localidad():
    mapa = ciudades.adaptar_ciudad(ciudad_de_prueba())["mapa"]
    construido = mundo.Mundo(mapa)
    construido.activar()
    assert not construido.aparcados_diferidos
    construido.desactivar()
    assert construido.aparcados == []
    assert construido.aparcados_diferidos


def test_separacion_de_poblacion_y_misiones():
    convertido = ciudades.adaptar_ciudad(ciudad_de_prueba())
    assert len(convertido["vida"]["gente_ciudad"]) == 1
    assert len(convertido["vida"]["misiones"]) == 1
    assert "gente_ciudad" not in convertido["mapa"]


def test_rechaza_ids_de_lugares_repetidos():
    datos = ciudad_de_prueba()
    datos["lugares"].append(dict(datos["lugares"][0]))
    with pytest.raises(ValueError, match="repetido"):
        ciudades.adaptar_ciudad(datos)
