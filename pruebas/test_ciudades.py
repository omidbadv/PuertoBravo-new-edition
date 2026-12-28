"""Pruebas de conversión de ciudades del paquete maestro al formato nativo."""

import math

import pytest

from juego import ciudades, mundo
from juego.entidades import Persona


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
        "info": {"id": ident, "nombre": nombre, "nombre_fa": "شهر آزمایشی"},
        "mapas": [{
            "id": ident, "nombre": nombre, "ancho": 360, "alto": 360,
            "tren_eje": "y", "tren_n": 200,
            "barrios": [
                {"id": ident + "_b1", "nombre": "Centro Ciudad Prueba", "nombre_fa": "مرکز شهر آزمایشی"},
                {"id": ident + "_b2", "nombre": "Norte Ciudad Prueba", "nombre_fa": "شمال شهر آزمایشی"},
                {"id": ident + "_b3", "nombre": "Puerto Ciudad Prueba", "nombre_fa": "بندر شهر آزمایشی"},
                {"id": ident + "_b4", "nombre": "Sur Ciudad Prueba", "nombre_fa": "جنوب شهر آزمایشی"},
            ],
            "calles": [{"nombre": n, "nombre_fa": f"خیابان {i + 1}"} for i, n in enumerate(calles)],
        }],
        "lugares": [
            {"id": ident + "_metro", "mapa": ident, "tipo": "metro", "nombre": "Metro Central", "nombre_fa": "مترو مرکزی", "x": 100, "y": 100},
            {"id": ident + "_tranvia_1", "mapa": ident, "tipo": "tranvia", "nombre": "Tranvía Norte", "x": 100, "y": 100},
            {"id": ident + "_tranvia_2", "mapa": ident, "tipo": "tranvia", "nombre": "Tranvía Sur", "x": 100, "y": 260},
            {"id": ident + "_tren", "mapa": ident, "tipo": "estacion_tren", "nombre": "Estación", "x": 60, "y": 200},
            {"id": ident + "_bus", "mapa": ident, "tipo": "estacion_bus", "nombre": "Terminal", "x": 260, "y": 200},
            {"id": ident + "_restaurante", "mapa": ident, "tipo": "restaurante", "nombre": "Restaurante", "nombre_fa": "رستوران", "x": 220, "y": 140},
        ],
        "gente_ciudad": [
            {"id": ident + "_npc_001", "nombre": "Ana", "nombre_fa": "آنا", "oficio": "camarera", "oficio_fa": "پیشخدمت", "edad": 28, "genero": "m", "caracter": "amable", "barrio": ident + "_b1"},
            {"id": ident + "_npc_002", "nombre": "Luis", "nombre_fa": "لوئیس", "oficio": "taxista", "oficio_fa": "راننده تاکسی", "edad": 41, "genero": "h", "caracter": "hablador", "barrio": ident + "_b2"},
        ],
        "misiones": [{"id": ident + "_m001", "mapa": ident, "titulo": "Visita el restaurante", "titulo_fa": "به رستوران سر بزن", "pasos": [{"tipo": "ir", "lugar": ident + "_restaurante", "texto": "Ve al restaurante", "texto_fa": "به رستوران برو"}]}],
    }


def test_adapta_la_geometria_al_formato_de_mundo():
    convertido = ciudades.adaptar_ciudad(ciudad_de_prueba())
    mapa = convertido["mapa"]

    assert mapa["id"] == "ciudad_prueba"
    assert mapa["tipo"] == "ciudad"
    assert len(mapa["avenidas"]) == 5
    assert len(mapa["calles"]) == 5
    assert len(mapa["calles_extra"]) == 2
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
    assert len(convertido["vida"]["gente_ciudad"]) == 2
    assert len(convertido["vida"]["misiones"]) == 1
    assert "gente_ciudad" not in convertido["mapa"]


def test_rechaza_ids_de_lugares_repetidos():
    datos = ciudad_de_prueba()
    datos["lugares"].append(dict(datos["lugares"][0]))
    with pytest.raises(ValueError, match="repetido"):
        ciudades.adaptar_ciudad(datos)

def test_misiones_se_adaptan_y_quedan_limitadas_a_su_ciudad():
    convertido = ciudades.adaptar_ciudad(ciudad_de_prueba())
    ids = {x["id"] for x in convertido["mapa"]["lugares"]}
    misiones = ciudades.adaptar_misiones(convertido["vida"], "ciudad_prueba", ids)
    assert len(misiones) == 1
    assert misiones[0]["lugar"] == "ciudad_prueba_restaurante"
    assert misiones[0]["mapas"] == ["ciudad_prueba"]


