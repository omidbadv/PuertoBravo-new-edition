"""Deportes náuticos competitivos: carreras de lanchas y remo deportivo.

El progreso del jugador es individual y se guarda aparte de la navegación recreativa,
la pesca y el surf. Los clubes, campeones y rivales son ficticios. Las pruebas se
pueden jugar sin poseer una embarcación y se narran por texto y sonido.
"""
import random

from . import contenido
from .ciudad_viva import Escena
from .i18n import tr
from .menus import Menu, Opcion
from .remo import Remo
from .subsistemas import Subsistema, registrar


DISCIPLINAS = {
    "motonautica": {
        "nombre": tr("Carreras de lanchas"),
        "unidad": tr("puntos de pilotaje"),
        "acciones": (
            ("salida", tr("Salida y aceleración progresiva"), 73, 2, tr("Acelera con suavidad para salir con estabilidad.")),
            ("boya", tr("Giro alrededor de la boya"), 58, 3, tr("Reduce a tiempo y toma la boya sin abrir demasiado la curva.")),
            ("ola", tr("Lectura de las olas"), 69, 2, tr("Ajusta el rumbo antes de cruzar la estela de otra lancha.")),
            ("rumbo", tr("Rumbo por el canal"), 78, 1, tr("Mantén una línea limpia entre las balizas.")),
            ("sprint", tr("Sprint de llegada"), 50, 3, tr("Reserva potencia y acelera al salir de la última curva.")),
        ),
        "niveles": ("Novato", "Piloto local", "Competidor", "Piloto experto", "Profesional", "Campeón"),
        "campeon": {
            "nombre": tr("Valeria Costa"),
            "procedencia": tr("Puerto Bravo"),
            "logro": tr("Campeona del Gran Premio de la Bahía; tres temporadas consecutivas."),
            "estilo": tr("Trazadas limpias, lectura del oleaje y aceleración progresiva."),
            "retadores": (tr("Izan Ferrer"), tr("Mara Vidal"), tr("Tomás Leal"), tr("Nora Sanz")),
        },
        "sede": "pb_circuito_motonautico",
        "dia": 2,
        "hora": 18 * 60,
        "duracion": 85,
        "inscripcion": 32,
        "entrada": 12,
        "sonido": "motor_lancha",
    },
    "remo": {
        "nombre": tr("Remo deportivo"),
        "unidad": tr("puntos de técnica y ritmo"),
        "acciones": (
            ("entrada", tr("Entrada de la pala"), 78, 1, tr("Introduce la pala con precisión y sin frenar la embarcación.")),
            ("impulso", tr("Impulso de piernas y tronco"), 70, 2, tr("Coordina la fuerza de las piernas con el movimiento del tronco.")),
            ("ritmo", tr("Ritmo de paladas"), 82, 1, tr("Conserva un ritmo constante y acompasa la tripulación.")),
            ("direccion", tr("Corrección de rumbo"), 66, 2, tr("Ajusta la dirección sin romper la cadencia.")),
            ("sprint", tr("Sprint final"), 54, 3, tr("Aumenta la frecuencia sin perder la técnica.")),
        ),
        "niveles": ("Iniciación", "Remero de club", "Competidor", "Avanzado", "Élite", "Campeón"),
        "campeon": {
            "nombre": tr("Iker Salvatierra"),
            "procedencia": tr("San Lucero"),
            "logro": tr("Campeón de la Regata de la Costa; vencedor en skiff y doble scull."),
            "estilo": tr("Cadencia constante, salida potente y gran resistencia."),
            "retadores": (tr("Alma Ríos"), tr("Pau Navarro"), tr("Inés Beltrán"), tr("Dani Soler")),
        },
        "sede": "pb_club_remo",
        "dia": 5,
        "hora": 19 * 60,
        "duracion": 90,
        "inscripcion": 24,
        "entrada": 10,
        "sonido": "agua_limpia",
    },
}

SEDE_EN_DISCIPLINA = {
    "pb_circuito_motonautico": "motonautica",
    "pb_club_remo": "remo",
}
INTERVALO = 7


