# Auditoría técnica del paquete maestro

## Alcance y método

Se inspeccionó `puerto_bravo_paquete_maestro_completo.zip` sin ejecutar los instaladores. Se verificó la integridad CRC del archivo, se analizaron todos los JSON y se inspeccionaron estáticamente los módulos Python y los scripts de instalación. Los scripts `instalar_todo.py` e `instalar_en_puerto_bravo.py` no se ejecutaron.

## Inventario verificado

- 283 archivos en el ZIP; 265 archivos JSON válidos y 18 archivos Python.
- CRC: sin errores. Los 265 JSON se pudieron decodificar.
- 100 archivos de ciudades ficticias.
- 25 distritos de Bozkırkent y 42 de Kızılboğaz.
- 79 archivos de provincias turcas; las 79 inspiraciones regionales son distintas y excluyen Estambul y Ankara.
- 200 registros de minijuegos y 15 módulos Python dentro de `juego/minijuegos`.
- 9 idiomas declarados: es, en, pt, ru, vi, pl, zh, de y fa.
- Los ocho catálogos no persas contienen 3.094 claves cada uno; el catálogo persa contiene 8.355 claves.

## Hallazgos críticos: ciudades

Los 100 archivos `ciudad_*.json` son JSON válidos y sus referencias internas a mapas y lugares no presentan errores en la auditoría básica. Sin embargo, los datos todavía no equivalen a 100 ciudades jugablemente distintas:

- Cada ciudad contiene exactamente 1 mapa, 18 lugares, 500 NPC y 100 misiones: 50.000 NPC y 10.000 misiones en total.
- Las 100 ciudades usan el mismo tamaño de mapa (360 × 360), el mismo patrón de 4 barrios y las mismas 12 calles.
- Los 18 puntos de interés ocupan exactamente las mismas 18 coordenadas en todas las ciudades.
- Las misiones se reducen a 10 tipos; cada una tiene un único paso de navegación (`ir`). Hay 100 misiones por ciudad, pero la estructura de objetivos es muy repetitiva.
- Los nombres de ciudad son únicos. Los nombres de los NPC no: el catálogo contiene solo unas 1.800 formas de nombre para 50.000 registros, con repeticiones frecuentes entre localidades.

Esto requiere enriquecer la identidad espacial, la distribución de lugares, los nombres de calles, los perfiles de NPC y las cadenas de misiones antes de presentar el conjunto como 100 ciudades completas y diferenciadas.

## Hallazgos críticos: incompatibilidad con el formato nativo

El motor actual no consume directamente el esquema de esos archivos:

- `Mundo` requiere `avenidas`, `calles` como lista de cadenas, `barrios` con rangos `i` y `j`, y lugares ubicados mediante `bloque` + `lado` + `pos` o `xy`.
- Los JSON del paquete describen mapas con `ancho`/`alto`, calles como objetos, barrios sin rangos de cuadrícula y lugares con coordenadas `x`/`y`.
- El motor calcula dimensiones y navegación a partir de avenidas, calles, barrios y bloques; no basta con renombrar claves.
- `crear_mapas(datos)` construye los mapas a partir de `datos["mapas"]`. La carga nativa actual lee la ciudad inicial desde `data/datos/ciudad.json`; los JSON adicionales de mapas se incorporan actualmente por el flujo de mods.

Por tanto, copiar los archivos a `data/datos` no los integra. Hace falta un adaptador explícito que transforme y valide la geometría, los barrios, las ubicaciones y las conexiones, además de un gestor de localidades compatible con los viajes y el guardado.

## Hallazgos críticos: colisiones de identificadores

Los archivos de Bozkırkent y Kızılboğaz reutilizan identificadores como `distrito_01`, `distrito_01_metro`, `distrito_01_npc_001` y `distrito_01_m01`. En el conjunto combinado se detectaron:

- 25 colisiones de identificadores de mapa.
- 225 colisiones de identificadores de lugares.
- 2.500 colisiones de identificadores de NPC.
- 250 colisiones de identificadores de misiones.

La solución correcta es asignar un espacio de nombres estable por región y reescribir de forma coordinada todas las referencias internas. No se debe cambiar solo el identificador de la entidad y dejar sus referencias antiguas.

