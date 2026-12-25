"""Deportes que juegas tú: fútbol, deportes de equipo, surf y equitación.

- Fútbol, en el Club Deportivo La Alameda o en el polideportivo de San Lucero: un partido con amigos, jugada a jugada
  (pasar, regatear o chutar), que sale mejor cuanto más en forma estás. Y la liga del barrio: te apuntas, y cada sábado
  por la mañana hay partido; se lleva la clasificación, y el que la gana al final de la estación, se lleva el trofeo.
- Surf, en las playas con chiringuito: alquilas una tabla y vas ola a ola (remar, ponerte de pie, girar o esperar la
  siguiente). Con la práctica coges más olas; en verano y con levante hay más.
- Caballo: clases en el hipódromo, comprar uno propio y montarlo por el campo, en los cotos de Villaseca y Fuentefría.
  Un lugar de los datos o de un mod también puede ser cuadra («cuadra_caballos») o camino para montar («montar_caballo»).
  Hay que pagar su cuadra y su comida cada día; si lo descuidas, pierde forma y te quiere menos.
- Además: baloncesto, voleibol, balonmano y bádminton, con partidos cortos por turnos y menús hablados.
- También están las pruebas deportivas (carreras, bici, travesía y triatlón), el gimnasio y el ring.

Todo sube tu forma y tu ánimo. Opción «Deportes que juegas tú» (Opciones, Vida, reputación y consecuencias): sí o no.
Subsistema p.sis.deportes; el estado en j.deportes (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import ocio
from . import progresion_deportiva
from .encuentros import dia_semana

AJ = Ajustes("deportes", {
    "jugadas": 5, "futbol_animo": 6, "futbol_horas": 2, "liga_inscripcion": 40, "liga_equipos": 6, "liga_premio": 500,
    "tabla_precio": 15, "olas": 5, "surf_horas": 2, "surf_animo": 6, "clase_caballo": 50, "caballo_precio": 6000, "cuadra_dia": 25,
    "paseo_animo": 8, "paseo_horas": 2, "forma_caballo_baja": 4, "xp_resistencia": 25,
    "colectivas_jugadas": 5, "colectivas_animo": 6, "colectivas_horas": 1,
    "colectivas_rival_pct": 45, "colectivas_practica": 1.5,
    "colectivas_practica_max": 15, "colectivas_habilidad_factor": 0.20, "colectivas_enfoque_factor": 0.10,
    "colectivas_racha_max": 5, "colectivas_racha_bono": 0.8, "colectivas_fatiga_max": 85,
    "colectivas_fatiga_resistencia": 0.18, "colectivas_fatiga_factor": 0.28,
    "colectivas_ventaja_max": 20, "colectivas_ventaja_base": 8, "colectivas_ventaja_tactica": 0.05,
    "colectivas_impulso_min": -8, "colectivas_impulso_max": 12,
    "colectivas_impulso_preparacion": 3, "colectivas_impulso_acierto": 4, "colectivas_impulso_fallo": 4,
    "colectivas_esfuerzo_intenso": 12, "colectivas_esfuerzo_preparacion": 4,
    "colectivas_esfuerzo_defensivo": 6, "colectivas_esfuerzo_normal": 8, "colectivas_resistencia_divisor": 250,
    "colectivas_precision_fallo_min": 3, "colectivas_precision_fallo_max": 6,
    "colectivas_precision_rival_min": -2, "colectivas_precision_rival_max": 1,
    "colectivas_beisbol_jonron_pct": 12, "colectivas_beisbol_rival_factor": 0.30,
    "colectivas_beisbol_rival_max_pct": 35, "colectivas_contra_bonus": 10,
    "colectivas_tactica_contra_factor": 0.08,
    "colectivas_mejora_min": 1, "colectivas_mejora_max": 4,
    "colectivas_mejora_acierto": 1, "colectivas_mejora_fallo": 1,
    "colectivas_acierto_alto": 0.75, "colectivas_acierto_bajo": 0.25,
    "colectivas_arco_viento_frontal": -8,
    "colectivas_arco_viento_lateral": -6,
    "colectivas_arco_distancia": -10,
    "colectivas_arco_presion_final": -4,
    "colectivas_arco_compensar_frontal": 8,
    "colectivas_arco_compensar_lateral": 6,
    "colectivas_inscripcion": 30, "colectivas_premio": 300, "colectivas_partidos_min": 3,
    "colectivas_partido_mejora": 2, "entreno_precio": 25, "entreno_horas": 1,
    "entreno_tecnica": 5, "entreno_resistencia": 4, "entreno_tactica": 3,
}, {
    "jugadas": [tr("Te llega el balón en el centro del campo; un rival viene a por ti."), tr("Robas un balón cerca de tu área."),
                tr("Te la ponen al hueco, cerca de la frontal."), tr("Un córner a tu favor: el balón cae a tu zona."),
                tr("Estás solo en la banda y el portero está adelantado.")],
    "jugadas_baloncesto": [tr("Recibes el balón en la frontal; un defensor te cierra el paso."), tr("Tu compañero te encuentra libre en la esquina."),
                           tr("Robas el balón y sales rápido al contraataque."), tr("Quedan pocos segundos de posesión; hay que decidir.")],
    "jugadas_voleibol": [tr("El rival manda el balón al fondo de tu campo."), tr("El saque viene flotando hacia tu zona."), tr("Tu equipo recibe y prepara el ataque."),
                         tr("El balón queda alto junto a la red.")],
    "jugadas_balonmano": [tr("Recibes cerca de la línea de nueve metros; la defensa se cierra."), tr("El pivote pide el balón entre dos defensores."),
                          tr("Recuperas el balón y el equipo sale al contraataque."), tr("El portero rival se adelanta un paso.")],
    "jugadas_badminton": [tr("El volante viene alto hacia el fondo de la pista."), tr("Tu rival se acerca a la red y deja espacio atrás."),
                         tr("El intercambio se alarga; busca un hueco."), tr("El volante cae cerca de la línea lateral.")],
    "frases_acierto_colectivo": [tr("¡Buena jugada! Sumas {puntos} al marcador."), tr("¡Punto para ti! Añades {puntos} al marcador.")],
    "frases_fallo_colectivo": [tr("La jugada no sale; el rival recupera la iniciativa."), tr("Se te escapa por poco. Toca defender.")],
    "jugadas_futbol_sala": [tr("Recibes en una pista pequeña y un rival te encierra junto a la banda."), tr("Un compañero se desmarca a tu espalda."),
                             tr("La defensa deja un hueco frente al área."), tr("El portero sale a tapar el primer palo.")],
    "jugadas_rugby": [tr("Tu equipo está cerca de la línea de ensayo."), tr("Un defensor sale a por ti y el apoyo llega por la derecha."),
                      tr("Hay espacio para patear a palos."), tr("El rival se ha cerrado y puedes cambiar el sentido del ataque.")],
    "jugadas_beisbol": [tr("El lanzador se prepara y el público guarda silencio."), tr("La bola viene rápida por el centro."),
                        tr("Hay un corredor en primera base."), tr("El lanzamiento viene alto y puedes esperar o batear.")],
    "jugadas_hockey": [tr("El disco queda junto a la banda."), tr("Un compañero entra libre por el centro."),
                       tr("El portero tapa el primer palo."), tr("El rival inicia una salida rápida.")],
    "jugadas_tenis_mesa": [tr("La pelota bota corta cerca de la red."), tr("El rival manda un golpe rápido hacia tu revés."),
                           tr("La pelota llega alta y ofrece ocasión de remate."), tr("El intercambio va de lado a lado de la mesa.")],
    "jugadas_squash": [tr("La pelota vuelve de la pared frontal hacia tu derecha."), tr("Tu rival se queda cerca de la línea de saque."),
                       tr("La pelota rebota muy cerca del suelo."), tr("Tienes tiempo para recuperar el centro de la pista.")],
    "jugadas_padel": [tr("La pareja rival sube a la red."), tr("La pelota rebota en el cristal del fondo."),
                      tr("Tu compañero cubre el centro y te deja la banda."), tr("La bola queda alta junto a la red.")],
    "jugadas_esgrima": [tr("Tu rival avanza con la punta en línea."), tr("Hay distancia para una finta y un cambio de ritmo."),
                        tr("El rival amaga un ataque al pecho."), tr("Tu parada puede abrir una respuesta inmediata.")],
    "jugadas_tiro_arco": [tr("La diana está a diez metros y el viento llega de frente."),
                          tr("La diana está a dieciocho metros; la brisa empuja desde la izquierda."),
                          tr("La siguiente ronda es más lejana y el silencio ayuda a concentrarte."),
                          tr("El juez anuncia el último disparo de la tanda.")],
    "frases_acierto_sin_puntos": [tr("Buena decisión: conservas la posesión y preparas la siguiente jugada."),
                                 tr("La acción sale bien. Ganas espacio para continuar.")],
    "frases_entreno": [tr("Entrenas {deporte} con enfoque en {enfoque}. Tu nivel pasa de {antes} a {despues} sobre 100.")],
    "frases_liga_ganada": [tr("¡Campeonato ganado en {deporte}! La liga te entrega {premio} para celebrarlo.")],
    "frases_liga_fin": [tr("Termina la liga de {deporte}: has jugado {j} partidos y sumado {p} puntos. La próxima temporada habrá otra oportunidad.")],
    "frases_gol": [tr("¡Gol! La clavas por la escuadra."), tr("¡Gol! Raso y por bajo de las piernas del portero.")],
    "frases_fallo": [tr("Se te va alta."), tr("El portero la para sin problemas.")],
    "frases_pase_bien": [tr("Buen pase: tu compañero la mete. ¡Gol!"), tr("Pase al hueco perfecto, y gol de tu equipo.")],
    "frases_pase_mal": [tr("El pase se queda corto y te la roban.")],
    "frases_regate_bien": [tr("Te lo quitas de encima con un amago y sigues."), tr("Un caño precioso. La grada, que son cuatro, aplaude.")],
    "frases_regate_mal": [tr("Te la quitan limpiamente.")],
    "frases_final_futbol": [tr("Final del partido: {a} a {b}. {como}")],
    "rivales_liga": [tr("Los del Barrio Viejo"), tr("Peña El Ancla"), tr("Deportivo Las Torres"), tr("Atlético La Colina"), tr("Polígono Hierro")],
    "frases_ola_bien": [tr("Coges la ola y te deslizas hasta la orilla."), tr("Te pones de pie a la primera y la ola te lleva.")],
    "frases_ola_mal": [tr("Te revuelca la espuma: tragas agua."), tr("Te caes al ponerte de pie.")],
    "frases_ola_espera": [tr("Dejas pasar la ola. Viene otra."),],
    "frases_final_surf": [tr("Sales del agua con {n} olas cogidas de {t}. Agotad[o|a] y feliz.")],
    "frases_campeon": [tr("¡Tu equipo gana la liga del barrio! Os dan el trofeo y {premio} para celebrarlo.")],
    "frases_liga_fin": [tr("Se acaba la liga del barrio: tu equipo suma {p} puntos. La próxima estación, más.")],
    "frases_paseo": [tr("Paseas a caballo con {n} entre olivos y encinas. El aire huele a tierra mojada."),
                     tr("{n} galopa por el camino del coto y tú te agarras riendo.")],
    "frases_caballo_descuidado": [tr("{n} está desatendido: ha perdido forma. Llévale a pasear."),],
    "frases_caballo_impago": [tr("No te llega para la cuadra de {n}: lo cuidan unos días a cuenta, pero se resiente."),],
}, cero=("liga_premio", "forma_caballo_baja", "cuadra_dia", "colectivas_animo", "colectivas_horas", "colectivas_rival_pct", "colectivas_practica",
        "colectivas_inscripcion", "colectivas_premio", "colectivas_partido_mejora", "entreno_precio", "entreno_horas",
        "entreno_tecnica", "entreno_resistencia", "entreno_tactica",
        "colectivas_practica_max",
        "colectivas_habilidad_factor",
        "colectivas_enfoque_factor",
        "colectivas_racha_max",
        "colectivas_racha_bono",
        "colectivas_fatiga_max",
        "colectivas_fatiga_resistencia",
        "colectivas_fatiga_factor",
        "colectivas_ventaja_max",
        "colectivas_ventaja_base",
        "colectivas_ventaja_tactica",
        "colectivas_impulso_min",
        "colectivas_impulso_max",
        "colectivas_impulso_preparacion",
        "colectivas_impulso_acierto",
        "colectivas_impulso_fallo",
        "colectivas_esfuerzo_intenso",
        "colectivas_esfuerzo_preparacion",
        "colectivas_esfuerzo_defensivo",
        "colectivas_esfuerzo_normal",
        "colectivas_precision_fallo_min",
        "colectivas_precision_fallo_max",
        "colectivas_precision_rival_min",
        "colectivas_precision_rival_max",
        "colectivas_beisbol_jonron_pct",
        "colectivas_beisbol_rival_factor",
        "colectivas_beisbol_rival_max_pct",
        "colectivas_contra_bonus",
        "colectivas_tactica_contra_factor",
        "colectivas_mejora_min",
        "colectivas_mejora_max",
        "colectivas_mejora_acierto",
        "colectivas_mejora_fallo",
        "colectivas_acierto_alto",
        "colectivas_acierto_bajo",
        "colectivas_arco_viento_frontal",
        "colectivas_arco_viento_lateral",
        "colectivas_arco_distancia",
        "colectivas_arco_presion_final",
        "colectivas_arco_compensar_frontal",
        "colectivas_arco_compensar_lateral"),
    negativos=("colectivas_impulso_min", "colectivas_precision_rival_min", "colectivas_arco_viento_frontal", "colectivas_arco_viento_lateral", "colectivas_arco_distancia", "colectivas_arco_presion_final", "colectivas_arco_compensar_frontal", "colectivas_arco_compensar_lateral"))

_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
FUTBOL = ("club_deportivo_pb", "sl_gimnasio")
SURF = ("chiringuito", "cb_chiringuito", "it_chiringuito")
CABALLO_COMPRA = ("hipodromo",)
CABALLO_MONTAR = ("vs_coto", "ff_coto", "vs_granja")

# Deportes de equipo y de raqueta que se juegan por turnos, con menús y avisos hablados.
COLECTIVOS = {
    "baloncesto": {
        "nombre": tr("baloncesto"), "texto": tr("Jugar al baloncesto"),
        "lugares": FUTBOL, "jugadas": "jugadas_baloncesto", "puntos_rival": 2,
        "ayuda": tr("Partido corto, posesión a posesión. Elige entre tirar, pasar, penetrar o buscar un triple."),
        "acciones": (
            (tr("Lanzar a canasta"), "tiro", -3, 2, tr("Busca el aro con un lanzamiento seguro.")),
            (tr("Pasar al compañero libre"), "pase", 12, 2, tr("El pase abre una ocasión clara.")),
            (tr("Penetrar botando"), "penetrar", 2, 2, tr("Intenta superar al defensor y acercarte al aro.")),
            (tr("Buscar un triple"), "triple", -18, 3, tr("Desde lejos vale tres puntos, pero es más difícil."))),
    },
    "voleibol": {
        "nombre": tr("voleibol"), "texto": tr("Jugar al voleibol"),
        "lugares": ("club_deportivo_pb", "pistas_playa"), "jugadas": "jugadas_voleibol", "puntos_rival": 1,
        "ayuda": tr("Partido corto por puntos: puedes sacar, colocar, rematar o intentar bloquear."),
        "acciones": (
            (tr("Sacar"), "saque", -5, 1, tr("Pon el balón en juego con un saque colocado.")),
            (tr("Recibir y colocar"), "colocar", 12, 1, tr("Controla la recepción y prepara el ataque.")),
            (tr("Rematar"), "rematar", -4, 1, tr("Busca un remate potente junto a la red.")),
            (tr("Bloquear"), "bloquear", -10, 1, tr("Lee el ataque rival y salta para bloquear."))),
    },
    "balonmano": {
        "nombre": tr("balonmano"), "texto": tr("Jugar al balonmano"),
        "lugares": FUTBOL, "jugadas": "jugadas_balonmano", "puntos_rival": 1,
        "ayuda": tr("Partido corto de balonmano: lanzar, combinar con el pivote o fintar a la defensa."),
        "acciones": (
            (tr("Lanzar a portería"), "lanzar", -4, 1, tr("Busca un hueco entre el portero y los defensores.")),
            (tr("Pasar al pivote"), "pase", 12, 1, tr("Mueve la defensa y busca al compañero mejor situado.")),
            (tr("Fintar y penetrar"), "finta", 3, 1, tr("Engaña al defensor antes de lanzar."))),
    },
    "badminton": {
        "nombre": tr("bádminton"), "texto": tr("Jugar al bádminton"),
        "lugares": ("club_deportivo_pb", "sl_gimnasio"), "jugadas": "jugadas_badminton", "puntos_rival": 1,
        "ayuda": tr("Intercambio de golpes: juega al fondo, deja el volante corto o remata."),
        "acciones": (
            (tr("Enviar el volante al fondo"), "fondo", 10, 1, tr("Obliga al rival a retroceder.")),
            (tr("Hacer una dejada"), "dejada", 5, 1, tr("Deja el volante cerca de la red.")),
            (tr("Rematar"), "remate", -10, 1, tr("Un golpe rápido y difícil de devolver."))),
    },
    "futbol_sala": {
        "nombre": tr("fútbol sala"), "texto": tr("Jugar al fútbol sala"),
        "lugares": FUTBOL, "jugadas": "jugadas_futbol_sala", "puntos_rival": 1,
        "ayuda": tr("Partido rápido en pista cubierta: pared, pase al hueco, regate o disparo."),
        "acciones": (
            (tr("Hacer una pared"), "pared", 12, 1, tr("Pasa y desmárcate para recibir de nuevo.")),
            (tr("Pase al segundo palo"), "pase", 8, 1, tr("Busca al compañero que entra por el lado contrario.")),
            (tr("Regate corto"), "regate", 0, 1, tr("Protege el balón y supera al defensor.")),
            (tr("Chutar con el empeine"), "tiro", -8, 1, tr("Disparo rápido a portería."))),
    },
    "rugby": {
        "nombre": tr("rugby"), "texto": tr("Jugar al rugby"),
        "lugares": ("club_deportivo_pb",), "jugadas": "jugadas_rugby", "puntos_rival": 5,
        "ayuda": tr("Partido breve de rugby: avanzar, pasar hacia atrás, buscar el ensayo o patear a palos."),
        "acciones": (
            (tr("Avanzar con el balón"), "avance", 4, 0, tr("Gana terreno y busca un hueco en la defensa.")),
            (tr("Pasar hacia atrás"), "pase", 12, 0, tr("El pase a un compañero mantiene vivo el ataque.")),
            (tr("Buscar el ensayo"), "ensayo", -8, 5, tr("Cruza la línea de ensayo con el balón controlado.")),
            (tr("Patear a palos"), "patada", -12, 3, tr("Intenta sumar puntos con una patada colocada."))),
    },
    "beisbol": {
        "nombre": tr("béisbol"), "texto": tr("Jugar al béisbol"),
        "lugares": ("club_deportivo_pb",), "jugadas": "jugadas_beisbol", "puntos_rival": 1,
        "ayuda": tr("Turnos de bateo: espera el lanzamiento, toca la bola o intenta un batazo largo para avanzar bases."),
        "acciones": (
            (tr("Bateo de contacto"), "contacto", 12, 1, tr("Busca un golpe seguro para poner la bola en juego.")),
            (tr("Batazo potente"), "potencia", -10, 2, tr("Intenta mandar la bola lejos y ganar más bases.")),
            (tr("Toque de sacrificio"), "toque", 6, 0, tr("Ayuda a que el corredor avance."))),
    },
    "hockey": {
        "nombre": tr("hockey"), "texto": tr("Jugar al hockey"),
        "lugares": ("club_deportivo_pb",), "jugadas": "jugadas_hockey", "puntos_rival": 1,
        "ayuda": tr("Partido de hockey: controla el disco, combina con tu equipo, tira o tapa el contraataque."),
        "acciones": (
            (tr("Conducir el disco"), "conducir", 5, 0, tr("Protege el disco mientras buscas espacio.")),
            (tr("Pasar a la banda"), "pase", 12, 0, tr("Abre el campo y cambia el lado del ataque.")),
            (tr("Tirar a portería"), "tiro", -8, 1, tr("Busca un hueco entre el portero y la defensa.")),
            (tr("Presionar al rival"), "presion", 2, 0, tr("Intenta recuperar el disco antes del tiro."))),
    },
    "tenis_mesa": {
        "nombre": tr("tenis de mesa"), "texto": tr("Jugar al tenis de mesa"),
        "lugares": ("sl_gimnasio", "club_deportivo_pb"), "jugadas": "jugadas_tenis_mesa", "puntos_rival": 1,
        "ayuda": tr("Rally de tenis de mesa: alterna golpes de derecha, revés, cortados y remates."),
        "acciones": (
            (tr("Golpe de derecha"), "derecha", 6, 1, tr("Un golpe estable para mantener el intercambio.")),
            (tr("Revés cruzado"), "reves", 10, 1, tr("Cambia el ángulo y desplaza al rival.")),
            (tr("Dejar la pelota corta"), "corto", 2, 1, tr("Obliga al rival a acercarse a la mesa.")),
            (tr("Rematar"), "remate", -12, 1, tr("Aprovecha una pelota alta para cerrar el punto."))),
    },
    "squash": {
        "nombre": tr("squash"), "texto": tr("Jugar al squash"),
        "lugares": ("sl_gimnasio",), "jugadas": "jugadas_squash", "puntos_rival": 1,
        "ayuda": tr("Intercambio rápido contra la pared: juega paralelo, cruza, deja corta o lanza un globo."),
        "acciones": (
            (tr("Golpe paralelo"), "paralelo", 8, 1, tr("Mantén la pelota pegada a la pared lateral.")),
            (tr("Cruzar la pista"), "cruzado", 5, 1, tr("Manda la pelota al lado opuesto.")),
            (tr("Dejada corta"), "dejada", -2, 1, tr("Busca que la pelota muera cerca de la pared frontal.")),
            (tr("Globo defensivo"), "globo", 12, 1, tr("Gana tiempo y recupera la posición."))),
    },
    "padel": {
        "nombre": tr("pádel"), "texto": tr("Jugar al pádel"),
        "lugares": ("club_deportivo_pb", "pistas_playa"), "jugadas": "jugadas_padel", "puntos_rival": 1,
        "ayuda": tr("Partido de pádel por puntos: globo, bandeja, volea y remate con las paredes en juego."),
        "acciones": (
            (tr("Jugar un globo"), "globo", 9, 1, tr("Supera a la pareja rival con una pelota alta.")),
            (tr("Hacer una bandeja"), "bandeja", 5, 1, tr("Mantén la red con un golpe controlado.")),
            (tr("Volea cerca de la red"), "volea", -3, 1, tr("Cierra el punto antes de que la bola rebote.")),
            (tr("Rematar por tres"), "remate", -12, 1, tr("Busca un remate ganador."))),
    },
    "esgrima": {
        "nombre": tr("esgrima"), "texto": tr("Practicar esgrima"),
        "lugares": ("sl_gimnasio",), "jugadas": "jugadas_esgrima", "puntos_rival": 1,
        "ayuda": tr("Asaltos de esgrima: mide la distancia, amaga, ataca o para y responde."),
        "acciones": (
            (tr("Ataque directo"), "ataque", -3, 1, tr("Entra con rapidez cuando se abra la línea.")),
            (tr("Hacer una finta"), "finta", 10, 1, tr("Provoca una reacción y cambia el objetivo.")),
            (tr("Parar y responder"), "respuesta", 7, 1, tr("Defiende primero y toca en la respuesta."))),
    },
    "tiro_arco": {
        "nombre": tr("tiro con arco"), "texto": tr("Practicar tiro con arco"),
        "lugares": ("galeria_tiro_puesto",), "jugadas": "jugadas_tiro_arco", "puntos_rival": 8,
        "ayuda": tr("Ronda de tiro con arco: escucha la distancia, elige la tensión y busca el centro de la diana."),
        "acciones": (
            (tr("Disparo de precisión"), "precision", 8, 10, tr("Suelta la cuerda con calma y busca el centro.")),
            (tr("Disparo rápido"), "rapido", -4, 8, tr("Gana tiempo, pero puede abrirse el grupo.")),
            (tr("Compensar el viento"), "viento", 12, 9, tr("Ajusta el tiro antes de soltar la cuerda."))),
    },
}

# Cada modalidad tiene reglas de puntuación y resolución distintas. El menú sigue siendo común,
# pero una preparación no equivale a una canasta y un lanzamiento a diana no es un punto de raqueta.
MODOS_COLECTIVOS = {
    "baloncesto": "ataque", "balonmano": "ataque", "futbol_sala": "ataque",
    "rugby": "ataque", "hockey": "ataque",
    "voleibol": "ataque", "esgrima": "duelo",
    "badminton": "rally", "tenis_mesa": "rally", "squash": "rally", "padel": "rally",
    "tiro_arco": "precision", "beisbol": "beisbol",
}
ACCIONES_PREPARACION = frozenset((
    "pase", "pared", "penetrar", "regate", "finta", "avance", "conducir", "presion",
    "saque", "colocar",
))
ACCIONES_INTENSAS = frozenset((
    "triple", "rematar", "remate", "tiro", "lanzar", "ensayo", "patada",
    "potencia", "ataque", "rapido", "respuesta", "volea",
))


def _limitar(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


def _avanzar_bases_beisbol(estado, pasos, bateador=True):
    """Avanza corredores y devuelve las carreras que llegan a home."""
    bases = estado.get("bases", [])
    nuevas = []
    carreras = 0
    for base in bases:
        destino = int(base) + int(pasos)
        if destino >= 4:
            carreras += 1
        else:
            nuevas.append(destino)
    if bateador:
        if int(pasos) >= 4:
            carreras += 1
        else:
            nuevas.append(int(pasos))
    estado["bases"] = sorted(set(nuevas))
    return carreras


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class Deportes(Subsistema):
    nombre = "deportes"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activo(self):
        return _cfg(self.p, "deportes", True) is not False and contenido.permite(self.p, "deportes")

    def st(self):
        return self.j.deportes

    def forma(self):
        """De 0 a 100: tu resistencia y cómo estás de ánimo."""
        p = self.p
        return max(5.0, min(95.0, 30 + p.nivel("resistencia") * 6 + (p.j.animo - 50) / 5.0
                            + progresion_deportiva.bono(p, "futbol", "tecnica") * 0.5))

    def _ganar(self, animo, horas):
        p = self.p
        p.cambiar_animo(animo)
        p.pasar_horas(horas)
        if hasattr(p, "ganar_xp"):
            p.ganar_xp("resistencia", AJ("xp_resistencia"))

    # ------------------------------------------------------------------ fútbol
    def partido(self, liga=False, azar=_AZAR):
        p = self.p
        jugadas = list(AJ.lista("jugadas"))
        azar.shuffle(jugadas)
        marcador = [0, 0]
        rival = azar.choice(AJ.lista("rivales_liga")) if liga and AJ.lista("rivales_liga") else tr("los de la otra pachanga")
        for _ in range(azar.randint(1, 3)):                     # lo que marcan sin ti
            if azar.random() < 0.5:
                marcador[1] += 1
        self._jugada(jugadas[:AJ.entero("jugadas")], marcador, liga, rival, azar)

    def _jugada(self, jugadas, marcador, liga, rival, azar):
        p = self.p
        if not jugadas:
            return self._fin_partido(marcador, liga, rival)
        f = self.forma()

        def accion(que):
            def g():
                p.app.cerrar(m)
                t = azar.random() * 100
                if que == "chutar":
                    ok = t < f * 0.6
                    p.son("balon_poste" if not ok else "estadio_gol", cat="interfaz", vol=0.6)
                    marcador[0] += ok
                    p.app.decir(AJ.frase("frases_gol" if ok else "frases_fallo"), True)
                elif que == "pasar":
                    ok = t < 40 + f * 0.3
                    marcador[0] += ok
                    p.son("silbato_arbitro" if not ok else "estadio_gol", cat="interfaz", vol=0.5)
                    p.app.decir(AJ.frase("frases_pase_bien" if ok else "frases_pase_mal"), True)
                else:
                    ok = t < f * 0.8
                    p.app.decir(AJ.frase("frases_regate_bien" if ok else "frases_regate_mal"), True)
                    if ok and azar.random() < 0.5:
                        marcador[0] += 1
                        p.son("estadio_gol", cat="interfaz", vol=0.6)
                        p.decir(AJ.frase("frases_gol"))
                if azar.random() < 0.25:
                    marcador[1] += 1
                self._jugada(jugadas[1:], marcador, liga, rival, azar)
            return g
        m = Menu(p.app, jugadas[0], [Opcion(tr("Chutar a puerta"), accion("chutar"), ayuda=tr("Si sale, es gol. Sale mejor cuanto más en forma estás.")),
                                     Opcion(tr("Pasar a un compañero"), accion("pasar"), ayuda=tr("Lo más seguro.")),
                                     Opcion(tr("Regatear"), accion("regatear"), ayuda=tr("Arriesgado: si sale, a veces acaba en gol."))], escapable=False)
        p.app.abrir(m)

    def _fin_partido(self, marcador, liga, rival):
        p, st = self.p, self.st()
        a, b = marcador
        como = tr("Ganáis.") if a > b else tr("Empate.") if a == b else tr("Perdéis.")
        p.son("silbato_arbitro", cat="interfaz")
        self._ganar(AJ.entero("futbol_animo") if a >= b else AJ.entero("futbol_animo") // 3, AJ.entero("futbol_horas"))
        if liga:
            st.liga["puntos"] = int(st.liga.get("puntos", 0)) + (3 if a > b else 1 if a == b else 0)
            st.liga["jugados"] = int(st.liga.get("jugados", 0)) + 1
            st.liga["ultimo"] = p.dia
        p.j.stats["partidos_futbol"] = p.j.stats.get("partidos_futbol", 0) + 1
        resultado = "gana" if a > b else "empate" if a == b else "pierde"
        progresion_deportiva.registrar_actividad(p, "futbol", "competicion", resultado=resultado, puntos=a)
        p.app.decir(AJ.frase("frases_final_futbol", a=a, b=b, como=como), True)

    def liga_txt(self):
        lg = self.st().liga
        if not lg:
            return tr("No estás apuntad[o|a] a la liga del barrio.")
        return tr("Liga del barrio: {j} partidos, {p} puntos.").format(j=int(lg.get("jugados", 0)), p=int(lg.get("puntos", 0)))

    def apuntarse(self):
        p, st = self.p, self.st()
        if st.liga:
            return self.liga_txt()
        if not p.pagar(AJ.entero("liga_inscripcion")):
            return ""
        st.liga = {"puntos": 0, "jugados": 0, "ultimo": -1, "estacion": ocio.estacion(p)[0]}
        return tr("Te apuntas a la liga del barrio. Hay partido cada sábado por la mañana, aquí mismo.")

    def hay_partido_liga(self):
        p, lg = self.p, self.st().liga
        if not lg or int(lg.get("ultimo", -1)) == p.dia:
            return False
        try:
            sabado = dia_semana(p) == 5
        except (AttributeError, TypeError, ValueError):
            sabado = False
        return sabado and 9 <= int(p.reloj // 60) % 24 < 14

    # ------------------------------------------------------- deportes colectivos
    def habilidad(self, deporte):
        """Nivel de práctica de cada disciplina, de cero a cien."""
        try:
            return max(0, min(100, int(self.p.j.stats.get("habilidad_deporte_" + deporte, 0))))
        except (TypeError, ValueError):
            return 0

    def habilidad_enfoque(self, deporte, enfoque):
        """Nivel específico de técnica, resistencia o táctica (compatible con partidas antiguas)."""
        if enfoque not in ("tecnica", "resistencia", "tactica"):
            return 0
        try:
            habilidades = dict(self.st().habilidades or {})
            niveles = dict(habilidades.get(deporte, {}))
            valor = niveles.get(enfoque)
            if valor is None:
                # Compatibilidad con partidas de pruebas anteriores de esta rama.
                valor = self.p.j.stats.get("habilidad_deporte_" + deporte + "_" + enfoque, 0)
                if valor:
                    niveles[enfoque] = valor
                    habilidades[deporte] = niveles
                    self.st().habilidades = habilidades
            return _limitar(int(valor or 0), 0, 100)
        except (AttributeError, TypeError, ValueError):
            return 0

    def _subir_habilidad(self, deporte, cantidad, enfoque=None):
        antes = self.habilidad(deporte)
        despues = min(100, antes + max(0, int(cantidad)))
        self.p.j.stats["habilidad_deporte_" + deporte] = despues
        if enfoque in ("tecnica", "resistencia", "tactica"):
            niveles = dict(self.st().habilidades or {})
            por_deporte = dict(niveles.get(deporte, {}))
            actual = self.habilidad_enfoque(deporte, enfoque)
            por_deporte[enfoque] = min(100, actual + max(0, int(cantidad)))
            niveles[deporte] = por_deporte
            self.st().habilidades = niveles
        return antes, despues

    def entrenar(self, deporte, enfoque="tecnica"):
        """Entrena una disciplina y guarda la mejora en las estadísticas de la partida."""
        if not self.activo() or deporte not in COLECTIVOS:
            return ""
        if enfoque not in ("tecnica", "resistencia", "tactica"):
            return ""
        antes = self.habilidad(deporte)
        if antes >= 100:
            return tr("Ya tienes el nivel máximo en {deporte}.").format(deporte=COLECTIVOS[deporte]["nombre"])
        if not self.p.pagar(AJ.entero("entreno_precio")):
            return ""
        _, despues = self._subir_habilidad(deporte, AJ.entero("entreno_" + enfoque), enfoque=enfoque)
        self.p.j.stats["entrenamientos_deportivos"] = int(self.p.j.stats.get("entrenamientos_deportivos", 0)) + 1
        self._ganar(2, AJ.entero("entreno_horas"))
        self.p.son("aplausos", cat="interfaz", vol=0.35)
        nombres = {"tecnica": tr("técnica"), "resistencia": tr("resistencia"), "tactica": tr("táctica")}
        return AJ.frase("frases_entreno", deporte=COLECTIVOS[deporte]["nombre"],
                        enfoque=nombres[enfoque], antes=antes, despues=despues)

    def menu_entrenamiento(self):
        p = self.p
        ops = [
            Opcion(datos["texto"], lambda deporte=deporte: self.menu_entrenamiento_enfoque(deporte),
                   ayuda=tr("Nivel general: {n}/100; técnica {t}, resistencia {r} y táctica {a}. Puedes especializarte en una.")
                   .format(n=self.habilidad(deporte), t=self.habilidad_enfoque(deporte, "tecnica"),
                           r=self.habilidad_enfoque(deporte, "resistencia"),
                           a=self.habilidad_enfoque(deporte, "tactica")))
            for deporte, datos in COLECTIVOS.items()
        ]
        p.app.abrir(Menu(p.app, tr("Elige qué deporte quieres entrenar"), ops))

    def menu_entrenamiento_enfoque(self, deporte):
        p = self.p
        m = None

        def hacer(enfoque):
            def accion():
                p.app.cerrar(m)
                texto = self.entrenar(deporte, enfoque)
                if texto:
                    p.app.decir(texto, True)
            return accion

        opciones = [
            Opcion(tr("Entrenar técnica"), hacer("tecnica"),
                   ayuda=tr("Mejora la ejecución de los movimientos y la precisión.")),
            Opcion(tr("Entrenar resistencia"), hacer("resistencia"),
                   ayuda=tr("Mejora la regularidad durante todo el partido.")),
            Opcion(tr("Entrenar táctica"), hacer("tactica"),
                   ayuda=tr("Ayuda a elegir mejor la acción en cada jugada.")),
        ]
        m = Menu(p.app, tr("Entrenamiento de {deporte}. Nivel {n} de 100.")
                 .format(deporte=COLECTIVOS[deporte]["nombre"], n=self.habilidad(deporte)), opciones)
        p.app.abrir(m)

    def _prefijo_liga(self, deporte):
        return "liga_deporte_" + deporte + "_"

    def liga_colectiva_activa(self, deporte):
        return bool(self.p.j.stats.get(self._prefijo_liga(deporte) + "activa", False))

    def liga_colectiva_txt(self, deporte):
        pref = self._prefijo_liga(deporte)
        if not self.liga_colectiva_activa(deporte):
            return tr("No estás inscrito en la liga de {deporte}.").format(deporte=COLECTIVOS[deporte]["nombre"])
        return (
            tr("Liga de {deporte}: {j} partidos, {p} puntos. Los encuentros son los sábados por la tarde.")
            .format(deporte=COLECTIVOS[deporte]["nombre"],
                    j=int(self.p.j.stats.get(pref + "jugados", 0)),
                    p=int(self.p.j.stats.get(pref + "puntos", 0)))
        )

    def apuntarse_liga_colectiva(self, deporte):
        if not self.activo() or deporte not in COLECTIVOS:
            return ""
        if self.liga_colectiva_activa(deporte):
            return self.liga_colectiva_txt(deporte)
        p = self.p
        if not p.pagar(AJ.entero("colectivas_inscripcion")):
            return ""
        pref = self._prefijo_liga(deporte)
        p.j.stats[pref + "activa"] = True
        p.j.stats[pref + "puntos"] = 0
        p.j.stats[pref + "jugados"] = 0
        p.j.stats[pref + "victorias"] = 0
        p.j.stats[pref + "ultimo"] = -1
        p.j.stats[pref + "estacion"] = ocio.estacion(p)[0]
        return (
            tr("Te has inscrito en la liga de {deporte}. Hay jornada los sábados de 14 a 20.")
            .format(deporte=COLECTIVOS[deporte]["nombre"])
        )

    def hay_partido_liga_colectiva(self, deporte):
        if not self.liga_colectiva_activa(deporte):
            return False
        pref = self._prefijo_liga(deporte)
        if int(self.p.j.stats.get(pref + "ultimo", -1)) == self.p.dia:
            return False
        try:
            sabado = dia_semana(self.p) == 5
        except (AttributeError, TypeError, ValueError):
            sabado = False
        hora = int(self.p.reloj // 60) % 24
        return sabado and 14 <= hora < 20

    def menu_ligas(self):
        p = self.p
        ops = [
            Opcion(lambda deporte=deporte: self.liga_colectiva_txt(deporte),
                   lambda deporte=deporte: self.menu_liga_deporte(deporte),
                   ayuda=tr("Inscripción, clasificación y jornadas de {deporte}.").format(deporte=datos["nombre"]))
            for deporte, datos in COLECTIVOS.items()
        ]
        p.app.abrir(Menu(p.app, tr("Ligas y torneos deportivos"), ops))

    def menu_liga_deporte(self, deporte):
        p = self.p
        m = None
        ops = []
        if not self.liga_colectiva_activa(deporte):
            def inscribir():
                p.app.cerrar(m)
                texto = self.apuntarse_liga_colectiva(deporte)
                if texto:
                    p.app.decir(texto, True)
            ops.append(Opcion(tr("Inscribirte en la liga: {e}").format(e=euros(AJ.entero("colectivas_inscripcion"))),
                              inscribir, ayuda=tr("Juegas una jornada los sábados. Los puntos se acumulan durante la estación.")))
        else:
            ops.append(Opcion(self.liga_colectiva_txt(deporte),
                              lambda: p.app.decir(self.liga_colectiva_txt(deporte), True)))
            if self.hay_partido_liga_colectiva(deporte):
                ops.append(Opcion(tr("Jugar la jornada de liga"), lambda: self.partido_colectivo(deporte, liga=True),
                                  ayuda=tr("Esta jornada cuenta para la clasificación de temporada.")))
        ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
        m = Menu(p.app, tr("Competición de {deporte}").format(deporte=COLECTIVOS[deporte]["nombre"]), ops)
        p.app.abrir(m)

    def partido_colectivo(self, deporte, liga=False, azar=_AZAR):
        """Inicia un partido con energía, ventaja, racha y marcador propios de cada modalidad."""
        if not self.activo() or deporte not in COLECTIVOS:
            return
        datos = COLECTIVOS[deporte]
        jugadas = list(AJ.lista(datos["jugadas"]))
        # Las escenas de tiro con arco siguen el orden de distancia y viento del recorrido.
        if deporte != "tiro_arco":
            azar.shuffle(jugadas)
        jugadas = jugadas[:max(1, AJ.entero("colectivas_jugadas"))]
        estado = {
            "fatiga": 0.0, "ventaja": 0.0, "racha": 0, "aciertos": 0, "fallos": 0,
            "ronda": 0, "bases": [], "outs": 0, "entradas": 1,
        }
        self._jugada_colectiva(deporte, jugadas, [0, 0], azar, liga, estado)

    def _jugada_colectiva(self, deporte, jugadas, marcador, azar, liga=False, estado=None):
        p = self.p
        datos = COLECTIVOS[deporte]
        modo = MODOS_COLECTIVOS.get(deporte, "rally")
        if estado is None:
            estado = {"fatiga": 0.0, "ventaja": 0.0, "racha": 0, "aciertos": 0, "fallos": 0,
                      "ronda": 0, "bases": [], "outs": 0, "entradas": 1}
        if not jugadas:
            return self._fin_partido_colectivo(deporte, marcador, liga, estado)

        partidos = int(p.j.stats.get("partidos_" + deporte, 0))
        practica = min(float(AJ("colectivas_practica_max")), partidos * float(AJ("colectivas_practica")))
        general = self.habilidad(deporte)
        base = 47.0 + (self.forma() - 50.0) * 0.55 + practica + general * float(AJ("colectivas_habilidad_factor"))
        tecnica = self.habilidad_enfoque(deporte, "tecnica")
        tactica = self.habilidad_enfoque(deporte, "tactica")
        resistencia = self.habilidad_enfoque(deporte, "resistencia")

        opciones = []
        m = None

        def elegir(accion_id, puntos, prob, coste, preparacion):
            def accion():
                p.app.cerrar(m)
                acierta = azar.random() * 100 < prob
                estado["ronda"] += 1
                estado["fatiga"] = min(float(AJ("colectivas_fatiga_max")), float(estado["fatiga"]) + coste)
                if acierta:
                    estado["aciertos"] += 1
                    estado["racha"] = min(AJ.entero("colectivas_racha_max"), int(estado.get("racha", 0)) + 1)
                else:
                    estado["fallos"] += 1
                    estado["racha"] = 0

                if modo == "rally":
                    if acierta:
                        marcador[0] += max(1, puntos)
                        frase = AJ.frase("frases_acierto_colectivo", puntos=max(1, puntos))
                        p.son("menu_ok", cat="interfaz", vol=0.5)
                    else:
                        marcador[1] += 1
                        frase = AJ.frase("frases_fallo_colectivo")
                        p.son("silbato_arbitro", cat="interfaz", vol=0.45)
                    p.app.decir(frase, True)

                elif modo == "duelo":
                    if acierta and preparacion:
                        estado["ventaja"] = min(float(AJ("colectivas_ventaja_max")),
                                                 float(estado["ventaja"]) + float(AJ("colectivas_ventaja_base")) +
                                                 tactica * float(AJ("colectivas_ventaja_tactica")))
                        p.son("menu_ok", cat="interfaz", vol=0.5)
                        p.app.decir(tr("Amago convincente: ganas la iniciativa sin sumar todavía un toque."), True)
                    elif acierta:
                        marcador[0] += 1
                        estado["ventaja"] = 0.0
                        p.son("menu_ok", cat="interfaz", vol=0.5)
                        p.app.decir(tr("¡Toque válido! Sumas un punto en el asalto."), True)
                    else:
                        marcador[1] += 1
                        estado["ventaja"] = 0.0
                        p.son("silbato_arbitro", cat="interfaz", vol=0.45)
                        p.app.decir(tr("Tu rival encuentra el hueco y suma un toque."), True)

                elif modo == "precision":
                    fallo_min, fallo_max = sorted((AJ.entero("colectivas_precision_fallo_min"), AJ.entero("colectivas_precision_fallo_max")))
                    puntos_tiro = puntos if acierta else max(0, puntos - azar.randint(fallo_min, fallo_max))
                    marcador[0] += puntos_tiro
                    rival_min, rival_max = sorted((AJ.entero("colectivas_precision_rival_min"), AJ.entero("colectivas_precision_rival_max")))
                    rival = max(0, int(datos["puntos_rival"]) + azar.randint(rival_min, rival_max))
                    marcador[1] += rival
                    frase = tr("La flecha suma {tuyo} puntos; el rival consigue {rival}.")
                    p.app.decir(frase.format(tuyo=puntos_tiro, rival=rival), True)
                    p.son("menu_ok" if acierta else "silbato_arbitro", cat="interfaz", vol=0.45)

                elif modo == "beisbol":
                    carreras_antes = marcador[0]
                    if acierta:
                        if accion_id == "toque":
                            carreras = _avanzar_bases_beisbol(estado, 1, bateador=False)
                            estado["outs"] += 1
                        else:
                            avance = 1 if accion_id == "contacto" else (4 if azar.random() * 100 < AJ.entero("colectivas_beisbol_jonron_pct") else 2)
                            carreras = _avanzar_bases_beisbol(estado, avance, bateador=True)
                        marcador[0] += carreras
                    else:
                        carreras = 0
                        estado["outs"] += 1
                    if estado["outs"] >= 3:
                        estado["outs"] = 0
                        estado["bases"] = []
                        estado["entradas"] += 1
                    prob_rival = _limitar(float(AJ.entero("colectivas_rival_pct")) * float(AJ("colectivas_beisbol_rival_factor")), 0, AJ.entero("colectivas_beisbol_rival_max_pct"))
                    if azar.random() * 100 < prob_rival:
                        marcador[1] += 1
                    nuevas = marcador[0] - carreras_antes
                    if nuevas:
                        frase = tr("¡Carrera! Tu equipo suma {n}.")
                        p.app.decir(frase.format(n=nuevas), True)
                    elif acierta:
                        p.app.decir(tr("Buen contacto. Corredores en base: {n}. Outs: {o}.")
                                    .format(n=len(estado["bases"]), o=estado["outs"]), True)
                    else:
                        p.app.decir(tr("Strike o batazo fuera. Outs: {o}.").format(o=estado["outs"]), True)
                    p.son("menu_ok" if acierta else "silbato_arbitro", cat="interfaz", vol=0.45)

                else:  # ataque: primero se construye la jugada; después se busca la anotación.
                    if acierta and preparacion:
                        estado["ventaja"] = min(float(AJ("colectivas_ventaja_max")), float(estado["ventaja"]) + float(AJ("colectivas_ventaja_base")) + tactica * float(AJ("colectivas_ventaja_tactica")))
                        frase = AJ.frase("frases_acierto_sin_puntos")
                        p.son("menu_ok", cat="interfaz", vol=0.5)
                        p.app.decir(frase, True)
                    elif acierta:
                        marcador[0] += max(0, puntos)
                        estado["ventaja"] = 0.0
                        frase = (AJ.frase("frases_acierto_colectivo", puntos=puntos) if puntos
                                 else AJ.frase("frases_acierto_sin_puntos"))
                        p.son("estadio_gol" if puntos else "menu_ok", cat="interfaz", vol=0.55)
                        p.app.decir(frase, True)
                    else:
                        estado["ventaja"] = 0.0
                        frase = AJ.frase("frases_fallo_colectivo")
                        prob_contra = _limitar(float(AJ.entero("colectivas_rival_pct")) +
                                               (AJ.entero("colectivas_contra_bonus") if not preparacion else 0) -
                                               tactica * float(AJ("colectivas_tactica_contra_factor")), 0, 85)
                        if azar.random() * 100 < prob_contra:
                            marcador[1] += datos["puntos_rival"]
                            frase += " " + tr("El rival aprovecha la pérdida y suma {p} puntos.").format(
                                p=datos["puntos_rival"])
                        p.son("silbato_arbitro", cat="interfaz", vol=0.45)
                        p.app.decir(frase, True)

                if acierta:
                    estado["racha"] = min(AJ.entero("colectivas_racha_max"), int(estado["racha"]))
                    estado["impulso"] = _limitar(float(estado.get("impulso", 0)) +
                                                     (AJ.entero("colectivas_impulso_preparacion") if preparacion else
                                                      AJ.entero("colectivas_impulso_acierto")),
                                                     AJ.entero("colectivas_impulso_min"), AJ.entero("colectivas_impulso_max"))
                else:
                    estado["impulso"] = _limitar(float(estado.get("impulso", 0)) - AJ.entero("colectivas_impulso_fallo"),
                                                     AJ.entero("colectivas_impulso_min"), AJ.entero("colectivas_impulso_max"))
                self._jugada_colectiva(deporte, jugadas[1:], marcador, azar, liga, estado)
            return accion

        for texto, accion_id, ajuste, puntos, ayuda in datos["acciones"]:
            preparacion = modo in ("ataque", "duelo") and accion_id in ACCIONES_PREPARACION
            enfoque = tactica if preparacion else tecnica
            ventaja = float(estado["ventaja"]) if modo in ("ataque", "duelo") and not preparacion else 0.0
            fatiga_efectiva = max(0.0, float(estado["fatiga"]) - resistencia * float(AJ("colectivas_fatiga_resistencia")))
            penalizacion_fatiga = fatiga_efectiva * float(AJ("colectivas_fatiga_factor"))
            impulso = float(estado.get("impulso", 0))
            ajuste_entorno = 0
            if modo == "precision":
                ronda = int(estado.get("ronda", 0))
                if ronda == 0:
                    ajuste_entorno = AJ.entero("colectivas_arco_viento_frontal")
                    if accion_id == "viento":
                        ajuste_entorno += AJ.entero("colectivas_arco_compensar_frontal")
                elif ronda == 1:
                    ajuste_entorno = AJ.entero("colectivas_arco_viento_lateral")
                    if accion_id == "viento":
                        ajuste_entorno += AJ.entero("colectivas_arco_compensar_lateral")
                elif ronda == 2:
                    ajuste_entorno = AJ.entero("colectivas_arco_distancia")
                else:
                    ajuste_entorno = AJ.entero("colectivas_arco_presion_final")
            prob = _limitar(base + ajuste + enfoque * float(AJ("colectivas_enfoque_factor")) + ventaja + impulso +
                    min(float(estado["racha"]), AJ.entero("colectivas_racha_max")) * float(AJ("colectivas_racha_bono")) +
                    ajuste_entorno - penalizacion_fatiga, 5.0, 95.0)
            if accion_id in ACCIONES_INTENSAS:
                coste = AJ.entero("colectivas_esfuerzo_intenso")
            elif preparacion:
                coste = AJ.entero("colectivas_esfuerzo_preparacion")
            elif accion_id in ("bloquear", "presion", "respuesta", "globo", "viento"):
                coste = AJ.entero("colectivas_esfuerzo_defensivo")
            else:
                coste = AJ.entero("colectivas_esfuerzo_normal")
            coste = max(0, int(round(coste * (1.0 - resistencia / float(AJ.entero("colectivas_resistencia_divisor"))))))
            esfuerzo = tr("alto") if coste >= 10 else tr("medio") if coste >= 6 else tr("bajo")
            ayuda_completa = ayuda + " " + tr("Probabilidad aproximada: {p} por ciento. Esfuerzo: {e}.").format(
                p=int(round(prob)), e=esfuerzo)
            opciones.append(Opcion(texto, elegir(accion_id, puntos, prob, coste, preparacion), ayuda=ayuda_completa))

        energia = max(0, int(round(100.0 - float(estado["fatiga"]))))
        titulo = tr("{jugada} Marcador: {a} a {b}. Energía: {e} por ciento.").format(
            jugada=jugadas[0], a=marcador[0], b=marcador[1], e=energia)
        if modo == "ataque" and estado["ventaja"]:
            titulo += " " + tr("Has preparado una ocasión.")
        if modo == "beisbol":
            titulo += " " + tr("Corredores en base: {n}. Outs: {o}.").format(
                n=len(estado["bases"]), o=estado["outs"])
        m = Menu(p.app, titulo, opciones, escapable=False)
        p.app.abrir(m)

    def _fin_partido_colectivo(self, deporte, marcador, liga=False, estado=None):
        p = self.p
        a, b = marcador
        modo = MODOS_COLECTIVOS.get(deporte, "rally")
        resultado = "gana" if a > b else "empata" if a == b else "pierde"
        como = tr("Ganas.") if resultado == "gana" else tr("Empatas.") if resultado == "empata" else tr("Pierdes.")
        clave = "partidos_" + deporte
        p.j.stats[clave] = int(p.j.stats.get(clave, 0)) + 1
        clave_resultado = {"gana": "victorias_", "empata": "empates_", "pierde": "derrotas_"}[resultado] + deporte
        p.j.stats[clave_resultado] = int(p.j.stats.get(clave_resultado, 0)) + 1
        p.j.stats["puntos_favor_" + deporte] = int(p.j.stats.get("puntos_favor_" + deporte, 0)) + a
        p.j.stats["puntos_contra_" + deporte] = int(p.j.stats.get("puntos_contra_" + deporte, 0)) + b
        historiales = dict(self.st().historiales or {})
        historial = list(historiales.get(deporte, []))
        if not historial:
            # Recupera el historial que guardaba una versión previa de esta rama.
            legado = p.j.stats.get("historial_deporte_" + deporte, [])
            if isinstance(legado, list):
                historial = list(legado)
        historial.append({"dia": int(p.dia), "marcador": [a, b], "resultado": resultado, "modo": modo})
        historiales[deporte] = historial[-10:]
        self.st().historiales = historiales
        estado = estado or {}
        rondas = max(1, int(estado.get("ronda", 0)))
        aciertos = int(estado.get("aciertos", 0))
        proporcion = aciertos / rondas
        mejora_min, mejora_max = sorted((AJ.entero("colectivas_mejora_min"), AJ.entero("colectivas_mejora_max")))
        mejora = _limitar(AJ.entero("colectivas_partido_mejora") +
                          int(proporcion >= float(AJ("colectivas_acierto_alto"))) * AJ.entero("colectivas_mejora_acierto") -
                          int(proporcion < float(AJ("colectivas_acierto_bajo"))) * AJ.entero("colectivas_mejora_fallo"),
                          mejora_min, mejora_max)
        self._subir_habilidad(deporte, mejora)
        animo = AJ.entero("colectivas_animo") if a >= b else AJ.entero("colectivas_animo") // 3
        self._ganar(animo, AJ.entero("colectivas_horas"))
        p.son("silbato_arbitro", cat="interfaz", vol=0.5)
        if modo == "beisbol":
            titulo_final = tr("Final de béisbol: {a} carreras a {b}. {como}")
        elif modo == "precision":
            titulo_final = tr("Puntuación final de tiro con arco: {a} a {b}. {como}")
        else:
            titulo_final = tr("Final de {deporte}: {a} a {b}. {como}")
        mensaje_final = titulo_final.format(deporte=COLECTIVOS[deporte]["nombre"], a=a, b=b, como=como)
        if estado.get("fatiga"):
            mensaje_final += " " + tr("Terminas con {e} por ciento de energía.").format(
                e=max(0, int(round(100 - estado["fatiga"]))))
        p.app.decir(mensaje_final, True)
        if liga:
            pref = self._prefijo_liga(deporte)
            if self.liga_colectiva_activa(deporte) and int(p.j.stats.get(pref + "ultimo", -1)) != p.dia:
                puntos = 3 if a > b else 1 if a == b else 0
                p.j.stats[pref + "jugados"] = int(p.j.stats.get(pref + "jugados", 0)) + 1
                p.j.stats[pref + "puntos"] = int(p.j.stats.get(pref + "puntos", 0)) + puntos
                p.j.stats[pref + "victorias"] = int(p.j.stats.get(pref + "victorias", 0)) + int(a > b)
                p.j.stats[pref + "ultimo"] = p.dia
                p.app.decir(tr("Jornada de liga: sumas {p} puntos. {total} en la clasificación.")
                            .format(p=puntos, total=int(p.j.stats[pref + "puntos"])), True)

    def resumen_deporte(self, deporte):
        """Resumen hablado de resultados, progresión e historial reciente."""
        if deporte not in COLECTIVOS:
            return ""
        stats = self.p.j.stats
        jugados = int(stats.get("partidos_" + deporte, 0) or 0)
        ganados = int(stats.get("victorias_" + deporte, 0) or 0)
        empatados = int(stats.get("empates_" + deporte, 0) or 0)
        perdidos = int(stats.get("derrotas_" + deporte, 0) or 0)
        favor = int(stats.get("puntos_favor_" + deporte, 0) or 0)
        contra = int(stats.get("puntos_contra_" + deporte, 0) or 0)
        texto = tr("{deporte}: {j} partidos; {g} victorias, {e} empates y {p} derrotas. Puntos a favor: {f}; en contra: {c}. Nivel general: {n} de 100.")
        salida = texto.format(deporte=COLECTIVOS[deporte]["nombre"], j=jugados, g=ganados,
                              e=empatados, p=perdidos, f=favor, c=contra, n=self.habilidad(deporte))
        for enfoque, etiqueta in (("tecnica", tr("técnica")), ("resistencia", tr("resistencia")),
                                  ("tactica", tr("táctica"))):
            salida += " " + tr("{e}: {n} de 100.").format(
                e=etiqueta, n=self.habilidad_enfoque(deporte, enfoque))
        historiales = self.st().historiales or {}
        historial = historiales.get(deporte, [])
        if not historial:
            legado = stats.get("historial_deporte_" + deporte, [])
            if isinstance(legado, list):
                historial = legado
        if historial:
            ultimos = []
            for item in historial[-3:]:
                marcador = item.get("marcador", [0, 0])
                resultado = {"gana": tr("victoria"), "empata": tr("empate"),
                             "pierde": tr("derrota")}.get(item.get("resultado"), tr("partido"))
                ultimos.append(tr("día {d}: {a} a {b}, {r}").format(
                    d=item.get("dia", "?"), a=marcador[0], b=marcador[1], r=resultado))
            salida += " " + tr("Últimos resultados: {v}.").format(v="; ".join(ultimos))
        else:
            salida += " " + tr("Todavía no has jugado ningún partido de esta disciplina.")
        return salida

    def menu_estadisticas_deportivas(self):
        p = self.p
        ops = [
            Opcion(lambda deporte=deporte: self.resumen_deporte(deporte),
                   lambda deporte=deporte: p.app.decir(self.resumen_deporte(deporte), True),
                   ayuda=tr("Consulta marcadores, victorias, derrotas y nivel de {deporte}.")
                   .format(deporte=datos["nombre"]))
            for deporte, datos in COLECTIVOS.items()
        ]
        p.app.abrir(Menu(p.app, tr("Estadísticas e historial deportivo"), ops))

    # ------------------------------------------------------------------ surf
    # ------------------------------------------------------------------ surf
    def surf(self, azar=_AZAR):
        p = self.p
        if not p.pagar(AJ.entero("tabla_precio")):
            return
        st = self.st()
        est = ocio.estacion(p)[0]
        olas = AJ.entero("olas") + (2 if est == "verano" else 0) + (2 if getattr(p, "viento", "") == "levante" else 0)
        self._ola(olas, olas, 0, azar)

    def _ola(self, quedan, total, cogidas, azar):
        p, st = self.p, self.st()
        if quedan <= 0:
            st.surf = int(st.surf) + cogidas
            progresion_deportiva.registrar_actividad(
                p, "surf", "competicion", resultado="solo", puntos=cogidas, marca=cogidas)
            self._ganar(AJ.entero("surf_animo") + cogidas, AJ.entero("surf_horas"))
            return p.app.decir(AJ.frase("frases_final_surf", n=cogidas, t=total), True)
        p.son("olas_casco", cat="ambiente", vol=0.6)
        habil = min(40, int(st.surf)) + self.forma() * 0.5 \
                + progresion_deportiva.bono(p, "surf") * 0.8

        def hacer(que):
            def g():
                p.app.cerrar(m)
                n = cogidas
                if que == "esperar":
                    p.app.decir(AJ.frase("frases_ola_espera"), True)
                else:
                    ok = azar.random() * 100 < habil + (10 if que == "remar" else 0)
                    n += ok
                    p.app.decir(AJ.frase("frases_ola_bien" if ok else "frases_ola_mal"), True)
                self._ola(quedan - 1, total, n, azar)
            return g
        m = Menu(p.app, tr("Viene una ola. Te quedan {n}.").format(n=quedan),
                 [Opcion(tr("Remar fuerte y ponerte de pie"), hacer("remar"), ayuda=tr("Lo de siempre: con práctica, sale.")),
                  Opcion(tr("Girar en la cresta"), hacer("girar"), ayuda=tr("Más difícil, para quien ya sabe.")),
                  Opcion(tr("Esperar la siguiente"), hacer("esperar"), ayuda=tr("No cuenta, pero no te caes."))], escapable=False)
        p.app.abrir(m)

    # ------------------------------------------------------------------ caballo
    def clase_caballo(self):
        p, st = self.p, self.st()
        if not p.pagar(AJ.entero("clase_caballo")):
            return ""
        st.equitacion = int(st.equitacion) + 1
        progresion_deportiva.registrar_actividad(
            p, "equitacion", "entrenamiento", xp=14, mejoras={"equilibrio": 2.5, "tecnica": 1.5})
        self._ganar(4, 1)
        return tr("Una clase de equitación: cada vez te sientes más segur[o|a] encima del caballo. Llevas {n}.").format(n=st.equitacion)

    def comprar_caballo(self, nombre=None):
        p, st = self.p, self.st()
        if st.caballo:
            return tr("Ya tienes a {n}.").format(n=st.caballo["n"])
        if int(st.equitacion) < 3:
            return tr("Antes de tener un caballo, unas clases: llevas {n} de 3.").format(n=st.equitacion)
        if not p.pagar(AJ.entero("caballo_precio")):
            return ""
        nombre = nombre or _AZAR.choice([tr("Lucero"), tr("Canela"), tr("Brisa"), tr("Tornado"), tr("Morena"), tr("Rayo")])
        st.caballo = {"n": nombre, "forma": 80, "carino": 50, "ultimo": p.dia}
        p.son("aplausos", cat="interfaz", vol=0.6)
        return tr("Ya tienes caballo: {n}. Vive en la cuadra del hipódromo; se le monta por el campo. La cuadra y la comida, {e} al día.").format(n=nombre, e=euros(AJ.entero("cuadra_dia")))

    def montar(self):
        p, st = self.p, self.st()
        c = st.caballo
        if not c:
            return tr("No tienes caballo.")
        c["forma"] = min(100, int(c["forma"]) + 10)
        c["carino"] = min(100, int(c["carino"]) + 5)
        c["ultimo"] = p.dia
        progresion_deportiva.registrar_actividad(
            p, "equitacion", "entrenamiento", xp=8, mejoras={"equilibrio": 1.5, "resistencia": 1.0})
        self._ganar(AJ.entero("paseo_animo"), AJ.entero("paseo_horas"))
        return AJ.frase("frases_paseo", n=c["n"])

    def _al_dia(self, dia):
        p, st = self.p, self.st()
        if not self.activo():
            return
        lg = st.liga
        if lg and lg.get("estacion") != ocio.estacion(p, dia)[0]:      # acaba la estación: se cierra la liga
            jugados, puntos = int(lg.get("jugados", 0)), int(lg.get("puntos", 0))
            if jugados >= 2 and puntos >= 2 * jugados:
                contenido.ingreso(p, "deportes", AJ.entero("liga_premio"))      # en un servidor que lo tiene en privado, se justifica (contenido.py)
                p.j.banco += AJ.entero("liga_premio")
                p.j.stats["ligas_ganadas"] = p.j.stats.get("ligas_ganadas", 0) + 1
                p.son("aplausos", cat="interfaz")
                p.decir(AJ.frase("frases_campeon", premio=euros(AJ.entero("liga_premio"))))
            elif jugados:
                p.decir(AJ.frase("frases_liga_fin", p=puntos))
            st.liga = {"puntos": 0, "jugados": 0, "ultimo": -1, "estacion": ocio.estacion(p, dia)[0]}
        estacion_actual = ocio.estacion(p, dia)[0]
        for deporte in COLECTIVOS:
            pref = self._prefijo_liga(deporte)
            if not self.liga_colectiva_activa(deporte) or p.j.stats.get(pref + "estacion") == estacion_actual:
                continue
            jugados = int(p.j.stats.get(pref + "jugados", 0))
            puntos = int(p.j.stats.get(pref + "puntos", 0))
            if jugados >= AJ.entero("colectivas_partidos_min") and puntos >= 2 * jugados:
                premio = AJ.entero("colectivas_premio")
                if premio:
                    contenido.ingreso(p, "deportes", premio)
                    p.j.banco += premio
                    p.son("aplausos", cat="interfaz")
                    p.decir(AJ.frase("frases_liga_ganada", deporte=COLECTIVOS[deporte]["nombre"], premio=euros(premio)))
            elif jugados:
                p.decir(AJ.frase("frases_liga_fin", deporte=COLECTIVOS[deporte]["nombre"], j=jugados, p=puntos))
            p.j.stats[pref + "puntos"] = 0
            p.j.stats[pref + "jugados"] = 0
            p.j.stats[pref + "victorias"] = 0
            p.j.stats[pref + "ultimo"] = -1
            p.j.stats[pref + "estacion"] = estacion_actual
        c = st.caballo
        if not c:
            return
        n = AJ.entero("cuadra_dia")
        if p.j.dinero + p.j.banco >= n:
            quita = min(p.j.dinero, n)
            p.j.dinero -= quita
            p.j.banco -= n - quita
        else:
            c["forma"] = max(0, int(c["forma"]) - 10)
            p.decir(AJ.frase("frases_caballo_impago", n=c["n"]))
        if dia - int(c.get("ultimo", dia)) > 3:
            c["forma"] = max(0, int(c["forma"]) - AJ.entero("forma_caballo_baja"))
            c["carino"] = max(0, int(c["carino"]) - 2)
            if c["forma"] < 40 and dia % 3 == 0:
                p.decir(AJ.frase("frases_caballo_descuidado", n=c["n"]))

    # ------------------------------------------------------------------ en cada sitio
    def opciones_lugar(self, l):
        if not self.activo() or l is None:
            return []
        p = self.p
        ops = []

        def decir(fn):
            def g():
                t = fn()
                if t:
                    p.app.decir(t, True)
            return g
        if l.id in FUTBOL:
            ops.extend(progresion_deportiva.opciones_disciplina(p, "futbol"))
            ops.append(Opcion(tr("Jugar un partido de fútbol con amigos"), lambda: self.partido(), ayuda=tr("Jugada a jugada: chutar, pasar o regatear. Sale mejor cuanto más en forma estás.")))
            if self.hay_partido_liga():
                ops.append(Opcion(tr("Jugar el partido de la liga del barrio"), lambda: self.partido(liga=True), ayuda=tr("Hoy es sábado: hay partido. Cuenta para la clasificación.")))
            ops.append(Opcion(lambda: self.liga_txt() if self.st().liga else tr("Apuntarte a la liga del barrio: {e}").format(e=euros(AJ.entero("liga_inscripcion"))),
                              decir(self.apuntarse), ayuda=tr("Un partido cada sábado por la mañana, aquí. Se lleva la cuenta de los puntos.")))
        for deporte, datos in COLECTIVOS.items():
            if l.id in datos["lugares"]:
                ops.append(Opcion(datos["texto"], lambda deporte=deporte: self.partido_colectivo(deporte), ayuda=datos["ayuda"]))
        if l.id in FUTBOL:
            ops.append(Opcion(tr("Entrenar una disciplina deportiva"), self.menu_entrenamiento,
                              ayuda=tr("Elige un deporte y trabaja técnica, resistencia o táctica. La práctica mejora tus resultados.")))
            ops.append(Opcion(tr("Consultar ligas y torneos deportivos"), self.menu_ligas,
                              ayuda=tr("Inscríbete en una liga, consulta tus puntos y juega las jornadas de los sábados.")))
            ops.append(Opcion(tr("Consultar estadísticas deportivas"), self.menu_estadisticas_deportivas,
                              ayuda=tr("Escucha el historial, los resultados y la progresión de cada disciplina.")))
        if l.id in SURF:
            ops.extend(progresion_deportiva.opciones_disciplina(p, "surf"))
            ops.append(Opcion(tr("Alquilar una tabla de surf: {e}").format(e=euros(AJ.entero("tabla_precio"))), lambda: self.surf(),
                              ayuda=tr("Ola a ola: remar y ponerte de pie, girar o esperar. En verano y con levante hay más olas.")))
        if l.id in CABALLO_COMPRA or l.get("cuadra_caballos"):           # el hipódromo, o una cuadra de los datos o de un mod
            ops.extend(progresion_deportiva.opciones_disciplina(p, "equitacion"))
            ops.append(Opcion(tr("Una clase de equitación: {e}").format(e=euros(AJ.entero("clase_caballo"))), decir(self.clase_caballo),
                              ayuda=tr("Con tres clases ya puedes tener caballo propio.")))
            if not self.st().caballo:
                ops.append(Opcion(tr("Comprar un caballo: {e}").format(e=euros(AJ.entero("caballo_precio"))), decir(self.comprar_caballo),
                                  ayuda=tr("Vive en la cuadra de aquí, se le monta por el campo y hay que pagar su cuadra cada día.")))
        if (l.id in CABALLO_MONTAR or l.get("montar_caballo")) and self.st().caballo:
            c = self.st().caballo
            ops.append(Opcion(tr("Montar a {n} por el campo. Forma {f}").format(n=c["n"], f=c["forma"]), decir(self.montar),
                              ayuda=tr("Un paseo a caballo: sube tu ánimo y su forma. Si lo dejas días sin salir, la pierde.")))
        if ops:
            ops.append(progresion_deportiva.opcion_resumen(p))
        return ops


def opciones(si_no):
    return [si_no("deportes", tr("Deportes que juegas tú"),
                  tr("Con sí, que es lo de serie, juegas al fútbol, fútbol sala, baloncesto, voleibol, balonmano, rugby, béisbol, hockey, tenis de mesa, squash, pádel, bádminton y esgrima; "
                     "practicas tiro con arco en la galería; entrenas técnica, resistencia y táctica; te apuntas a ligas de temporada; surfeas en las playas; y das clases de "
                     "equitación, compras un caballo y lo cuidas. Todo sube tu forma, tu ánimo y tus habilidades. Con no, no salen."))]
