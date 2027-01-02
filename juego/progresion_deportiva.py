"""Carrera deportiva transversal y preparación técnica de las disciplinas clásicas.

Los subsistemas de clubes, artes marciales y deportes náuticos conservan sus propios
reglamentos y palmarés. Este módulo añade una trayectoria común y completa la
preparación de fútbol, surf, equitación, deportes de raqueta, precisión y resistencia.
"""
import random

from .i18n import tr
from .menus import Menu, Opcion


ATRIBUTOS = ("tecnica", "precision", "resistencia", "coordinacion", "equilibrio", "tactica", "fuerza", "ritmo")

DISCIPLINAS = {
    "futbol": (tr("Fútbol"), "tecnica"),
    "surf": (tr("Surf"), "equilibrio"),
    "equitacion": (tr("Equitación"), "equilibrio"),
    "tenis": (tr("Tenis"), "precision"),
    "golf": (tr("Golf"), "precision"),
    "billar": (tr("Billar"), "precision"),
    "dardos": (tr("Dardos"), "precision"),
    "bolos": (tr("Bolos"), "precision"),
    "pulsos": (tr("Pulsos"), "fuerza"),
    "correr": (tr("Carrera a pie"), "resistencia"),
    "bici": (tr("Ciclismo"), "resistencia"),
    "nadar": (tr("Natación"), "resistencia"),
    "triatlon": (tr("Triatlón"), "resistencia"),
    "baloncesto": (tr("Baloncesto"), "coordinacion"),
    "voleibol": (tr("Voleibol"), "tecnica"),
    "balonmano": (tr("Balonmano"), "coordinacion"),
    "futbol_sala": (tr("Fútbol sala"), "tecnica"),
    "futbol_playa": (tr("Fútbol playa"), "equilibrio"),
    "lucha_libre": (tr("Lucha libre"), "coordinacion"),
    "judo": (tr("Judo"), "tecnica"),
    "taekwondo": (tr("Taekwondo"), "equilibrio"),
    "karate": (tr("Karate deportivo"), "precision"),
    "jiu_jitsu": (tr("Jiu-jitsu brasileño"), "tecnica"),
    "kickboxing": (tr("Kickboxing"), "coordinacion"),
    "muay_thai": (tr("Muay Thai"), "resistencia"),
    "kung_fu": (tr("Kung-fu"), "equilibrio"),
    "motonautica": (tr("Carreras de lanchas"), "precision"),
    "remo": (tr("Remo deportivo"), "ritmo"),
}