## Datos regionales de Turquía

Se preparó la conversión nativa de las 79 provincias turcas: los 79 archivos contienen 1.082 mapas entre capitales, ciudades pequeñas y pueblos. El paquete regional genera 1.082 mapas y 1.082 archivos separados de vida, conserva 4.231 lugares, 4.740 perfiles NPC y 632 misiones, y transforma los 1.003 enlaces originales de autobús y dolmuş en 2.006 conexiones direccionales de ida y vuelta.

Los nombres de mapa repetidos se desambiguaron hasta obtener 1.082 nombres únicos en español y persa. Los identificadores de mapas, lugares, NPC y misiones usan el espacio de nombres `turquia_`; las referencias de misiones y conexiones se reescriben junto con ellos. Las geometrías originales de 340, 200 y 140 metros se adaptan a la cuadrícula 4×4 del motor con transformaciones deterministas por localidad.

El cargador nativo combina `indice.json` e `indice_turquia.json` y puede leer los mapas y los archivos de vida desde `paquete_provincias_turcas.zip`. La población y las misiones siguen cargándose por demanda. El paquete de instalación se entrega aparte y debe colocarse bajo `data/datos/ciudades`; no se instala como mod.

La validación estructural comprobó CRC, unicidad de identificadores y nombres, coordenadas, referencias de NPC y misiones y destinos de las conexiones. Sigue pendiente ejecutar el juego completo y comprobar la navegación, el transporte y la accesibilidad con teclado y NVDA. La validación del paquete no equivale a una prueba de juego completa.

## Minijuegos

Los 200 registros tienen identificadores y códigos únicos y están marcados como implementados. El paquete contiene 200 clases registradas, pero la mayoría son especializaciones declarativas de seis motores genéricos compartidos; solo cinco minijuegos usan clases personalizadas. La prueba incluida comprueba que cada juego se abre y termina enviándole directamente la solución que el motor expone. Eso verifica el ciclo básico, pero no demuestra que las 200 mecánicas tengan controles, progresión, sonido y reglas verdaderamente diferenciados.

El gestor registra el subsistema `minijuegos_extra`, pero el instalador deja pendiente conectar su configuración a `configurar_modulos(d)`. También hay que adaptar el acceso al jugador: el gestor del paquete consulta `p.jugador`, mientras que el patrón de este repositorio usa `p.j`.

## Instaladores: no usar

- `instalar_todo.py` copia los 253 archivos de `data/mods` a la carpeta de mods del juego. Esto contradice el requisito de integrar las ciudades como contenido nativo y no como mods.
- `instalar_en_puerto_bravo.py` copia los módulos y datos de minijuegos, modifica `juego/mundo.py` de forma textual y crea una copia de seguridad; aun así, deja indicado que falta llamar al cargador desde `configurar_modulos(d)`.
- Ninguno de los dos instaladores integra las 100 ciudades en el motor nativo.

No ejecutar estos instaladores ni copiar sus carpetas de mods al repositorio.

## Plan de integración seguro

1. Crear un adaptador de datos que convierta una localidad del paquete al esquema nativo del motor, con validación estricta y errores legibles.
2. Asignar identificadores con espacios de nombres estables a Bozkırkent y Kızılboğaz, actualizando todos los enlaces y referencias.
3. Separar el catálogo ligero de localidades de los datos completos. Cargar solo el índice al inicio y preparar la localidad solicitada al viajar; limitar la caché y liberar referencias de localidades abandonadas sin tocar datos compartidos.
4. Mantener el formato de guardado y las rutas de viaje existentes. No cargar 50.000 NPC ni todos los mapas al iniciar.
5. Mejorar progresivamente la variedad real de las 100 ciudades: geometría, puntos de interés, nombres, NPC, transporte y misiones.
6. Integrar los minijuegos como subsistema siguiendo `juego/subsistemas.py`, sin ampliar las clases base de `Partida` ni añadir estado suelto a `Jugador`.
7. Añadir pruebas de conversión, colisiones, referencias, carga diferida, descarga, navegación y accesibilidad por teclado/lector de pantalla.
8. Validar con las pruebas rápidas y `pruebas/test_arquitectura.py`. No fusionar a `main`, publicar ni crear una versión de lanzamiento sin autorización.

