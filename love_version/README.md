# It's Just a Hug — LÖVE 11.5

Port de la versión Pygame a Lua para R36S (ArkOS/PortMaster). Esta carpeta
contiene **solo el código y archivos de distribución**, no otra copia de
los mapas, fuentes, sprites o sonidos. La fuente de esos recursos sigue
siendo la carpeta ya existente shared_files/data del repositorio.

## Estructura de desarrollo

    game-it-s-just-a-hug/
    ├── processing_version/   # Original Processing/Java (sin cambios)
    ├── python_version/       # Original Pygame (sin cambios)
    ├── shared_files/data/    # Única fuente de recursos comunes
    └── love_version/
        ├── main.lua
        ├── game.lua
        ├── conf.lua
        ├── build.py
        ├── VERSION
        ├── portmaster/       # Lanzador, metadatos y portada
        ├── tests/
        ├── ci/               # Workflow opcional, no activo por defecto
        ├── RELEASE_NOTES.md
        └── dist/             # Generado, ignorado por Git

## Construir

Desde la raíz del repositorio, con Python 3.8 o superior:

    python love_version/build.py

En Linux o macOS, usa python3 si python no está disponible. El script usa
solo la biblioteca estándar de Python. No necesitas LÖVE para empaquetar.

Genera dos artefactos en love_version/dist/:

- **itsjustahug.zip** — port listo para la instalación manual en ArkOS,
  con el .sh, código Lua, recursos, portada y metadatos. Su nombre coincide
  con port.json; el número de versión se encuentra en VERSION dentro del
  paquete y en el tag del release.
- **itsjustahug.love** — versión de escritorio para desarrollo o pruebas
  con LÖVE 11.5 instalado.

Los archivos compartidos se copian al directorio temporal de compilación
donde LÖVE los puede cargar como data/. No dupliques esa carpeta en Git,
ni uses enlaces simbólicos a ../shared_files: el paquete de distribución
debe ser autónomo, tanto en Linux como en Windows.

Prueba de escritorio:

    love love_version/dist/itsjustahug.love

En Windows también puedes abrir el archivo .love con love.exe.

## Pruebas

Si tienes un intérprete Lua instalado (Lua 5.1+ o LuaJIT), ejecuta:

    python love_version/build.py --test

Esto ejecuta el smoke test Lua (API LÖVE simulada) antes de empaquetar. No
equivale a probar el motor gráfico ni los botones en hardware; prueba el ZIP
en una R36S antes de publicar.

## Instalación en R36S

Consulta portmaster/README.md. El ZIP que produce build.py incluye ese mismo
README. No requiere Python instalado en la consola: PortMaster proporciona
LÖVE 11.5.

## Flujo Git recomendado

1. Crea una rama nueva desde la rama que ya contiene las versiones Processing
   y Python y shared_files (en el ZIP entregado aparece como add_media).
   Nombre sugerido: port/love-r36s.
2. Copia esta carpeta love_version en la raíz, sin cambiar los recursos
   existentes. Añade únicamente los archivos fuente.
3. Ejecuta el build, prueba el ZIP en la consola, y haz commit del código.
   El directorio dist no debe entrar al historial.
4. Haz push de la rama y crea un tag independiente para el port, por ejemplo:

       git tag -a r36s-v0.4.0 -m "Port LÖVE para R36S v0.4.0"
       git push origin r36s-v0.4.0

   Si el tag ya existe, elige la versión correcta en lugar de sobrescribirlo.
5. En GitHub, abre Releases > Draft a new release, selecciona ese tag,
   sube **love_version/dist/itsjustahug.zip** como archivo adjunto y marca
   Pre-release mientras se valida en hardware. El ZIP auto-generado del
   código fuente no es un paquete instalable.
6. Usa RELEASE_NOTES.md como base de la descripción. Verifica que las
   licencias y permisos de redistribución de los recursos estén en orden
   antes de hacer un release público.

Opcional: copia ci/build-love.yml.example a
.github/workflows/build-love.yml en la raíz si quieres que GitHub Actions
genere automáticamente los dos archivos y ejecute pruebas en cada cambio
relevante o tag r36s-v*. El workflow solo sube artefactos a Actions; no crea
ni publica releases por su cuenta.

## Versionado

VERSION y los tags r36s-vX.Y.Z identifican las versiones del port. Conserva
los tags y releases históricos de Processing. Cuando el port esté listo,
abre un pull request de port/love-r36s a la rama principal: así las tres
implementaciones compartirán recursos y podrán evolucionar juntas.
