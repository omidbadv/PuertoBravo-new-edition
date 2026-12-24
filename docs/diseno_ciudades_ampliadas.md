# Ciudades ampliadas: integración nativa y carga por demanda

## Objetivo

Incorporar las ciudades diseñadas para Puerto Bravo como localidades nativas del juego. No son mods, no llevan extensión `.pbm` y no se guardan en `data/mods`. Sus datos forman parte del contenido oficial de `data/datos`, con identificadores estables y compatibilidad con el sistema de mapas de `juego/mundo.py`.

La integración debe conservar el carácter de audiojuego: navegación, orientación, interacción, avisos y ayuda utilizables sin información visual, con teclado, mando y lector de pantalla.

## Organización propuesta

- `data/datos/ciudades/indice.json`: catálogo ligero de ciudades disponibles. Contiene únicamente identificador, nombre, descripción breve, región, conexiones y ruta del archivo de datos.
- `data/datos/ciudades/<id>.json`: ficha completa de una ciudad: avenidas, calles, barrios, bloques, lugares, transporte, conexiones y configuración ambiental.
- `data/datos/ciudades/<id>_vida.json` (solo cuando el volumen lo justifique): contenido específico y voluminoso de esa ciudad, separado de su geometría básica.
- `juego/ciudades.py`: catálogo y gestor de carga/descarga por demanda. No debe convertirse en otra clase base de `Partida`.
- `pruebas/test_ciudades.py`: integridad del catálogo, identificadores, enlaces, carga diferida y liberación de recursos.

Los archivos de ciudad reutilizarán el formato que ya entiende `Mundo`. La ciudad original Puerto Bravo seguirá siendo la ciudad inicial y conservará su identificador actual.

## Carga ligera: nada de cargar el mundo entero al arrancar

1. Al iniciar, leer solo el índice pequeño de ciudades y los metadatos imprescindibles para el menú.
2. Al seleccionar una ciudad o viajar hacia ella, cargar su JSON principal y construir su objeto `Mundo`.
3. Cargar los paquetes secundarios de esa ciudad únicamente cuando una función concreta los necesite.
4. Mantener en memoria la ciudad activa y, como máximo, las localidades vecinas necesarias para viajes inmediatos. No construir todos los mapas ni precargar todos sus recursos.
5. Al abandonar una ciudad, retirar referencias a sus datos temporales, cachés acústicas y recursos que no estén compartidos. No liberar recursos globales ni datos de una partida que sigan en uso.
6. Las transiciones deben anunciarse por voz y ofrecer una orientación acústica de llegada. Si la carga tarda, informar de que se está preparando la localidad sin bloquear la respuesta del teclado.
7. Si una ciudad falla al cargar, informar por voz del nombre y el motivo recuperable, mantener la partida segura y permitir volver a la localidad anterior.

La implementación deberá integrarse con el ciclo real de `mundo.cargar_datos()`, `crear_mapas()` y los viajes existentes. No se debe cambiar el comportamiento de los servidores ni la huella del mundo sin pruebas específicas. La carga diferida debe conservar el formato de guardado y la compatibilidad con partidas antiguas.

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
- Carga de una ciudad sin cargar las demás.
- Descarga segura al salir y conservación de la partida.
- Pruebas de arquitectura, importaciones y esquemas, además de las pruebas específicas.

## Material de entrada pendiente

Para trasladar fielmente las ciudades diseñadas con Gemini hacen falta sus archivos, textos o exportaciones originales. Hasta recibirlos, no se inventarán barrios, trazados, lugares ni características atribuidas a esos diseños. El gestor y las reglas de integración se preparan primero; después se incorporará cada ciudad conservando todos sus detalles y completando los lugares repetidos con nombres ficticios únicos.

## Criterio de entrega

La integración final se hará en los datos y módulos nativos del juego. No se publicará como mod ni se creará ningún archivo `.pbm`. Los cambios se validarán en una rama separada y no se fusionarán ni publicarán sin autorización.