# id, nombre, atributo, dificultad base, explicación
ENTRENAMIENTOS = {
    "futbol": (
        (("control", tr("Control orientado"), "tecnica", 78, tr("Primer toque y protección del balón.")),
         ("pase", tr("Pases a distintas distancias"), "precision", 76, tr("Ajusta fuerza y dirección del pase.")),
         ("regate", tr("Conducción y regate"), "coordinacion", 65, tr("Cambia de ritmo sin perder el balón.")),
         ("tiro", tr("Finalización a portería"), "precision", 58, tr("Busca colocación antes que fuerza.")),
         ("tactica", tr("Lectura de espacios"), "tactica", 70, tr("Anticipa movimientos y elige cuándo pasar."))),
        tr("Entrenamiento de fútbol")),
    "surf": (
        (("remada", tr("Remada y lectura de la serie"), "resistencia", 75, tr("Ajusta el esfuerzo a la llegada de las olas.")),
         ("puesta", tr("Puesta en pie sobre la tabla"), "equilibrio", 60, tr("Levántate en un movimiento fluido.")),
         ("linea", tr("Recorrido por la pared de la ola"), "tecnica", 62, tr("Mantén la velocidad sin cerrar la trayectoria.")),
         ("giro", tr("Giro y cambio de canto"), "coordinacion", 54, tr("Cambia de dirección conservando el equilibrio.")),
         ("mar", tr("Lectura del mar y seguridad"), "tactica", 78, tr("Elige una ola adecuada y evita zonas peligrosas."))),
        tr("Entrenamiento de surf")),
    "equitacion": (
        (("asiento", tr("Asiento y postura"), "equilibrio", 78, tr("Mantén una postura estable y relajada.")),
         ("riendas", tr("Contacto y control de riendas"), "tecnica", 70, tr("Da ayudas suaves y coherentes.")),
         ("pasos", tr("Transiciones entre aires"), "coordinacion", 62, tr("Coordina las ayudas al cambiar de paso.")),
         ("circulos", tr("Círculos y trazados"), "precision", 66, tr("Conserva una trayectoria regular.")),
         ("caballo", tr("Confianza y cuidado del caballo"), "tactica", 82, tr("Observa el comportamiento y respeta sus límites."))),
        tr("Entrenamiento de equitación")),
    "tenis": (
        (("saque", tr("Saque y lanzamiento de pelota"), "precision", 60, tr("Coordina lanzamiento, contacto y equilibrio.")),
         ("derecha", tr("Derecha y revés"), "tecnica", 72, tr("Ajusta la preparación y el punto de impacto.")),
         ("pies", tr("Desplazamiento y recuperación"), "coordinacion", 76, tr("Vuelve a una posición equilibrada después del golpe.")),
         ("volea", tr("Volea y juego en la red"), "precision", 58, tr("Acorta el movimiento y controla la dirección.")),
         ("tactica", tr("Construcción del punto"), "tactica", 70, tr("Cambia alturas y direcciones para abrir la pista."))),
        tr("Entrenamiento de tenis")),
    "golf": (
        (("agarre", tr("Agarre y colocación"), "tecnica", 78, tr("Revisa postura, alineación y agarre.")),
         ("hierro", tr("Golpe con hierro"), "precision", 64, tr("Controla la distancia y el contacto.")),
         ("madera", tr("Salida con madera"), "coordinacion", 55, tr("Coordina el giro sin forzar el movimiento.")),
         ("putt", tr("Putt de distancia"), "precision", 72, tr("Calcula la caída y la velocidad del green.")),
         ("campo", tr("Estrategia de campo"), "tactica", 76, tr("Elige la zona segura y el palo adecuado."))),
        tr("Entrenamiento de golf")),
    "billar": (
        (("postura", tr("Postura y puente"), "equilibrio", 80, tr("Estabiliza el cuerpo y el apoyo de la mano.")),
         ("linea", tr("Línea de tiro"), "precision", 64, tr("Visualiza la trayectoria antes de ejecutar.")),
         ("efecto", tr("Control de efecto"), "tecnica", 55, tr("Regula el punto de contacto con la bola blanca.")),
         ("fuerza", tr("Control de fuerza"), "precision", 70, tr("Ajusta la velocidad para dejar una buena posición.")),
         ("defensa", tr("Seguridad y posición"), "tactica", 74, tr("Piensa en la siguiente jugada, no solo en embocar."))),
        tr("Entrenamiento de billar")),
    "dardos": (
        (("postura", tr("Postura y alineación"), "equilibrio", 80, tr("Mantén una base estable.")),
         ("agrupacion", tr("Agrupación de lanzamientos"), "precision", 66, tr("Busca repetir el mismo punto de salida.")),
         ("ritmo", tr("Ritmo de lanzamiento"), "ritmo", 74, tr("Evita acelerar el gesto al final.")),
         ("altura", tr("Control de altura"), "coordinacion", 62, tr("Coordina brazo y liberación.")),
         ("cierre", tr("Cálculo de cierres"), "tactica", 70, tr("Planifica la combinación para cerrar la partida."))),
        tr("Entrenamiento de dardos")),
    "bolos": (
        (("carrera", tr("Aproximación a la línea"), "coordinacion", 76, tr("Sincroniza pasos y balanceo.")),
         ("soltada", tr("Liberación de la bola"), "tecnica", 68, tr("Suelta la bola con suavidad y control.")),
         ("direccion", tr("Línea de entrada"), "precision", 64, tr("Elige una referencia constante.")),
         ("efecto", tr("Lectura del aceite y efecto"), "tactica", 56, tr("Adapta la trayectoria a la pista.")),
         ("repuesto", tr("Conversión de spares"), "precision", 72, tr("Practica las posiciones que quedan abiertas."))),
        tr("Entrenamiento de bolos")),
    "pulsos": (
        (("agarre", tr("Agarre y muñeca"), "fuerza", 66, tr("Trabaja fuerza de mano sin perder alineación.")),
         ("antebrazo", tr("Resistencia de antebrazo"), "resistencia", 72, tr("Mantén un esfuerzo controlado.")),
         ("estabilidad", tr("Estabilidad del hombro"), "equilibrio", 76, tr("Conserva una postura estable y segura.")),
         ("tecnica", tr("Técnica de palanca"), "tecnica", 58, tr("Aprende la mecánica sin tirones bruscos.")),
         ("salida", tr("Reacción y salida"), "coordinacion", 64, tr("Responde a la señal sin anticiparte."))),
        tr("Preparación de pulsos")),
    "correr": (
        (("rodaje", tr("Rodaje aeróbico"), "resistencia", 80, tr("Mantén un ritmo que puedas sostener.")),
         ("intervalos", tr("Intervalos controlados"), "ritmo", 62, tr("Alterna tramos vivos y recuperación.")),
         ("tecnica", tr("Técnica de carrera"), "coordinacion", 72, tr("Trabaja cadencia y apoyo.")),
         ("respiracion", tr("Respiración y cadencia"), "resistencia", 76, tr("Coordina respiración y zancada.")),
         ("sprint", tr("Aceleración final"), "fuerza", 55, tr("Reserva energía para el último tramo."))),
        tr("Preparación de carrera")),
    "bici": (
        (("cadencia", tr("Cadencia constante"), "ritmo", 78, tr("Pedalea con una frecuencia regular.")),
         ("fondo", tr("Resistencia de fondo"), "resistencia", 80, tr("Construye resistencia sin salir de tu zona de control.")),
         ("subida", tr("Trabajo de subida"), "fuerza", 60, tr("Mantén el esfuerzo en una pendiente.")),
         ("curva", tr("Trazada y curvas"), "tecnica", 68, tr("Frena antes y conserva una línea limpia.")),
         ("peloton", tr("Lectura del pelotón"), "tactica", 64, tr("Elige cuándo protegerte y cuándo atacar."))),
        tr("Preparación ciclista")),
    "nadar": (
        (("tecnica", tr("Técnica de brazada"), "tecnica", 72, tr("Busca un recorrido eficaz de la mano.")),
         ("respirar", tr("Respiración bilateral"), "coordinacion", 68, tr("Gira para respirar sin perder la alineación.")),
         ("patada", tr("Patada y posición"), "equilibrio", 70, tr("Mantén el cuerpo horizontal.")),
         ("series", tr("Series de resistencia"), "resistencia", 64, tr("Regula el ritmo para completar la distancia.")),
         ("viraje", tr("Orientación y virajes"), "precision", 60, tr("Controla la aproximación y la salida."))),
        tr("Preparación de natación")),
    "triatlon": (
        (("transicion", tr("Transiciones"), "coordinacion", 58, tr("Cambia de disciplina sin perder tiempo.")),
         ("agua", tr("Nado en aguas abiertas"), "resistencia", 64, tr("Mantén orientación y respiración.")),
         ("bici", tr("Ritmo sobre la bicicleta"), "ritmo", 68, tr("Administra el esfuerzo de la etapa ciclista.")),
         ("carrera", tr("Carrera después de la bici"), "resistencia", 55, tr("Adapta la zancada con las piernas fatigadas.")),
         ("estrategia", tr("Distribución del esfuerzo"), "tactica", 70, tr("Evita gastar todas las fuerzas en la primera etapa."))),
        tr("Preparación de triatlón")),
}

