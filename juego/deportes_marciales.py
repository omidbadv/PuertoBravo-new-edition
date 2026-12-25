"""Lucha libre profesional y artes marciales regladas (Puerto Bravo).

Este módulo añade únicamente disciplinas ausentes del juego:
- lucha libre profesional (espectáculo deportivo, no combate real);
- judo;
- taekwondo;
- karate deportivo;
- jiu-jitsu brasileño;
- kickboxing;
- muay thai (también conocido como Thai boxing);
- kung-fu deportivo.

Boxeo y MMA ya existen en el gimnasio y no se duplican aquí.
Los campeones son personajes ficticios del mundo del juego.
El progreso individual y los títulos personales se guardan por separado
de las ligas y de los combates de boxeo/MMA.
"""
import random

from . import contenido
from .ciudad_viva import Escena
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar


DISCIPLINAS = {
    "lucha_libre": {
        "nombre": tr("Lucha libre profesional"),
        "categoria": tr("Espectáculo deportivo"),
        "unidad": tr("valoración del público"),
        "acciones": (
            ("entrada", tr("Entrada al cuadrilátero"), 83, 2, tr("Construye una entrada memorable y conecta con el público.")),
            ("promo", tr("Presentación y micrófono"), 76, 2, tr("Cuenta la historia del combate y provoca una reacción de la grada.")),
            ("llaves", tr("Secuencia técnica de llaves"), 68, 3, tr("Coordina una secuencia ensayada con tu rival.")),
            ("acrobacia", tr("Movimiento aéreo espectacular"), 47, 4, tr("Una maniobra vistosa y arriesgada dentro del espectáculo.")),
            ("final", tr("Remate escénico"), 54, 4, tr("Cierra la historia del combate con un final claro y seguro.")),
        ),
        "niveles": ("Debutante", "Promesa", "Especialista", "Estrella", "Estelar", "Leyenda"),
    },
    "judo": {
        "nombre": tr("Judo"),
        "categoria": tr("Arte marcial reglado"),
        "unidad": tr("puntos técnicos"),
        "acciones": (
            ("agarre", tr("Preparación del agarre"), 82, 1, tr("Busca una posición equilibrada y controlada.")),
            ("desequilibrio", tr("Desequilibrio técnico"), 69, 2, tr("Lee el movimiento del rival y aprovecha su desplazamiento.")),
            ("proyeccion", tr("Proyección reglamentaria"), 54, 3, tr("Ejecuta una acción puntuable dentro de las reglas.")),
            ("control", tr("Control en suelo"), 64, 2, tr("Mantén una posición estable y demuestra control.")),
            ("transicion", tr("Transición y continuidad"), 73, 2, tr("Enlaza las fases del combate sin perder la posición.")),
        ),
        "niveles": ("Cinturón blanco", "Cinturón amarillo", "Cinturón naranja", "Cinturón verde", "Cinturón azul", "Cinturón marrón", "Cinturón negro"),
    },
    "taekwondo": {
        "nombre": tr("Taekwondo"),
        "categoria": tr("Arte marcial reglado"),
        "unidad": tr("puntos técnicos"),
        "acciones": (
            ("guardia", tr("Guardia y desplazamiento"), 83, 1, tr("Administra la distancia y conserva el equilibrio.")),
            ("objetivo", tr("Acción controlada al peto"), 72, 2, tr("Busca una acción válida sobre una zona puntuable.")),
            ("contra", tr("Contraataque puntuable"), 65, 2, tr("Responde a la iniciativa del rival dentro del reglamento.")),
            ("giro", tr("Técnica de giro"), 48, 3, tr("Una acción avanzada que exige coordinación y control.")),
            ("defensa", tr("Defensa y salida"), 78, 1, tr("Evita una acción y recupera una posición favorable.")),
        ),
        "niveles": ("Cinturón blanco", "Cinturón amarillo", "Cinturón verde", "Cinturón azul", "Cinturón rojo", "Cinturón negro"),
    },
    "karate": {
        "nombre": tr("Karate deportivo"),
        "categoria": tr("Arte marcial reglado"),
        "unidad": tr("puntos técnicos"),
        "acciones": (
            ("kata", tr("Kata"), 78, 2, tr("Precisión, ritmo y control en una secuencia técnica.")),
            ("distancia", tr("Control de distancia"), 80, 1, tr("Lee la distancia y conserva una posición segura.")),
            ("punto", tr("Acción puntuable controlada"), 66, 2, tr("Una acción precisa y válida según el reglamento.")),
            ("defensa", tr("Defensa y respuesta"), 70, 2, tr("Neutraliza la iniciativa y responde con control.")),
            ("equilibrio", tr("Equilibrio y técnica"), 84, 1, tr("Demuestra postura, coordinación y dominio técnico.")),
        ),
        "niveles": ("Cinturón blanco", "Cinturón amarillo", "Cinturón naranja", "Cinturón verde", "Cinturón azul", "Cinturón marrón", "Cinturón negro"),
    },
    "jiu_jitsu": {
        "nombre": tr("Jiu-jitsu brasileño"),
        "categoria": tr("Arte marcial reglado"),
        "unidad": tr("puntos técnicos"),
        "acciones": (
            ("posicion", tr("Control de posición"), 79, 1, tr("Mantén una posición estable y mejora tu control.")),
            ("guardia", tr("Trabajo de guardia"), 73, 2, tr("Usa el movimiento y la colocación para crear oportunidades.")),
            ("barrido", tr("Barrido puntuable"), 61, 2, tr("Cambia la posición de forma reglamentaria.")),
            ("pase", tr("Pase de guardia"), 56, 3, tr("Supera una fase de control y mejora tu posición.")),
            ("ventaja", tr("Ventaja técnica"), 67, 2, tr("Consigue una posición favorable y administra el tiempo.")),
        ),
        "niveles": ("Faixa branca", "Faixa azul", "Faixa roxa", "Faixa marrom", "Faixa preta"),
    },
    "kickboxing": {
        "nombre": tr("Kickboxing"),
        "categoria": tr("Deporte de combate reglado"),
        "unidad": tr("puntos técnicos"),
        "acciones": (
            ("guardia", tr("Guardia y control de distancia"), 82, 1, tr("Conserva una guardia estable y mide la distancia.")),
            ("combinacion", tr("Combinación de puños"), 74, 2, tr("Enlaza golpes reglamentarios con equilibrio.")),
            ("patada", tr("Patada circular controlada"), 62, 2, tr("Gira la cadera y controla la técnica.")),
            ("esquiva", tr("Esquiva y contraataque"), 68, 2, tr("Sal de la línea de ataque y recupera la posición.")),
            ("desplazamiento", tr("Desplazamiento y salida"), 78, 1, tr("Muévete sin cruzar los pies ni perder la postura.")),
        ),
        "niveles": ("Principiante", "Intermedio", "Avanzado", "Competidor", "Experto", "Maestro"),
    },
    "muay_thai": {
        "nombre": tr("Muay thai / Thai boxing (boxeo tailandés)"),
        "categoria": tr("Deporte de combate reglado"),
        "unidad": tr("puntos técnicos"),
        "acciones": (
            ("guardia", tr("Guardia y pasos de Muay Thai"), 80, 1, tr("Mantén la postura y administra la distancia.")),
            ("patada", tr("Patada media controlada"), 65, 2, tr("Coordina el giro de cadera y el regreso a la guardia.")),
            ("rodilla", tr("Técnica de rodilla al saco"), 58, 2, tr("Practica la mecánica sobre el saco, sin contacto con otra persona.")),
            ("codo", tr("Trayectoria técnica de codo al pao"), 55, 2, tr("Trabaja la trayectoria con protecciones y supervisión.")),
            ("clinche", tr("Equilibrio y control de clinch"), 61, 3, tr("Entrena la postura y el control deportivo con un compañero.")),
        ),
        "niveles": ("Principiante", "Intermedio", "Avanzado", "Competidor", "Experto", "Kru"),
    },
    "kung_fu": {
        "nombre": tr("Kung-fu deportivo"),
        "categoria": tr("Arte marcial tradicional y deportivo"),
        "unidad": tr("puntos técnicos"),
        "acciones": (
            ("forma", tr("Forma tradicional"), 77, 2, tr("Coordina las posiciones y la secuencia de movimientos.")),
            ("postura", tr("Posturas y equilibrio"), 84, 1, tr("Mantén la estabilidad y la alineación del cuerpo.")),
            ("bloqueo", tr("Bloqueos técnicos"), 75, 1, tr("Practica defensas controladas y precisas.")),
            ("sanda", tr("Desplazamiento de sanda"), 62, 2, tr("Trabaja el movimiento deportivo y la distancia.")),
            ("coordinacion", tr("Coordinación y velocidad"), 68, 2, tr("Enlaza movimientos con ritmo y control.")),
        ),
        "niveles": ("Alumno", "Principiante", "Intermedio", "Avanzado", "Instructor", "Maestro"),
    },
}