## Verificación estructural de ciudades y distritos

Se revisaron las referencias y coordenadas de los archivos fuente, no solo el manifiesto:

| Grupo | Mapas | Lugares | NPC | Misiones |
|---|---:|---:|---:|---:|
| 100 ciudades | 100 | 1.800 | 50.000 | 10.000 |
| 25 distritos de Bozkirkent | 25 | 350 | 2.500 | 250 |
| 42 distritos de Kızılboğaz | 42 | 630 | 4.200 | 420 |
| **Total preparado** | **167** | **2.780** | **56.700** | **10.670** |

- No se encontraron ids repetidos dentro de cada grupo, referencias de lugares o misiones rotas ni coordenadas fuera de los límites declarados.
- Los nombres de los 2.780 lugares y los 167 mapas son únicos en estos tres grupos.
- Los dos grupos de distritos reutilizan ids como `distrito_01`, incluidos lugares, NPC y misiones. El conversor les antepone `bozkirkent_` o `kizilbogaz_` para que no colisionen.
- Las 100 ciudades principales comparten exactamente la misma disposición espacial: una sola variante geométrica para las 100. Sus nombres y puntos de interés son distintos, pero no son 100 trazados urbanos independientes.
- Los 25 distritos de Bozkirkent tienen 20 disposiciones geométricas distintas; los 42 de Kızılboğaz también tienen 20. Los archivos no definen barrios internos, por lo que el conversor asigna un único barrio que cubre cada distrito.

## Material que sigue pendiente

Los 79 archivos de provincias turcas contienen 1.082 mapas, 4.231 lugares, 4.740 NPC y 632 misiones. Sus ids de mapa son únicos, pero solo hay 147 nombres de mapa distintos entre los 1.082; antes de integrarlos hace falta desambiguar nombres con la provincia y diseñar cómo se agrupan los viajes para no presentar más de mil destinos en una sola lista. Los 200 minijuegos registrados también siguen pendientes de integración y pruebas en el motor.

## Estado y cambios posteriores a la auditoría

La auditoría sigue siendo el diagnóstico de referencia. En la rama de trabajo `integracion-ciudades-base` ya se añadieron:

- `juego/ciudades.py`: conversión al esquema de `Mundo`, índice, carga de vida por ciudad, localización persa y adaptación de misiones.
- Integración de los mapas ligeros en `mundo.cargar_datos()`; perfiles de peatones y misiones se activan al entrar en la localidad y se liberan al salir.
- Aparcamientos generados solo para la ciudad activa.
- `herramientas/preparar_ciudades.py`: prepara 167 localidades (100 ciudades y 67 distritos) en `data/datos/ciudades`, sin tocar `data/mods`.
- `pruebas/test_ciudades.py`: pruebas de geometría, coordenadas, construcción de `Mundo`, perfiles, misiones y localización persa.
- Diseño técnico actualizado para reflejar el grafo de viajes real del motor.

El conversor ya cubre las 100 ciudades y los 67 distritos regionales. Las 79 provincias turcas y los 200 minijuegos siguen pendientes de integración. Se generó además un paquete de datos `PuertoBravo_ciudades_nativas.zip` de 1,9 MB con los 167 mapas, 167 fichas de vida y el índice. Se verificaron el CRC del ZIP, los 167 ids de mapa, los 2.780 ids de lugar, los 56.700 ids de NPC, los 10.670 ids de misión y todas las referencias de misión a lugares. El ZIP no está comprometido en GitHub: debe extraerse dentro de `data/datos/ciudades` en la copia local del proyecto. Tampoco se han ejecutado las pruebas ni los instaladores. La rama `main` no se ha modificado y no se ha publicado ninguna versión.


## Geometría urbana diferenciada en la conversión nativa

