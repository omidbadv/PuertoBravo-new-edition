# Integración nativa de las 79 provincias turcas

## Alcance del paquete

La auditoría de `puerto_bravo_paquete_maestro_completo.zip` confirmó 79 archivos `tr_prov_01.json` a `tr_prov_79.json`. No representan solo 79 mapas: contienen **1.082 localidades** entre capitales provinciales, ciudades pequeñas y pueblos.

La conversión preparada genera:

- 1.082 mapas nativos.
- 4.231 lugares originales.
- 2.006 puntos de conexión direccionales para conservar los 1.003 enlaces de autobús y dolmuş.
- 4.740 perfiles de NPC.
- 632 misiones.
- 1.082 archivos ligeros de mapa y 1.082 archivos separados de población/misiones.

Los nombres de mapas repetidos se desambiguaron con nombres ficticios únicos. Los nombres de los lugares de interés de la fuente ya eran únicos y no colisionaban con los de las 167 localidades del paquete principal.

## Formato y carga

Los datos se entregan en:

- `data/datos/ciudades/indice_turquia.json`
- `data/datos/ciudades/paquete_provincias_turcas.zip`

`juego/ciudades.py` combina `indice.json` con `indice_turquia.json`. Lee primero archivos sueltos y, si no existen, lee el miembro correspondiente del ZIP regional. Los mapas se cargan desde el índice; la población y las misiones permanecen diferidas hasta que se activa una localidad.

Los 1.082 mapas se adaptaron a la cuadrícula 4×4 del motor. Las localidades de 140 y 200 metros se escalaron proporcionalmente al formato nativo, con transformaciones geométricas deterministas por identificador. Esto produce planos de juego diferenciados; no pretende ser una reproducción cartográfica real.

## Conectividad y límites de validación

Los 1.003 enlaces originales se conservaron y se representaron mediante 2.006 puntos de conexión con destino `a_mapa`, para permitir el viaje de ida y vuelta dentro de cada red provincial.

Se comprobaron CRC del ZIP, unicidad de identificadores, unicidad de nombres finales de mapas, referencias de destinos, coordenadas, referencias de NPC y misiones, y coherencia de los 1.082 pares mapa/vida.

**Pendiente:** ejecutar el juego completo con esta expansión instalada y comprobar navegación, menús, transporte y accesibilidad real con teclado y NVDA. La validación estructural del paquete no equivale a una prueba de juego completa. Los cambios permanecen en la rama `integracion-ciudades-base`; no se fusionan con `main` ni se publican desde esta tarea.