def test_se_aplican_los_nombres_persas_al_cargar():
    from juego import i18n

    convertido = ciudades.adaptar_ciudad(ciudad_de_prueba())
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(i18n, "actual", lambda: "fa")
    try:
        mapa = ciudades._localizar_mapa(convertido["mapa"])
        vida = ciudades._localizar_vida(convertido["vida"])
        assert mapa["nombre"] == "شهر آزمایشی"
        assert mapa["lugares"][0]["nombre"] == "مترو مرکزی"
        assert vida["gente_ciudad"][0]["nombre"] == "آنا"
        assert vida["misiones"][0]["titulo"] == "به رستوران سر بزن"
        assert vida["misiones"][0]["pasos"][0]["texto"] == "به رستوران برو"
    finally:
        monkeypatch.undo()

def test_los_peatones_reciben_perfiles_de_la_ciudad():
    convertido = ciudades.adaptar_ciudad(ciudad_de_prueba())
    mapa = mundo.Mundo(convertido["mapa"])
    mapa.vida = convertido["vida"]
    perfiles = [mapa.persona_ciudad(), mapa.persona_ciudad()]
    assert {p["id"] for p in perfiles} == {"ciudad_prueba_npc_001", "ciudad_prueba_npc_002"}
    peatón = Persona("civil", 0, 0, perfiles[0])
    assert peatón.nombre == perfiles[0]["nombre"]
    assert peatón.perfil_ciudad["id"] == perfiles[0]["id"]
    assert peatón.oficio_ciudad == perfiles[0]["oficio"]
    assert peatón.edad_ciudad == perfiles[0]["edad"]

def distrito_de_prueba():
    ident = "distrito_01"
    return {
        "info": {"id": ident, "nombre": "Kızılboğaz", "nombre_fa": "قزل‌بوغاز", "sin_conexion": True},
        "mapas": [{
            "id": ident, "nombre": "Adalar, Kızılboğaz", "nombre_fa": "آدالار، قزل‌بوغاز",
            "ancho": 340, "alto": 340,
            "calles": [
                "Büyükada Caddesi", "Nizam Caddesi", "Liman Yolu", "Çarşı Bulvarı",
                "Sahil Caddesi", "Çınar Sokak", "Meydan Sokak", "İskele Yolu",
            ],
        }],
        "lugares": [
            {"id": ident + "_metro", "mapa": ident, "tipo": "metro", "nombre": "Metro Adalar", "nombre_fa": "مترو آدالار", "x": 100, "y": 100},
            {"id": ident + "_ocio", "mapa": ident, "tipo": "ocio", "nombre": "Sala de ocio", "x": 200, "y": 200},
        ],
        "gente_ciudad": [{"id": ident + "_npc_001", "nombre": "Ayşe", "oficio": "comerciante"}],
        "misiones": [{
            "id": ident + "_m001", "titulo": "Visita el metro",
            "pasos": [{"tipo": "ir", "lugar": ident + "_metro", "texto": "Ve al metro"}],
        }],
    }


def test_distritos_regionales_reciben_ids_unicos_y_referencias_actualizadas():
    convertido = ciudades.adaptar_distrito(distrito_de_prueba(), "kizilbogaz")
    mapa = convertido["mapa"]
    vida = convertido["vida"]
    assert mapa["id"] == "kizilbogaz_distrito_01"
    assert len(mapa["avenidas"]) == 5
    assert len(mapa["calles"]) == 5
    assert len(mapa["barrios"]) == 1
    assert mapa["solo_sin_conexion"]
    assert mapa["lugares"][0]["id"] == "kizilbogaz_distrito_01_metro"
    assert mapa["lugares"][0]["tipo"] == "monumento"
    assert vida["gente_ciudad"][0]["barrio"] == "kizilbogaz_distrito_01_barrio"
    assert vida["misiones"][0]["pasos"][0]["lugar"] == "kizilbogaz_distrito_01_metro"
    misiones = ciudades.adaptar_misiones(vida, mapa["id"], {x["id"] for x in mapa["lugares"]})
    assert misiones[0]["mapas"] == ["kizilbogaz_distrito_01"]


def _ciudad_de_paquete(ident):
    datos = ciudad_de_prueba()
    anterior = datos["info"]["id"]
    datos["info"]["id"] = ident
    datos["info"]["nombre"] = f"Ciudad {ident}"
    mapa = datos["mapas"][0]
    mapa["id"] = ident
    mapa["nombre"] = f"Ciudad {ident}"
    for lugar in datos["lugares"]:
        lugar["id"] = lugar["id"].replace(anterior, ident)
        lugar["mapa"] = ident
    for persona in datos["gente_ciudad"]:
        persona["id"] = persona["id"].replace(anterior, ident)
    for mision in datos["misiones"]:
        mision["id"] = mision["id"].replace(anterior, ident)
        for paso in mision["pasos"]:
            paso["lugar"] = paso["lugar"].replace(anterior, ident)
    return datos


def test_cada_ciudad_del_paquete_tiene_un_perfil_geografico_reproducible():
    perfiles = [ciudades._perfil_geografia(f"ciudad_{n:03}") for n in range(1, 101)]
    firmas = {
        (
            p["perfil"], p["bloques_x"], p["bloques_y"], p["rotacion"], p["espejo"],
            p["fase"], p["escala_x"], p["escala_y"], p["sesgo_x"], p["sesgo_y"],
            p["onda_x"], p["onda_y"],
        )
        for p in perfiles
    }
    assert len(perfiles) == 100
    assert len(firmas) == 100
    assert all(3 <= p["bloques_x"] <= 7 and 3 <= p["bloques_y"] <= 7 for p in perfiles)


