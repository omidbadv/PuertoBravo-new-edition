"""Motonáutica y remo: instalaciones, entrenamiento y competiciones accesibles."""
import copy
import os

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


def test_el_entrenamiento_guarda_progreso_individual_sin_mezclarlo_con_los_deportes(robot):
    from juego.menus import Menu

    for disciplina in sorted(DN.DISCIPLINAS):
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