CAMPEONES = {
    "lucha_libre": {
        "nombre": tr("El Huracán de la Bahía"),
        "identidad": tr("Mateo Cruz"),
        "procedencia": tr("Puerto Bravo"),
        "logro": tr("Campeón absoluto de Lucha Estelar; tres temporadas en la cima."),
        "estilo": tr("Entradas espectaculares, dominio del ritmo y finales dramáticos."),
        "frase": tr("«¡Que se oiga hasta el faro!»"),
        "retadores": (tr("La Sombra Carmesí"), tr("Toro del Puerto"), tr("Relámpago Norte"), tr("Reina Fénix")),
    },
    "judo": {
        "nombre": tr("Nadia Soler"),
        "identidad": tr("Nadia Soler"),
        "procedencia": tr("San Lucero"),
        "logro": tr("Campeona de la Copa Tatami del Norte; cinco finales consecutivas."),
        "estilo": tr("Equilibrio, lectura del rival y puntuación técnica."),
        "frase": tr("«La paciencia también gana combates.»"),
        "retadores": (tr("Bruno Leal"), tr("Inés Valcárcel"), tr("Tomás Roca"), tr("Vera Montes")),
    },
    "taekwondo": {
        "nombre": tr("Álex Navarro"),
        "identidad": tr("Álex Navarro"),
        "procedencia": tr("Puerto Bravo"),
        "logro": tr("Campeón de la Copa Costa Dorada; especialista en combates por puntos."),
        "estilo": tr("Desplazamiento, precisión y acciones rápidas controladas."),
        "frase": tr("«Primero la distancia; después, el punto.»"),
        "retadores": (tr("Lara Vidal"), tr("Héctor Marín"), tr("Sofía Beltrán"), tr("Dani Ferrer")),
    },
    "karate": {
        "nombre": tr("Mara Belmonte"),
        "identidad": tr("Mara Belmonte"),
        "procedencia": tr("Monteferro"),
        "logro": tr("Campeona del Open de San Telmo; doble ganadora de kata y kumite."),
        "estilo": tr("Técnica limpia, ritmo y control de distancia."),
        "frase": tr("«La técnica se demuestra con control.»"),
        "retadores": (tr("Iván Paredes"), tr("Clara Ríos"), tr("Nico Salvatierra"), tr("Elena Costa")),
    },
    "jiu_jitsu": {
        "nombre": tr("Iker Sato"),
        "identidad": tr("Iker Sato"),
        "procedencia": tr("San Lucero"),
        "logro": tr("Campeón de la Liga del Tatami; cuatro defensas de título."),
        "estilo": tr("Control posicional, transiciones y paciencia táctica."),
        "frase": tr("«Cada posición cuenta.»"),
        "retadores": (tr("Rafa Cid"), tr("Noa Benítez"), tr("Leo Vidal"), tr("Mina Torres")),
    },
    "kickboxing": {
        "nombre": tr("Sofía Roldán"),
        "identidad": tr("Sofía Roldán"),
        "procedencia": tr("Puerto Bravo"),
        "logro": tr("Campeona de la Copa K-1 del Puerto; seis defensas de título."),
        "estilo": tr("Distancia, combinaciones precisas y desplazamiento constante."),
        "frase": tr("«La técnica abre el camino.»"),
        "retadores": (tr("Damián Cruz"), tr("Eva Salvatierra"), tr("Nico Ferrán"), tr("Lara Montes")),
    },
    "muay_thai": {
        "nombre": tr("Krit Sutham"),
        "identidad": tr("Krit Sutham"),
        "procedencia": tr("Bangkok, residente en Puerto Bravo"),
        "logro": tr("Campeón del Circuito de los Ocho Miembros; cuatro defensas consecutivas."),
        "estilo": tr("Ritmo, equilibrio, trabajo de clinch y control técnico."),
        "frase": tr("«Respeto, paciencia y precisión.»"),
        "retadores": (tr("Pim Araya"), tr("Mateo Ríos"), tr("Niran Costa"), tr("Lucía Pons")),
    },
    "kung_fu": {
        "nombre": tr("Mei Lin Duarte"),
        "identidad": tr("Mei Lin Duarte"),
        "procedencia": tr("Monteferro"),
        "logro": tr("Campeona del Festival de Artes del Dragón; vencedora en formas y sanda."),
        "estilo": tr("Formas tradicionales, equilibrio y técnica deportiva controlada."),
        "frase": tr("«La constancia pule cada movimiento.»"),
        "retadores": (tr("Dario Wen"), tr("Aina Soler"), tr("Bruno Tan"), tr("Carla Xu")),
    },
}