PRUEBAS = {
    "carrera_10k": ("correr",),
    "bici_vuelta": ("bici",),
    "travesia": ("nadar",),
    "triatlon": ("nadar", "bici", "correr", "triatlon"),
}

def _estado(p):
    raiz = getattr(p.j, "deportes", None)
    if raiz is None:
        return None
    carrera = getattr(raiz, "carrera_deportiva", None)
    if not isinstance(carrera, dict):
        carrera = {}
        raiz.carrera_deportiva = carrera
    carrera.setdefault("disciplinas", {})
    carrera.setdefault("totales", {})
    for clave, valor in {
        "xp": 0, "sesiones": 0, "competiciones": 0, "victorias": 0,
        "derrotas": 0, "empates": 0, "titulos": 0,
    }.items():
        carrera["totales"].setdefault(clave, valor)
    return carrera

def ficha(p, disciplina):
    if disciplina not in DISCIPLINAS:
        return None
    carrera = _estado(p)
    if carrera is None:
        return None
    fichas = carrera["disciplinas"]
    f = fichas.get(disciplina)
    if not isinstance(f, dict):
        f = {}
        fichas[disciplina] = f
    for clave, valor in {
        "xp": 0, "nivel": 1, "sesiones": 0, "competiciones": 0,
        "victorias": 0, "derrotas": 0, "empates": 0, "titulos": 0,
        "fatiga": 0.0, "ultimo_dia": int(getattr(p, "dia", 1)),
        "mejor_marca": None, "habilidades": {},
    }.items():
        f.setdefault(clave, valor)
    if not isinstance(f.get("habilidades"), dict):
        f["habilidades"] = {}
    for atributo in ATRIBUTOS:
        f["habilidades"].setdefault(atributo, 0.0)
    return f

