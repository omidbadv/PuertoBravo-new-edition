"""Deportes nuevos para Puerto Bravo: baloncesto, voleibol, balonmano, fútbol sala y fútbol playa.

Los clubes y las ligas de este módulo son ficción y sirven únicamente para los
partidos de espectadores. La progresión del protagonista vive en
j.deportes.progreso_personal y solo cambia al entrenar por cuenta propia.
No hay fichajes, plantillas del jugador ni puntos personales en las tablas
de los clubes. Los deportes que ya tiene el juego no se vuelven a registrar.
"""
import random

from . import contenido
from .ciudad_viva import Escena
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar


DEPORTES_NUEVOS = {
    "baloncesto": {
        "nombre": tr("baloncesto"),
        "acciones": (
            ("tiro_libre", tr("Tiro libre"), 82, 1, tr("Busca una ejecución limpia desde la línea.")),
            ("tiro_cercano", tr("Lanzamiento cercano"), 74, 2, tr("Controla el equilibrio y termina cerca del aro.")),
            ("entrada", tr("Entrada a canasta"), 59, 2, tr("Coordina los pasos y protege el balón.")),
            ("triple", tr("Lanzamiento de tres puntos"), 38, 3, tr("Es más difícil, pero vale tres puntos.")),
        ),
    },
    "voleibol": {
        "nombre": tr("voleibol"),
        "acciones": (
            ("saque", tr("Saque dirigido"), 58, 1, tr("Busca una zona libre del campo contrario.")),
            ("recepcion", tr("Recepción de antebrazos"), 76, 1, tr("Amortigua el balón y oriéntalo hacia la colocación.")),
            ("colocacion", tr("Colocación"), 70, 1, tr("Levanta el balón con precisión para preparar el ataque.")),
            ("remate", tr("Remate"), 49, 1, tr("Salta en el momento oportuno y dirige el golpe.")),
        ),
    },
    "balonmano": {
        "nombre": tr("balonmano"),
        "acciones": (
            ("pase", tr("Pase en carrera"), 80, 1, tr("Mantén la precisión mientras avanzas.")),
            ("finta", tr("Finta y cambio de dirección"), 62, 1, tr("Engaña al defensor sin perder el control.")),
            ("lanzamiento", tr("Lanzamiento en apoyo"), 67, 1, tr("Ajusta el apoyo y busca una esquina de la portería.")),
            ("salto", tr("Lanzamiento en suspensión"), 45, 2, tr("Exige coordinación, salto y precisión.")),
        ),
    },
    "futbol_sala": {
        "nombre": tr("fútbol sala (futsal)"),
        "acciones": (
            ("pase", tr("Pase rápido de primera"), 82, 1, tr("Mueve el balón con precisión en espacios cortos.")),
            ("pared", tr("Pared y desmarque"), 70, 2, tr("Combina con un compañero y ataca el espacio libre.")),
            ("regate", tr("Regate corto"), 63, 2, tr("Protege el balón y supera al defensor sin perderlo.")),
            ("remate", tr("Remate a portería"), 55, 2, tr("Ajusta el disparo antes de que cierre el portero.")),
        ),
    },
    "futbol_playa": {
        "nombre": tr("fútbol playa"),
        "acciones": (
            ("control", tr("Control sobre la arena"), 74, 1, tr("Amortigua el balón en una superficie irregular.")),
            ("chilena", tr("Chilena acrobática"), 42, 3, tr("Una acción espectacular que exige coordinación y control.")),
            ("pase", tr("Pase elevado"), 69, 1, tr("Levanta el balón para superar la defensa.")),
            ("volea", tr("Volea a portería"), 57, 2, tr("Golpea el balón en el aire y busca un ángulo libre.")),
        ),
    },
}

# Un calendario por liga. Los seis cruces forman una vuelta completa entre cuatro
# clubes; al terminar, comienza otra temporada con el mismo formato.
CRUCES = ((0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2))

