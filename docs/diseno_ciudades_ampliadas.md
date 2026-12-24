# Ciudades ampliadas: integración nativa y carga por demanda

## Objetivo

Incorporar las ciudades diseñadas para Puerto Bravo como localidades nativas del juego. No son mods, no llevan extensión `.pbm` y no se guardan en `data/mods`. Sus datos forman parte del contenido oficial de `data/datos`, con identificadores estables y compatibilidad con el sistema de mapas de `juego/mundo.py`.

La integración debe conservar el carácter de audiojuego: navegación, orientación, interacción, avisos y ayuda utilizables sin información visual, con teclado, mando y lector de pantalla.

## Organización propuesta

- `data/datos/ciudades/indice.json`: catálogo ligero con el identificador, el nombre y las rutas de cada ciudad.
- `data/datos/ciudades/mapas/<id>.json`: geometría nativa que entiende `Mundo`, con barrios, avenidas, calles y lugares.
- `data/datos/ciudades/vida/<id>.json`: población y misiones de una localidad, separadas de su mapa para no cargarlas todas al arrancar.
- `juego/ciudades.py`: conversión, lectura del índice y carga de la vida de una sola localidad.
- `herramientas/preparar_ciudades.py`: conversor del ZIP original. Escribe en `data/datos/ciudades`; nunca copia ciudades a `data/mods`.
- `pruebas/test_ciudades.py`: conversión, coordenadas, referencias, construcción de `Mundo` y activación diferida.

La ciudad original Puerto Bravo conserva su identificador y sigue siendo el inicio de serie. El motor necesita conocer los mapas ligeros para resolver los viajes entre localidades; por eso se cargan sus geometrías y puntos de interés, pero no los más de 56.000 perfiles de población ni las más de 10.000 misiones de todas las localidades a la vez.

## Carga ligera: nada de cargar el mundo entero al arrancar

1. Al iniciar, leer el índice y las geometrías ligeras de los mapas. El grafo de viajes del motor trabaja con `app.mapas`, así que estas fichas pequeñas se registran desde el principio.
2. No generar los aparcamientos de las 167 localidades al arrancar. Se generan al activar una localidad y se liberan al activar otra.
3. Al activar una ciudad del paquete, leer únicamente su archivo `vida/<id>.json`, con los perfiles y misiones de esa localidad. Las 100 ciudades principales tienen 500 perfiles y 100 misiones cada una; los 67 distritos regionales tienen 100 perfiles y 10 misiones cada uno. Al salir, retirar esa referencia.
4. Los peatones reciben perfiles de esa localidad y se recorren sin repetir hasta agotar su lista. El perfil queda unido al peatón temporal y se libera al cambiar de ciudad.
5. Las misiones se convierten al formato del motor, se limitan a su mapa y se añaden solo mientras esa localidad está activa. Los encargos del paquete son objetivos sencillos de tipo «ir»; no se presentan como cadenas de misiones complejas.
6. Los archivos de vida no se abren al construir el catálogo ni al iniciar el menú. Si falta uno, el mapa sigue siendo jugable y no se cargan datos de otras ciudades.
7. Las transiciones siguen usando `Partida.cambiar_mapa`, el GPS y los viajes del motor. No se altera el formato de guardado.

La geometría ligera de las 167 localidades permanece registrada para que el motor pueda encontrar estaciones y aeropuertos de destino. Los aparcamientos se generan solo en la localidad activa y se liberan al salir. La población y las misiones sí se cargan por demanda. Es una adaptación deliberada al grafo global que ya utiliza el juego.

## Identidad de lugares: prohibidos los nombres de relleno

Cada establecimiento o punto de interés tendrá identidad propia, incluso cuando varios lugares compartan categoría. No se repetirán nombres genéricos ni se dejarán fichas vacías.