SEDE = "pb_centro_combate"
HORA_EVENTO = 20 * 60
DURACION_EVENTO = 95
ENTRADA = 22
INSCRIPCION = 35
INTERVALO = 7
DIA_INICIAL = {
    "lucha_libre": 3,
    "judo": 4,
    "taekwondo": 5,
    "karate": 6,
    "jiu_jitsu": 7,
    "kickboxing": 1,
    "muay_thai": 2,
    "kung_fu": 3,
}


def _limitar(v, minimo, maximo):
    return max(minimo, min(maximo, v))


def _hora(minutos):
    return f"{int(minutos) // 60:02d}:{int(minutos) % 60:02d}"


@registrar
class DeportesMarciales(Subsistema):
    """Entrenamiento individual, campeonatos ficticios y lucha libre de espectáculo."""

    nombre = "deportes_marciales"

    def __init__(self, p):
        super().__init__(p)
        self._sesion = None
        self._menu_sesion = None
        self._combate = None
        self._menu_combate = None

    def activo(self):
        try:
            encendido = self.p.cfg["deportes"]
        except (KeyError, TypeError, AttributeError):
            encendido = True
        return encendido is not False and contenido.permite(self.p, "deportes")

    def conectar(self, eventos):
        return None

    def progreso(self, disciplina):
        datos = getattr(self.j.deportes, "progreso_marcial", None)
        if not isinstance(datos, dict):
            datos = {}
            self.j.deportes.progreso_marcial = datos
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
        datos = getattr(self.j.deportes, "palmares_marcial", None)
        if not isinstance(datos, dict):
            datos = {}
            self.j.deportes.palmares_marcial = datos
        ficha = datos.get(disciplina)
        if not isinstance(ficha, dict):
            ficha = {}
            datos[disciplina] = ficha
        for clave, valor in {
            "participaciones": 0, "victorias": 0, "derrotas": 0,
            "campeon": False, "titulos": 0, "defensas": 0,
        }.items():
            ficha.setdefault(clave, valor)
        return ficha

    def grado(self, disciplina):
        xp = int(self.progreso(disciplina)["xp"])
        etiquetas = DISCIPLINAS[disciplina]["niveles"]
        paso = max(1, 150 // max(1, len(etiquetas) - 1))
        indice = min(len(etiquetas) - 1, xp // paso)
        return etiquetas[indice]

    def ficha_personal(self, disciplina):
        if disciplina not in DISCIPLINAS:
            return tr("No existe una ficha para esa disciplina.")
        f = self.progreso(disciplina)
        p = self.palmares(disciplina)
        nombre = DISCIPLINAS[disciplina]["nombre"]
        return tr("Tu ficha de {nombre}: {grado}; {xp} de experiencia, {puntos} puntos acumulados, "
                  "{sesiones} sesiones y mejor marca {mejor}. En campeonatos: {victorias} victorias, "
                  "{derrotas} derrotas, {titulos} títulos y {defensas} defensas.").format(
                      nombre=nombre, grado=self.grado(disciplina), xp=f["xp"], puntos=f["puntos"],
                      sesiones=f["sesiones"], mejor=f["mejor_sesion"],
                      victorias=p["victorias"], derrotas=p["derrotas"],
                      titulos=p["titulos"], defensas=p["defensas"])

    def perfiles_campeones(self):
        lineas = [tr("Campeones oficiales del Centro de Combate de Puerto Bravo:")]
        for ident, datos in CAMPEONES.items():
            vigente = tr("Tú") if self.palmares(ident)["campeon"] else datos["nombre"]
            lineas.append(tr("{disciplina}: campeón vigente, {vigente}. Campeón de origen: {nombre}, de {procedencia}. "
                             "{logro} Estilo: {estilo}").format(
                disciplina=DISCIPLINAS[ident]["nombre"], vigente=vigente, nombre=datos["nombre"],
                procedencia=datos["procedencia"], logro=datos["logro"], estilo=datos["estilo"]))
            lineas.append(tr("Frase característica: {frase} Retadores: {retadores}.").format(
                frase=datos["frase"], retadores=", ".join(datos["retadores"])))
        lineas.append(tr("Todos estos deportistas y sus palmarés son personajes inventados para Puerto Bravo."))
        return "\n".join(lineas)

    def calendario(self):
        lineas = [tr("Calendario del Centro de Combate. Cada disciplina tiene su propia jornada semanal:")]
        for ident in DIA_INICIAL:
            proximo = self.proximo_evento(ident)
            vigente = tr("Tú") if self.palmares(ident)["campeon"] else CAMPEONES[ident]["nombre"]
            lineas.append(tr("{disciplina}: día {dia}, {hora}; campeón vigente: {campeon}; retador anunciado: {retador}.").format(
                disciplina=DISCIPLINAS[ident]["nombre"], dia=proximo["dia"],
                hora=_hora(HORA_EVENTO), campeon=vigente, retador=proximo["rival"]))
        lineas.append(tr("Los títulos y las clasificaciones de estas veladas no se mezclan con el fútbol, el boxeo ni las MMA."))
        return "\n".join(lineas)

    def nombre_rival(self, disciplina):
        p = self.palmares(disciplina)
        if p["campeon"]:
            retadores = CAMPEONES[disciplina]["retadores"]
            indice = (int(p["defensas"]) + int(p["victorias"])) % len(retadores)
            return retadores[indice]
        return CAMPEONES[disciplina]["nombre"]

    def proximo_evento(self, disciplina):
        inicio = DIA_INICIAL[disciplina]
        hoy = max(1, int(self.p.dia))
        if hoy <= inicio:
            dia = inicio
        else:
            rondas = (hoy - inicio + INTERVALO - 1) // INTERVALO
            dia = inicio + rondas * INTERVALO
        if dia == hoy and self.p.reloj > HORA_EVENTO + DURACION_EVENTO:
            dia += INTERVALO
        return {"disciplina": disciplina, "dia": dia, "hora": HORA_EVENTO,
                "sede": SEDE, "rival": self.nombre_rival(disciplina)}

    def menu_lugar(self, p, l):
        if not self.activo():
            self.p.app.decir(tr("El centro deportivo está cerrado."), True)
            return
        titulo = tr("{nombre}. Centro de lucha libre y artes marciales.").format(nombre=l.nombre)
        self.p.app.abrir(Menu(self.p.app, titulo, [
            Opcion(l.desc or l.nombre, ayuda=tr("El menú incluye entrenamiento individual, cartelera, campeones y participación en veladas.")),
        ]))

    def opciones_lugar(self, l):
        if l is None or getattr(l, "id", "") != SEDE or not self.activo():
            return []
        ops = []
        for ident, datos in DISCIPLINAS.items():
            nombre = datos["nombre"]
            ops.append(Opcion(
                tr("Entrenamiento individual: {nombre}").format(nombre=nombre),
                lambda d=ident: self.entrenar(d),
                ayuda=tr("Entrenas por tu cuenta. Ganas experiencia y marcas personales; no necesitas pertenecer a un club ni a una liga.")
            ))
            ops.append(Opcion(
                tr("Consultar tu ficha: {nombre}").format(nombre=nombre),
                lambda d=ident: self.p.app.decir(self.ficha_personal(d), True),
                ayuda=tr("Tu nivel, puntos, sesiones y palmarés individual.")
            ))
        ops.append(Opcion(tr("Conocer a los campeones y sus retadores"),
                          lambda: self.p.app.decir(self.perfiles_campeones(), True),
                          ayuda=tr("Biografías, títulos y estilos de los campeones ficticios.")))
        ops.append(Opcion(tr("Consultar calendario de veladas"),
                          lambda: self.p.app.decir(self.calendario(), True),
                          ayuda=tr("Fechas de las veladas de lucha libre, judo, taekwondo, karate y jiu-jitsu brasileño.")))
        for ident, datos in DISCIPLINAS.items():
            evento = self.proximo_evento(ident)
            nombre = datos["nombre"]
            if evento["dia"] == self.p.dia:
                if self.p.reloj <= HORA_EVENTO + DURACION_EVENTO:
                    ops.append(Opcion(
                        tr("Competir hoy: {nombre} contra {rival}").format(nombre=nombre, rival=evento["rival"]),
                        lambda d=ident: self.competir(d),
                        ayuda=tr("Participas en la velada. En lucha libre se valora el espectáculo; en las artes marciales se puntúa la ejecución deportiva.")
                    ))
                    ops.append(Opcion(
                        tr("Ver la velada de {nombre}").format(nombre=nombre),
                        lambda d=ident: self.ver_velada(d),
                        ayuda=tr("Como espectador: presentación, ambiente, fases del encuentro y resultado narrados.")
                    ))
            else:
                ops.append(Opcion(
                    tr("Próxima velada de {nombre}: día {dia}, {hora}").format(
                        nombre=nombre, dia=evento["dia"], hora=_hora(HORA_EVENTO)),
                    lambda d=ident: self.p.app.decir(self.calendario(), True),
                    ayuda=tr("La jornada aún no ha llegado. Consulta el calendario para conocer la programación.")
                ))
        if ops:
            from . import progresion_deportiva
            ops.append(progresion_deportiva.opcion_resumen(self.p))
        return ops

    # ------------------------------------------------------------------ entrenamiento personal
    def entrenar(self, disciplina):
        if not self.activo() or disciplina not in DISCIPLINAS:
            self.p.app.decir(tr("Ese entrenamiento no está disponible."), True)
            return
        if self._sesion is not None or self._combate is not None:
            self.p.app.decir(tr("Ya tienes una actividad deportiva en marcha."), True)
            return
        semilla = getattr(self.j, "semilla", 0)
        f = self.progreso(disciplina)
        self._sesion = {
            "disciplina": disciplina, "turno": 0, "total": 5,
            "puntos": 0, "aciertos": 0, "xp": 0,
            "rng": random.Random(f"{semilla}:{self.p.dia}:{self.p.reloj}:{disciplina}:{f['sesiones']}"),
        }
        self._mostrar_ejercicio()

    def _mostrar_ejercicio(self):
        s = self._sesion
        if s is None:
            return
        d = s["disciplina"]
        lista = DISCIPLINAS[d]["acciones"]
        ops = [Opcion(nombre, lambda k=ident: self._resolver_ejercicio(k), ayuda=ayuda)
               for ident, nombre, base, puntos, ayuda in lista]
        ops.append(Opcion(tr("Cancelar sesión"), self.cancelar_entrenamiento,
                          ayuda=tr("La sesión incompleta no guarda puntos ni experiencia.")))
        m = Menu(self.p.app, tr("{nombre}: ejercicio {n} de {total}").format(
            nombre=DISCIPLINAS[d]["nombre"], n=s["turno"] + 1, total=s["total"]),
            ops, escapable=False)
        self._menu_sesion = m
        self.p.app.abrir(m)

    def cancelar_entrenamiento(self):
        m = self._menu_sesion
        if m is not None and m in self.p.app.pila:
            self.p.app.cerrar(m)
        self._menu_sesion = None
        self._sesion = None
        self.p.app.decir(tr("Has cancelado la sesión. No se guarda ningún resultado."), True)

    def _resolver_ejercicio(self, ident):
        s = self._sesion
        if s is None:
            return
        d = s["disciplina"]
        accion = next((a for a in DISCIPLINAS[d]["acciones"] if a[0] == ident), None)
        if accion is None:
            return
        m = self._menu_sesion
        if m is not None and m in self.p.app.pila:
            self.p.app.cerrar(m)
        self._menu_sesion = None
        _, nombre, base, puntos, ayuda = accion
        nivel = int(self.progreso(d)["nivel"])
        try:
            resistencia = float(self.p.nivel("resistencia"))
        except (TypeError, ValueError, AttributeError):
            resistencia = 1.0
        from . import progresion_deportiva
        prob = _limitar(base + (nivel - 1) * 2 + _limitar(resistencia, 0, 10) * 0.6
                        + progresion_deportiva.bono(self.p, d), 18, 97)
        ok = s["rng"].random() * 100 < prob
        ganados = puntos if ok else 0
        s["turno"] += 1
        s["puntos"] += ganados
        s["aciertos"] += int(ok)
        s["xp"] += 8 + ganados * 3 if ok else 4
        if ok:
            self.p.son("campana_ring", cat="interfaz", vol=0.25)
            self.p.app.decir(tr("Ejecución correcta: {nombre}. Obtienes {puntos} {unidad}.").format(
                nombre=nombre, puntos=ganados, unidad=DISCIPLINAS[d]["unidad"]), True)
        else:
            self.p.son("silbato_arbitro", cat="interfaz", vol=0.25)
            self.p.app.decir(tr("La ejecución no puntúa esta vez: {nombre}. La práctica mejora tu control.").format(nombre=nombre), True)
        if s["turno"] >= s["total"]:
            self._terminar_entrenamiento()
        else:
            self._mostrar_ejercicio()

    def _terminar_entrenamiento(self):
        s = self._sesion
        if s is None:
            return
        d = s["disciplina"]
        f = self.progreso(d)
        f["xp"] = int(f["xp"]) + int(s["xp"])
        f["nivel"] = min(20, 1 + f["xp"] // 120)
        f["puntos"] = int(f["puntos"]) + int(s["puntos"])
        f["mejor_sesion"] = max(int(f["mejor_sesion"]), int(s["puntos"]))
        f["sesiones"] = int(f["sesiones"]) + 1
        f["aciertos"] = int(f["aciertos"]) + int(s["aciertos"])
        f["intentos"] = int(f["intentos"]) + int(s["turno"])
        from . import progresion_deportiva
        atributo = progresion_deportiva.DISCIPLINAS[d][1]
        mejoras = {atributo: 2.0}
        mejoras["coordinacion"] = mejoras.get("coordinacion", 0.0) + 1.0
        progresion_deportiva.registrar_actividad(
            self.p, d, "entrenamiento", puntos=s["puntos"], xp=s["xp"], mejoras=mejoras)
        resumen = tr("Sesión completada de {nombre}: {puntos} {unidad}, {aciertos} aciertos de {intentos}. "
                     "Experiencia ganada: {xp}. Tu nivel es {nivel}; tu grado actual: {grado}.").format(
            nombre=DISCIPLINAS[d]["nombre"], puntos=s["puntos"], unidad=DISCIPLINAS[d]["unidad"], aciertos=s["aciertos"],
            intentos=s["turno"], xp=s["xp"], nivel=f["nivel"], grado=self.grado(d))
        self._sesion = None
        self._menu_sesion = None
        self.p.cambiar_animo(2)
        self.p.pasar_horas(1.0)
        self.p.app.decir(resumen, True)

    # ------------------------------------------------------------------ veladas y cinturones
    def competir(self, disciplina):
        if not self.activo() or disciplina not in DISCIPLINAS:
            return
        if self._combate is not None or self._sesion is not None:
            self.p.app.decir(tr("Ya tienes una actividad deportiva en marcha."), True)
            return
        evento = self.proximo_evento(disciplina)
        if evento["dia"] != self.p.dia or self.p.reloj > HORA_EVENTO + DURACION_EVENTO:
            self.p.app.decir(tr("La próxima velada es el día {dia}, a las {hora}.").format(
                dia=evento["dia"], hora=_hora(HORA_EVENTO)), True)
            return
        if self.p.reloj < HORA_EVENTO - 120:
            self.p.app.decir(tr("La inscripción abre a las {hora}.").format(hora=_hora(HORA_EVENTO)), True)
            return
        if not self.p.pagar(INSCRIPCION):
            return
        if self.p.reloj < HORA_EVENTO:
            self.p.son("pasan_horas", cat="interfaz")
            self.p.pasar_horas((HORA_EVENTO - self.p.reloj) / 60.0)
        rival = self.nombre_rival(disciplina)
        campeon = bool(self.palmares(disciplina)["campeon"])
        semilla = getattr(self.j, "semilla", 0)
        self._combate = {
            "disciplina": disciplina, "rival": rival,
            "turno": 0, "total": 5, "puntos": 0, "aciertos": 0,
            "campeon_defiende": campeon,
            "rng": random.Random(f"{semilla}:velada:{self.p.dia}:{disciplina}:{self.palmares(disciplina)['participaciones']}"),
        }
        self._mostrar_fase()

    def _mostrar_fase(self):
        c = self._combate
        if c is None:
            return
        d = c["disciplina"]
        ops = [Opcion(nombre, lambda k=ident: self._resolver_fase(k), ayuda=ayuda)
               for ident, nombre, base, puntos, ayuda in DISCIPLINAS[d]["acciones"]]
        m = Menu(self.p.app, tr("{nombre} contra {rival}: fase {n} de {total}").format(
            nombre=DISCIPLINAS[d]["nombre"], rival=c["rival"],
            n=c["turno"] + 1, total=c["total"]), ops, escapable=False)
        self._menu_combate = m
        self.p.app.abrir(m)

    def _resolver_fase(self, ident):
        c = self._combate
        if c is None:
            return
        d = c["disciplina"]
        accion = next((a for a in DISCIPLINAS[d]["acciones"] if a[0] == ident), None)
        if accion is None:
            return
        m = self._menu_combate
        if m is not None and m in self.p.app.pila:
            self.p.app.cerrar(m)
        self._menu_combate = None
        _, nombre, base, puntos, ayuda = accion
        nivel = int(self.progreso(d)["nivel"])
        from . import progresion_deportiva
        prob = _limitar(base + (nivel - 1) * 1.8
                        + progresion_deportiva.bono(self.p, d), 15, 97)
        ok = c["rng"].random() * 100 < prob
        c["turno"] += 1
        c["aciertos"] += int(ok)
        c["puntos"] += puntos if ok else 0
        self.p.son("estadio_canticos" if ok else "silbato_arbitro", cat="interfaz", vol=0.25)
        if d == "lucha_libre":
            resultado = tr("La grada responde con entusiasmo.") if ok else tr("El público no conecta con la secuencia.")
        else:
            resultado = tr("La acción puntúa.") if ok else tr("La acción no puntúa.")
        self.p.app.decir(
            tr("Fase {n}: {accion}. {resultado}").format(
                n=c["turno"], accion=nombre, resultado=resultado), True)
        if c["turno"] >= c["total"]:
            self._terminar_velada()
        else:
            self._mostrar_fase()

    def _terminar_velada(self):
        c = self._combate
        if c is None:
            return
        d = c["disciplina"]
        record = self.palmares(d)
        f = self.progreso(d)
        from . import progresion_deportiva
        fuerza_rival = 6 + c["rng"].randint(0, 8) + (3 if c["campeon_defiende"] else 0)
        c["puntos"] += int(round(progresion_deportiva.bono(self.p, d, "tecnica") * 0.15))
        jugador_gana = c["puntos"] >= fuerza_rival
        record["participaciones"] += 1
        f["xp"] += 18 + c["puntos"] * 4
        f["nivel"] = min(20, 1 + int(f["xp"]) // 120)
        f["puntos"] += c["puntos"]
        if jugador_gana:
            record["victorias"] += 1
            if c["campeon_defiende"]:
                record["defensas"] += 1
            else:
                record["titulos"] += 1
            record["campeon"] = True
            resultado = tr("¡Victoria! Superas a {rival} por puntuación técnica.").format(rival=c["rival"])
            if not c["campeon_defiende"]:
                resultado += " " + tr("Te proclamas campeón o campeona de {disciplina}.").format(
                    disciplina=DISCIPLINAS[d]["nombre"])
            else:
                resultado += " " + tr("Has defendido tu título.")
        else:
            record["derrotas"] += 1
            if c["campeon_defiende"]:
                record["campeon"] = False
                resultado = tr("Pierdes la defensa del título ante {rival}. La próxima jornada podrás intentar recuperarlo.").format(rival=c["rival"])
            else:
                resultado = tr("{rival} gana la velada por puntuación técnica. La experiencia queda registrada en tu historial.").format(rival=c["rival"])
        resumen = tr("{resultado} Marcador personal: {puntos}. Aciertos: {aciertos} de {intentos}. Experiencia ganada: {xp}.").format(
            resultado=resultado, puntos=c["puntos"], aciertos=c["aciertos"],
            intentos=c["turno"], xp=18 + c["puntos"] * 4)
        self._combate = None
        self._menu_combate = None
        progresion_deportiva.registrar_actividad(
            self.p, d, "competicion", resultado="gana" if jugador_gana else "pierde",
            puntos=c["puntos"], xp=18 + c["puntos"] * 2,
            titulo=bool(jugador_gana and not c["campeon_defiende"]),
            mejoras={progresion_deportiva.DISCIPLINAS[d][1]: 1.5, "tactica": 1.0})
        self.p.cambiar_animo(2 if jugador_gana else -1)
        self.p.pasar_horas(1.5)
        self.p.app.decir(resumen, True)

    # ------------------------------------------------------------------ mirar desde la grada
    def ver_velada(self, disciplina):
        if not self.activo() or disciplina not in DISCIPLINAS:
            return
        evento = self.proximo_evento(disciplina)
        if evento["dia"] != self.p.dia or self.p.reloj > HORA_EVENTO + DURACION_EVENTO:
            self.p.app.decir(tr("La próxima velada es el día {dia}, a las {hora}.").format(
                dia=evento["dia"], hora=_hora(HORA_EVENTO)), True)
            return
        if self.p.reloj < HORA_EVENTO - 120:
            self.p.app.decir(tr("La grada abre a las {hora}.").format(hora=_hora(HORA_EVENTO)), True)
            return
        if not self.p.pagar(ENTRADA):
            return
        if self.p.reloj < HORA_EVENTO:
            self.p.son("pasan_horas", cat="interfaz")
            self.p.pasar_horas((HORA_EVENTO - self.p.reloj) / 60.0)
        self._escena_velada(disciplina, evento)

    def _escena_velada(self, disciplina, evento):
        datos = DISCIPLINAS[disciplina]
        campeon = CAMPEONES[disciplina]["nombre"]
        rival = self.nombre_rival(disciplina)
        if self.palmares(disciplina)["campeon"]:
            campeon, rival = tr("El campeón local"), CAMPEONES[disciplina]["nombre"]
        titulo = tr("Velada de {disciplina}: {campeon} contra {rival}").format(
            disciplina=datos["nombre"], campeon=campeon, rival=rival)
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}:{self.p.dia}:{disciplina}:grada")
        fases = []
        for n in range(1, 4):
            accion = rng.choice(datos["acciones"])[1]
            puntos = rng.randint(0, 4)
            fases.append(tr("Fase {n}: {accion}. El marcador suma {puntos} puntos.").format(
                n=n, accion=accion, puntos=puntos))
        ganador = campeon if rng.random() < 0.55 else rival

        def acabar():
            self.p.pasar_horas(DURACION_EVENTO / 60.0)

        c = Escena(self.p, titulo, al_acabar=acabar)
        c.al_salir = lambda: (
            self.p.pasar_horas(DURACION_EVENTO / 60.0 * max(0.1, c.hechos / max(1, c.total))),
            setattr(c, "final", tr("Te marchas antes del anuncio final. La velada continúa sin ti.")),
        )
        c.bucle("estadio_publico", 0.3)
        c.paso(0.8, tr("la entrada de los participantes"), lambda: (
            c.son("megafonia_estadio", vol=0.6),
            c.decir(tr("El público llena el Centro de Combate. Suenan los nombres de {campeon} y {rival}.").format(
                campeon=campeon, rival=rival)),
        ))
        if disciplina == "lucha_libre":
            c.paso(1.0, tr("la presentación"), lambda: (
                c.son("estadio_canticos", vol=0.8),
                c.decir(tr("Luces, música y una entrada espectacular. La grada corea el nombre del campeón.")),
            ))
        c.paso(0.7, tr("la campana"), lambda: (
            c.son("campana_ring", vol=0.8),
            c.decir(tr("Suena la campana. Comienza el encuentro.")),
        ))
        for n, texto in enumerate(fases, 1):
            c.paso(1.0, tr("la fase {n}").format(n=n),
                   lambda texto=texto: (c.son("estadio_canticos", vol=0.5), c.decir(texto)))
        final = tr("Resultado de la velada: gana {ganador}.").format(ganador=ganador)
        if disciplina == "lucha_libre":
            final += " " + tr("El público se pone en pie para el cierre del espectáculo.")
        c.paso(0.8, tr("el anuncio final"), lambda: (
            c.son("campana_ring", vol=0.8), c.decir(final)))
        c.final = final
        self.p.app.abrir(c)