LIGAS = {
    "liga_bahia_baloncesto": {
        "deporte": "baloncesto",
        "nombre": tr("Liga de Baloncesto de la Bahía"),
        "ciclo": 3,
        "hora": 19 * 60,
        "duracion": 105,
        "entrada": 18,
        "sedes": ("pb_arena_bahia",),
        "clubes": (
            {"id": "cb_mareas", "nombre": tr("Club Baloncesto Mareas"), "fuerza": 74, "capitan": tr("Hugo Ríos")},
            {"id": "lobos_alameda", "nombre": tr("Lobos de la Alameda"), "fuerza": 69, "capitan": tr("Nicolás Vera")},
            {"id": "titanes_torres", "nombre": tr("Titanes de Las Torres"), "fuerza": 78, "capitan": tr("Marcos Luján")},
            {"id": "union_faro", "nombre": tr("Unión del Faro"), "fuerza": 66, "capitan": tr("Iván Soler")},
        ),
    },
    "copa_voley_dorada": {
        "deporte": "voleibol",
        "nombre": tr("Copa Vóley de Playa Dorada"),
        "ciclo": 4,
        "hora": 18 * 60,
        "duracion": 100,
        "entrada": 14,
        "sedes": ("pb_pista_voley",),
        "clubes": (
            {"id": "sol_dorado", "nombre": tr("Vóley Sol Dorado"), "fuerza": 73, "capitan": tr("Clara Montes")},
            {"id": "nauticos_faro", "nombre": tr("Náuticos del Faro"), "fuerza": 70, "capitan": tr("Álex Pardo")},
            {"id": "atletica_santelmo", "nombre": tr("Atlética San Telmo"), "fuerza": 67, "capitan": tr("Lucía Rivas")},
            {"id": "marea_alta", "nombre": tr("Marea Alta Vóley"), "fuerza": 77, "capitan": tr("Daniel Costa")},
        ),
    },
    "liga_mano_norte": {
        "deporte": "balonmano",
        "nombre": tr("Liga Norte de Balonmano"),
        "ciclo": 5,
        "hora": 20 * 60,
        "duracion": 110,
        "entrada": 16,
        "sedes": ("sl_pabellon_balmano", "mf_pabellon_minero"),
        "clubes": (
            {"id": "halcones_lucero", "nombre": tr("Halcones Universitarios de San Lucero"), "fuerza": 76, "capitan": tr("Mateo Gil")},
            {"id": "obreros_monteferro", "nombre": tr("Obreros de Monteferro"), "fuerza": 72, "capitan": tr("Sergio Alba")},
            {"id": "marineros_bravo", "nombre": tr("Marineros de Puerto Bravo"), "fuerza": 68, "capitan": tr("Raúl Ferrer")},
            {"id": "union_villaseca", "nombre": tr("Unión de Villaseca"), "fuerza": 65, "capitan": tr("Pablo Navas")},
        ),
    },
    "liga_futsal_puerto": {
        "deporte": "futbol_sala",
        "nombre": tr("Liga de Fútbol Sala de Puerto Bravo"),
        "ciclo": 4,
        "hora": 19 * 60,
        "duracion": 105,
        "entrada": 16,
        "sedes": ("pb_pabellon_futsal",),
        "clubes": (
            {"id": "futsal_mareas", "nombre": tr("Mareas Futsal"), "fuerza": 77, "capitan": tr("Álvaro Cid")},
            {"id": "futsal_faro", "nombre": tr("Atlético del Faro"), "fuerza": 72, "capitan": tr("Joel Rivas")},
            {"id": "futsal_colina", "nombre": tr("Deportivo La Colina"), "fuerza": 75, "capitan": tr("Nerea Soler")},
            {"id": "futsal_puerto", "nombre": tr("Unión del Puerto"), "fuerza": 69, "capitan": tr("Bruno Vidal")},
        ),
    },
    "copa_futbol_playa": {
        "deporte": "futbol_playa",
        "nombre": tr("Copa de Fútbol Playa de Playa Dorada"),
        "ciclo": 5,
        "hora": 18 * 60,
        "duracion": 100,
        "entrada": 14,
        "sedes": ("pb_campo_futbol_playa",),
        "clubes": (
            {"id": "arena_dorada", "nombre": tr("Arena Dorada"), "fuerza": 76, "capitan": tr("Leo Marín")},
            {"id": "olas_bravas", "nombre": tr("Olas Bravas"), "fuerza": 73, "capitan": tr("Marta Leal")},
            {"id": "sol_costero", "nombre": tr("Sol Costero"), "fuerza": 70, "capitan": tr("Héctor Pardo")},
            {"id": "tiburones_playa", "nombre": tr("Tiburones de Playa"), "fuerza": 78, "capitan": tr("Inés Costa")},
        ),
    },
}

