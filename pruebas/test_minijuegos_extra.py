"""Integración nativa del salón de minijuegos."""

from juego import subsistemas
from juego.estado_minijuegos_extra import EstadoMinijuegosExtra


def test_estado_de_minijuegos_se_guarda_y_se_recupera():
    estado = EstadoMinijuegosExtra()
    estado.reiniciar_dia(12)
    estado.partidas_hoy["eco_memoria"] = 2
    estado.records["eco_memoria"] = 950
    estado.victorias["eco_memoria"] = 4

    guardado = estado.a_dict()
    recuperado = EstadoMinijuegosExtra()
    recuperado.de_dict(guardado)

    assert recuperado.ultimo_dia == 12
    assert recuperado.partidas_hoy == {"eco_memoria": 2}
    assert recuperado.records == {"eco_memoria": 950}
    assert recuperado.victorias == {"eco_memoria": 4}


def test_el_limite_diario_se_reinicia_solo_al_cambiar_el_dia():
    estado = EstadoMinijuegosExtra()
    estado.reiniciar_dia(4)
    estado.partidas_hoy["duelo_reflejos"] = 3

    estado.reiniciar_dia(4)
    assert estado.partidas_hoy["duelo_reflejos"] == 3

    estado.reiniciar_dia(5)
    assert estado.partidas_hoy == {}
    assert estado.ultimo_dia == 5


def test_el_gestor_registra_los_doscientos_minijuegos_del_paquete():
    import importlib

    assert "minijuegos.gestor" in subsistemas.MODULOS
    subsistemas.clases()
    modulo = importlib.import_module("juego.minijuegos.gestor")
    modulo.configurar()
    modulo.cargar_registros()

    assert len(modulo.CONFIG_MINIJUEGOS) == 200
    assert len(modulo.MINIJUEGOS) == 200
    assert set(modulo.CONFIG_MINIJUEGOS) == set(modulo.MINIJUEGOS)
    assert len({cls.id for cls in modulo.MINIJUEGOS.values()}) == 200
