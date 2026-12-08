# DosXT: MS-DOS (PC XT) for the Game & Watch (retro-go SD)

*[Leer en español](README.es.md)*

An emulated PC XT as an external core for the **retro-go SD** firmware:
XTulator's 8088 CPU, Sergey Kiselev's free BIOS, CGA, EGA and VGA graphics,
mouse, AdLib and Sound Blaster. It shows up in the menu as **DosXT** and each
disk image is picked like a ROM.

- It boots **FreeDOS**, which comes with every release (`dosxt-freedos.zip`),
  or **your own MS-DOS**.
- For games that want a 286/386 (demanding VGA, extended memory) there is the
  other core, [DosAT-retro-go-sd](https://github.com/julenvitoria/DosAT-retro-go-sd)
  (`dosat.bin`). Both live on the same card.
- It needs a firmware from the `external_cores` branch (ABI v2, `b791f15` of
  11-10-2026 or later). With an older one the launcher says "ABI mismatch".

## On the SD card

```
/cores/dosxt.bin           <- the core (out/dosxt.bin)
/bios/dosxt/!BOOT.img      <- boot floppy: FreeDOS (included) or your MS-DOS
/data/dos/dosxt/MONKEY.cfg <- each game's configuration (optional), same name
/roms/dos/MONKEY.img       <- each game, as a disk image
```

## Making the images

**The easy way for games: [DOS G&W Imager](https://julenvitoria.github.io/dos-gnw-imager/)**, a web page that makes the
game's `.img` and its `.cfg` from the game's folder or `.zip`. Nothing to
install, and the files never leave your browser. You choose what your DosXT
boots from and it works out the game's drive letter. You get a `.zip` to unzip
at the root of the SD card, and a separate button downloads the latest core
(`dosxt-freedos.zip`, also unzipped at the root, once). With the FreeDOS
option, the game's download brings the boot disk too.

From the command line, everything is done with `tools/fat12.py`, which only
needs Python 3 (Windows, Linux or macOS).

**1. The boot floppy**, once. The easiest is the **FreeDOS** one that comes
with every release: unzip `dosxt-freedos.zip` at the root of the SD card and
the core lands in `/cores/dosxt.bin` and the disk in `/bios/dosxt/!BOOT.img`.
It is a hard disk with FreeDOS installed, like an MS-DOS `c.img`: the game is
A: (floppy) or D: (hard disk). FreeDOS leaves 477 KB free (509 KB with `video = cga`); if a game
says it is short of memory, use your MS-DOS, which takes less.

If you have MS-DOS, **5.0** is the better one: it takes less memory than 6.22,
and it is the one DosXT has been tested with. It is installed on a hard disk
(`c.img`) as [docs/discos.en.md](docs/discos.en.md#installing-ms-dos-on-a-hard-disk)
explains. To make the floppy from MS-DOS 6.22 disk 1:

```
python3 tools/fat12.py bootdisk Disk01.img !BOOT.img
```

**2. Each game's image**, from the game's folder:

```
python3 tools/fat12.py new prince.img PRINCE/*            # 1.44 MB floppy
python3 tools/fat12.py newhd monkey.img --size 8 MONKEY   # hard disk, for large games
```

More ways (a bootable floppy per game, installing MS-DOS on a hard disk, adding
files to an image…): [**docs/discos.en.md**](docs/discos.en.md).

## Configuring a game (`.cfg`)

> **The `.cfg` made by DOS G&W Imager is a starting point.** Every game is
> different: try it on the console and make the final adjustments yourself
> (above all `cpu` and the buttons) by editing the `.cfg` with any text editor.

The `.cfg` tells the core which DOS to boot and what to type at the prompt. A
complete example:

```ini
; /data/dos/dosxt/MONKEY.cfg  -- the game is the hard disk /roms/dos/MONKEY.img
boot   = !BOOT.img      ; boot DOS from this floppy (A:); the game is on C:
run    = c:;cd \monkey;monkey a   ; typed at the prompt (";" = Enter)
cpu    = 16             ; MHz: 4.77, 8, 10, 12, 16 or 20
mouse  = on             ; the D-pad moves the mouse pointer
b      = click          ; B: left mouse button
a      = click2         ; A: right mouse button
start  = f5             ; START: F5 (in Monkey Island, save game)
select = space          ; SELECT: Space (pause)
```

- With a boot floppy, the game is on **B:** if it is a floppy and on **C:** if
  it is a hard disk.
- Without a `.cfg`, the image boots by itself if it is a boot floppy.
- **Every option**: [**docs/cfg.en.md**](docs/cfg.en.md). **Key names**:
  [docs/teclas.en.md](docs/teclas.en.md). Ready-made examples:
  [examples/cfg/](examples/cfg/).

## Controls

| Button | What it does |
|---|---|
| D-pad | Arrows (or the pointer, with `mouse = on`) |
| A / B | Enter / Space |
| **GAME** | **Opens the on-screen keyboard** (CPU, disk swap…) |
| TIME | Esc |
| PAUSE/SET | retro-go menu; with the D-pad, volume and brightness |

On-screen keyboard, disk swapping, CPU speed and mouse:
[docs/controles.en.md](docs/controles.en.md). Video and sound:
[docs/video-sonido.en.md](docs/video-sonido.en.md).

## Save states

From the retro-go menu (**PAUSE/SET**) you can save the game into any of its
slots and come back to it whenever you like. When you launch a game that has
saves, retro-go lets you choose between **Resume** and starting over.

- **What is saved:** the whole PC XT: CPU, all of memory (with DOS and the game
  loaded), video, sound and which floppy was in A:. A save is about 1 MB and
  takes a few seconds to save and to load.
- **A save only works with the same `dosxt.bin`.** After updating the core,
  older saves are refused: nothing is loaded and the game carries on as it
  was.
- **Disk images are not rolled back.** Whatever the game wrote to its `.img`
  (its own saved games, high scores) stays as it is, and the restored DOS may
  not know about it until it reads the disk again. The safest thing is to use
  either retro-go's saves or the game's own, not both.

## More

- [docs/desarrollo.en.md](docs/desarrollo.en.md): how it is built and how to
  build it.
- Licence: XTulator is GPLv2+ and Sergey Kiselev's BIOS GPLv3, so `dosxt.bin` is
  **GPLv3**. font8x8 by Daniel Hepper (public domain). No Microsoft software is
  included.