- Cada lugar tendrá un `id` único y estable dentro del mundo, nombre ficticio distintivo, tipo, barrio, ubicación y descripción concreta.
- Los negocios equivalentes tendrán marcas ficticias diferentes, personalidad, especialidad y oferta coherentes con su entorno.
- Restaurantes y cafeterías: nombre, estilo, carta o especialidad, ambiente y sonidos característicos.
- Hoteles y alojamientos: nombre, categoría, servicios, instalaciones y ambiente.
- Tiendas y mercados: nombre comercial, productos y particularidades.
- Hospitales, clínicas, comisarías, estaciones, parques, centros deportivos, salas de ocio, museos y demás servicios: función, instalaciones, servicios y descripción acústica.
- Calles, plazas, barrios y edificios relevantes tendrán nombres propios coherentes con la historia y la cultura ficticias de cada ciudad.
- No se copiarán marcas reales. Los nombres de personas y organizaciones del mundo también serán ficticios.
- Un lugar no se considerará terminado por tener solo un nombre: deberá tener descripción útil, posición válida y las interacciones que permita su tipo.

La unicidad se comprobará mediante pruebas. Se permitirán nombres iguales solo cuando el diseño lo justifique expresamente (por ejemplo, una cadena ficticia con sucursales), y cada sucursal tendrá identidad y ubicación propias.

## Contenido y sistemas de juego

Las ciudades deben aprovechar los sistemas que ya existen en el juego, no duplicarlos con implementaciones paralelas. Durante la integración se hará un inventario de qué funciones ya soportan los tipos de lugar y se conectarán los datos de cada ciudad a esos sistemas: transporte, trabajos, comercios, servicios, ocio, deportes, turismo, vida social, emergencias y actividades al aire libre.

Cada actividad deberá tener entrada accesible, instrucciones por voz, confirmación de acciones y resultados audibles. Las actividades que requieran una mecánica nueva se implementarán como subsistemas y estados según `AGENTS.md`; no se añadirán mixins a `Partida`.

## Validación antes de integrar una ciudad

- JSON válido y esquema compatible con el editor.
- Identificadores únicos y referencias a barrios, conexiones y recursos existentes.
- Coordenadas dentro de los límites del mapa y fachadas/lugares sin solapamientos indebidos.
- Todos los lugares con nombre, tipo, descripción y ubicación válidos.
- Nombres ficticios diferenciados entre establecimientos de la misma categoría.
- Menús y navegación completamente operables sin visión.
- Carga de los mapas ligeros y de una sola ficha de vida por vez.
- Descarga de la ficha de vida y de los aparcamientos al salir.
- Conservación de la partida y compatibilidad con los viajes existentes.
- Pruebas de arquitectura, importaciones y esquemas, además de las pruebas específicas.

## Paquete auditado y límites actuales

El archivo fuente localizado es `puerto_bravo_paquete_maestro_completo.zip`. La auditoría encontró 100 ciudades, 25 distritos de Bozkırkent, 42 de Kızılboğaz, 79 provincias turcas y un paquete de 200 minijuegos. Las 100 ciudades traen una geometría repetida y los distritos de las dos regiones turcas comparten identificadores; esos problemas están documentados en `docs/auditoria_paquete_maestro.md`.

El conversor prepara 100 ciudades y 67 distritos (25 de Bozkirkent y 42 de Kızılboğaz), conserva los textos persas, activa los perfiles de peatones y adapta las misiones de tipo «ir». Los 12 nombres de vías de cada una de las 100 ciudades principales se conservan: 5 avenidas y 5 calles alimentan la cuadrícula actual, y los 2 nombres restantes quedan como metadatos porque el motor no tiene 7 calles horizontales para un mapa de 360 metros. Los distritos regionales reciben prefijos propios para evitar colisiones de ids; su cuadrícula de 340 metros se normaliza al formato de 4×4 bloques del motor y se les asigna un único barrio que cubre todo el distrito, ya que el paquete no proporciona barrios internos. Aún no se incorporan las 79 provincias turcas ni el paquete de minijuegos. Las estaciones de metro se conservan identificadas como tales en `tipo_paquete`, pero se convierten temporalmente en puntos descriptivos: el motor todavía no tiene una red de metro propia. No se debe presentar esa mecánica como implementada.

## Criterio de entrega

La integración final se hará en los datos y módulos nativos del juego. No se publicará como mod ni se creará ningún archivo `.pbm`. Los cambios se validarán en una rama separada y no se fusionarán ni publicarán sin autorización.