NOMBRE_SEDES = {
    "pb_arena_bahia": tr("Arena Bahía Central"),
    "pb_pista_voley": tr("Pabellón de Vóley Playa Dorada"),
    "sl_pabellon_balmano": tr("Pabellón Universitario de San Lucero"),
    "mf_pabellon_minero": tr("Pabellón Minero de Monteferro"),
    "pb_pabellon_futsal": tr("Pabellón de Fútbol Sala del Puerto"),
    "pb_campo_futbol_playa": tr("Estadio de Arena Playa Dorada"),
}
ENTRENAMIENTO_EN = {
    "pb_arena_bahia": "baloncesto",
    "pb_pista_voley": "voleibol",
    "sl_pabellon_balmano": "balonmano",
    "mf_pabellon_minero": "balonmano",
    "pb_pabellon_futsal": "futbol_sala",
    "pb_campo_futbol_playa": "futbol_playa",
}
LIGA_EN_SEDE = {
    "pb_arena_bahia": "liga_bahia_baloncesto",
    "pb_pista_voley": "copa_voley_dorada",
    "sl_pabellon_balmano": "liga_mano_norte",
    "mf_pabellon_minero": "liga_mano_norte",
    "pb_pabellon_futsal": "liga_futsal_puerto",
    "pb_campo_futbol_playa": "copa_futbol_playa",
}


def _limitar(v, minimo, maximo):
    return max(minimo, min(maximo, v))


def _hora_txt(minutos):
    return f"{int(minutos) // 60:02d}:{int(minutos) % 60:02d}"


