"""Compatibilidad de las maniobras de regata con cada clase de embarcación."""

import pytest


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



def test_cada_tripulacion_tiene_tantos_remeros_como_su_embarcacion(robot):
    remo = robot.nueva_partida().sis.deportes_nauticos.remo
    embarcaciones = {x["id"]: x for x in remo.embarcaciones()}

    for equipo in remo.equipos():
        embarcacion = embarcaciones[equipo["embarcacion"]]
        assert len(equipo["remadores"]) == int(embarcacion["tripulantes"]), (
            f"{equipo['nombre']}: {len(equipo['remadores'])} nombres para "
            f"{embarcacion['tripulantes']} plazas en {embarcacion['nombre']}"
        )
