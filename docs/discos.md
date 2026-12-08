# Crear las imágenes de disco

*[Read in English](discos.en.md) · Vuelve al [README](../README.es.md)*

Todo se hace con `tools/fat12.py`, que solo necesita Python 3. Para ver todas
sus órdenes: `python3 tools/fat12.py`; para la ayuda de una:
`python3 tools/fat12.py help <orden>`.

## Cómo las trata el núcleo

- Una imagen de **hasta 2,88 MB** es un disquete: se arranca desde A:.
- Una **más grande** es un disco duro: se arranca desde C:.
- Lo que el DOS escribe (partidas guardadas, configuración) se guarda en la
  imagen, en la tarjeta.

## El disquete de arranque (`!BOOT.img`)

Va en `/bios/dosxt/`. Hay dos opciones:

**FreeDOS (incluido).** Cada versión de DosXT trae `dosxt-freedos.zip`, con el
core y el disco: descomprímelo en la raíz de la SD. Es un disco duro pequeño
(3 MB) con FreeDOS 1.3 instalado (núcleo para 8086 y FreeCOM), libre (GPL),
como un MS-DOS en `c.img`: arranca directo en `C:\>` con el teclado de EE. UU.,
como el teclado en pantalla, y el juego queda en A: (disquete) o D: (disco
duro): `run = a:;juego`. Deja 477 KB libres, 509 KB con `video = cga`.
Lo hace esta orden, desde el disco de arranque de la edición en disquetes de
FreeDOS 1.3 (`144m/x86BOOT.img` de `FD13-FloppyEdition.zip`); con `--floppy`
lo hace en un disquete (el juego queda entonces en B: o C:):

```
python3 tools/fat12.py freedosdisk x86BOOT.img !BOOT.img
```

**Tu MS-DOS.** El disco 1 de instalación de MS-DOS 6.22 arranca, pero lanza
el instalador. Esto hace una copia que se queda en `A:\>` con el teclado
español:

```
python3 tools/fat12.py bootdisk Disk01.img !BOOT.img
```

Trae `FORMAT`, `FDISK`, `SYS`, `EDIT`, `QBASIC`, `MEM`… El original no se
modifica. MS-DOS ocupa menos memoria que FreeDOS: úsalo si un juego dice que
le falta. Mejor el **5.0**, que ocupa menos que el 6.22 y es con el que se ha
probado DosXT (instalado en un disco duro, más abajo).

## Un juego en disquete

```
python3 tools/fat12.py new prince.img PRINCE/*
```

Crea un disquete de 1,44 MB con esos archivos. No arranca solo: en su `.cfg`
pon `boot = !BOOT.img` y `run = b:;prince` (ver [cfg.md](cfg.md)).

**O todo en uno**, un disquete que arranca y lanza el juego sin `.cfg`:

```
python3 tools/fat12.py sysdisk Disk01.img prince.img --run "prince" PRINCE/*
```

Lleva el DOS mínimo (IO.SYS, MSDOS.SYS y COMMAND.COM de tu disco 1), los
archivos del juego y un AUTOEXEC.BAT que lo arranca. `--run` admite varias
órdenes separadas por `;` (`"loadfix rick"`, `"c:;cd \loom;loom"`).

## Un juego grande en disco duro

```
python3 tools/fat12.py newhd monkey.img --size 8 MONKEY
```

Cada carpeta pasa a ser un directorio del disco (`C:\MONKEY`). Por defecto
16 MB, hasta 500 MB con `--size`. Arrancando desde `!BOOT.img`, el disco queda
en C: (`run = c:;cd \monkey;monkey`).

## Meter o ver archivos

```
python3 tools/fat12.py add juego.img ALLEYCAT.EXE    # añadir (también carpetas)
python3 tools/fat12.py ls juego.img                  # ver qué hay dentro
python3 tools/fat12.py extract juego.img carpeta     # sacarlo todo
```

## Instalar MS-DOS en un disco duro

Para arrancar con un DOS instalado en lugar de un disquete:

1. Crea un disco vacío: `python3 tools/fat12.py newhd c.img --size 32`.
2. Copia `c.img` y los discos de instalación (`Disk01.img`, `Disk02.img`…) a
   `/roms/dos/`.
3. Arranca `Disk01.img` desde el menú: el instalador ve `c.img` como C:.
4. Cuando pida otro disco, ábrelo con la tecla **A:** del teclado en pantalla
   y elige el siguiente.
5. Al terminar, en la lista de discos elige **(sacar el disco de A:)** y pulsa
   Intro: el PC arranca desde C:.

Después mueve `c.img` a `/bios/dosxt/`. Desde entonces, `boot = c.img` en el
`.cfg` de un juego arranca ese DOS, y el juego queda en A: (`run = a:;juego`). Probado con MS-DOS 5.0 en español.
Consejo: a "Ejecutar Shell al inicio" contesta NO; en un 8088 es lento.

## Para el otro núcleo (`dosat.bin`)

`todsk` convierte una imagen o una carpeta en el `.dsk` que usa DosAT:

```
python3 tools/fat12.py todsk monkey MONKEY.dsk --run "CD MONKEY;MONKEY"
```
