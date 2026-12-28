"""Remo deportivo: embarcaciones, técnica, tripulaciones y regatas.

Toda la interacción es sonora y de teclado. El club presta las embarcaciones y
facilita tripulaciones abiertas: el progreso y el palmarés pertenecen al jugador,
no a un club ni a una liga.
"""
import random

from .ciudad_viva import Escena
from .i18n import tr
from .menus import Menu, Opcion


class Remo:
    """Sistema completo de entrenamiento y competición de remo."""

    def __init__(self, deportes):
        self.deportes = deportes
        self._actividad = None
        self._menu = None

    @property
    def p(self):
        return self.deportes.p

    @property
    def j(self):
        return self.deportes.j

    def datos(self, tipo=None):
        filas = self.p.datos.get("remo", [])
        if not isinstance(filas, list):
            return []
        return [x for x in filas if isinstance(x, dict) and (tipo is None or x.get("tipo") == tipo)]

    def de(self, tipo, ident):
        return next((x for x in self.datos(tipo) if x.get("id") == ident), None)

    def progreso(self):
        ficha = self.deportes.progreso("remo")
        valores = {
            "tecnica": 38, "resistencia": 35, "coordinacion": 34,
            "equilibrio": 32, "ritmo": 34, "kilometros": 0.0,
            "kilometros_competicion": 0.0, "kilometros_entrenamiento": 0.0,
            "entrenos_agua": 0, "entrenos_seco": 0, "mejores_tiempos": {},
            "sesiones_por_tipo": {}, "embarcacion_preferida": "skiff",
            "podios": 0, "medallas": {"oro": 0, "plata": 0, "bronce": 0},
        }
        for clave, valor in valores.items():
            if clave not in ficha or ficha[clave] is None:
                ficha[clave] = valor.copy() if isinstance(valor, (dict, list)) else valor
        for clave in ("mejores_tiempos", "sesiones_por_tipo", "medallas"):
            if not isinstance(ficha[clave], dict):
                ficha[clave] = valores[clave].copy()
        return ficha

    def palmares(self):
        ficha = self.deportes.palmares("remo")
        for clave, valor in {
            "podios": 0, "segundos": 0, "terceros": 0, "mejor_tiempo": 0.0,
            "titulos_vigentes": {}, "titulos_por_clase": {}, "victorias_por_distancia": {},
        }.items():
            if clave not in ficha or ficha[clave] is None:
                ficha[clave] = valor.copy() if isinstance(valor, dict) else valor
        for clave in ("titulos_vigentes", "titulos_por_clase", "victorias_por_distancia"):
            if not isinstance(ficha[clave], dict):
                ficha[clave] = {}
        return ficha

    def nivel(self):
        f = self.progreso()
        f["nivel"] = min(20, max(1, 1 + int(f.get("xp", 0)) // 180))
        return f["nivel"]

    def embarcaciones(self):
        return self.datos("embarcacion")

    def pruebas(self):
        return self.datos("prueba")

    def equipos(self):
        return self.datos("equipo")

    def sesiones(self):
        return self.datos("sesion")

    def ejercicios(self, sesion):
        return [x for x in self.datos("ejercicio") if x.get("sesion") == sesion]

    def maniobras(self, fase):
        return [x for x in self.datos("maniobra") if x.get("fase") in ("todas", fase)]

    def condiciones(self):
        return self.datos("condicion")

    def _embarcacion(self, ident):
        return self.de("embarcacion", ident)

    def disponibles(self):
        nivel = self.nivel()
        return [x for x in self.embarcaciones() if int(x.get("nivel", 1) or 1) <= nivel]

    def _tiempo(self, segundos):
        segundos = max(0, int(round(float(segundos))))
        minutos, resto = divmod(segundos, 60)
        if minutos:
            return tr("{minutos} min {segundos} s").format(minutos=minutos, segundos=f"{resto:02d}")
        return tr("{segundos} segundos").format(segundos=resto)

    def _hora(self, minutos):
        return f"{int(minutos) // 60:02d}:{int(minutos) % 60:02d}"

    def _hora_prueba(self, prueba):
        """Hora común para calendario, inscripción y salida; cero usa el valor predeterminado."""
        return int(prueba.get("hora", 18 * 60) or 18 * 60)

    def _fecha_evento(self, prueba):
        dia = max(1, int(self.p.dia))
        inicial = max(1, int(prueba.get("dia", 1) or 1))
        ciclo = max(1, int(prueba.get("ciclo", 7) or 7))
        if dia <= inicial:
            fecha = inicial
        else:
            fecha = inicial + ((dia - inicial + ciclo - 1) // ciclo) * ciclo
        hora = self._hora_prueba(prueba)
        duracion = int(prueba.get("duracion", 60) or 60)
        if fecha == dia and self.p.reloj > hora + duracion:
            fecha += ciclo
        return fecha

    def proximo_evento(self):
        pruebas = self.pruebas()
        if not pruebas:
            return {"dia": 5, "hora": 19 * 60, "nombre": tr("Regata de la Costa"),
                    "distancia": 2000, "id": "regata_2000", "duracion": 90}
        return min(pruebas, key=lambda x: (self._fecha_evento(x), self._hora_prueba(x)))

    def calendario(self):
        pruebas = sorted(self.pruebas(), key=lambda x: (self._fecha_evento(x), self._hora_prueba(x)))
        if not pruebas:
            return tr("Todavía no hay regatas configuradas.")
        lineas = [tr("Calendario de remo. Las pruebas se repiten según su ciclo:")]
        for prueba in pruebas:
            lineas.append(tr("{nombre}: día {dia}, a las {hora}; {distancia} metros. Inscripción: {precio} euros.").format(
                nombre=prueba["nombre"], dia=self._fecha_evento(prueba),
                hora=self._hora(self._hora_prueba(prueba)), distancia=prueba["distancia"],
                precio=prueba.get("inscripcion", 0)))
        return "\n".join(lineas)

    def opciones_lugar(self, lugar):
        if lugar is None or lugar.id != "pb_club_remo" or not self.deportes.activo():
            return []
        ops = [
            Opcion(tr("Entrenar remo: elegir embarcación y sesión"), self.menu_entrenar,
                   ayuda=tr("Elige entre skiff, doble, cuatro y ocho; después, técnica, resistencia, equilibrio, ritmo o coordinación de tripulación. El club presta el material.")),
            Opcion(tr("Conocer las embarcaciones y modalidades"), lambda: self.p.app.decir(self.embarcaciones_txt(), True),
                   ayuda=tr("Explica la diferencia entre scull y remo de punta, el número de remeros y qué embarcaciones has desbloqueado.")),
            Opcion(tr("Consultar tu ficha, marcas y palmarés de remo"), lambda: self.p.app.decir(self.ficha_txt(), True),
                   ayuda=tr("Incluye habilidades, kilómetros, medallas, regatas y mejores tiempos por distancia y embarcación.")),
            Opcion(tr("Consultar el calendario de regatas"), lambda: self.p.app.decir(self.calendario(), True),
                   ayuda=tr("Tres circuitos: sprint de 500 metros, medio fondo de 1.000 metros y regata clásica de 2.000 metros.")),
            Opcion(tr("Conocer los equipos, capitanes y campeones"), lambda: self.p.app.decir(self.equipos_txt(), True),
                   ayuda=tr("Perfiles de equipos y remeros ficticios del circuito de Puerto Bravo.")),
        ]
        hoy = [x for x in self.pruebas() if self._fecha_evento(x) == self.p.dia
               and self._hora_prueba(x) - 90 <= self.p.reloj <= self._hora_prueba(x) + int(x.get("duracion", 60))]

        if hoy:
            for prueba in hoy:
                ops.append(Opcion(
                    tr("Inscribirte en {nombre}: {precio} euros").format(
                        nombre=prueba["nombre"], precio=prueba.get("inscripcion", 0)),
                    lambda ident=prueba["id"]: self.menu_inscripcion(ident),
                    ayuda=tr("Elige la embarcación y participa en una regata con parciales, fatiga, condiciones del agua y clasificación final.")))
                ops.append(Opcion(
                    tr("Escuchar la regata: {nombre}").format(nombre=prueba["nombre"]),
                    lambda ident=prueba["id"]: self.ver_regata(ident),
                    ayuda=tr("Escucha la salida, los tramos, los equipos rivales y la llegada.")))
        else:
            siguiente = self.proximo_evento()
            ops.append(Opcion(
                tr("Próxima regata: día {dia}, {hora}").format(
                    dia=self._fecha_evento(siguiente), hora=self._hora(self._hora_prueba(siguiente))),
                lambda: self.p.app.decir(self.calendario(), True),
                ayuda=tr("No hay una regata dentro del horario de hoy. Consulta aquí las próximas fechas.")))
        return ops

    def embarcaciones_txt(self):
        ficha = self.progreso()
        lineas = [tr("Embarcaciones del Club de Remo Puerto Bravo. El equipo se presta: no tienes que comprarlo ni unirte a un club.")]
        for b in self.embarcaciones():
            nivel = int(b.get("nivel", 1) or 1)
            disponible = nivel <= self.nivel()
            estado = tr("desbloqueada") if disponible else tr("bloqueada hasta el nivel {nivel}").format(nivel=nivel)
            modalidad = tr("scull, dos remos por remero") if b.get("modalidad") == "scull" else tr("remo de punta, un remo por remero")
            lineas.append(tr("{nombre}: {tripulantes} remeros; {modalidad}; estabilidad {estabilidad} de 100; nivel {nivel_requerido}: {estado}. {descripcion}").format(
                nombre=b["nombre"], tripulantes=b["tripulantes"], modalidad=modalidad,
                estabilidad=b["estabilidad"], nivel_requerido=nivel, estado=estado,
                descripcion=b.get("descripcion", "")))
        lineas.append(tr("Tu embarcación preferida: {nombre}.").format(
            nombre=next((x["nombre"] for x in self.embarcaciones() if x["id"] == ficha["embarcacion_preferida"]), tr("Skiff individual"))))
        return "\n".join(lineas)

    def ficha_txt(self):
        f, p = self.progreso(), self.palmares()
        lineas = [
            tr("Tu ficha de remo. Nivel {nivel}, {xp} puntos de experiencia.").format(nivel=self.nivel(), xp=f["xp"]),
            tr("Técnica {tecnica}, resistencia {resistencia}, coordinación {coordinacion}, equilibrio {equilibrio}, ritmo {ritmo}.").format(
                tecnica=f["tecnica"], resistencia=f["resistencia"], coordinacion=f["coordinacion"],
                equilibrio=f["equilibrio"], ritmo=f["ritmo"]),
            tr("Entrenamientos: {sesiones}; en el agua: {agua}; kilómetros totales: {km}.").format(
                sesiones=f["sesiones"], agua=f["entrenos_agua"], km=round(f["kilometros"], 2)),
            tr("Regatas: {part}; victorias: {win}; podios: {podios}; segundos puestos: {segundos}; terceros: {terceros}.").format(
                part=p["participaciones"], win=p["victorias"], podios=p["podios"],
                segundos=p["segundos"], terceros=p["terceros"]),
            tr("Medallas: oro {oro}, plata {plata}, bronce {bronce}. Títulos: {titulos}; defensas: {defensas}.").format(
                oro=f["medallas"]["oro"], plata=f["medallas"]["plata"], bronce=f["medallas"]["bronce"],
                titulos=p["titulos"], defensas=p["defensas"]),
        ]
        if f.get("mejores_tiempos"):
            lineas.append(tr("Tus mejores marcas:"))
            for clave, marca in sorted(f["mejores_tiempos"].items()):
                lineas.append(tr("{prueba}: {tiempo}.").format(prueba=clave.replace("_", " "), tiempo=self._tiempo(marca)))
        else:
            lineas.append(tr("Todavía no has registrado un tiempo oficial."))
        return "\n".join(lineas)

    def equipos_txt(self):
        lineas = [tr("Equipos y tripulaciones ficticios del circuito de remo:")]
        for equipo in sorted(self.equipos(), key=lambda x: int(x.get("fuerza", 0)), reverse=True):
            barco = self._embarcacion(equipo.get("embarcacion", "doble_scull"))
            lineas.append(tr("{nombre}. Capitán o capitana: {capitan}. Procedencia: {procedencia}. Embarcación habitual: {barco}. Fuerza {fuerza}, técnica {tecnica}, resistencia {resistencia}, coordinación {coordinacion}. Estilo: {estilo} Remeros: {remeros}.").format(
                nombre=equipo["nombre"], capitan=equipo["capitan"], procedencia=equipo.get("procedencia", ""),
                barco=barco["nombre"] if barco else tr("sin especificar"),
                fuerza=equipo["fuerza"], tecnica=equipo["tecnica"], resistencia=equipo["resistencia"],
                coordinacion=equipo["coordinacion"], estilo=equipo.get("estilo", ""),
                remeros=", ".join(equipo.get("remadores", []))))
        lineas.append(tr("La tripulación abierta del club te acompaña cuando compites en dobles, cuatros u ochos; no quedas fichado por ninguno de estos equipos."))
        return "\n".join(lineas)

    def menu_entrenar(self):
        if not self.deportes.activo():
            self.p.app.decir(tr("El entrenamiento deportivo está desactivado."), True)
            return
        barcos = self.disponibles()
        if not barcos:
            self.p.app.decir(tr("No hay embarcaciones disponibles para tu nivel."), True)
            return
        ops = [Opcion(
            tr("{nombre}: {tripulantes} remeros").format(nombre=b["nombre"], tripulantes=b["tripulantes"]),
            lambda ident=b["id"]: self.menu_sesiones(ident),
            ayuda=tr("{modalidad}. {descripcion}").format(
                modalidad=tr("Scull") if b.get("modalidad") == "scull" else tr("Remo de punta"),
                descripcion=b.get("descripcion", ""))) for b in barcos]
        bloqueadas = [b for b in self.embarcaciones() if int(b.get("nivel", 1)) > self.nivel()]
        if bloqueadas:
            siguiente = min(bloqueadas, key=lambda x: int(x.get("nivel", 1)))
            ops.append(Opcion(
                tr("Siguiente desbloqueo: {nombre}, nivel {nivel}").format(nombre=siguiente["nombre"], nivel=siguiente["nivel"]),
                ayuda=tr("Sigue entrenando y sumando experiencia para desbloquear más tipos de embarcación.")))
        self.p.app.abrir(Menu(self.p.app, tr("Elige la embarcación prestada para entrenar"), ops))

    def menu_sesiones(self, embarcacion_id):
        barco = self._embarcacion(embarcacion_id)
        if barco is None or int(barco.get("nivel", 1)) > self.nivel():
            self.p.app.decir(tr("Esa embarcación todavía está bloqueada."), True)
            return
        ops = []
        for sesion in self.sesiones():
            if int(sesion.get("tripulantes_minimos", 1) or 1) > int(barco.get("tripulantes", 1)):
                continue
            ops.append(Opcion(
                tr("{nombre}: {duracion} minutos").format(nombre=sesion["nombre"], duracion=sesion["duracion"]),
                lambda ident=sesion["id"], bote=embarcacion_id: self.entrenar(ident, bote),
                ayuda=sesion.get("descripcion", "")))
        self.p.app.abrir(Menu(self.p.app, tr("Elige el tipo de entrenamiento con {nombre}").format(nombre=barco["nombre"]), ops))

    def entrenar(self, sesion_id, embarcacion_id):
        if not self.deportes.activo() or self._actividad is not None:
            self.p.app.decir(tr("Ya tienes una actividad deportiva en marcha o el deporte está desactivado."), True)
            return
        sesion = next((x for x in self.sesiones() if x["id"] == sesion_id), None)
        barco = self._embarcacion(embarcacion_id)
        if sesion is None or barco is None:
            return
        ejercicios = self.ejercicios(sesion_id)
        if not ejercicios:
            self.p.app.decir(tr("Esta sesión no tiene ejercicios configurados."), True)
            return
        if int(barco.get("nivel", 1)) > self.nivel():
            self.p.app.decir(tr("Todavía no tienes nivel suficiente para esa embarcación."), True)
            return
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}:remo:entreno:{self.p.dia}:{sesion_id}:{embarcacion_id}:{self.progreso()['sesiones']}")
        self._actividad = {
            "modo": "entrenamiento", "sesion": sesion_id, "sesion_nombre": sesion["nombre"],
            "embarcacion": embarcacion_id, "turno": 0, "total": 5,
            "xp": 0, "puntos": 0, "aciertos": 0, "kilometros": float(sesion.get("kilometros", 0) or 0),
            "rng": rng,
        }
        self._mostrar_entrenamiento()

    def _mostrar_entrenamiento(self):
        a = self._actividad
        if a is None:
            return
        ejercicios = self.ejercicios(a["sesion"])
        ops = [Opcion(x["nombre"], lambda ident=x["id"]: self._resolver_ejercicio(ident),
                      ayuda=x.get("ayuda", "")) for x in ejercicios]
        ops.append(Opcion(tr("Cancelar sesión"), self.cancelar,
                          ayuda=tr("La sesión incompleta no guarda experiencia, kilómetros ni progresos.")))
        barco = self._embarcacion(a["embarcacion"])
        titulo = tr("{sesion} con {barco}, ejercicio {n} de {total}").format(
            sesion=a["sesion_nombre"], barco=barco["nombre"], n=a["turno"] + 1, total=a["total"])
        self._menu = Menu(self.p.app, titulo, ops, escapable=False)
        self.p.app.abrir(self._menu)

    def _resolver_ejercicio(self, ident):
        a = self._actividad
        if a is None or a["modo"] != "entrenamiento":
            return
        ejercicio = next((x for x in self.ejercicios(a["sesion"]) if x["id"] == ident), None)
        if ejercicio is None:
            return
        if self._menu is not None and self._menu in self.p.app.pila:
            self.p.app.cerrar(self._menu)
        self._menu = None
        f = self.progreso()
        habilidad = ejercicio.get("habilidad", "tecnica")
        base = float(ejercicio.get("base", 65) or 65)
        from . import progresion_deportiva
        prob = base + (float(f.get(habilidad, 35)) - 35) * 0.25
        prob += progresion_deportiva.bono(self.p, "remo", habilidad) 
        if habilidad == "resistencia":
            try:
                prob += max(0, float(self.p.nivel("resistencia"))) * 0.4
            except (TypeError, ValueError, AttributeError):
                pass
        prob = max(20, min(96, prob))
        bien = a["rng"].random() * 100 < prob
        ganancia = max(1, int(ejercicio.get("ganancia", 2) or 2))
        ganancia_real = ganancia if bien else max(1, ganancia // 2)
        f[habilidad] = min(100, int(f.get(habilidad, 35)) + ganancia_real)
        xp = (10 + ganancia_real * 4) if bien else 5
        a["xp"] += xp
        a["puntos"] += ganancia_real
        a["aciertos"] += int(bien)
        a["turno"] += 1
        if a["kilometros"] > 0:
            sonido = "puente_agua" if bien else "agua_limpia"
        else:
            sonido = "marcador_enviar" if bien else "silbato_arbitro"
        self.p.son(sonido, cat="interfaz", vol=0.28)
        nombres_habilidades = {
            "tecnica": tr("técnica"), "resistencia": tr("resistencia"),
            "coordinacion": tr("coordinación"), "equilibrio": tr("equilibrio"),
            "ritmo": tr("ritmo"),
        }
        texto = tr("Bien ejecutado: {ejercicio}. Mejoras {habilidad} en {puntos} puntos y ganas {xp} de experiencia.").format(
            ejercicio=ejercicio["nombre"], habilidad=nombres_habilidades.get(habilidad, tr(habilidad)), puntos=ganancia_real, xp=xp) if bien else tr(
                "La ejecución no queda limpia: {ejercicio}. Aun así, corriges un detalle y ganas {puntos} puntos de práctica.").format(
                    ejercicio=ejercicio["nombre"], puntos=ganancia_real)
        self.p.app.decir(texto, True)
        if a["turno"] >= a["total"]:
            self._terminar_entrenamiento()
        else:
            self._mostrar_entrenamiento()

    def _terminar_entrenamiento(self):
        a = self._actividad
        if a is None:
            return
        f = self.progreso()
        f["xp"] = int(f.get("xp", 0)) + int(a["xp"])
        f["nivel"] = min(20, 1 + f["xp"] // 180)
        f["puntos"] = int(f.get("puntos", 0)) + int(a["puntos"])
        f["mejor_sesion"] = max(int(f.get("mejor_sesion", 0)), int(a["puntos"]))
        f["sesiones"] = int(f.get("sesiones", 0)) + 1
        f["aciertos"] = int(f.get("aciertos", 0)) + int(a["aciertos"])
        f["intentos"] = int(f.get("intentos", 0)) + int(a["turno"])
        f["kilometros"] = round(float(f["kilometros"]) + float(a["kilometros"]), 2)
        f["kilometros_entrenamiento"] = round(float(f["kilometros_entrenamiento"]) + float(a["kilometros"]), 2)
        if a["kilometros"]:
            f["entrenos_agua"] += 1
        else:
            f["entrenos_seco"] += 1
        f["sesiones_por_tipo"][a["sesion"]] = int(f["sesiones_por_tipo"].get(a["sesion"], 0)) + 1
        f["embarcacion_preferida"] = a["embarcacion"]
        from . import progresion_deportiva
        progresion_deportiva.registrar_actividad(
            self.p, "remo", "entrenamiento", puntos=a["puntos"], xp=a["xp"],
            mejoras={"ritmo": 2.0, "resistencia": 1.5, "tecnica": 1.0})
        barco = self._embarcacion(a["embarcacion"])
        resultado = tr("Entrenamiento de {sesion} completado con {barco}. Cinco ejercicios, {aciertos} correctos. Experiencia: {xp}. Nivel: {nivel}. Distancia de la sesión: {km} kilómetros.").format(
            sesion=a["sesion_nombre"], barco=barco["nombre"], aciertos=a["aciertos"],
            xp=a["xp"], nivel=f["nivel"], km=a["kilometros"])
        self._actividad = None
        self._menu = None
        self.p.cambiar_animo(2)
        self.p.pasar_horas(float(next((x.get("duracion", 60) for x in self.sesiones() if x["id"] == a["sesion"]), 60)) / 60.0)
        self.p.app.decir(resultado, True)

    def menu_inscripcion(self, prueba_id):
        prueba = next((x for x in self.pruebas() if x["id"] == prueba_id), None)
        if prueba is None:
            return
        ops = [Opcion(
            tr("{nombre}: {tripulantes} remeros").format(nombre=b["nombre"], tripulantes=b["tripulantes"]),
            lambda bote=b["id"], evento=prueba_id: self.competir(evento, bote),
            ayuda=tr("{modalidad}. {descripcion}").format(
                modalidad=tr("Scull") if b.get("modalidad") == "scull" else tr("Remo de punta"),
                descripcion=b.get("descripcion", ""))) for b in self.disponibles()]
        self.p.app.abrir(Menu(self.p.app,
            tr("Elige embarcación para {nombre}, {distancia} metros. Inscripción: {precio} euros.").format(
                nombre=prueba["nombre"], distancia=prueba["distancia"], precio=prueba.get("inscripcion", 0)),
            ops))

    def menu_competir(self):
        if not self.deportes.activo():
            self.p.app.decir(tr("Las regatas están desactivadas en las opciones deportivas."), True)
            return
        pruebas = [x for x in self.pruebas() if self._fecha_evento(x) == self.p.dia
                   and self._hora_prueba(x) - 90 <= self.p.reloj <= self._hora_prueba(x) + int(x.get("duracion", 60))]
        if not pruebas:
            self.p.app.decir(self.calendario(), True)
            return
        self.p.app.abrir(Menu(self.p.app, tr("Regatas disponibles hoy"), [
            Opcion(tr("{nombre}: {distancia} metros").format(nombre=x["nombre"], distancia=x["distancia"]),
                   lambda ident=x["id"]: self.menu_inscripcion(ident),
                   ayuda=tr("Inscripción: {precio} euros.").format(precio=x.get("inscripcion", 0)))
            for x in pruebas]))

    def competir(self, prueba_id, embarcacion_id):
        if not self.deportes.activo() or self._actividad is not None:
            self.p.app.decir(tr("Ya tienes una actividad en marcha o el deporte está desactivado."), True)
            return
        prueba = next((x for x in self.pruebas() if x["id"] == prueba_id), None)
        barco = self._embarcacion(embarcacion_id)
        if prueba is None or barco is None or int(barco.get("nivel", 1)) > self.nivel():
            self.p.app.decir(tr("La regata o la embarcación no están disponibles para ti."), True)
            return
        fecha = self._fecha_evento(prueba)
        hora = self._hora_prueba(prueba)
        if fecha != self.p.dia or not hora - 90 <= self.p.reloj <= hora + int(prueba.get("duracion", 60)):
            self.p.app.decir(tr("La próxima edición de {nombre} es el día {dia}, a las {hora}.").format(
                nombre=prueba["nombre"], dia=fecha, hora=self._hora(hora)), True)
            return
        if not self.p.pagar(int(prueba.get("inscripcion", 0))):
            return
        if self.p.reloj < hora:
            self.p.son("pasan_horas", cat="interfaz")
            self.p.pasar_horas((hora - self.p.reloj) / 60.0)
        f, p = self.progreso(), self.palmares()
        semilla = getattr(self.j, "semilla", 0)
        rng = random.Random(f"{semilla}:remo:regata:{self.p.dia}:{prueba_id}:{embarcacion_id}:{p['participaciones']}")
        condiciones = self.condiciones()
        condicion = rng.choice(condiciones) if condiciones else {"nombre": tr("Agua en calma"), "factor_tiempo": 1.0}
        equipos = self.equipos()
        rivales = list(equipos)
        rng.shuffle(rivales)
        tramos = max(2, int(prueba.get("tramos", 4) or 4))
        distancia = int(prueba.get("distancia", 1000))
        part = {
            "modo": "competicion", "prueba": prueba_id, "prueba_nombre": prueba["nombre"],
            "distancia": distancia, "embarcacion": embarcacion_id, "turno": 0,
            "total": tramos, "tiempo": 0.0, "fatiga": 0.0, "penalizacion": 0.0,
            "parciales": [], "rng": rng, "condicion": condicion,
            "rivales": rivales, "tiempos_rivales": {},
        }
        for equipo in rivales:
            barco_rival = self._embarcacion(equipo.get("embarcacion", "doble_scull")) or barco
            part["tiempos_rivales"][equipo["id"]] = self._tiempo_equipo(equipo, barco_rival, distancia, condicion, rng)
        self._actividad = part
        self.p.son("amb_mar", cat="interfaz", vol=0.2)
        self.p.app.decir(tr("Te alineas en la salida de {prueba}, a bordo de {barco}. {condicion}. La tripulación abierta ocupa los puestos restantes.").format(
            prueba=prueba["nombre"], barco=barco["nombre"], condicion=condicion.get("detalle", "")), True)
        self._mostrar_carrera()

    def _tiempo_equipo(self, equipo, barco, distancia, condicion, rng):
        fuerza = sum(float(equipo.get(k, 60)) for k in ("fuerza", "tecnica", "resistencia", "coordinacion")) / 4
        nivel = 1.16 - fuerza * 0.0021
        estabilidad = 1.0 + (60.0 - float(barco.get("estabilidad", 60))) * 0.001
        return (distancia / 500.0) * 112.0 / max(0.75, float(barco.get("velocidad", 1.0))) * nivel * estabilidad \
            * float(condicion.get("factor_tiempo", 1.0)) * rng.uniform(0.985, 1.025)

    def _mostrar_carrera(self):
        a = self._actividad
        if a is None or a["modo"] != "competicion":
            return
        barco = self._embarcacion(a["embarcacion"])
        fase = "salida" if a["turno"] == 0 else "final" if a["turno"] == a["total"] - 1 else "medio"
        ops = []
        tripulantes = int(barco.get("tripulantes", 1) or 1)
        for maniobra in self.maniobras(fase):
            if tripulantes == 1 and int(maniobra.get("bono_coordinacion", 0) or 0) > 0:
                continue
            if tripulantes > 1 and maniobra.get("solo_tripulante", False):
                continue
            ops.append(Opcion(
                maniobra["nombre"],
                lambda ident=maniobra["id"]: self._resolver_maniobra(ident),
                ayuda=maniobra.get("ayuda", "")))
        ops.append(Opcion(tr("Abandonar la regata"), self.cancelar,
                          ayuda=tr("Abandonas la prueba; no se registra una marca oficial.")))
        distancia_tramo = int(round(a["distancia"] / a["total"]))
        titulo = tr("{prueba}, tramo {n} de {total}, {metros} metros. Fatiga {fatiga} por ciento.").format(
            prueba=a["prueba_nombre"], n=a["turno"] + 1, total=a["total"],
            metros=min(distancia_tramo, a["distancia"] - a["turno"] * distancia_tramo),
            fatiga=int(a["fatiga"]))
        self._menu = Menu(self.p.app, titulo, ops, escapable=False)
        self.p.app.abrir(self._menu)

    def _resolver_maniobra(self, ident):
        a = self._actividad
        if a is None or a["modo"] != "competicion":
            return
        maniobra = next((x for x in self.maniobras(
            "salida" if a["turno"] == 0 else "final" if a["turno"] == a["total"] - 1 else "medio"
        ) if x["id"] == ident), None)
        if maniobra is None:
            return
        if self._menu is not None and self._menu in self.p.app.pila:
            self.p.app.cerrar(self._menu)
        self._menu = None
        f = self.progreso()
        barco = self._embarcacion(a["embarcacion"])
        media = sum(float(f.get(k, 35)) for k in ("tecnica", "resistencia", "coordinacion", "equilibrio")) / 4
        bono = float(maniobra.get("bono_tecnica", 0) or 0) * 0.35
        from . import progresion_deportiva
        habilidad = max(0.7, min(1.2, 1.12 - (media + bono) * 0.0017))
        habilidad *= max(0.94, 1.0 - progresion_deportiva.bono(self.p, "remo", "ritmo") * 0.004)
        fatiga = 1.0 + a["fatiga"] * 0.0028
        sincronizacion = 1.0
        if int(barco.get("tripulantes", 1)) > 1:
            falta = max(0.0, 55.0 - (float(f["coordinacion"]) + float(maniobra.get("bono_coordinacion", 0))))
            sincronizacion += falta * 0.0012
        condicion = float(a["condicion"].get("factor_tiempo", 1.0))
        estabilidad = 1.0 + (60.0 - float(barco.get("estabilidad", 60))) * 0.001
        factor = float(maniobra.get("factor_tiempo", 1.0))
        distancia_tramo = a["distancia"] / a["total"]
        ruido = a["rng"].uniform(0.985, 1.025)
        segundos = (distancia_tramo / 500.0) * 112.0 / max(0.75, float(barco.get("velocidad", 1.0))) \
            * habilidad * fatiga * sincronizacion * condicion * estabilidad * factor * ruido
        a["tiempo"] += segundos
        a["parciales"].append(segundos)
        coste = float(maniobra.get("fatiga", 0) or 0) * (1.0 - float(f["resistencia"]) / 250.0)
        recuperar = float(maniobra.get("recupera", 0) or 0)
        a["fatiga"] = max(0.0, min(100.0, a["fatiga"] + coste - recuperar))
        a["turno"] += 1
        self.p.son("puente_agua" if a["fatiga"] < 75 else "olas_casco", cat="interfaz", vol=0.28)
        puesto = self._puesto_provisional(a)
        texto = tr("Tramo completado. Parcial: {parcial}. Tiempo acumulado: {tiempo}. Fatiga: {fatiga} por ciento. Puesto provisional: {puesto} de {total}.").format(
            parcial=self._tiempo(segundos), tiempo=self._tiempo(a["tiempo"]),
            fatiga=int(a["fatiga"]), puesto=puesto, total=len(a["rivales"]) + 1)
        self.p.app.decir(texto, True)
        if a["turno"] >= a["total"]:
            self._terminar_regata()
        else:
            self._mostrar_carrera()

    def _puesto_provisional(self, a):
        media = a["tiempo"] / max(1, a["turno"])
        estimado = media * a["total"]
        mejores = sorted(a["tiempos_rivales"].values())
        return 1 + sum(1 for tiempo in mejores if tiempo <= estimado - 0.001)

    def _terminar_regata(self):
        a = self._actividad
        if a is None:
            return
        f, p = self.progreso(), self.palmares()
        clave = f"{a['embarcacion']}_{a['distancia']}"
        anteriores = float(f["mejores_tiempos"].get(clave, 0) or 0)
        mejoro = not anteriores or a["tiempo"] < anteriores
        if mejoro:
            f["mejores_tiempos"][clave] = round(a["tiempo"], 2)
        f["xp"] = int(f.get("xp", 0)) + 22 + int(a["distancia"] / 100)
        f["nivel"] = min(20, 1 + f["xp"] // 180)
        f["kilometros"] = round(float(f["kilometros"]) + a["distancia"] / 1000.0, 2)
        f["kilometros_competicion"] = round(float(f["kilometros_competicion"]) + a["distancia"] / 1000.0, 2)
        f["puntos"] = int(f.get("puntos", 0)) + max(1, 6 - self._puesto_final(a))
        f["embarcacion_preferida"] = a["embarcacion"]
        tiempos = [(a["tiempo"], tr("Tu embarcación"))]
        tiempos.extend((t, next((x["nombre"] for x in a["rivales"] if x["id"] == ident), ident))
                       for ident, t in a["tiempos_rivales"].items())
        tiempos.sort(key=lambda x: x[0])
        puesto = next(i + 1 for i, x in enumerate(tiempos) if x[1] == tr("Tu embarcación"))
        p["participaciones"] += 1
        p["mejor_tiempo"] = a["tiempo"] if not p["mejor_tiempo"] else min(float(p["mejor_tiempo"]), a["tiempo"])
        clave_titulo = f"{a['prueba']}:{a['embarcacion']}"
        vigentes = p["titulos_vigentes"]
        defendia = bool(vigentes.get(clave_titulo))
        if puesto == 1:
            p["victorias"] += 1
            p["titulos"] += int(not defendia)
            p["defensas"] += int(defendia)
            p["titulos_vigentes"][clave_titulo] = True
            p["victorias_por_distancia"][str(a["distancia"])] = int(p["victorias_por_distancia"].get(str(a["distancia"]), 0)) + 1
            f["medallas"]["oro"] += 1
            resultado = tr("¡Oro y victoria! Ganas la regata de {distancia} metros.").format(distancia=a["distancia"])
        else:
            p["derrotas"] += 1
            p["titulos_vigentes"].pop(clave_titulo, None)
            if puesto == 2:
                p["segundos"] += 1
                f["medallas"]["plata"] += 1
                resultado = tr("Medalla de plata. Terminas segundo, a {diferencia} del ganador.").format(
                    diferencia=self._tiempo(a["tiempo"] - tiempos[0][0]))
            elif puesto == 3:
                p["terceros"] += 1
                f["medallas"]["bronce"] += 1
                resultado = tr("Medalla de bronce. Terminas tercero.")
            else:
                resultado = tr("Terminas en el puesto {puesto}. La experiencia y el tiempo oficial quedan registrados.").format(puesto=puesto)
        from . import progresion_deportiva
        progresion_deportiva.registrar_actividad(
            self.p, "remo", "competicion",
            resultado="gana" if puesto == 1 else "pierde",
            puntos=max(1, 6 - puesto), xp=22 + int(a["distancia"] / 100),
            marca=a["tiempo"], menor=True,
            titulo=bool(puesto == 1 and not defendia),
            mejoras={"ritmo": 1.5, "resistencia": 1.0, "tecnica": 1.0})
        if puesto <= 3:
            p["podios"] += 1
            f["podios"] += 1
        if mejoro:
            resultado += " " + tr("¡Nuevo récord personal en esta embarcación y distancia!")
        lineas = [resultado, tr("Tu tiempo: {tiempo}. Puesto: {puesto} de {total}.").format(
            tiempo=self._tiempo(a["tiempo"]), puesto=puesto, total=len(tiempos))]
        lineas.append(tr("Clasificación:"))
        for i, (tiempo, nombre) in enumerate(tiempos, 1):
            lineas.append(tr("{puesto}. {nombre}: {tiempo}.").format(
                puesto=i, nombre=nombre, tiempo=self._tiempo(tiempo)))
        lineas.append(tr("Experiencia ganada: {xp}. Nivel actual: {nivel}. Kilómetros acumulados: {km}.").format(
            xp=22 + int(a["distancia"] / 100), nivel=f["nivel"], km=f["kilometros"]))
        self._actividad = None
        self._menu = None
        self.p.cambiar_animo(2 if puesto == 1 else 1 if puesto <= 3 else 0)
        self.p.pasar_horas(float(next((x.get("duracion", 60) for x in self.pruebas() if x["id"] == a["prueba"]), 60)) / 60.0)
        self.p.app.decir("\n".join(lineas), True)

    def _puesto_final(self, actividad):
        return 1 + sum(1 for tiempo in actividad["tiempos_rivales"].values() if tiempo < actividad["tiempo"])

    def menu_espectador(self):
        if not self.deportes.activo():
            self.p.app.decir(tr("Las regatas están desactivadas en las opciones deportivas."), True)
            return
        pruebas = [x for x in self.pruebas() if self._fecha_evento(x) == self.p.dia
                   and self._hora_prueba(x) - 90 <= self.p.reloj <= self._hora_prueba(x) + int(x.get("duracion", 60))]
        if not pruebas:
            self.p.app.decir(self.calendario(), True)
            return
        self.p.app.abrir(Menu(self.p.app, tr("Regatas que puedes escuchar hoy"), [
            Opcion(tr("{nombre}, {distancia} metros: entrada {precio} euros").format(
                        nombre=x["nombre"], distancia=x["distancia"], precio=x.get("entrada", 0)),
                   lambda ident=x["id"]: self.ver_regata(ident))
            for x in pruebas]))

    def ver_regata(self, prueba_id):
        if not self.deportes.activo():
            self.p.app.decir(tr("Las regatas están desactivadas en las opciones deportivas."), True)
            return
        prueba = next((x for x in self.pruebas() if x["id"] == prueba_id), None)
        if prueba is None:
            return
        fecha = self._fecha_evento(prueba)
        hora = self._hora_prueba(prueba)
        if fecha != self.p.dia or not hora - 90 <= self.p.reloj <= hora + int(prueba.get("duracion", 60)):
            self.p.app.decir(tr("La próxima regata es el día {dia}, a las {hora}.").format(
                dia=fecha, hora=self._hora(hora)), True)
            return
        if not self.p.pagar(int(prueba.get("entrada", 0))):
            return
        if self.p.reloj < hora:
            self.p.son("pasan_horas", cat="interfaz")
            self.p.pasar_horas((hora - self.p.reloj) / 60.0)
        self._escena_regata(prueba)

    def _escena_regata(self, prueba):
        rng = random.Random(f"{getattr(self.j, 'semilla', 0)}:{self.p.dia}:remo:espectador:{prueba['id']}")
        barco = next((x for x in self.embarcaciones() if x["id"] == "doble_scull"), self.embarcaciones()[0])
        condicion = rng.choice(self.condiciones()) if self.condiciones() else {"nombre": tr("Agua en calma"), "factor_tiempo": 1.0}
        equipos = self.equipos()
        tiempos = [
            (self._tiempo_equipo(
                x, self._embarcacion(x.get("embarcacion", "doble_scull")) or barco,
                prueba["distancia"], condicion, rng), x["nombre"])
            for x in equipos
        ]
        tiempos.sort(key=lambda x: x[0])
        fases = []
        tramos = max(2, int(prueba.get("tramos", 4)))
        for n in range(1, tramos + 1):
            lider = tiempos[0][1]
            metros = int(round(prueba["distancia"] / tramos))
            fases.append(tr("Tramo {n}: las tripulaciones recorren {metros} metros. {lider} pasa por delante; el viento y la corriente modifican el ritmo.").format(
                n=n, metros=metros, lider=lider))
        orden = tr("Resultado final. ") + " ".join(
            tr("{puesto}, {nombre}: {tiempo}.").format(puesto=i + 1, nombre=x[1], tiempo=self._tiempo(x[0]))
            for i, x in enumerate(tiempos[:3]))
        duracion = float(prueba.get("duracion", 60)) / 60.0

        def acabar():
            self.p.pasar_horas(duracion)

        escena = Escena(self.p, tr("{nombre}: regata de {distancia} metros").format(
            nombre=prueba["nombre"], distancia=prueba["distancia"]), al_acabar=acabar)
        escena.al_salir = lambda: (
            self.p.pasar_horas(duracion * max(0.1, escena.hechos / max(1, escena.total))),
            setattr(escena, "final", tr("Te marchas antes de la llegada. La regata continúa sin ti.")),
        )
        escena.bucle("amb_mar", 0.25)
        escena.paso(0.8, tr("Presentación de las tripulaciones"), lambda: (
            escena.son("megafonia_estadio", vol=0.35),
            escena.decir(tr("Las embarcaciones se alinean en las calles. {condicion}.").format(
                condicion=condicion.get("detalle", "")))))
        for n, texto in enumerate(fases, 1):
            escena.paso(1.0, tr("Tramo {n}").format(n=n),
                        lambda texto=texto: (escena.son("puente_agua", vol=0.3), escena.decir(texto)))
        escena.paso(0.8, tr("Llegada y clasificación"), lambda: (
            escena.son("marcador_enviar", vol=0.45), escena.decir(orden)))
        return self.p.app.abrir(escena)

    def cancelar(self):
        menu = self._menu
        if menu is not None and menu in self.p.app.pila:
            self.p.app.cerrar(menu)
        self._menu = None
        self._actividad = None
        self.p.app.decir(tr("Has abandonado la actividad. No se guarda ningún resultado oficial."), True)
