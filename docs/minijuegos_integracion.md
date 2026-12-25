# Salón de minijuegos: integración nativa

## Contenido

El paquete maestro contiene 200 minijuegos registrados. La estructura de código comparte seis motores generales para secuencias, precisión, deducción, evasión, dados y decisiones. Cinco juegos especiales tienen lógica propia: Eco Memoria, Duelo de Reflejos, Reloj Ciego, Ganzúa de Pines y Blackjack 21. El número 200 describe los juegos disponibles, no 200 motores independientes.

## Instalación dentro del juego

El código y el catálogo se entregan juntos en `PuertoBravo_minijuegos_instalacion.zip`, que coloca el recurso en `data/datos/minijuegos_fuente.zip`. El recurso binario se distribuye aparte del código de la rama y hay que extraer el instalador en la raíz del repositorio. No se instala como mod ni se ejecutan los instaladores del paquete original. `juego.subsistemas` añade la ruta interna del ZIP al paquete de Python y carga el gestor; las clases de cada categoría se importan al abrir el salón por primera vez.

El punto de entrada para el jugador es el casino: opción «Salón de minijuegos». Las categorías y los juegos se presentan mediante los menús de Puerto Bravo, con lectura de títulos, posición, ayuda y navegación por teclado o mando.

## Controles y sonido

Los juegos que requieren elegir una dirección, opción o resultado usan el menú accesible. Los que requieren un número o una medida utilizan `EntradaTexto`, compatible con el teclado y el lector de pantalla. El Duelo de Reflejos usa el reloj monotónico y una señal audible; Reloj Ciego mide el tiempo real transcurrido. Las señales del paquete se asignan a sonidos que ya existen en el juego.

## Guardado

Los récords, las victorias, el número de partidas del día y la fecha del último reinicio viven en `EstadoMinijuegosExtra`, dentro del jugador. El sistema `Estado` conserva la compatibilidad con el formato de guardado y reinicia el límite diario al cambiar el día.

## Límites de validación

La prueba automatizada comprueba el estado persistente y la disponibilidad de los 200 registros cuando el paquete está instalado; si falta el ZIP, esa comprobación se marca como omitida y el casino informa que falta el recurso. Además, se ejecutó una prueba aislada con un adaptador simulado de la partida: se importaron las 200 clases, se verificó la coincidencia de los 200 identificadores con el catálogo y las 200 clases se construyeron e iniciaron correctamente. Esto no equivale a completar una partida de principio a fin para cada juego. Esta prueba aislada no sustituye la ejecución en Windows con el motor completo, el teclado, el mando y el lector de pantalla. La batería real del proyecto debe ejecutarse antes de fusionar o distribuir una versión.
