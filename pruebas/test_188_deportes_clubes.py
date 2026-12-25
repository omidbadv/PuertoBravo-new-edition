"""Deportes de clubes nuevos: baloncesto, voleibol, balonmano, fútbol sala y fútbol playa."""
import copy
import os

from juego import deportes_clubes as DC
from juego.estado_evolucion import EstadoDeportes


def test_solo_se_registran_los_deportes_que_faltaban():
    # Fútbol, surf, equitación, tenis, golf, bolos, dardos, billar,
    # atletismo/carreras, boxeo y MMA ya tienen sistemas propios.
    assert set(DC.DEPORTES_NUEVOS) == {
        "baloncesto", "voleibol", "balonmano", "futbol_sala", "futbol_playa",
    }
    assert not (set(DC.DEPORTES_NUEVOS) & {
        "futbol", "surf", "equitacion", "tenis", "golf", "bolos",
        "dardos", "billar", "atletismo", "boxeo", "mma",
    })


def test_las_seis_sedes_se_cargan_en_sus_ciudades():
    from juego import mundo

    datos = mundo.cargar_datos()
    mapas = mundo.crear_mapas(datos)
    esperados = {
        "puerto_bravo": {"pb_arena_bahia", "pb_pista_voley", "pb_pabellon_futsal", "pb_campo_futbol_playa"},
        "san_lucero": {"sl_pabellon_balmano"},
        "monteferro": {"mf_pabellon_minero"},
    }
    for mapa_id, ids in esperados.items():
        assert mapa_id in mapas
        assert ids <= set(mapas[mapa_id].lugares)
    assert mapas["puerto_bravo"].lugares["pb_arena_bahia"].nombre == "Arena Bahía Central"


def test_los_pabellones_abren_un_menu_con_entrenamiento_y_partidos(robot):
    from juego import menus_lugar

    p = robot.nueva_partida()
    p.dia = 2
    p.reloj = 18 * 60
    l = p.lugares["pb_arena_bahia"]
    p.j.x, p.j.y = l.x, l.y
    menus_lugar.lugar(p, l)
    menu = robot.app.pila[-1]
    textos = [o.texto for o in menu.opciones]
    assert any("Entrenamiento individual de baloncesto" in t for t in textos)
    assert any("Cartelera y clubes" in t for t in textos)
    assert any("Asistir al partido" in t for t in textos)


def test_el_progreso_personal_se_guarda_en_un_campo_aparte():
    original = EstadoDeportes()
    original.progreso_personal = {
        "baloncesto": {
            "xp": 27, "nivel": 1, "puntos_totales": 8, "mejor_puntuacion": 8,
            "sesiones": 1, "aciertos": 4, "intentos": 5, "ultimo_dia": 7,
        }
    }
    guardado = original.a_dict()
    assert "dp_progreso_personal" in guardado
    assert "dp_liga" in guardado
    recuperado = EstadoDeportes()
    recuperado.de_dict(guardado)
    assert recuperado.progreso_personal == original.progreso_personal
    assert recuperado.liga == original.liga


def test_futsal_y_futbol_playa_tienen_entrenamiento_y_liga_en_sus_sedes(robot):
    from juego import menus_lugar
    from juego.menus import Menu

    p = robot.nueva_partida()
    p.dia = 1
    p.reloj = 18 * 60

    for lugar_id, nombre in (
        ("pb_pabellon_futsal", "fútbol sala (futsal)"),
        ("pb_campo_futbol_playa", "fútbol playa"),
    ):
        local = p.lugares[lugar_id]
        p.j.x, p.j.y = local.x, local.y
        menus_lugar.lugar(p, local)

        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        textos = [o.texto for o in menu.opciones]

        assert any(f"Entrenamiento individual de {nombre}" in t for t in textos)
        assert any("Cartelera y clubes" in t for t in textos)

        robot.app.cerrar(menu)


import pytest


@pytest.mark.parametrize("deporte", sorted(DC.DEPORTES_NUEVOS))
def test_entrenar_suma_puntos_y_experiencia_sin_unirse_a_clubes(robot, deporte):
    from juego.menus import Menu

    p = robot.nueva_partida()
    dp = p.sis.deportes_clubes
    liga_antes = copy.deepcopy(p.j.deportes.liga)
    dp.entrenar(deporte)

    for _ in range(5):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()

    ficha = p.j.deportes.progreso_personal[deporte]
    assert ficha["sesiones"] == 1
    assert ficha["intentos"] == 5
    assert ficha["xp"] > 0
    assert ficha["nivel"] >= 1
    assert p.j.deportes.liga == liga_antes
    assert not any(k in ficha for k in ("club", "equipo", "liga", "plantilla"))


def test_las_tres_ligas_producen_marcadores_y_fases_de_partido(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes_clubes
    for liga_id in DC.LIGAS:
        resultado = dp._simular(liga_id, temporada=0, indice=0)
        assert resultado["ganador"] in (resultado["a"], resultado["b"])
        assert resultado["marcador_a"] != resultado["marcador_b"]
        assert resultado["segmentos"]


def test_ver_un_partido_no_cambia_la_ficha_deportiva_personal_ni_la_liga_del_futbol(robot):
    from juego.ciudad_viva import Escena

    p = robot.nueva_partida()
    p.j.dinero = 1000
    p.dia = 2
    p.reloj = 18 * 60
    antes = copy.deepcopy(p.j.deportes.progreso_personal)
    liga_futbol_antes = copy.deepcopy(p.j.deportes.liga)

    p.sis.deportes_clubes.asistir_partido("liga_bahia_baloncesto", "pb_arena_bahia")

    assert isinstance(robot.app.pila[-1], Escena)
    assert p.j.deportes.progreso_personal == antes
    assert p.j.deportes.liga == liga_futbol_antes


def test_el_mod_deportivo_se_incluye_en_la_compilacion_y_en_las_pruebas():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ignorados = open(os.path.join(raiz, ".gitignore"), encoding="utf-8").read()
    compilar = open(os.path.join(raiz, "compilar.bat"), encoding="utf-8").read()
    assert "!data/mods/puerto_bravo_deportes.json" in ignorados
    assert "data\\mods\\puerto_bravo_deportes.json" in compilar

    from datos_por_proceso import de_serie
    assert "puerto_bravo_deportes.json" in de_serie("mods")