El paquete fuente sigue teniendo un único patrón geométrico repetido en sus 100 ciudades. Para corregirlo sin inventar una cartografía que el motor no puede representar, el adaptador \`juego/ciudades.py\` genera una planta ficticia y reproducible para cada id \`ciudad_001\` a \`ciudad_100\`:

- Diez familias urbanas: compacta, costera ancha, valle lineal, portuaria, metropolitana, ribereña, industrial, montañosa, histórica y periférica.
- Cada ciudad recibe una semilla propia, orientación, posible espejo, escala, sesgo y deformación suave de las coordenadas de sus puntos de interés.
- La cuadrícula del motor pasa a variar entre 3 y 7 manzanas por eje (270 a 630 metros); por ello cambian también el número de avenidas y calles.
- Los barrios se vuelven a distribuir sobre la nueva cuadrícula. Se recalculan el eje y el tramo de la vía del tren según la estación ya transformada, y el orden de las paradas del tranvía según su posición.
- También se generan superficies nativas en manzanas concretas: plazas, zonas verdes, franjas de arena y muelles. El motor las usa en sus descripciones espaciales y reglas de tránsito; las zonas costeras son superficies de juego, no un mar físico simulado.
- La transformación es determinista: volver a ejecutar \`herramientas/preparar_ciudades.py\` con el mismo paquete produce la misma geometría.

Se generó \`PuertoBravo_ciudades_nativas_geografia_v2.zip\` con los 167 mapas y sus fichas de vida. La comprobación de salida dio 100 huellas geométricas distintas para las 100 ciudades principales, ningún punto fuera de su mapa, separación mínima entre puntos de interés de 19,92 metros y asignación única de cada manzana a un barrio. El índice mantiene 167 localidades, 2.780 lugares, 56.700 perfiles de NPC y 10.670 misiones; no se modificaron los 67 distritos regionales.

**Límite importante:** estas son plantas urbanas ficticias generadas para adaptarse al motor actual. \`Mundo\` sigue usando una cuadrícula ortogonal con manzanas de 90 metros; no se han creado calles curvas, costas navegables, ríos, pendientes ni cartografía real. Las familias nombran el carácter del trazado, no una simulación física de ese relieve.


## Integración nativa del salón de minijuegos

La integración del paquete de 200 minijuegos se prepara en la rama de desarrollo:

- El casino ofrece «Salón de minijuegos» y el gestor presenta categorías y títulos con los menús accesibles del juego.
- Los módulos de las categorías se importan al abrir el salón; no se registran 200 clases al arrancar.
- El código del paquete y su catálogo JSON se conservan dentro de \`data/datos/minijuegos_fuente.zip\`. El paquete se carga mediante la ruta interna del ZIP, sin instalar mods ni ejecutar los instaladores originales.
- Se añadió \`EstadoMinijuegosExtra\` al jugador: récords, victorias, partidas del día y fecha de reinicio quedan en el guardado normal.
- La capa de compatibilidad usa \`p.j\`, \`p.son\`, \`p.pagar\` y \`p.dar_dinero\` del motor de Puerto Bravo.
- Los juegos numéricos usan \`EntradaTexto\`; los de selección usan \`Menu\`; Duelo de Reflejos y Reloj Ciego utilizan temporización monotónica real. Los efectos de audio del paquete se asignan a sonidos existentes.
- El catálogo contiene 200 registros: seis motores generales compartidos y cinco juegos con lógica propia. No se presentan como 200 implementaciones de motor independientes.

Se añadieron \`pruebas/test_minijuegos_extra.py\` y \`docs/minijuegos_integracion.md\`. La prueba aislada de compatibilidad simuló la interfaz de la partida: importó las 200 clases, confirmó que sus identificadores coinciden con los 200 registros del catálogo y construyó e inició las 200 clases. Esto no equivale a completar una partida de principio a fin para cada juego. Los 15 módulos Python compilan sin errores de sintaxis y el ZIP supera su comprobación CRC.

**Entrega del recurso:** el código de la rama espera el archivo \`data/datos/minijuegos_fuente.zip\`. Se preparó \`PuertoBravo_minijuegos_instalacion.zip\`, que contiene ese archivo en su ruta de destino y un LEEME. El recurso binario se entrega aparte para copiarlo a la carpeta raíz del proyecto; todavía no está comprometido como blob binario en GitHub.

**Pendiente antes de una versión distribuible:** ejecutar \`pruebas/test_minijuegos_extra.py\`, \`pruebas/test_arquitectura.py\` y la batería rápida en Windows con Python 3.15, verificar el acceso con mando y lector de pantalla en el motor real y completar las traducciones del manual. No se ha fusionado a \`main\` ni se ha publicado una versión.