@registrar
class DeportesClubes(Subsistema):
    """Entrenamiento individual y competiciones ficticias para espectadores."""

    nombre = "deportes_clubes"

    def __init__(self, p):
        super().__init__(p)
        self._sesion = None
        self._menu_entreno = None

    def activo(self):
        try:
            encendido = self.p.cfg["deportes"]
        except (KeyError, TypeError, AttributeError):
            encendido = True
        return encendido is not False and contenido.permite(self.p, "deportes")

    def conectar(self, eventos):
        # Los resultados de liga salen de una semilla y el calendario del juego;
        # no necesitan modificar la partida ni el progreso del protagonista.
        return None

    def _progreso(self, deporte):
        datos = getattr(self.j.deportes, "progreso_personal", None)
        if not isinstance(datos, dict):
            datos = {}
            self.j.deportes.progreso_personal = datos
        ficha = datos.get(deporte)
        if not isinstance(ficha, dict):
            ficha = {}
            datos[deporte] = ficha
        inicial = {
            "xp": 0,
            "nivel": 1,
            "puntos_totales": 0,
            "mejor_puntuacion": 0,
            "sesiones": 0,
            "aciertos": 0,
            "intentos": 0,
            "ultimo_dia": 0,
        }
        for clave, valor in inicial.items():
            ficha.setdefault(clave, valor)
        return ficha

    def ficha_personal(self, deporte):
        if deporte not in DEPORTES_NUEVOS:
            return tr("No hay una ficha para esa disciplina.")
        f = self._progreso(deporte)
        nombre = DEPORTES_NUEVOS[deporte]["nombre"]
        return tr("Tu historial individual de {deporte}: nivel {nivel}, {xp} puntos de experiencia, "
                  "{puntos} puntos acumulados, mejor sesión {mejor}, {sesiones} sesiones y "
                  "{aciertos} aciertos de {intentos} intentos.").format(
                      deporte=nombre, nivel=f["nivel"], xp=f["xp"], puntos=f["puntos_totales"],
                      mejor=f["mejor_puntuacion"], sesiones=f["sesiones"],
                      aciertos=f["aciertos"], intentos=f["intentos"])

    def menu_lugar(self, p, l):
        """Abre el menú base; oficios_jugados.en_menu añade después las acciones deportivas."""
        if not self.activo():
            self.p.app.decir(tr("Las instalaciones deportivas están cerradas."), True)
            return
        titulo = tr("{nombre}. Instalación deportiva.").format(nombre=l.nombre)
        self.p.app.abrir(Menu(self.p.app, titulo, [
            Opcion(l.desc or l.nombre, ayuda=tr("Descripción accesible del recinto. Las opciones de entrenamiento y competición aparecen a continuación.")),
        ]))

    def opciones_lugar(self, l):
        if l is None or not self.activo():
            return []
        ident = getattr(l, "id", "")
        ops = []
        deporte = ENTRENAMIENTO_EN.get(ident)
        if deporte:
            nombre = DEPORTES_NUEVOS[deporte]["nombre"]
            ops.extend((
                Opcion(tr("Entrenamiento individual de {deporte}").format(deporte=nombre),
                       lambda d=deporte: self.entrenar(d),
                       ayuda=tr("Sesión personal de cinco ejercicios. Ganas puntos, experiencia y niveles propios; "
                                "no requiere ficharte por ningún club ni participar en una liga.")),
                Opcion(tr("Consultar tu progreso en {deporte}").format(deporte=nombre),
                       lambda d=deporte: self.p.app.decir(self.ficha_personal(d), True),
                       ayuda=tr("Solo muestra tus marcas y tu progreso individual.")),
            ))
        liga_id = LIGA_EN_SEDE.get(ident)
        if liga_id:
            liga = LIGAS[liga_id]
            ops.extend((
                Opcion(tr("Cartelera y clubes: {liga}").format(liga=liga["nombre"]),
                       lambda lid=liga_id: self.p.app.decir(self.cartelera(lid), True),
                       ayuda=tr("Consulta los clubes inventados, las jornadas y el pabellón donde se juega cada encuentro.")),
                Opcion(tr("Clasificación: {liga}").format(liga=liga["nombre"]),
                       lambda lid=liga_id: self.p.app.decir(self.clasificacion(lid), True),
                       ayuda=tr("Tabla independiente de los resultados de los clubes. No afecta a tu ficha deportiva.")),
                Opcion(self.texto_opcion_partido(liga_id, ident),
                       lambda lid=liga_id, sede=ident: self.asistir_partido(lid, sede),
                       ayuda=tr("Entra como espectador. La escena se narra por sonido y texto, con ambiente de grada, "
                                "presentación de los equipos, jugadas y marcador final.")),
            ))
        if ops:
            from . import progresion_deportiva
            ops.append(progresion_deportiva.opcion_resumen(self.p))
        return ops

    # ------------------------------------------------------------------ entrenamiento personal
    def entrenar(self, deporte):
        if not self.activo() or deporte not in DEPORTES_NUEVOS:
            self.p.app.decir(tr("Ese entrenamiento no está disponible."), True)
            return
        if self._sesion is not None:
            self.p.app.decir(tr("Ya tienes una sesión deportiva en marcha."), True)
            return
        f = self._progreso(deporte)
        semilla = getattr(self.j, "semilla", 0)
        rng = random.Random(f"{semilla}:{self.p.dia}:{self.p.reloj}:{deporte}:{f['sesiones']}")
        self._sesion = {
            "deporte": deporte,
            "turno": 0,
            "total": 5,
            "puntos": 0,
            "aciertos": 0,
            "xp": 0,
            "rng": rng,
        }
        self._mostrar_turno()

    def _mostrar_turno(self):
        sesion = self._sesion
        if sesion is None:
            return
        deporte = sesion["deporte"]
        datos = DEPORTES_NUEVOS[deporte]
        n = sesion["turno"] + 1
        ops = []
        for ident, nombre, base, puntos, ayuda in datos["acciones"]:
            ops.append(Opcion(nombre, lambda k=ident: self._resolver_ejercicio(k),
                              ayuda=ayuda))
        ops.append(Opcion(tr("Cancelar la sesión"), self.cancelar_entrenamiento,
                          ayuda=tr("Sales sin guardar los puntos de esta sesión incompleta.")))
        m = Menu(self.p.app, tr("{deporte}: ejercicio {n} de {total}").format(
            deporte=datos["nombre"], n=n, total=sesion["total"]), ops, escapable=False)
        self._menu_entreno = m
        self.p.app.abrir(m)

    def cancelar_entrenamiento(self):
        m = self._menu_entreno
        if m is not None and m in self.p.app.pila:
            self.p.app.cerrar(m)
        self._sesion = None
        self._menu_entreno = None
        self.p.app.decir(tr("Has terminado la sesión antes de completarla. No se guarda ninguna marca."), True)

    def _resolver_ejercicio(self, ident):
        sesion = self._sesion
        if sesion is None:
            return
        deporte = sesion["deporte"]
        accion = next((a for a in DEPORTES_NUEVOS[deporte]["acciones"] if a[0] == ident), None)
        if accion is None:
            return
        m = self._menu_entreno
        if m is not None and m in self.p.app.pila:
            self.p.app.cerrar(m)
        self._menu_entreno = None

        _, nombre, base, puntos, _ = accion
        nivel = self._progreso(deporte)["nivel"]
        try:
            forma = float(self.p.nivel("resistencia"))
        except (TypeError, ValueError, AttributeError):
            forma = 1.0
        from . import progresion_deportiva
        probabilidad = _limitar(base + (nivel - 1) * 2.2 + _limitar(forma, 0, 10) * 0.8
                                + progresion_deportiva.bono(self.p, deporte), 20, 96)
        acierta = sesion["rng"].random() * 100 < probabilidad
        ganados = puntos if acierta else 0
        sesion["turno"] += 1
        sesion["puntos"] += ganados
        sesion["aciertos"] += int(acierta)
        sesion["xp"] += (6 + ganados * 3) if acierta else 4

        if acierta:
            self.p.son("estadio_canticos", vol=0.35)
            texto = tr("Bien ejecutado: {accion}. Sumas {puntos} puntos.").format(accion=nombre, puntos=ganados)
        else:
            self.p.son("silbato_arbitro", vol=0.35)
            texto = tr("No sale esta vez: {accion}. No sumas puntos; puedes mejorar con la práctica.").format(accion=nombre)
        self.p.app.decir(texto, True)

        if sesion["turno"] >= sesion["total"]:
            self._terminar_entrenamiento()
        else:
            self._mostrar_turno()

    def _terminar_entrenamiento(self):
        sesion = self._sesion
        if sesion is None:
            return
        deporte = sesion["deporte"]
        f = self._progreso(deporte)
        f["xp"] = int(f.get("xp", 0)) + int(sesion["xp"])
        f["nivel"] = min(20, 1 + f["xp"] // 100)
        f["puntos_totales"] = int(f.get("puntos_totales", 0)) + int(sesion["puntos"])
        f["mejor_puntuacion"] = max(int(f.get("mejor_puntuacion", 0)), int(sesion["puntos"]))
        f["sesiones"] = int(f.get("sesiones", 0)) + 1
        f["aciertos"] = int(f.get("aciertos", 0)) + int(sesion["aciertos"])
        f["intentos"] = int(f.get("intentos", 0)) + int(sesion["turno"])
        f["ultimo_dia"] = int(self.p.dia)
        from . import progresion_deportiva
        atributo = progresion_deportiva.DISCIPLINAS[deporte][1]
        mejoras = {atributo: 2.0}
        mejoras["coordinacion"] = mejoras.get("coordinacion", 0.0) + 1.2
        progresion_deportiva.registrar_actividad(
            self.p, deporte, "entrenamiento", puntos=sesion["puntos"],
            xp=sesion["xp"], mejoras=mejoras)
        resumen = tr("Sesión completada de {deporte}: {puntos} puntos, {aciertos} aciertos de {intentos}. "
                     "Experiencia ganada: {xp}. Tu nivel personal es {nivel}.").format(
                         deporte=DEPORTES_NUEVOS[deporte]["nombre"], puntos=sesion["puntos"],
                         aciertos=sesion["aciertos"], intentos=sesion["turno"],
                         xp=sesion["xp"], nivel=f["nivel"])
        self._sesion = None
        self._menu_entreno = None
        self.p.cambiar_animo(2)
        self.p.pasar_horas(1.0)
        self.p.app.decir(resumen, True)

    # ------------------------------------------------------------------ calendarios y ligas de ficción
    def _proximo(self, liga_id):
        liga = LIGAS[liga_id]
        ciclo = liga["ciclo"]
        dia_actual = max(2, int(self.p.dia))
        ronda = max(0, (dia_actual - 2 + ciclo - 1) // ciclo)
        dia = 2 + ronda * ciclo
        if dia == dia_actual and self.p.reloj > liga["hora"] + liga["duracion"]:
            ronda += 1
            dia = 2 + ronda * ciclo
        temporada, indice = divmod(ronda, len(CRUCES))
        a, b = CRUCES[indice]
        sede = liga["sedes"][indice % len(liga["sedes"])]
        clubes = liga["clubes"]
        return {
            "ronda": ronda,
            "temporada": temporada + 1,
            "indice": indice,
            "dia": dia,
            "sede": sede,
            "a": a,
            "b": b,
            "local": clubes[a],
            "visitante": clubes[b],
        }

    def texto_opcion_partido(self, liga_id, sede_id):
        liga = LIGAS[liga_id]
        partido = self._proximo(liga_id)
        nombre_sede = NOMBRE_SEDES[partido["sede"]]
        hora = _hora_txt(liga["hora"])
        if partido["sede"] != sede_id:
            return tr("Próximo encuentro: día {dia}, {hora}, en {sede}").format(
                dia=partido["dia"], hora=hora, sede=nombre_sede)
        if partido["dia"] == self.p.dia:
            if self.p.reloj > liga["hora"] + liga["duracion"]:
                return tr("El partido de hoy ya ha terminado; consulta la próxima jornada.")
            return tr("Asistir al partido de hoy: {local} contra {visitante}, {hora}; entrada {precio}.").format(
                local=partido["local"]["nombre"], visitante=partido["visitante"]["nombre"],
                hora=hora, precio=f"{liga['entrada']} euros")
        return tr("Próximo partido: {local} contra {visitante}, día {dia} a las {hora}; entrada {precio}.").format(
            local=partido["local"]["nombre"], visitante=partido["visitante"]["nombre"],
            dia=partido["dia"], hora=hora, precio=f"{liga['entrada']} euros")

    def cartelera(self, liga_id):
        liga = LIGAS[liga_id]
        actual = self._proximo(liga_id)
        lineas = [
            tr("{liga}. Temporada {temporada}.").format(liga=liga["nombre"], temporada=actual["temporada"]),
            tr("Clubes participantes:"),
        ]
        for club in liga["clubes"]:
            lineas.append(tr("{nombre}, capitán {capitan}.").format(
                nombre=club["nombre"], capitan=club["capitan"]))
        lineas.append(tr("Próximos encuentros:"))
        for n in range(6):
            ronda = actual["ronda"] + n
            temporada, indice = divmod(ronda, len(CRUCES))
            a, b = CRUCES[indice]
            dia = 2 + ronda * liga["ciclo"]
            sede = liga["sedes"][indice % len(liga["sedes"])]
            lineas.append(tr("Día {dia}, {hora}: {local} contra {visitante}, en {sede}.").format(
                dia=dia, hora=_hora_txt(liga["hora"]),
                local=liga["clubes"][a]["nombre"], visitante=liga["clubes"][b]["nombre"],
                sede=NOMBRE_SEDES[sede]))
        lineas.append(tr("La competición pertenece a estos clubes ficticios. Tu progreso deportivo se registra por separado."))
        return "\n".join(lineas)

    def clasificacion(self, liga_id):
        liga = LIGAS[liga_id]
        ciclo = liga["ciclo"]
        temporada = max(0, (max(2, int(self.p.dia)) - 2) // (ciclo * len(CRUCES)))
        inicio = 2 + temporada * ciclo * len(CRUCES)
        tabla = []
        for club in liga["clubes"]:
            tabla.append({
                "nombre": club["nombre"], "pj": 0, "pg": 0, "pp": 0,
                "puntos": 0, "favor": 0, "contra": 0,
            })
        for indice in range(len(CRUCES)):
            dia = inicio + indice * ciclo
            if dia > self.p.dia or (dia == self.p.dia and self.p.reloj <= liga["hora"] + liga["duracion"]):
                break
            a, b = CRUCES[indice]
            resultado = self._simular(liga_id, temporada, indice)
            ta, tb = tabla[a], tabla[b]
            ta["pj"] += 1
            tb["pj"] += 1
            ta["favor"] += resultado["marcador_a"]
            ta["contra"] += resultado["marcador_b"]
            tb["favor"] += resultado["marcador_b"]
            tb["contra"] += resultado["marcador_a"]
            ganador = resultado["ganador"]
            if ganador == a:
                ta["pg"] += 1
                ta["puntos"] += 3
                tb["pp"] += 1
            else:
                tb["pg"] += 1
                tb["puntos"] += 3
                ta["pp"] += 1
        tabla.sort(key=lambda t: (-t["puntos"], -t["pg"], -(t["favor"] - t["contra"]), -t["favor"], t["nombre"]))
        lineas = [tr("Clasificación de {liga}, temporada {temporada}:").format(
            liga=liga["nombre"], temporada=temporada + 1)]
        for n, equipo in enumerate(tabla, 1):
            lineas.append(tr("{puesto}. {nombre}: {puntos} puntos, {pj} jugados, {pg} victorias, "
                             "{pp} derrotas, diferencia {diferencia}.").format(
                                 puesto=n, nombre=equipo["nombre"], puntos=equipo["puntos"],
                                 pj=equipo["pj"], pg=equipo["pg"], pp=equipo["pp"],
                                 diferencia=equipo["favor"] - equipo["contra"]))
        lineas.append(tr("Esta tabla solo mide a los clubes de la liga; no contiene jugadores controlados por el usuario."))
        return "\n".join(lineas)

    def _simular(self, liga_id, temporada, indice):
        liga = LIGAS[liga_id]
        a, b = CRUCES[indice]
        clubes = liga["clubes"]
        ca, cb = clubes[a], clubes[b]
        diferencia = ca["fuerza"] - cb["fuerza"]
        semilla = getattr(self.j, "semilla", 0)
        rng = random.Random(f"{semilla}:{liga_id}:{temporada}:{indice}")
        deporte = liga["deporte"]
        segmentos = []
        if deporte == "baloncesto":
            pa = [rng.randint(16, 27) for _ in range(4)]
            pb = [rng.randint(16, 27) for _ in range(4)]
            ajuste = int(round(diferencia / 16.0))
            pa[-1] = max(8, pa[-1] + ajuste)
            pb[-1] = max(8, pb[-1] - ajuste)
            if sum(pa) == sum(pb):
                if diferencia >= 0:
                    pa[-1] += 1
                else:
                    pb[-1] += 1
            for n, (x, y) in enumerate(zip(pa, pb), 1):
                segmentos.append(tr("Cuarto {n}: {a} anota {x}, {b} anota {y}.").format(
                    n=n, a=ca["nombre"], x=x, b=cb["nombre"], y=y))
            marcador_a, marcador_b = sum(pa), sum(pb)
        elif deporte == "voleibol":
            sets_a = sets_b = 0
            puntos_a = puntos_b = 0
            prob_a = _limitar(0.5 + diferencia / 150.0, 0.28, 0.72)
            while sets_a < 3 and sets_b < 3:
                gana_a = rng.random() < prob_a
                limite = 15 if sets_a == 2 and sets_b == 2 else 25
                perdedor = rng.randint(limite - 7, limite - 1)
                ganador = limite + (1 if perdedor == limite - 1 else 0)
                x, y = (ganador, perdedor) if gana_a else (perdedor, ganador)
                puntos_a += x
                puntos_b += y
                sets_a += int(gana_a)
                sets_b += int(not gana_a)
                segmentos.append(tr("Set {n}: {a} {x}, {b} {y}.").format(
                    n=sets_a + sets_b, a=ca["nombre"], x=x, b=cb["nombre"], y=y))
            marcador_a, marcador_b = sets_a, sets_b
        else:
            pa = [rng.randint(12, 19), rng.randint(12, 19)]
            pb = [rng.randint(12, 19), rng.randint(12, 19)]
            ajuste = int(round(diferencia / 13.0))
            pa[-1] = max(5, pa[-1] + ajuste)
            pb[-1] = max(5, pb[-1] - ajuste)
            if sum(pa) == sum(pb):
                if diferencia >= 0:
                    pa[-1] += 1
                else:
                    pb[-1] += 1
            segmentos.append(tr("Descanso: {a} {x}, {b} {y}.").format(
                a=ca["nombre"], x=pa[0], b=cb["nombre"], y=pb[0]))
            segmentos.append(tr("Segunda parte: {a} suma {x}, {b} suma {y}.").format(
                a=ca["nombre"], x=pa[1], b=cb["nombre"], y=pb[1]))
            marcador_a, marcador_b = sum(pa), sum(pb)
        ganador = a if marcador_a > marcador_b else b
        return {
            "a": a, "b": b, "ganador": ganador,
            "marcador_a": marcador_a, "marcador_b": marcador_b,
            "segmentos": segmentos,
        }

    # ------------------------------------------------------------------ asistir como espectador
    def asistir_partido(self, liga_id, sede_id):
        if not self.activo() or liga_id not in LIGAS:
            return
        if getattr(self.j, "veh", None):
            self.p.app.decir(tr("Bájate del vehículo antes de entrar al pabellón."), True)
            return
        liga = LIGAS[liga_id]
        partido = self._proximo(liga_id)
        if partido["sede"] != sede_id or partido["dia"] != self.p.dia:
            self.p.app.decir(self.texto_opcion_partido(liga_id, sede_id), True)
            return
        inicio = liga["hora"]
        fin = inicio + liga["duracion"]
        if self.p.reloj > fin:
            self.p.app.decir(tr("El encuentro ya ha terminado. Consulta la cartelera para ver la próxima jornada."), True)
            return
        if self.p.reloj < inicio and inicio - self.p.reloj > 180:
            self.p.app.decir(tr("La taquilla abre más cerca de la hora del partido. Vuelve a las {hora}.").format(
                hora=_hora_txt(inicio)), True)
            return
        if not self.p.pagar(liga["entrada"]):
            return
        if self.p.reloj < inicio:
            self.p.son("pasan_horas", cat="interfaz")
            self.p.pasar_horas((inicio - self.p.reloj) / 60.0)
        resultado = self._simular(liga_id, partido["temporada"] - 1, partido["indice"])
        self._escena_partido(liga, partido, resultado)

    def _escena_partido(self, liga, partido, resultado):
        p = self.p
        local = partido["local"]
        visitante = partido["visitante"]
        titulo = tr("{liga}: {local} contra {visitante}").format(
            liga=liga["nombre"], local=local["nombre"], visitante=visitante["nombre"])

        def acabar():
            p.pasar_horas(liga["duracion"] / 60.0)

        c = Escena(p, titulo, al_acabar=acabar)
        c.al_salir = lambda: (
            p.pasar_horas(liga["duracion"] / 60.0 * max(0.1, c.hechos / max(1, c.total))),
            setattr(c, "final", tr("Te marchas antes del final. El resultado completo queda en la clasificación.")),
        )
        c.bucle("estadio_publico", 0.3)
        c.paso(0.8, tr("la llegada a la grada"), lambda: (
            c.son("megafonia_estadio", vol=0.65),
            c.decir(tr("Las gradas se llenan en {sede}. Esta noche se enfrentan {local} y {visitante}.").format(
                sede=NOMBRE_SEDES[partido["sede"]], local=local["nombre"], visitante=visitante["nombre"])),
        ))

        def recibir_equipos():
            c.son("estadio_canticos", vol=0.7)
            c.elegir(tr("Los dos equipos salen a la pista. ¿Cómo los recibes?"), [
                (tr("Aplaudir a los dos equipos"), tr("Un aplauso deportivo para ambos clubes."),
                 lambda: c.decir(tr("Aplaudes mientras los equipos saludan a la grada."))),
                (tr("Animar al equipo local"), tr("Te unes al cántico de la afición local."),
                 lambda: (c.son("estadio_canticos", vol=0.9), c.decir(tr("Te sumas al cántico de la grada local.")))),
                (tr("Escuchar la presentación"), tr("Atiendes a la megafonía y a los nombres de los titulares."),
                 lambda: c.decir(tr("La megafonía presenta a los capitanes y al equipo arbitral."))),
            ])
        c.paso(1.0, tr("la presentación de los equipos"), recibir_equipos)
        c.paso(0.5, tr("el comienzo"), lambda: (
            c.son("silbato_arbitro", vol=0.8),
            c.decir(tr("El árbitro hace sonar el silbato. Comienza el encuentro.")),
        ))
        for n, texto in enumerate(resultado["segmentos"], 1):
            c.paso(1.0, tr("la fase {n} del encuentro").format(n=n),
                   lambda texto=texto: (c.son("estadio_canticos", vol=0.55), c.decir(texto)))
        final = tr("Resultado final: {local} {a}, {visitante} {b}. Gana {ganador}.").format(
            local=local["nombre"], a=resultado["marcador_a"],
            visitante=visitante["nombre"], b=resultado["marcador_b"],
            ganador=local["nombre"] if resultado["ganador"] == partido["a"] else visitante["nombre"])
        c.paso(0.8, tr("el resultado final"), lambda: (
            c.son("silbato_arbitro", vol=0.8),
            c.decir(final),
        ))
        c.final = final
        p.app.abrir(c)
