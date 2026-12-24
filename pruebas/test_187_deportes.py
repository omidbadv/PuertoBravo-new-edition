"""Issue 141 (1.8.6): deportes que juegas tú: fútbol con la liga del barrio, surf y tu caballo."""
import random

import pygame
import pytest

from ayudas.menus import elegir
from juego import config, deportes as DP


def _elegir_todo(robot, primero=True, tope=20):
    """Contesta los menús que se van abriendo, siempre con la primera opción."""
    from juego.menus import Menu
    for _ in range(tope):
        m = robot.app.pila[-1]
        if not isinstance(m, Menu) or m is robot.app.pila[0] or m.escapable:
            return
        m.opciones[0].accion()


def test_la_opcion_existe():
    assert config.POR_DEFECTO["deportes"] is True


def test_un_partido_de_futbol_y_la_liga(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    l = p.lugares["club_deportivo_pb"]
    assert any("fútbol" in o.texto for o in dp.opciones_lugar(l))
    antes = p.j.stats.get("partidos_futbol", 0)
    dp.partido()
    _elegir_todo(robot)
    assert p.j.stats["partidos_futbol"] == antes + 1 and "Final del partido" in robot.dicho()
    p.j.dinero = 1000
    assert "Te apuntas" in dp.apuntarse() and p.j.deportes.liga


@pytest.mark.parametrize(("personaje", "deportes", "vida", "visible"), [
    ("Dani", True, None, True),
    ("Nerea", True, None, True),
    ("Dani", False, None, False),
    ("Dani", True, "no", False),
    ("Dani", True, "privado", True),
])
def test_el_futbol_sale_al_entrar_en_la_alameda(robot, personaje, deportes, vida, visible):
    p = robot.nueva_partida(personaje=personaje, genero="m" if personaje == "Nerea" else "h")
    p.cfg["deportes"] = deportes
    l = p.lugares["club_deportivo_pb"]
    p.j.x, p.j.y = l.x, l.y
    p.en_servidor = vida is not None
    if p.en_servidor:
        p.sv = {"info": {"contenido": {"sis": {"vida": vida}}}}
    try:
        robot.tecla(pygame.K_RETURN)
        menu = robot.app.pila[-1]
        assert menu.titulo.startswith(l.nombre)
        textos = [o.texto for o in menu.opciones]
        assert "Jugar al tenis" in textos
        assert "Carreras deportivas: inscribirte" in textos
        amistoso = "Jugar un partido de fútbol con amigos"
        assert textos.count(amistoso) == int(visible)
        assert any(t.startswith("Apuntarte a la liga del barrio:") for t in textos) is visible
        if visible and not p.en_servidor:
            elegir(robot, amistoso, tecla=pygame.K_F1)
            assert "Jugada a jugada" in robot.dicho()
            elegir(robot, amistoso)
            assert "Chutar a puerta" in [o.texto for o in robot.app.pila[-1].opciones]
    finally:
        p.en_servidor = False
        p.sv = None


def test_surf_ola_a_ola(robot):
    p = robot.nueva_partida()
    p.j.dinero = 100
    p.sis.deportes.surf()
    _elegir_todo(robot)
    assert "olas cogidas" in robot.dicho()


def test_el_caballo_pide_clases_cuidados_y_se_monta(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    p.j.dinero = 100000
    assert "clases" in dp.comprar_caballo()
    for _ in range(3):
        dp.clase_caballo()
    assert "Ya tienes caballo" in dp.comprar_caballo("Lucero")
    assert any("Montar a Lucero" in o.texto for o in dp.opciones_lugar(p.lugares["vs_coto"]))
    assert "Lucero" in dp.montar()
    dinero = p.j.dinero + p.j.banco
    dp._al_dia(p.dia + 1)
    assert p.j.dinero + p.j.banco == dinero - DP.AJ.entero("cuadra_dia")



def test_nuevos_deportes_colectivos_y_partido_completo(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    textos = [o.texto for o in dp.opciones_lugar(p.lugares["club_deportivo_pb"])]
    assert "Jugar al baloncesto" in textos
    assert "Jugar al voleibol" in textos
    assert "Jugar al balonmano" in textos
    assert "Jugar al bádminton" in textos
    playa = [o.texto for o in dp.opciones_lugar(p.lugares["pistas_playa"])]
    assert "Jugar al voleibol" in playa

    antes = p.j.stats.get("partidos_baloncesto", 0)
    dp.partido_colectivo("baloncesto", azar=random.Random(7))
    _elegir_todo(robot)
    assert p.j.stats["partidos_baloncesto"] == antes + 1
    assert "Final de baloncesto" in robot.dicho()


def test_catalogo_ampliado_deportes_en_los_lugares(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    club = [o.texto for o in dp.opciones_lugar(p.lugares["club_deportivo_pb"])]
    assert {
        "Jugar al fútbol sala", "Jugar al rugby", "Jugar al béisbol", "Jugar al hockey",
        "Jugar al pádel", "Jugar al baloncesto", "Jugar al voleibol",
    } <= set(club)
    gimnasio = [o.texto for o in dp.opciones_lugar(p.lugares["sl_gimnasio"])]
    assert {"Jugar al tenis de mesa", "Jugar al squash", "Practicar esgrima"} <= set(gimnasio)
    assert "galeria_tiro_puesto" in DP.COLECTIVOS["tiro_arco"]["lugares"]


def test_entrenamiento_mejora_habilidad_y_usa_el_tiempo(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    p.j.dinero = 1000
    antes = dp.habilidad("baloncesto")
    texto = dp.entrenar("baloncesto", "tecnica")
    assert "baloncesto" in texto
    assert dp.habilidad("baloncesto") > antes
    assert p.j.stats["entrenamientos_deportivos"] == 1


def test_liga_colectiva_guarda_la_jornada(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    p.j.dinero = 1000
    assert "inscrito" in dp.apuntarse_liga_colectiva("rugby")
    dp.partido_colectivo("rugby", liga=True, azar=random.Random(17))
    _elegir_todo(robot)
    pref = dp._prefijo_liga("rugby")
    assert p.j.stats[pref + "jugados"] == 1
    assert p.j.stats[pref + "ultimo"] == p.dia


def test_las_jugadas_de_las_nuevas_disciplinas_se_cargan_desde_datos(robot):
    robot.nueva_partida()
    for deporte in (
        "futbol_sala", "rugby", "beisbol", "hockey", "tenis_mesa",
        "squash", "padel", "esgrima", "tiro_arco",
    ):
        assert DP.AJ.lista("jugadas_" + deporte)



def test_pase_de_baloncesto_prepara_una_ocasion_sin_regalar_puntos(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes

    class AzarSeguro:
        def random(self):
            return 0.0

        def randint(self, minimo, maximo):
            return minimo

    marcador = [0, 0]
    dp._jugada_colectiva("baloncesto", ["Un pase de prueba."], marcador, AzarSeguro())
    menu = robot.app.pila[-1]
    menu.opciones[1].accion()  # Pasar al compañero: acción de preparación.
    assert marcador == [0, 0]


def test_entrenamiento_guarda_especializacion_por_disciplina_y_enfoque(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    p.j.dinero = 1000
    antes = dp.habilidad_enfoque("baloncesto", "tecnica")
    dp.entrenar("baloncesto", "tecnica")
    assert dp.habilidad_enfoque("baloncesto", "tecnica") > antes
    assert dp.habilidad_enfoque("baloncesto", "resistencia") == 0
    assert p.j.deportes.habilidades["baloncesto"]["tecnica"] > antes


def test_partido_guarda_historial_marcador_y_modalidad(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    dp.partido_colectivo("tiro_arco", azar=random.Random(23))
    _elegir_todo(robot)
    historial = dp.st().historiales["tiro_arco"]
    assert len(historial) == 1
    assert historial[0]["modo"] == "precision"
    assert len(historial[0]["marcador"]) == 2
    assert p.j.stats["partidos_tiro_arco"] == 1


def test_beisbol_usa_bases_y_outs_en_su_estado_de_partido(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    estado = {"bases": [1, 3], "outs": 0, "entradas": 1}
    carreras = DP._avanzar_bases_beisbol(estado, 1, bateador=True)
    assert carreras == 1
    assert estado["bases"] == [1, 2]



def test_voley_y_esgrima_distinguen_preparacion_de_punto(robot):
    robot.nueva_partida()
    assert DP.MODOS_COLECTIVOS["voleibol"] == "ataque"
    assert DP.MODOS_COLECTIVOS["esgrima"] == "duelo"
    assert {"saque", "colocar", "finta"} <= DP.ACCIONES_PREPARACION



def test_estadisticas_deportivas_exponen_historial_y_niveles(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    p.j.stats["partidos_baloncesto"] = 2
    p.j.stats["victorias_baloncesto"] = 1
    p.j.stats["derrotas_baloncesto"] = 1
    p.j.stats["puntos_favor_baloncesto"] = 8
    p.j.stats["puntos_contra_baloncesto"] = 6
    dp.st().historiales["baloncesto"] = [
        {"dia": 12, "marcador": [4, 2], "resultado": "gana", "modo": "ataque"}
    ]
    resumen = dp.resumen_deporte("baloncesto")
    assert "2 partidos" in resumen
    assert "8" in resumen and "6" in resumen
    assert "12" in resumen
    dp.menu_estadisticas_deportivas()
    assert len(robot.app.pila[-1].opciones) == len(DP.COLECTIVOS)



def test_estado_deportes_guarda_historial_y_habilidades_en_su_campo(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    dp._subir_habilidad("padel", 7, enfoque="tactica")
    dp.st().historiales["padel"] = [
        {"dia": 4, "marcador": [3, 1], "resultado": "gana", "modo": "rally"}
    ]
    assert p.j.deportes.habilidades["padel"]["tactica"] == 7
    assert p.j.deportes.historiales["padel"][0]["marcador"] == [3, 1]



def test_la_progresion_y_el_historial_anteriores_se_migran_al_estado_deportes(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    p.j.stats["habilidad_deporte_squash_tecnica"] = 13
    p.j.stats["historial_deporte_squash"] = [
        {"dia": 9, "marcador": [2, 1], "resultado": "gana", "modo": "rally"}
    ]
    assert dp.habilidad_enfoque("squash", "tecnica") == 13
    assert p.j.deportes.habilidades["squash"]["tecnica"] == 13
    resumen = dp.resumen_deporte("squash")
    assert "día 9" in resumen



def test_la_finta_de_esgrima_crea_iniciativa_sin_sumar_toque(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes

    class AzarSeguro:
        def random(self):
            return 0.0

        def randint(self, minimo, maximo):
            return minimo

    marcador = [0, 0]
    estado = {"fatiga": 0, "ventaja": 0, "racha": 0, "impulso": 0, "ronda": 0,
              "aciertos": 0, "fallos": 0, "bases": [], "outs": 0, "entradas": 1}
    dp._jugada_colectiva("esgrima", ["Primer asalto", "Segundo asalto"], marcador, AzarSeguro(), estado=estado)
    menu = robot.app.pila[-1]
    menu.opciones[1].accion()
    assert marcador == [0, 0]
    assert estado["ventaja"] > 0


def test_el_viento_y_la_distancia_modifican_el_tiro_con_arco(robot):
    p = robot.nueva_partida()
    dp = p.sis.deportes
    class AzarSeguro:
        def random(self):
            return 0.0
        def randint(self, minimo, maximo):
            return minimo
    estado = {"fatiga": 0, "ventaja": 0, "racha": 0, "impulso": 0, "ronda": 0,
              "aciertos": 0, "fallos": 0, "bases": [], "outs": 0, "entradas": 1}
    dp._jugada_colectiva("tiro_arco", ["Diana cercana"], [0, 0], AzarSeguro(), estado=estado)
    menu = robot.app.pila[-1]
    ayuda_precision = menu.opciones[0].ayuda
    ayuda_viento = menu.opciones[2].ayuda
    assert ayuda_precision != ayuda_viento
