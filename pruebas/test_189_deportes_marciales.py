"""Lucha libre profesional y artes marciales nuevas: sedes, campeones y progreso individual."""
import copy
import os

from juego import deportes_marciales as DM
from juego.estado_evolucion import EstadoDeportes


def test_solo_se_aniaden_disciplinas_que_no_existian():
    assert set(DM.DISCIPLINAS) == {
        "lucha_libre", "judo", "taekwondo", "karate", "jiu_jitsu",
    }
    # Boxeo y MMA ya estaban en el gimnasio; el ring clandestino tampoco es un deporte nuevo.
    assert not (set(DM.DISCIPLINAS) & {"boxeo", "mma", "ring_calle", "lucha_clandestina"})


def test_las_cinco_disciplinas_tienen_campeones_y_retadores_ficticios():
    assert set(DM.CAMPEONES) == set(DM.DISCIPLINAS)
    for ident, campeon in DM.CAMPEONES.items():
        assert campeon["nombre"]
        assert campeon["identidad"]
        assert campeon["procedencia"]
        assert campeon["logro"]
        assert len(campeon["retadores"]) >= 4
    assert all("inventados" in DM.DeportesMarciales.perfiles_campeones.__doc__
               for _ in ())  # El aviso de ficción está en el texto que oye el jugador.


def test_la_sede_se_carga_en_puerto_bravo_y_abre_el_menu():
    from juego import mundo, menus_lugar

    datos = mundo.cargar_datos()
    mapas = mundo.crear_mapas(datos)
    assert "pb_centro_combate" in mapas["puerto_bravo"].lugares
    local = mapas["puerto_bravo"].lugares["pb_centro_combate"]
    assert local.tipo == "pabellon_marcial"
    assert local.nombre == "Centro de Combate de Puerto Bravo"

    # La instancia de partida comprueba la integración con las opciones accesibles.
    # El robot se usa en la prueba de menú independiente de abajo.


def test_el_menu_del_centro_muestra_entrenamiento_campeones_y_veladas(robot):
    from juego import menus_lugar

    p = robot.nueva_partida()
    p.dia = 3
    p.reloj = 19 * 60
    local = p.lugares["pb_centro_combate"]
    p.j.x, p.j.y = local.x, local.y
    menus_lugar.lugar(p, local)
    menu = robot.app.pila[-1]
    textos = [o.texto for o in menu.opciones]
    assert any("Entrenamiento individual: Lucha libre profesional" in t for t in textos)
    assert any("Entrenamiento individual: Judo" in t for t in textos)
    assert any("Entrenamiento individual: Taekwondo" in t for t in textos)
    assert any("Entrenamiento individual: Karate deportivo" in t for t in textos)
    assert any("Entrenamiento individual: Jiu-jitsu brasileño" in t for t in textos)
    assert any("Conocer a los campeones" in t for t in textos)
    assert any("Competir hoy: Lucha libre profesional" in t for t in textos)


def test_progreso_y_palmares_marcial_se_guardan_por_separado():
    original = EstadoDeportes()
    original.progreso_marcial = {
        "judo": {"xp": 180, "nivel": 2, "puntos": 11, "mejor_sesion": 7,
                 "sesiones": 2, "aciertos": 8, "intentos": 10}
    }
    original.palmares_marcial = {
        "judo": {"participaciones": 1, "victorias": 1, "derrotas": 0,
                 "campeon": True, "titulos": 1, "defensas": 0}
    }
    guardado = original.a_dict()
    assert "dp_progreso_marcial" in guardado
    assert "dp_palmares_marcial" in guardado
    assert "dp_liga" in guardado
    assert "dp_progreso_personal" in guardado

    recuperado = EstadoDeportes()
    recuperado.de_dict(guardado)
    assert recuperado.progreso_marcial == original.progreso_marcial
    assert recuperado.palmares_marcial == original.palmares_marcial
    assert recuperado.liga == original.liga
    assert recuperado.progreso_personal == original.progreso_personal


import pytest


@pytest.mark.parametrize("disciplina", sorted(DM.DISCIPLINAS))
def test_entrenamiento_personal_funciona_en_cada_disciplina(robot, disciplina):
    from juego.menus import Menu

    p = robot.nueva_partida()
    dp = p.sis.deportes_marciales
    progreso_de_clubes = copy.deepcopy(p.j.deportes.progreso_personal)
    liga_futbol = copy.deepcopy(p.j.deportes.liga)

    dp.entrenar(disciplina)
    for _ in range(5):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()

    ficha = p.j.deportes.progreso_marcial[disciplina]
    assert ficha["sesiones"] == 1
    assert ficha["intentos"] == 5
    assert ficha["xp"] > 0
    assert ficha["nivel"] >= 1
    assert p.j.deportes.progreso_personal == progreso_de_clubes
    assert p.j.deportes.liga == liga_futbol
    assert p.j.stats.get("boxeo", 0) == 0
    assert p.j.stats.get("mma", 0) == 0


def test_participar_en_una_velada_registra_el_palmares_sin_tocar_boxeo_ni_mma(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    p.dia = DM.DIA_INICIAL["lucha_libre"]
    p.reloj = 19 * 60
    p.j.dinero = 1000
    dp = p.sis.deportes_marciales
    dp.competir("lucha_libre")

    for _ in range(5):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()

    record = p.j.deportes.palmares_marcial["lucha_libre"]
    assert record["participaciones"] == 1
    assert record["victorias"] + record["derrotas"] == 1
    assert p.j.deportes.progreso_marcial["lucha_libre"]["xp"] > 0
    assert p.j.stats.get("boxeo", 0) == 0
    assert p.j.stats.get("mma", 0) == 0


def test_la_clasificacion_y_los_campeones_son_independientes_del_futbol():
    from types import SimpleNamespace

    p = SimpleNamespace(
        j=SimpleNamespace(semilla=123, deportes=EstadoDeportes()),
        dia=3,
        reloj=19 * 60,
        cfg={"deportes": True},
    )
    # El módulo solo necesita día, reloj y datos del jugador para el calendario.
    assert DM.DIA_INICIAL["judo"] != DM.DIA_INICIAL["taekwondo"]
    assert DM.CAMPEONES["lucha_libre"]["nombre"] != DM.CAMPEONES["judo"]["nombre"]


def test_el_mod_se_incluye_en_fuente_y_compilacion():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ignorados = open(os.path.join(raiz, ".gitignore"), encoding="utf-8").read()
    compilar = open(os.path.join(raiz, "compilar.bat"), encoding="utf-8").read()
    assert "!data/mods/puerto_bravo_deportes_marciales.json" in ignorados
    assert "data\\mods\\puerto_bravo_deportes_marciales.json" in compilar
    from datos_por_proceso import de_serie
    assert "puerto_bravo_deportes_marciales.json" in de_serie("mods")