def test_dos_ciudades_con_el_mismo_mapa_original_generan_plantas_distintas():
    primera = ciudades.adaptar_ciudad(_ciudad_de_paquete("ciudad_001"))["mapa"]
    segunda = ciudades.adaptar_ciudad(_ciudad_de_paquete("ciudad_002"))["mapa"]

    assert primera["geografia_paquete"] != segunda["geografia_paquete"]
    assert (len(primera["avenidas"]), len(primera["calles"])) != (
        len(segunda["avenidas"]), len(segunda["calles"])
    )

    def coordenadas(mapa):
        return {
            lugar["id"]: (
                lugar["bloque"][0] * mundo.B + mundo.ACERA + lugar["xy"][0],
                lugar["bloque"][1] * mundo.B + mundo.ACERA + lugar["xy"][1],
            )
            for lugar in mapa["lugares"]
        }

    assert coordenadas(primera) != coordenadas(segunda)
    for mapa in (primera, segunda):
        assert mapa["tren_eje"] in ("H", "V")
        limite = len(mapa["calles"]) if mapa["tren_eje"] == "H" else len(mapa["avenidas"])
        assert 0 <= mapa["tren_n"] < limite


def test_ciudades_rectangulares_respetan_los_limites_de_su_geometria():
    mapa = ciudades.adaptar_ciudad(_ciudad_de_paquete("ciudad_002"))["mapa"]
    geografia = mapa["geografia_paquete"]

    assert geografia["bloques_x"] != geografia["bloques_y"]
    assert len(mapa["avenidas"]) == geografia["bloques_x"] + 1
    assert len(mapa["calles"]) == geografia["bloques_y"] + 1

    construido = mundo.Mundo(mapa)
    assert construido.ancho == geografia["bloques_x"] * mundo.B
    assert construido.alto == geografia["bloques_y"] * mundo.B


def test_las_cien_ciudades_respetan_los_limites_de_su_geometria():
    for numero in range(1, 101):
        ident = f"ciudad_{numero:03}"
        mapa = ciudades.adaptar_ciudad(_ciudad_de_paquete(ident))["mapa"]
        geografia = mapa["geografia_paquete"]
        nx = geografia["bloques_x"]
        ny = geografia["bloques_y"]
        ancho = nx * mundo.B
        alto = ny * mundo.B

        assert len(mapa["avenidas"]) == nx + 1, ident
        assert len(mapa["calles"]) == ny + 1, ident
        for lugar in mapa["lugares"]:
            x = lugar["bloque"][0] * mundo.B + mundo.ACERA + lugar["xy"][0]
            y = lugar["bloque"][1] * mundo.B + mundo.ACERA + lugar["xy"][1]
            assert 0 <= x <= ancho, f"{ident}: {lugar['id']} sale del ancho"
            assert 0 <= y <= alto, f"{ident}: {lugar['id']} sale del alto"


def test_las_ciudades_tienen_superficies_urbanas_propias():
    compacta = ciudades.adaptar_ciudad(_ciudad_de_paquete("ciudad_001"))["mapa"]
    costera = ciudades.adaptar_ciudad(_ciudad_de_paquete("ciudad_002"))["mapa"]

    assert compacta["bloques"] != costera["bloques"]
    assert "plaza" in compacta["bloques"].values()
    assert {"arena", "muelle"} <= set(costera["bloques"].values())
    for mapa in (compacta, costera):
        nx = len(mapa["avenidas"]) - 1
        ny = len(mapa["calles"]) - 1
        for clave, tipo in mapa["bloques"].items():
            i, j = (int(n) for n in clave.split(","))
            assert 0 <= i < nx and 0 <= j < ny
            assert tipo in {"plaza", "hierba", "arena", "muelle"}


def test_el_orden_del_tranvia_sigue_la_posicion_final_de_las_paradas():
    mapa = ciudades.adaptar_ciudad(ciudad_de_prueba())["mapa"]
    paradas = [l for l in mapa["lugares"] if l["tipo"] == "tranvia"]
    centro_x = (len(mapa["avenidas"]) - 1) * mundo.B / 2
    centro_y = (len(mapa["calles"]) - 1) * mundo.B / 2
    esperadas = sorted(
        paradas,
        key=lambda l: math.atan2(
            l["bloque"][1] * mundo.B + mundo.ACERA + l["xy"][1] - centro_y,
            l["bloque"][0] * mundo.B + mundo.ACERA + l["xy"][0] - centro_x,
        ),
    )
    assert [l["id"] for l in paradas] == [l["id"] for l in esperadas]
    assert [l["orden"] for l in paradas] == list(range(1, len(paradas) + 1))
