"""Motonáutica y remo: instalaciones, entrenamiento y competiciones accesibles."""
import copy
import os

import pytest

from juego import deportes_nauticos as DN
from juego.estado_evolucion import EstadoDeportes


def test_solo_se_registran_las_dos_nuevas_disciplinas_nauticas():
    assert set(DN.DISCIPLINAS) == {"motonautica", "remo"}
    assert not (set(DN.DISCIPLINAS) & {"surf", "equitacion", "pesca", "barcos"})


def test_las_dos_instalaciones_nauticas_se_cargan_en_puerto_bravo():
    from juego import mundo

    datos = mundo.cargar_datos()
    mapas = mundo.crear_mapas(datos)
    esperados = {"pb_circuito_motonautico", "pb_club_remo"}
    assert esperados <= set(mapas["puerto_bravo"].lugares)
    assert mapas["puerto_bravo"].lugares["pb_circuito_motonautico"].tipo == "centro_nautico"
    assert mapas["puerto_bravo"].lugares["pb_club_remo"].nombre == "Club de Remo Puerto Bravo"


def test_las_sedes_abren_opciones_accesibles_de_entrenamiento_y_competicion(robot):
    from juego import menus_lugar

    p = robot.nueva_partida()
    p.dia = 1
    p.reloj = 18 * 60
    local = p.lugares["pb_circuito_motonautico"]
    p.j.x, p.j.y = local.x, local.y
    menus_lugar.lugar(p, local)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any("Entrenamiento individual: Carreras de lanchas" in t for t in textos)
    assert any("Conocer al campeón" in t for t in textos)
    assert any("Próxima competición" in t for t in textos)

def test_el_club_de_remo_muestra_menu_completo_y_regatas_del_dia(robot):
    from juego import menus_lugar

    p = robot.nueva_partida()
    p.dia = 2
    p.reloj = 18 * 60
    local = p.lugares["pb_club_remo"]
    p.j.x, p.j.y = local.x, local.y
    menus_lugar.lugar(p, local)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any("Entrenar remo: elegir embarcación y sesión" in t for t in textos)
    assert any("Conocer las embarcaciones y modalidades" in t for t in textos)
    assert any("Inscribirte en Sprint de la Bahía" in t for t in textos)
    assert any("Escuchar la regata: Sprint de la Bahía" in t for t in textos)


def test_el_entrenamiento_guarda_progreso_individual_sin_mezclarlo_con_los_deportes(robot):
    from juego.menus import Menu

    for disciplina in ("motonautica",):
        p = robot.nueva_partida()
        dp = p.sis.deportes_nauticos
        progreso_clubes = copy.deepcopy(p.j.deportes.progreso_personal)
        dp.entrenar(disciplina)
        for _ in range(5):
            menu = robot.app.pila[-1]
            assert isinstance(menu, Menu)
            menu.opciones[0].accion()
        ficha = p.j.deportes.progreso_nautico[disciplina]
        assert ficha["sesiones"] == 1
        assert ficha["intentos"] == 5
        assert ficha["xp"] > 0
        assert ficha["nivel"] >= 1
        assert p.j.deportes.progreso_personal == progreso_clubes


