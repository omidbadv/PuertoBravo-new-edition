"""Carrera deportiva transversal: técnica, fatiga, recuperación y progresión.

Las fichas personales de cada subsistema siguen separadas; esta capa reúne el
historial de todas las disciplinas sin sustituir sus palmarés específicos.
"""
import pytest

from juego import progresion_deportiva as PD
from juego import deportes_clubes as DC
from juego import deportes_marciales as DM
from juego import deportes_nauticos as DN
from juego.estado_evolucion import EstadoDeportes


def test_todas_las_familias_deportivas_estan_en_el_registro_compartido():
    registradas = set(PD.DISCIPLINAS)
    assert set(DC.DEPORTES_NUEVOS) <= registradas
    assert set(DM.DISCIPLINAS) <= registradas
    assert set(DN.DISCIPLINAS) <= registradas
    assert len(registradas) == 28


def test_todas_las_disciplinas_clasicas_tienen_programa_especializado():
    esperadas = {
        "futbol", "surf", "equitacion", "tenis", "golf", "billar",
        "dardos", "bolos", "pulsos", "correr", "bici", "nadar", "triatlon",
    }
    assert esperadas <= set(PD.ENTRENAMIENTOS)
    for disciplina in esperadas:
        ejercicios, nombre = PD.ENTRENAMIENTOS[disciplina]
        assert nombre
        assert len(ejercicios) == 5
        assert all(ejercicio[2] in PD.ATRIBUTOS for ejercicio in ejercicios)


def test_las_carreras_multideporte_asignan_progreso_a_sus_etapas():
    assert PD.PRUEBAS["carrera_10k"] == ("correr",)
    assert PD.PRUEBAS["bici_vuelta"] == ("bici",)
    assert PD.PRUEBAS["travesia"] == ("nadar",)
    assert set(PD.PRUEBAS["triatlon"]) == {"nadar", "bici", "correr", "triatlon"}


def test_la_carrera_deportiva_se_guarda_y_se_recupera():
    original = EstadoDeportes()
    original.carrera_deportiva = {
        "totales": {"xp": 120, "sesiones": 2, "competiciones": 1},
        "disciplinas": {
            "tenis": {
                "xp": 80, "nivel": 1, "sesiones": 2, "fatiga": 18.0,
                "habilidades": {"precision": 8.0},
            }
        },
    }
    guardado = original.a_dict()
    assert "dp_carrera_deportiva" in guardado
    recuperado = EstadoDeportes()
    recuperado.de_dict(guardado)
    assert recuperado.carrera_deportiva == original.carrera_deportiva


def test_el_registro_global_separa_resultados_y_calcula_fatiga_y_habilidad(robot):
    p = robot.nueva_partida()
    antes = PD.bono(p, "tenis", "precision")
    ficha = PD.registrar_actividad(
        p, "tenis", "entrenamiento", xp=50,
        mejoras={"precision": 12.0, "coordinacion": 3.0},
    )
    assert ficha["sesiones"] == 1
    assert ficha["fatiga"] == 18.0
    assert PD.bono(p, "tenis", "precision") > antes
    PD.registrar_actividad(
        p, "tenis", "competicion", resultado="gana", puntos=7,
        xp=30, marca=7, titulo=True,
    )
    assert ficha["competiciones"] == 1
    assert ficha["victorias"] == 1
    assert ficha["titulos"] == 1
    assert PD._estado(p)["totales"]["sesiones"] == 1
    assert PD._estado(p)["totales"]["competiciones"] == 1
    p.dia += 3
    assert PD.fatiga_actual(p, "tenis") == 0


@pytest.mark.parametrize("disciplina", sorted(PD.ENTRENAMIENTOS))
def test_las_sesiones_clasicas_se_pueden_completar_y_mejoran_la_ficha(robot, disciplina):
    from juego.menus import Menu

    p = robot.nueva_partida()
    PD.entrenar(p, disciplina)
    for _ in range(5):
        menu = p.app.pila[-1]
        assert isinstance(menu, Menu)
        menu.opciones[0].accion()
    ficha = PD.ficha(p, disciplina)
    assert ficha["sesiones"] == 1
    assert ficha["xp"] > 0
    assert ficha["fatiga"] > 0
    assert sum(ficha["habilidades"].values()) > 0
    assert PD._estado(p)["totales"]["sesiones"] == 1


def test_el_entrenamiento_incompleto_no_guarda_progreso(robot):
    from juego.menus import Menu

    p = robot.nueva_partida()
    PD.entrenar(p, "tenis")
    menu = p.app.pila[-1]
    assert isinstance(menu, Menu)
    menu.opciones[-1].accion()
    ficha = PD.ficha(p, "tenis")
    assert ficha["sesiones"] == 0
    assert ficha["xp"] == 0
    assert ficha["fatiga"] == 0


def test_el_resumen_general_reune_actividad_de_varias_familias(robot):
    p = robot.nueva_partida()
    PD.registrar_actividad(p, "tenis", "entrenamiento", xp=20)
    PD.registrar_actividad(p, "remo", "competicion", resultado="gana", xp=35)
    texto = PD.resumen_txt(p)
    assert "carrera deportiva general" in texto.lower()
    assert "tenis" in texto.lower()
    assert "remo" in texto.lower()
    assert PD.rango_general(p)



def test_la_carrera_deportiva_se_conserva_en_el_guardado_normal_del_jugador():
    from juego.entidades import Jugador

    jugador = Jugador()
    jugador.deportes.carrera_deportiva = {
        "totales": {"xp": 240, "sesiones": 3, "competiciones": 2, "victorias": 1},
        "disciplinas": {
            "remo": {
                "xp": 90, "nivel": 1, "sesiones": 1, "fatiga": 18.0,
                "habilidades": {"ritmo": 4.5},
            }
        },
    }

    guardado = jugador.a_dict()
    recuperado = Jugador()
    recuperado.de_dict(guardado)

    assert recuperado.deportes.carrera_deportiva == jugador.deportes.carrera_deportiva


@pytest.mark.parametrize(
    ("familia", "disciplina"),
    [
        ("clubes", "baloncesto"),
        ("marciales", "judo"),
        ("nauticos", "motonautica"),
        ("remo", "remo"),
    ],
)
def test_cada_familia_deportiva_alimenta_la_carrera_compartida(robot, familia, disciplina):
    from juego.menus import Menu

    p = robot.nueva_partida()
    totales = PD._estado(p)["totales"]
    sesiones_antes = totales["sesiones"]

    if familia == "clubes":
        p.sis.deportes_clubes.entrenar(disciplina)
    elif familia == "marciales":
        p.sis.deportes_marciales.entrenar(disciplina)
    elif familia == "nauticos":
        p.sis.deportes_nauticos.entrenar(disciplina)
    else:
        p.sis.deportes_nauticos.remo.entrenar("tecnica", "skiff")

    for _ in range(5):
        menu = p.app.pila[-1]
        assert isinstance(menu, Menu), f"{familia}/{disciplina}: falta la fase de entrenamiento"
        menu.opciones[0].accion()

    ficha = PD.ficha(p, disciplina)
    assert ficha["sesiones"] == 1
    assert ficha["xp"] > 0
    assert ficha["fatiga"] > 0
    assert PD._estado(p)["totales"]["sesiones"] == sesiones_antes + 1