def fatiga_actual(p, disciplina):
    f = ficha(p, disciplina)
    if f is None:
        return 0.0
    dias = max(0, int(getattr(p, "dia", 1)) - int(f.get("ultimo_dia", 1)))
    return max(0.0, min(100.0, float(f.get("fatiga", 0)) - dias * 18.0))

def bono(p, disciplina, atributo=None):
    """Bonificación neta de rendimiento, en puntos porcentuales."""
    f = ficha(p, disciplina)
    if f is None:
        return 0.0
    atributo = atributo or DISCIPLINAS[disciplina][1]
    if atributo not in ATRIBUTOS:
        atributo = DISCIPLINAS[disciplina][1]
    habilidad = float(f["habilidades"].get(atributo, 0.0))
    fatiga = fatiga_actual(p, disciplina)
    return max(-8.0, min(12.0, habilidad * 0.28 + (int(f.get("nivel", 1)) - 1) * 0.25 - fatiga * 0.08))

def registrar_actividad(p, disciplina, tipo, resultado=None, puntos=0, xp=None,
                        marca=None, menor=False, titulo=False, mejoras=None):
    """Registra una sesión o competición en la carrera transversal."""
    if disciplina not in DISCIPLINAS:
        return None
    f = ficha(p, disciplina)
    carrera = _estado(p)
    if f is None or carrera is None:
        return None
    tipo = str(tipo or "actividad")
    puntos = float(puntos or 0)
    ganancia = int(xp if xp is not None else (18 if tipo == "entrenamiento" else 14))
    ganancia = max(0, min(250, ganancia))
    f["xp"] = int(f.get("xp", 0)) + ganancia
    f["nivel"] = min(30, 1 + int(f["xp"]) // 100)
    if tipo == "entrenamiento":
        f["sesiones"] = int(f.get("sesiones", 0)) + 1
        f["fatiga"] = min(100.0, fatiga_actual(p, disciplina) + 18.0)
        mejoras = mejoras or {DISCIPLINAS[disciplina][1]: 2.0}
    else:
        f["competiciones"] = int(f.get("competiciones", 0)) + 1
        f["fatiga"] = min(100.0, fatiga_actual(p, disciplina) + 12.0)
        atributo = DISCIPLINAS[disciplina][1]
        mejoras = mejoras or {atributo: 1.0}
        if resultado == "gana":
            f["victorias"] = int(f.get("victorias", 0)) + 1
        elif resultado == "pierde":
            f["derrotas"] = int(f.get("derrotas", 0)) + 1
        elif resultado == "empate":
            f["empates"] = int(f.get("empates", 0)) + 1
    for atributo, valor in (mejoras or {}).items():
        if atributo in ATRIBUTOS:
            f["habilidades"][atributo] = max(0.0, min(100.0,
                float(f["habilidades"].get(atributo, 0.0)) + float(valor)))
    if marca is not None:
        antes = f.get("mejor_marca")
        try:
            mejor = antes is None or (float(marca) < float(antes) if menor else float(marca) > float(antes))
        except (TypeError, ValueError):
            mejor = False
        if mejor:
            f["mejor_marca"] = float(marca)
    if titulo:
        f["titulos"] = int(f.get("titulos", 0)) + 1
    f["ultimo_dia"] = int(getattr(p, "dia", 1))
    total = carrera["totales"]
    total["xp"] = int(total.get("xp", 0)) + ganancia
    if tipo == "entrenamiento":
        total["sesiones"] = int(total.get("sesiones", 0)) + 1
    else:
        total["competiciones"] = int(total.get("competiciones", 0)) + 1
        if resultado == "gana":
            total["victorias"] = int(total.get("victorias", 0)) + 1
        elif resultado == "pierde":
            total["derrotas"] = int(total.get("derrotas", 0)) + 1
        elif resultado == "empate":
            total["empates"] = int(total.get("empates", 0)) + 1
    if titulo:
        total["titulos"] = int(total.get("titulos", 0)) + 1
    return f

def rango_general(p):
    total = _estado(p)["totales"]["xp"]
    return (
        tr("Aficionado") if total < 150 else
        tr("Deportista amateur") if total < 500 else
        tr("Competidor regional") if total < 1100 else
        tr("Competidor avanzado") if total < 2200 else
        tr("Deportista de élite") if total < 4000 else tr("Leyenda deportiva")
    )

def ficha_txt(p, disciplina):
    if disciplina not in DISCIPLINAS:
        return tr("No existe esa disciplina.")
    f = ficha(p, disciplina)
    nombre = DISCIPLINAS[disciplina][0]
    fatiga = int(round(fatiga_actual(p, disciplina)))
    habilidades = ", ".join(
        tr("{nombre}: {valor}").format(nombre=tr(k.capitalize()), valor=int(round(v)))
        for k, v in sorted(f["habilidades"].items(), key=lambda x: -x[1]) if v > 0
    ) or tr("Todavía sin especialidades desarrolladas")
    return tr("Tu carrera de {nombre}: nivel {nivel}, {xp} XP, {sesiones} entrenamientos, "
              "{competiciones} competiciones, {victorias} victorias, {derrotas} derrotas, "
              "{titulos} títulos y fatiga actual del {fatiga} por ciento. Habilidades: {habilidades}.").format(
        nombre=nombre, nivel=f["nivel"], xp=f["xp"], sesiones=f["sesiones"],
        competiciones=f["competiciones"], victorias=f["victorias"],
        derrotas=f["derrotas"], titulos=f["titulos"], fatiga=fatiga,
        habilidades=habilidades)

def resumen_txt(p):
    carrera = _estado(p)
    t = carrera["totales"]
    activas = [(ident, f) for ident, f in carrera["disciplinas"].items()
               if isinstance(f, dict) and (int(f.get("sesiones", 0)) or int(f.get("competiciones", 0)))]
    activas.sort(key=lambda x: (-int(x[1].get("xp", 0)), x[0]))
    lineas = [
        tr("Tu carrera deportiva general: {rango}.").format(rango=rango_general(p)),
        tr("{xp} XP, {sesiones} entrenamientos, {competiciones} competiciones, "
           "{victorias} victorias, {derrotas} derrotas y {titulos} títulos.").format(
            xp=t["xp"], sesiones=t["sesiones"], competiciones=t["competiciones"],
            victorias=t["victorias"], derrotas=t["derrotas"], titulos=t["titulos"]),
    ]
    if activas:
        lineas.append(tr("Disciplinas con actividad registrada:"))
        for ident, f in activas:
            lineas.append(tr("{nombre}: nivel {nivel}, {xp} XP; {sesiones} entrenamientos y "
                             "{competiciones} competiciones.").format(
                nombre=DISCIPLINAS.get(ident, (ident, ""))[0], nivel=f.get("nivel", 1),
                xp=f.get("xp", 0), sesiones=f.get("sesiones", 0),
                competiciones=f.get("competiciones", 0)))
    else:
        lineas.append(tr("Todavía no hay actividades deportivas registradas."))
    lineas.append(tr("La fatiga baja con los días de descanso; no necesitas entrenar a diario."))
    return "\n".join(lineas)

def opciones_disciplina(p, disciplina):
    if disciplina not in ENTRENAMIENTOS:
        return []
    nombre = DISCIPLINAS[disciplina][0]
    return [
        Opcion(tr("Entrenamiento especializado: {nombre}").format(nombre=nombre),
               lambda d=disciplina: entrenar(p, d),
               ayuda=tr("Cinco ejercicios elegidos por ti. Cada ejercicio desarrolla una habilidad y deja fatiga que se recupera descansando.")),
        Opcion(tr("Consultar tu carrera de {nombre}").format(nombre=nombre),
               lambda d=disciplina: p.app.decir(ficha_txt(p, d), True),
               ayuda=tr("Muestra nivel, habilidades, entrenamientos, resultados y fatiga.")),
    ]

def opcion_resumen(p):
    return Opcion(tr("Consultar tu carrera deportiva general"),
                  lambda: p.app.decir(resumen_txt(p), True),
                  ayuda=tr("Reúne tu experiencia, sesiones, competiciones, victorias y títulos de todas las disciplinas."))

def opciones_lugar(p, lugar):
    """Añade preparación para los juegos clásicos disponibles en el local."""
    from . import ocio
    ids = {g.get("id") for g in ocio.juegos_en(p, lugar)}
    ops = []
    for ident in ("futbol", "surf", "equitacion", "tenis", "golf", "billar", "dardos", "bolos", "pulsos"):
        if ident in ids:
            ops.extend(opciones_disciplina(p, ident))
    if "pruebas" in ids:
        vistos = set()
        for prueba in ocio.pruebas_en(p, lugar):
            for disciplina in PRUEBAS.get(prueba.get("id"), ()):
                if disciplina in ENTRENAMIENTOS and disciplina not in vistos:
                    ops.extend(opciones_disciplina(p, disciplina))
                    vistos.add(disciplina)
    if ops:
        ops.append(opcion_resumen(p))
    return ops

def entrenar(p, disciplina):
    """Sesión de cinco ejercicios, con mejora por atributo y recuperación por descanso."""
    if disciplina not in ENTRENAMIENTOS:
        p.app.decir(tr("Ese programa de entrenamiento no está disponible."), True)
        return
    f = ficha(p, disciplina)
    acciones, nombre = ENTRENAMIENTOS[disciplina]
    semilla = getattr(p.j, "semilla", 0)
    sesion = {
        "turno": 0, "total": 5, "xp": 0, "aciertos": 0,
        "mejoras": {}, "menu": None,
        "rng": random.Random("{s}:{d}:{r}:{id}:{n}".format(
            s=semilla, d=p.dia, r=p.reloj, id=disciplina, n=f["sesiones"])),
    }

    def mostrar():
        n = sesion["turno"] + 1
        ops = [Opcion(titulo, lambda k=ident: resolver(k), ayuda=ayuda)
               for ident, titulo, atributo, base, ayuda in acciones]
        ops.append(Opcion(tr("Cancelar entrenamiento"), cancelar,
                          ayuda=tr("La sesión incompleta no guarda experiencia ni fatiga.")))
        m = Menu(p.app, tr("{nombre}: ejercicio {n} de {total}").format(
            nombre=nombre, n=n, total=sesion["total"]), ops, escapable=False)
        sesion["menu"] = m
        p.app.abrir(m)

    def cancelar():
        m = sesion.get("menu")
        if m is not None and m in p.app.pila:
            p.app.cerrar(m)
        sesion["menu"] = None
        p.app.decir(tr("Has cancelado el entrenamiento. No se guarda ningún progreso."), True)

    def resolver(ident):
        accion = next((x for x in acciones if x[0] == ident), None)
        if accion is None:
            return
        m = sesion.get("menu")
        if m is not None and m in p.app.pila:
            p.app.cerrar(m)
        sesion["menu"] = None
        _, titulo, atributo, base, ayuda = accion
        prob = base + (int(f["nivel"]) - 1) * 0.35 + bono(p, disciplina, atributo) * 0.3
        prob -= fatiga_actual(p, disciplina) * 0.12
        acierto = sesion["rng"].random() * 100 < max(25.0, min(96.0, prob))
        sesion["turno"] += 1
        sesion["aciertos"] += int(acierto)
        sesion["xp"] += 9 if acierto else 5
        mejora = 2.6 if acierto else 1.0
        sesion["mejoras"][atributo] = sesion["mejoras"].get(atributo, 0.0) + mejora
        p.son("menu_ok" if acierto else "menu_mover", cat="interfaz", vol=0.25)
        p.app.decir(
            tr("Bien ejecutado: {ejercicio}. Mejoras {atributo}.").format(
                ejercicio=titulo, atributo=tr(atributo.capitalize()))
            if acierto else
            tr("No sale perfecto: {ejercicio}. Aun así, el ejercicio suma práctica.").format(ejercicio=titulo),
            True)
        if sesion["turno"] >= sesion["total"]:
            terminar()
        else:
            mostrar()

    def terminar():
        mejoras = sesion["mejoras"]
        f2 = registrar_actividad(
            p, disciplina, "entrenamiento", puntos=sesion["aciertos"],
            xp=sesion["xp"], mejoras=mejoras)
        if f2 is not None:
            p.cambiar_animo(2)
            p.pasar_horas(1.0)
            p.app.decir(tr("Sesión completada de {nombre}: {aciertos} aciertos de {total}, "
                           "{xp} XP y nivel {nivel}. Tu fatiga actual es {fatiga} por ciento.").format(
                nombre=nombre, aciertos=sesion["aciertos"], total=sesion["total"],
                xp=sesion["xp"], nivel=f2["nivel"],
                fatiga=int(round(fatiga_actual(p, disciplina)))), True)

    mostrar()