def test_una_regata_o_carrera_registra_palmares_sin_alterar_otras_ramas(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    p.dia = DN.DISCIPLINAS["motonautica"]["dia"]
    p.reloj = 18 * 60
    p.j.dinero = 1000
    progreso_marcial = copy.deepcopy(p.j.deportes.progreso_marcial)
    p.sis.deportes_nauticos.competir("motonautica")
    for _ in range(5):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()
    record = p.j.deportes.palmares_nautico["motonautica"]
    assert record["participaciones"] == 1
    assert record["victorias"] + record["derrotas"] == 1
    assert p.j.deportes.progreso_nautico["motonautica"]["xp"] > 0
    assert p.j.deportes.progreso_marcial == progreso_marcial



def test_calendario_general_incluye_lanchas_y_regatas_de_remo(robot):
    p = robot.nueva_partida()
    texto = p.sis.deportes_nauticos.calendario()
    assert "Carreras de lanchas" in texto
    assert "Calendario de remo" in texto
    assert "Regata Clásica de la Costa" in texto


def test_remo_tiene_una_flotilla_completa_tres_distancias_y_cinco_sesiones(robot):
    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    assert len(remo.embarcaciones()) == 6
    assert len(remo.pruebas()) == 3
    assert len(remo.equipos()) == 4
    assert len(remo.sesiones()) == 6
    assert len(remo.condiciones()) == 5
    assert len(remo.datos("ejercicio")) == 30
    assert {x["distancia"] for x in remo.pruebas()} == {500, 1000, 2000}
    assert {x["id"] for x in remo.embarcaciones()} >= {
        "skiff", "doble_scull", "dos_sin", "cuatro_scull", "cuatro_sin", "ocho_con",
    }
    ids_embarcaciones = {x["id"] for x in remo.embarcaciones()}
    assert all(x["embarcacion"] in ids_embarcaciones for x in remo.equipos())
    assert {x["id"] for x in remo.sesiones()} >= {
        "tecnica", "resistencia", "coordinacion", "equilibrio", "fuerza_seco", "remoergometro",
    }


def test_menu_del_club_de_remo_muestra_sesiones_calendario_y_flotilla(robot):
    from juego import menus_lugar

    p = robot.nueva_partida()
    p.dia = 1
    p.reloj = 18 * 60
    local = p.lugares["pb_club_remo"]
    p.j.x, p.j.y = local.x, local.y
    menus_lugar.lugar(p, local)
    textos = [o.texto for o in robot.app.pila[-1].opciones]
    assert any("Entrenar remo: elegir embarcación y sesión" in t for t in textos)
    assert any("Conocer las embarcaciones y modalidades" in t for t in textos)
    assert any("Consultar tu ficha, marcas y palmarés de remo" in t for t in textos)
    assert any("Consultar el calendario de regatas" in t for t in textos)
    assert any("Conocer los equipos, capitanes y campeones" in t for t in textos)


def test_entrenamiento_de_remo_mejora_atributos_y_registra_kilometros(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    progreso_otros = copy.deepcopy(p.j.deportes.progreso_personal)
    progreso_marcial = copy.deepcopy(p.j.deportes.progreso_marcial)
    tecnica_antes = remo.progreso()["tecnica"]
    remo.entrenar("tecnica", "skiff")
    for _ in range(5):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()
    ficha = remo.progreso()
    assert ficha["sesiones"] == 1
    assert ficha["entrenos_agua"] == 1
    assert ficha["kilometros"] == 2.0
    assert ficha["kilometros_entrenamiento"] == 2.0
    assert ficha["sesiones_por_tipo"]["tecnica"] == 1
    assert ficha["intentos"] == 5
    assert ficha["xp"] > 0
    assert ficha["tecnica"] > tecnica_antes
    assert p.j.deportes.progreso_personal == progreso_otros
    assert p.j.deportes.progreso_marcial == progreso_marcial


def test_preparacion_en_seco_no_suma_kilometros_de_agua(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    remo.entrenar("fuerza_seco", "skiff")
    for _ in range(5):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()
    ficha = remo.progreso()
    assert ficha["entrenos_seco"] == 1
    assert ficha["kilometros"] == 0
    assert ficha["sesiones_por_tipo"]["fuerza_seco"] == 1

def test_remoergometro_mejora_ritmo_y_resistencia_sin_salir_al_agua(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    ritmo_antes = remo.progreso()["ritmo"]
    remo.entrenar("remoergometro", "skiff")
    for _ in range(5):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()
    ficha = remo.progreso()
    assert ficha["entrenos_seco"] == 1
    assert ficha["kilometros"] == 0
    assert ficha["sesiones_por_tipo"]["remoergometro"] == 1
    assert ficha["ritmo"] > ritmo_antes


def test_regata_de_tres_tramos_registra_tiempo_clasificacion_y_medalla(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    prueba = remo.de("prueba", "sprint_500")
    assert prueba is not None, "La prueba sprint_500 debe estar configurada en los datos de remo"

    # El calendario es dato del juego: la fecha y la hora se obtienen del
    # mismo cálculo que usan la inscripción y la competición.
    p.dia = remo._fecha_evento(prueba)
    p.reloj = remo._hora_prueba(prueba)
    p.cfg["deportes"] = True
    p.j.dinero = 1000

    tramos = int(prueba.get("tramos", 4) or 4)
    assert tramos == 3, f"Se esperaban 3 tramos, pero la prueba tiene {tramos}"

    remo.competir("sprint_500", "skiff")

    assert remo._actividad is not None, (
        "La regata no se inició. Mensaje: " + robot.dicho()
    )
    assert remo._actividad["total"] == tramos

    for etapa in range(tramos):
        menu = robot.app.pila[-1]
        assert isinstance(menu, Menu), (
            f"La regata terminó antes de la etapa {etapa + 1}. "
            f"Actividad: {remo._actividad}. Mensaje: {robot.dicho()}"
        )
        maniobra = next(
            (o for o in menu.opciones if o.texto != "Abandonar la regata"),
            None,
        )
        assert maniobra is not None, (
            f"No hay maniobras disponibles en la etapa {etapa + 1}: "
            f"{[o.texto for o in menu.opciones]}"
        )
        maniobra.accion()

    ficha = remo.progreso()
    record = remo.palmares()
    assert record["participaciones"] == 1
    assert record["victorias"] + record["derrotas"] == 1
    assert record["podios"] in (0, 1)
    assert ficha["kilometros_competicion"] == 0.5
    assert ficha["kilometros"] == 0.5
    assert ficha["mejores_tiempos"]["skiff_500"] > 0
    assert sum(ficha["medallas"].values()) in (0, 1)
    assert record["mejor_tiempo"] > 0
    assert "skiff 500" in remo.ficha_txt()


def test_el_ocho_se_desbloquea_al_alcanzar_el_nivel_ocho(robot):
    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    assert "ocho_con" not in {x["id"] for x in remo.disponibles()}
    remo.progreso()["xp"] = 7 * 180
    assert remo.nivel() == 8
    assert "ocho_con" in {x["id"] for x in remo.disponibles()}


def test_los_datos_antiguos_de_remo_reciben_campos_nuevos_sin_perder_marcas(robot):
    p = robot.nueva_partida()
    dp = p.j.deportes
    dp.progreso_nautico = {"remo": {"xp": 180, "nivel": 2, "sesiones": 3, "puntos": 8}}
    dp.palmares_nautico = {"remo": {"participaciones": 2, "victorias": 1, "derrotas": 1, "titulos": 1}}
    remo = p.sis.deportes_nauticos.remo
    texto = remo.ficha_txt()
    assert "Entrenamientos: 3" in texto
    assert "victorias: 1" in texto.lower()
    assert dp.progreso_nautico["remo"]["xp"] == 180
    assert dp.palmares_nautico["remo"]["titulos"] == 1


def test_los_campos_especificos_de_remo_se_guardan_en_el_estado():
    original = EstadoDeportes()
    original.progreso_nautico = {
        "remo": {"xp": 540, "sesiones": 4, "tecnica": 70, "kilometros": 8.5,
                 "mejores_tiempos": {"doble_scull_1000": 244.2}},
    }
    original.palmares_nautico = {
        "remo": {"participaciones": 3, "victorias": 1, "medallas": {"oro": 1}},
    }
    guardado = original.a_dict()
    recuperado = EstadoDeportes()
    recuperado.de_dict(guardado)
    assert recuperado.progreso_nautico == original.progreso_nautico
    assert recuperado.palmares_nautico == original.palmares_nautico

def test_el_estado_nautico_se_guarda_en_campos_separados():
    original = EstadoDeportes()
    original.progreso_nautico = {"remo": {"xp": 90, "nivel": 1, "sesiones": 2}}
    original.palmares_nautico = {"remo": {"participaciones": 1, "victorias": 1, "campeon": True}}
    guardado = original.a_dict()
    assert "dp_progreso_nautico" in guardado
    assert "dp_palmares_nautico" in guardado
    recuperado = EstadoDeportes()
    recuperado.de_dict(guardado)
    assert recuperado.progreso_nautico == original.progreso_nautico
    assert recuperado.palmares_nautico == original.palmares_nautico


def test_el_mod_nautico_se_incluye_en_fuente_y_compilacion():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ignorados = open(os.path.join(raiz, ".gitignore"), encoding="utf-8").read()
    compilar = open(os.path.join(raiz, "compilar.bat"), encoding="utf-8").read()
    assert "!data/mods/puerto_bravo_deportes_nauticos.json" in ignorados
    assert "data\\mods\\puerto_bravo_deportes_nauticos.json" in compilar
    from datos_por_proceso import de_serie
    assert "puerto_bravo_deportes_nauticos.json" in de_serie("mods")


def test_regata_usa_la_hora_predeterminada_si_ocio_guarda_cero(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    prueba = remo.de("prueba", "sprint_500")
    assert prueba is not None

    tenia_hora = "hora" in prueba
    hora_anterior = prueba.get("hora")
    try:
        # Cero se interpreta como hora predeterminada en el calendario y al inscribirse.
        prueba["hora"] = 0
        p.dia = max(1, int(prueba.get("dia", 2) or 2))
        p.reloj = int(prueba.get("hora", 18 * 60) or 18 * 60)
        p.cfg["deportes"] = True
        p.j.dinero = 1000

        remo.competir("sprint_500", "skiff")

        assert isinstance(p.app.pila[-1], Menu)
        assert remo._actividad is not None
    finally:
        if tenia_hora:
            prueba["hora"] = hora_anterior
        else:
            prueba.pop("hora", None)



@pytest.mark.parametrize(
    ("embarcacion_id", "individual"),
    [
        ("skiff", True),
        ("doble_scull", False),
        ("dos_sin", False),
        ("cuatro_scull", False),
        ("cuatro_sin", False),
        ("ocho_con", False),
    ],
)
def test_las_maniobras_individuales_solo_aparecen_en_skiff(robot, embarcacion_id, individual):
    from juego.menus import Menu

    p = robot.nueva_partida()
    remo = p.sis.deportes_nauticos.remo
    remo.progreso()["xp"] = 7 * 180
    prueba = remo.de("prueba", "sprint_500")
    assert prueba is not None
    p.dia = remo._fecha_evento(prueba)
    p.reloj = remo._hora_prueba(prueba)
    p.cfg["deportes"] = True
    p.j.dinero = 1000

    remo.competir("sprint_500", embarcacion_id)

    nombres_individuales = (
        "Salida controlada de skiff",
        "Palada sostenida de skiff",
        "Sprint final individual",
    )
    for etapa, nombre_individual in enumerate(nombres_individuales):
        menu = p.app.pila[-1]
        assert isinstance(menu, Menu), f"{embarcacion_id}: falta el menú de la etapa {etapa + 1}"
        textos = [op.texto for op in menu.opciones]
        assert (nombre_individual in textos) is individual, (
            f"{embarcacion_id}: disponibilidad incorrecta de {nombre_individual}: {textos}"
        )
        maniobras = [op for op in menu.opciones if op.texto != "Abandonar la regata"]
        assert maniobras, f"{embarcacion_id}: no hay maniobras válidas en la etapa {etapa + 1}"
        maniobras[0].accion()

    assert remo._actividad is None
    assert remo.palmares()["participaciones"] == 1