def _limitar(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


def _hora(minutos):
    return f"{int(minutos) // 60:02d}:{int(minutos) % 60:02d}"


@registrar
class DeportesNauticos(Subsistema):
    """Práctica, carreras, regatas y palmarés náutico individual."""

    nombre = "deportes_nauticos"

    def __init__(self, p):
        super().__init__(p)
        self._actividad = None
        self._menu_actividad = None
        self.remo = Remo(self)

    def activo(self):
        try:
            encendido = self.p.cfg["deportes"]
        except (KeyError, TypeError, AttributeError):
            encendido = True
        return encendido is not False and contenido.permite(self.p, "deportes")

    def conectar(self, eventos):
        return None

    def progreso(self, disciplina):
        datos = getattr(self.j.deportes, "progreso_nautico", None)
        if not isinstance(datos, dict):
            datos = {}
            self.j.deportes.progreso_nautico = datos
        ficha = datos.get(disciplina)
        if not isinstance(ficha, dict):
            ficha = {}
            datos[disciplina] = ficha
        for clave, valor in {
            "xp": 0, "nivel": 1, "puntos": 0, "mejor_sesion": 0,
            "sesiones": 0, "aciertos": 0, "intentos": 0,
        }.items():
            ficha.setdefault(clave, valor)
        return ficha

    def palmares(self, disciplina):
        datos = getattr(self.j.deportes, "palmares_nautico", None)
        if not isinstance(datos, dict):
            datos = {}
            self.j.deportes.palmares_nautico = datos
        ficha = datos.get(disciplina)
        if not isinstance(ficha, dict):
            ficha = {}
            datos[disciplina] = ficha
        for clave, valor in {
            "participaciones": 0, "victorias": 0, "derrotas": 0,
            "campeon": False, "titulos": 0, "defensas": 0, "mejor_marca": 0,
        }.items():
            ficha.setdefault(clave, valor)
        return ficha

    def grado(self, disciplina):
        xp = int(self.progreso(disciplina)["xp"])
        niveles = DISCIPLINAS[disciplina]["niveles"]
        paso = max(1, 150 // max(1, len(niveles) - 1))
        return niveles[min(len(niveles) - 1, xp // paso)]

    def ficha_personal(self, disciplina):
        if disciplina not in DISCIPLINAS:
            return tr("No existe una ficha para esa disciplina.")
        f = self.progreso(disciplina)
        p = self.palmares(disciplina)
        return tr("Tu ficha de {nombre}: {grado}; {xp} de experiencia, {puntos} puntos, "
                  "{sesiones} entrenamientos y mejor sesión {mejor}. En competiciones: "
                  "{victorias} victorias, {derrotas} derrotas, {titulos} títulos y "
                  "{defensas} defensas. Mejor marca: {marca}.").format(
            nombre=DISCIPLINAS[disciplina]["nombre"], grado=self.grado(disciplina),
            xp=f["xp"], puntos=f["puntos"], sesiones=f["sesiones"],
            mejor=f["mejor_sesion"], victorias=p["victorias"], derrotas=p["derrotas"],
            titulos=p["titulos"], defensas=p["defensas"], marca=p["mejor_marca"])

    def perfiles_campeones(self):
        lineas = [tr("Campeones y retadores de los deportes náuticos de Puerto Bravo:")]
        for ident, datos in DISCIPLINAS.items():
            c = datos["campeon"]
            vigente = tr("Tú") if self.palmares(ident)["campeon"] else c["nombre"]
            lineas.append(tr("{deporte}: campeón vigente, {vigente}. Campeón de origen: {nombre}, de {procedencia}. "
                             "{logro} Estilo: {estilo} Retadores: {retadores}.").format(
                deporte=datos["nombre"], vigente=vigente, nombre=c["nombre"],
                procedencia=c["procedencia"], logro=c["logro"], estilo=c["estilo"],
                retadores=", ".join(c["retadores"])))
        lineas.append(tr("Todos los campeones y rivales son personajes ficticios de Puerto Bravo."))
        return "\n".join(lineas)

    def nombre_rival(self, disciplina):
        p = self.palmares(disciplina)
        retadores = DISCIPLINAS[disciplina]["campeon"]["retadores"]
        if p["campeon"]:
            return retadores[(int(p["defensas"]) + int(p["victorias"])) % len(retadores)]
        return DISCIPLINAS[disciplina]["campeon"]["nombre"]

    def proximo_evento(self, disciplina):
        if disciplina == "remo":
            return self.remo.proximo_evento()
        datos = DISCIPLINAS[disciplina]
        hoy = max(1, int(self.p.dia))
        inicio = datos["dia"]
        if hoy <= inicio:
            dia = inicio
        else:
            rondas = (hoy - inicio + INTERVALO - 1) // INTERVALO
            dia = inicio + rondas * INTERVALO
        if dia == hoy and self.p.reloj > datos["hora"] + datos["duracion"]:
            dia += INTERVALO
        return {"dia": dia, "hora": datos["hora"], "sede": datos["sede"],
                "rival": self.nombre_rival(disciplina)}

    def menu_lugar(self, p, l):
        if not self.activo():
            self.p.app.decir(tr("El centro náutico está cerrado."), True)
            return
        titulo = tr("{nombre}. Instalación de entrenamiento y competición náutica.").format(nombre=l.nombre)
        self.p.app.abrir(Menu(self.p.app, titulo, [
            Opcion(l.desc or l.nombre,
                   ayuda=tr("Recinto accesible con entrenamiento individual, carreras, regatas y pruebas narradas por sonido.")),
        ]))

    def opciones_lugar(self, l):
        if l is None or not self.activo():
            return []
        disciplina = SEDE_EN_DISCIPLINA.get(getattr(l, "id", ""))
        if disciplina == "remo":
            return self.remo.opciones_lugar(l)
        if disciplina is None:
            return []
        datos = DISCIPLINAS[disciplina]
        nombre = datos["nombre"]
        ops = [
            Opcion(tr("Entrenamiento individual: {nombre}").format(nombre=nombre),
                   lambda d=disciplina: self.entrenar(d),
                   ayuda=tr("Practicas cinco fases por tu cuenta. Tu progreso y tus marcas se guardan aparte de las competiciones.")),
            Opcion(tr("Consultar tu ficha: {nombre}").format(nombre=nombre),
                   lambda d=disciplina: self.p.app.decir(self.ficha_personal(d), True),
                   ayuda=tr("Muestra tus niveles, sesiones, marcas, victorias y títulos personales.")),
            Opcion(tr("Conocer al campeón y sus retadores: {nombre}").format(nombre=nombre),
                   lambda: self.p.app.decir(self.perfiles_campeones(), True),
                   ayuda=tr("Consulta perfiles y rivales ficticios del circuito náutico.")),
        ]
        evento = self.proximo_evento(disciplina)
        if evento["dia"] == self.p.dia and datos["hora"] - 90 <= self.p.reloj <= evento["hora"] + datos["duracion"]:
            ops.append(Opcion(
                tr("Competir hoy: {nombre} contra {rival}").format(nombre=nombre, rival=evento["rival"]),
                lambda d=disciplina: self.competir(d),
                ayuda=tr("Participa en una carrera de lanchas o una regata deportiva; el resultado queda en tu palmarés.")))
            ops.append(Opcion(
                tr("Ver la prueba de {nombre}").format(nombre=nombre),
                lambda d=disciplina: self.ver_competicion(d),
                ayuda=tr("Asiste como espectador a una prueba narrada con ambiente, fases y resultado.")))
        else:
            ops.append(Opcion(
                tr("Próxima competición de {nombre}: día {dia}, {hora}").format(
                    nombre=nombre, dia=evento["dia"], hora=_hora(evento["hora"])),
                lambda d=disciplina: self.p.app.decir(self.calendario(d), True),
                ayuda=tr("Consulta la fecha y el rival de la siguiente competición.")))
        if ops:
            from . import progresion_deportiva
            ops.append(progresion_deportiva.opcion_resumen(self.p))
        return ops

    def calendario(self, disciplina=None):
        if disciplina == "remo":
            return self.remo.calendario()
        ids = (disciplina,) if disciplina == "motonautica" else ("motonautica",)
        lineas = [tr("Calendario de competiciones náuticas:")]
        for ident in ids:
            evento = self.proximo_evento(ident)
            lineas.append(tr("{nombre}: día {dia}, {hora}; rival anunciado: {rival}.").format(
                nombre=DISCIPLINAS[ident]["nombre"], dia=evento["dia"],
                hora=_hora(evento["hora"]), rival=evento["rival"]))
        if disciplina is None:
            lineas.append(self.remo.calendario())
        return "\n".join(lineas)

    def entrenar(self, disciplina):
        if disciplina == "remo":
            self.remo.menu_entrenar()
            return
        if not self.activo() or disciplina not in DISCIPLINAS:
            self.p.app.decir(tr("Ese entrenamiento náutico no está disponible."), True)
            return
        if self._actividad is not None:
            self.p.app.decir(tr("Ya tienes una actividad náutica en marcha."), True)
            return
        ficha = self.progreso(disciplina)
        semilla = getattr(self.j, "semilla", 0)
        self._actividad = {
            "modo": "entrenamiento", "disciplina": disciplina, "turno": 0,
            "total": 5, "puntos": 0, "aciertos": 0, "xp": 0,
            "rng": random.Random(f"{semilla}:nautico:entreno:{self.p.dia}:{disciplina}:{ficha['sesiones']}"),
        }
        self._mostrar_fase()

    def competir(self, disciplina):
        if disciplina == "remo":
            self.remo.menu_competir()
            return
        if not self.activo() or disciplina not in DISCIPLINAS:
            return
        if self._actividad is not None:
            self.p.app.decir(tr("Ya tienes una actividad náutica en marcha."), True)
            return
        datos = DISCIPLINAS[disciplina]
        evento = self.proximo_evento(disciplina)
        if evento["dia"] != self.p.dia or self.p.reloj > datos["hora"] + datos["duracion"]:
            self.p.app.decir(tr("La próxima competición es el día {dia}, a las {hora}.").format(
                dia=evento["dia"], hora=_hora(datos["hora"])), True)
            return
        if self.p.reloj < datos["hora"] - 90:
            self.p.app.decir(tr("La inscripción abre a las {hora}.").format(hora=_hora(datos["hora"])), True)
            return
        if not self.p.pagar(datos["inscripcion"]):
            return
        if self.p.reloj < datos["hora"]:
            self.p.son("pasan_horas", cat="interfaz")
            self.p.pasar_horas((datos["hora"] - self.p.reloj) / 60.0)
        semilla = getattr(self.j, "semilla", 0)
        record = self.palmares(disciplina)
        self._actividad = {
            "modo": "competicion", "disciplina": disciplina, "turno": 0,
            "total": 5, "puntos": 0, "aciertos": 0, "xp": 0,
            "rival": self.nombre_rival(disciplina), "defendiendo": bool(record["campeon"]),
            "rng": random.Random(f"{semilla}:nautico:carrera:{self.p.dia}:{disciplina}:{record['participaciones']}"),
        }
        self._mostrar_fase()

    def _mostrar_fase(self):
        a = self._actividad
        if a is None:
            return
        datos = DISCIPLINAS[a["disciplina"]]
        ops = [Opcion(nombre, lambda k=ident: self._resolver_fase(k), ayuda=ayuda)
               for ident, nombre, base, puntos, ayuda in datos["acciones"]]
        if a["modo"] == "entrenamiento":
            ops.append(Opcion(tr("Cancelar sesión"), self.cancelar,
                              ayuda=tr("La sesión incompleta no guarda puntos ni experiencia.")))
        if a["modo"] == "competicion":
            titulo = tr("{nombre} contra {rival}: fase {n} de {total}").format(
                nombre=datos["nombre"], rival=a["rival"], n=a["turno"] + 1, total=a["total"])
        else:
            titulo = tr("{nombre}: fase {n} de {total}").format(
                nombre=datos["nombre"], n=a["turno"] + 1, total=a["total"])
        m = Menu(self.p.app, titulo, ops, escapable=False)
        self._menu_actividad = m
        self.p.app.abrir(m)

    def cancelar(self):
        m = self._menu_actividad
        if m is not None and m in self.p.app.pila:
            self.p.app.cerrar(m)
        self._menu_actividad = None
        self._actividad = None
        self.p.app.decir(tr("Has cancelado el entrenamiento. No se guarda ningún resultado."), True)

    def _resolver_fase(self, ident):
        a = self._actividad
        if a is None:
            return
        datos = DISCIPLINAS[a["disciplina"]]
        accion = next((x for x in datos["acciones"] if x[0] == ident), None)
        if accion is None:
            return
        m = self._menu_actividad
        if m is not None and m in self.p.app.pila:
            self.p.app.cerrar(m)
        self._menu_actividad = None
        _, nombre, base, puntos, ayuda = accion
        nivel = int(self.progreso(a["disciplina"])["nivel"])
        try:
            resistencia = float(self.p.nivel("resistencia"))
        except (TypeError, ValueError, AttributeError):
            resistencia = 1.0
        from . import progresion_deportiva
        probabilidad = _limitar(base + (nivel - 1) * 1.7 + _limitar(resistencia, 0, 10) * 0.5
                                + progresion_deportiva.bono(self.p, a["disciplina"]), 15, 98)
        acierta = a["rng"].random() * 100 < probabilidad
        ganados = puntos if acierta else 0
        a["turno"] += 1
        a["puntos"] += ganados
        a["aciertos"] += int(acierta)
        a["xp"] += 8 + ganados * 3 if acierta else 4
        self.p.son(datos["sonido"] if acierta else "agua_limpia", cat="interfaz", vol=0.25)
        estado = tr("Fase correcta: {nombre}. Obtienes {puntos} {unidad}.").format(
            nombre=nombre, puntos=ganados, unidad=datos["unidad"]) if acierta else tr(
                "La maniobra no puntúa esta vez: {nombre}. La práctica mejora tu control.").format(nombre=nombre)
        self.p.app.decir(estado, True)
        if a["turno"] >= a["total"]:
            if a["modo"] == "entrenamiento":
                self._terminar_entrenamiento()
            else:
                self._terminar_competicion()
        else:
            self._mostrar_fase()

    def _terminar_entrenamiento(self):
        a = self._actividad
        if a is None:
            return
        d = a["disciplina"]
        f = self.progreso(d)
        f["xp"] += int(a["xp"])
        f["nivel"] = min(20, 1 + f["xp"] // 120)
        f["puntos"] += int(a["puntos"])
        f["mejor_sesion"] = max(f["mejor_sesion"], int(a["puntos"]))
        f["sesiones"] += 1
        f["aciertos"] += int(a["aciertos"])
        f["intentos"] += int(a["turno"])
        from . import progresion_deportiva
        atributo = progresion_deportiva.DISCIPLINAS[d][1]
        mejoras = {atributo: 1.5}
        mejoras["tecnica"] = mejoras.get("tecnica", 0.0) + 1.0
        progresion_deportiva.registrar_actividad(
            self.p, d, "entrenamiento", puntos=a["puntos"], xp=a["xp"], mejoras=mejoras)
        resumen = tr("Entrenamiento completado de {nombre}: {puntos} {unidad}, {aciertos} aciertos de {intentos}. "
                     "Experiencia ganada: {xp}. Nivel {nivel}; categoría actual: {grado}.").format(
            nombre=DISCIPLINAS[d]["nombre"], puntos=a["puntos"], unidad=DISCIPLINAS[d]["unidad"],
            aciertos=a["aciertos"], intentos=a["turno"], xp=a["xp"], nivel=f["nivel"], grado=self.grado(d))
        self._actividad = None
        self._menu_actividad = None
        self.p.cambiar_animo(2)
        self.p.pasar_horas(1.0)
        self.p.app.decir(resumen, True)

    def _terminar_competicion(self):
        a = self._actividad
        if a is None:
            return
        d = a["disciplina"]
        datos = DISCIPLINAS[d]
        f = self.progreso(d)
        record = self.palmares(d)
        from . import progresion_deportiva
        marca_rival = a["rng"].randint(8, 15)
        a["puntos"] += int(round(progresion_deportiva.bono(self.p, d) * 0.15))
        gana = int(a["puntos"]) >= marca_rival
        record["participaciones"] += 1
        record["mejor_marca"] = max(record["mejor_marca"], int(a["puntos"]))
        f["xp"] += 18 + int(a["puntos"]) * 4
        f["nivel"] = min(20, 1 + f["xp"] // 120)
        f["puntos"] += int(a["puntos"])
        if gana:
            record["victorias"] += 1
            if a["defendiendo"]:
                record["defensas"] += 1
            else:
                record["titulos"] += 1
            record["campeon"] = True
            resultado = tr("¡Victoria! Superas a {rival} con {puntos} puntos frente a {marca}.").format(
                rival=a["rival"], puntos=a["puntos"], marca=marca_rival)
            if not a["defendiendo"]:
                resultado += " " + tr("Te proclamas campeón o campeona del circuito de {nombre}.").format(nombre=datos["nombre"])
            else:
                resultado += " " + tr("Has defendido tu título.")
        else:
            record["derrotas"] += 1
            if a["defendiendo"]:
                record["campeon"] = False
                resultado = tr("Pierdes la defensa del título ante {rival}. Podrás intentar recuperarlo en la próxima prueba.").format(rival=a["rival"])
            else:
                resultado = tr("{rival} gana la prueba. Tus puntos y tu experiencia quedan registrados.").format(rival=a["rival"])
        resumen = tr("{resultado} Tu marca: {puntos}; marca rival: {rival}. Aciertos: {aciertos} de {intentos}. "
                     "Experiencia ganada: {xp}.").format(
            resultado=resultado, puntos=a["puntos"], rival=marca_rival,
            aciertos=a["aciertos"], intentos=a["turno"], xp=18 + int(a["puntos"]) * 4)
        self._actividad = None
        self._menu_actividad = None
        progresion_deportiva.registrar_actividad(
            self.p, d, "competicion", resultado="gana" if gana else "pierde",
            puntos=a["puntos"], xp=18 + int(a["puntos"]) * 2,
            titulo=bool(gana and not a["defendiendo"]),
            mejoras={progresion_deportiva.DISCIPLINAS[d][1]: 1.5, "tecnica": 1.0, "resistencia": 0.5})
        self.p.cambiar_animo(2 if gana else -1)
        self.p.pasar_horas(1.5)
        self.p.app.decir(resumen, True)

    def ver_competicion(self, disciplina):
        if disciplina == "remo":
            self.remo.menu_espectador()
            return
        if not self.activo() or disciplina not in DISCIPLINAS:
            return
        datos = DISCIPLINAS[disciplina]
        evento = self.proximo_evento(disciplina)
        if evento["dia"] != self.p.dia or self.p.reloj > datos["hora"] + datos["duracion"]:
            self.p.app.decir(tr("La próxima competición es el día {dia}, a las {hora}.").format(
                dia=evento["dia"], hora=_hora(datos["hora"])), True)
            return
        if self.p.reloj < datos["hora"] - 90:
            self.p.app.decir(tr("La zona de espectadores abre a las {hora}.").format(hora=_hora(datos["hora"])), True)
            return
        if not self.p.pagar(datos["entrada"]):
            return
        if self.p.reloj < datos["hora"]:
            self.p.son("pasan_horas", cat="interfaz")
            self.p.pasar_horas((datos["hora"] - self.p.reloj) / 60.0)
        self._escena_competicion(disciplina)

    def _escena_competicion(self, disciplina):
        datos = DISCIPLINAS[disciplina]
        record = self.palmares(disciplina)
        if record["campeon"]:
            vigente = tr("Tú")
            rival = self.nombre_rival(disciplina)
        else:
            vigente = datos["campeon"]["nombre"]
            rival = datos["campeon"]["retadores"][0]
        titulo = tr("{nombre}: {campeon} contra {rival}").format(
            nombre=datos["nombre"], campeon=vigente, rival=rival)
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}:{self.p.dia}:{disciplina}:grada")
        fases = []
        for n in range(1, 4):
            accion = rng.choice(datos["acciones"])[1]
            puntos = rng.randint(1, 4)
            fases.append(tr("Fase {n}: {accion}. La marca provisional suma {puntos} puntos.").format(
                n=n, accion=accion, puntos=puntos))
        ganador = vigente if rng.random() < 0.55 else rival
        duracion = datos["duracion"]

        def acabar():
            self.p.pasar_horas(duracion / 60.0)

        c = Escena(self.p, titulo, al_acabar=acabar)
        c.al_salir = lambda: (
            self.p.pasar_horas(duracion / 60.0 * max(0.1, c.hechos / max(1, c.total))),
            setattr(c, "final", tr("Te marchas antes del anuncio final. La prueba continúa sin ti.")),
        )
        c.bucle("amb_mar", 0.3)
        c.paso(0.8, tr("la presentación de los participantes"), lambda: (
            c.son("megafonia_estadio", vol=0.45),
            c.decir(tr("Los competidores se preparan en la línea de salida. El público espera el inicio de {nombre}.").format(nombre=datos["nombre"])),
        ))
        for n, texto in enumerate(fases, 1):
            c.paso(1.0, tr("la fase {n}").format(n=n),
                   lambda texto=texto: (c.son(datos["sonido"], vol=0.5), c.decir(texto)))
        c.paso(0.8, tr("la llegada"), lambda: (
            c.son("marcador_enviar", vol=0.5),
            c.decir(tr("Resultado de la prueba: gana {ganador}.").format(ganador=ganador)),
        ))
        return self.p.app.abrir(c)
