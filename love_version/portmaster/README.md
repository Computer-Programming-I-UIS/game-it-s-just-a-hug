# It's Just a Hug — R36S / ArkOS (PortMaster)
## Edición 0.4 — multijugador local en una sola consola

Adaptación del proyecto Python/Pygame de Juan Sebastian Guerrero Peña y
Sebastián García Angarita al motor LÖVE 11.5 (Lua). La versión Python original
no se ha modificado. Se usan los mapas, sprites, fondo, fuentes, música y
efectos de sonido entregados en el RAR. No es un port publicado en el catálogo.

### Portada e instalación
La imagen entregada por el autor está en itsjustahug/cover.png. El gameinfo.xml
del port apunta a esa portada para instalaciones gestionadas por PortMaster.
La portada es opcional y no afecta al funcionamiento del juego.

Para instalar manualmente en ArkOS, apaga la consola, conecta la microSD de
juegos al PC y copia el lanzador y la carpeta itsjustahug del ZIP a
EASYROMS/ports/. No reemplaces ni elimines archivos de otros juegos.
EmulationStation administra por separado su gamelist.xml; este paquete no lo
modifica.

No necesitas Python, pip, teclado, ratón ni instalar librerías en la consola.
PortMaster proporciona el ejecutable LÖVE. No se requiere conectar la consola
a Internet para jugar una vez esté actualizado PortMaster.

### Controles compartidos
| Acción | Azul (Jugador 1) | Rojo (Jugador 2) |
|---|---|---|
| Mover a la izquierda | Cruceta o stick hacia la izquierda | Y o stick derecho hacia la izquierda |
| Mover a la derecha | Cruceta o stick hacia la derecha | A o stick derecho hacia la derecha |
| Saltar | Arriba de cruceta, stick arriba o L1 | X, stick derecho arriba o R1 |

Los botones frontales de rojo se asignan a Y, A y X según la configuración
SDL de PortMaster. Los sticks y los gatillos mantienen su comportamiento.
En el menú: cruceta o stick izquierdo, START / A para aceptar y SELECT / B
para volver. Durante la partida START o SELECT abre la pausa. En ella puedes
continuar, reiniciar o volver al menú. SELECT + START activa el cierre de
emergencia estándar de PortMaster cuando esté configurado por el firmware.

Con teclado (PC): A/D/W para azul, flechas para rojo, Enter para aceptar y Esc
para volver o pausar.

### Funcionalidad y cambios
- Pantalla 640x480 de la R36S: arena original 1120x576 escalada sin deformarla,
  con las zonas libres utilizadas para la puntuación y controles.
- Dos jugadores, física a pasos de 60 Hz, saltos, colisiones, teletransporte,
  transferencia por contacto con separación previa, temporizador de 60 s,
  explosión, marcador y rondas consecutivas con mapas aleatorios.
- Selector con los diez mapas originales, incluidos los vacíos; solo los mapas
  con suelo participan en la selección aleatoria.
- Pantallas de título, menú, instrucciones, créditos y pausa.
- Audio original (sin añadir música), reproducido en streaming.
- Adaptación de físicas, menú y audio a Lua; no es una conversión binaria de
  Pygame. No se añadió CPU o multijugador remoto. No se añadió editor de mapas,
  tampoco estaba implementado en la versión Python entregada.

### Si no inicia
Cuando se ejecute el lanzador se crea **itsjustahug/log.txt**. Lee o envía ese
archivo completo. Por ejemplo:
- "Falta LÖVE 11.5 compartido": actualizar PortMaster, no el firmware completo.
- No detecta gamepad: enviar las líneas "Joystick:" del log junto con el modelo
  de R36S y la versión de ArkOS. Los controles usan SDL GameController.
- Si solo vuelve al menú de Ports, confirmar que los archivos están al mismo
  nivel y no hay una carpeta ZIP extra.

### Desarrollo y prueba
En un PC con LÖVE 11.5 instalado, ejecutar desde esta carpeta:
    love gamedata
Los módulos gamedata/main.lua y gamedata/game.lua contienen el código.
Prueba de lógica y callbacks con una API simulada (Lua 5.1+ o LuaJIT):
    cd gamedata
    lua ../tests/smoke.lua
La versión 0.1 fue validada por el autor en una R36S física.
En 0.2 se verificaron Y/A/X y el orden de capas. En 0.3 se comprueba además
la posición relativa del temporizador respecto al sprite original. En 0.4 se
restaura la tipografía pixelada Monogram en las instrucciones,
con los textos sin flechas especiales. Falta una prueba física de 0.4.

### Uso y créditos
El archivo es para la prueba privada del autor; antes de proponerlo al
catálogo público de PortMaster, verificar las licencias de todos los recursos,
añadir las correspondientes declaraciones de licencia y hacer pruebas físicas.
Consulta README-original.md para los créditos originales.

Referencias técnicas:
- https://portmaster.games/contribute/porting/engines/love2d/
- https://portmaster.games/contribute/porting/script-templates/
- https://portmaster.games/installation/supported-handhelds/
