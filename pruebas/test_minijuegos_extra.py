"""Integración nativa del salón de minijuegos."""

import os

import pytest

from juego import rutas, subsistemas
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

    paquete = os.path.join(rutas.DATOS, "minijuegos_fuente.zip")
    if not os.path.isfile(paquete):
        pytest.skip("Instala minijuegos_fuente.zip en data/datos para probar el catálogo.")
    assert "minijuegos.gestor" in subsistemas.MODULOS
    subsistemas.clases()
    modulo = importlib.import_module("juego.minijuegos.gestor")
    modulo.configurar()
    modulo.cargar_registros()

    assert len(modulo.CONFIG_MINIJUEGOS) == 200
    assert len(modulo.MINIJUEGOS) == 200
    assert set(modulo.CONFIG_MINIJUEGOS) == set(modulo.MINIJUEGOS)
    assert len({cls.id for cls in modulo.MINIJUEGOS.values()}) == 200


def test_el_casino_avisa_si_falta_el_paquete_de_minijuegos():
    from types import SimpleNamespace
    from juego.menus_lugar import _salon_minijuegos

    mensajes = []
    partida = SimpleNamespace(
        sis=SimpleNamespace(),
        decir=lambda texto, interrumpir=False: mensajes.append(texto),
    )
    _salon_minijuegos(partida)
    assert len(mensajes) == 1
    assert "minijuegos_fuente.zip" in mensajes[0]


def test_escape_cierra_la_partida_y_no_deja_un_juego_activo():
    import importlib
    from types import SimpleNamespace

    paquete = os.path.join(rutas.DATOS, "minijuegos_fuente.zip")
    if not os.path.isfile(paquete):
        pytest.skip("Instala minijuegos_fuente.zip para probar el gestor.")
    subsistemas.clases()
    modulo = importlib.import_module("juego.minijuegos.gestor")
    sonidos = []
    mensajes = []
    partida = SimpleNamespace(son=lambda nombre: sonidos.append(nombre),
                              decir=lambda texto, interrumpir=False: mensajes.append(texto))
    gestor = modulo.GestorMinijuegos(partida)
    class Juego:
        activa = True
        def registrar_derrota(self):
            self.activa = False
    juego = Juego()
    gestor.actual = juego

    gestor._cancelar_juego(juego)

    assert not juego.activa
    assert gestor.actual is None
    assert sonidos == ["menu_atras"]
    assert len(mensajes) == 1



def test_el_estado_de_minijuegos_se_conserva_en_el_guardado_normal_del_jugador():
    from juego.entidades import Jugador

    jugador = Jugador()
    estado = jugador.minijuegos_extra
    estado.reiniciar_dia(12)
    estado.partidas_hoy["eco_memoria"] = 2
    estado.records["eco_memoria"] = 950
    estado.victorias["eco_memoria"] = 4

    guardado = jugador.a_dict()
    recuperado = Jugador()
    recuperado.de_dict(guardado)

    assert recuperado.minijuegos_extra.ultimo_dia == 12
    assert recuperado.minijuegos_extra.partidas_hoy == {"eco_memoria": 2}
    assert recuperado.minijuegos_extra.records == {"eco_memoria": 950}
    assert recuperado.minijuegos_extra.victorias == {"eco_memoria": 4}
