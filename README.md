# Touhou 7: Perfect Cherry Blossom — H700 port

H700 handheld port (`english` branch, release 2.3) for Anbernic H700 devices
(RG35XX H and related 640×480 H700 models). It is a native aarch64 SDL2/OpenGL
ES 3 port of Touhou 7 v1.00b with an optional native Touhou Patch Center English
translation layer (no thcrap runtime).

![Touhou 7: Perfect Cherry Blossom running on H700 in English](screenshots/h700-english.jpg)

## What you need to bring

- Your own Japanese **Touhou 7 v1.00b** game data: copy `th07.dat` and
  `thbgm.dat` into the `th07/` game folder.
- Do **not** copy the original `th07.exe`; it is not needed (the port uses
  hardcoded v1.00b checksum values for replays and scores).
- Use the clean package for your platform: **`th07-nextui.zip`** for
  NextUI/BaseOS or **`th07-muos.zip`** for muOS/Knulli. Clean packages do not
  include game data, music or MS Gothic.

## Setup on NextUI / BaseOS

1. Download the clean **`th07-nextui.zip`** package.
2. Extract `Touhou 7.sh` and the `th07/` folder into
   `Roms/Ports (PORTS)/.ports/` (giving `.ports/Touhou 7.sh` and
   `.ports/th07/`).
3. Copy `Touhou 7.sh` to `Roms/Ports (PORTS)/Touhou 7.sh` so it appears in the
   Ports menu.
4. Copy your own Japanese v1.00b `th07.dat` and `thbgm.dat` into
   `Roms/Ports (PORTS)/.ports/th07/`.
5. Launch **Touhou 7** from the Ports menu.

## Setup on muOS / Knulli

1. Download the clean **`th07-muos.zip`** package (bundles the KMSDRM/Wayland
   SDL2 stack).
2. Copy `Touhou 7.sh` to `/roms/ports/`.
3. Copy the contents of `th07/` into `/roms/ports/th07/`.
4. Copy `th07.dat` and `thbgm.dat` into `/roms/ports/th07/`.
5. Launch **Touhou 7** from the Ports menu. The muOS/Knulli package is not
   device-validated.

## English language and fonts

English is enabled by the bundled `english/` folder in the clean package. Delete
or rename `th07/english/` to play with the original Japanese text/resources; no
rebuild is needed and no thcrap runtime is required. Bundled font is Noto Sans JP
(SIL OFL 1.1); an optional `msgothic.ttc` placed in the game folder takes
priority for the Japanese path. No Fontconfig runtime library is required. Keep
the licence notices in `th07/licenses/` when redistributing.

## Controls

| Input | Action |
|---|---|
| D-pad / left stick | Move |
| South face (`b`) / `Z` | Shoot / confirm |
| East face (`a`) / `X` | Bomb / cancel |
| L1 / West face (`x`) / Left Shift | Focus |
| R1 / North face (`y`) / Left Ctrl | Skip dialogue |
| Start | Pause / menu |
| Back / Select | Pause / menu (mapped to Escape, not Home; no snapshot BMPs) |
| **Menu (Guide) + Start** | **Exit cleanly and save `th07.cfg`** |

## Documentation

- [RELEASE.md](RELEASE.md) — release notes and changelog
- [PROGRESS.md](PROGRESS.md) — validation history and known limitations
- [BUILDING.md](BUILDING.md) — build and toolchain steps
- [ENGLISH.md](ENGLISH.md) — English translation layer and generator

## Credits and license

- Original game: Team Shanghai Alice / ZUN. Game data and music are not
  distributed.
- Upstream port: [some100/th07](https://github.com/some100/th07) `portable`
  branch. See the upstream README for upstream build documentation, history and
  credits.
- License: **CC0 1.0 Universal**, the same license as upstream. H700 port and
  English-integration changes are CC0 1.0 Universal; see [LICENSE](LICENSE).
- English translation and translated images: Touhou Patch Center `thpatch/lang_en`
  contributors, CC BY-SA 4.0; see [ENGLISH.md](ENGLISH.md) and the release
  packages' `licenses/` notices.
- Noto Sans JP: SIL OFL 1.1 (`NotoSansJP-LICENSE.txt`). Bundled runtime
  libraries retain their own licenses.
---

*AI disclosure: Parts of this H700 port's code, documentation, and release packaging were developed with assistance from AI coding agents under maintainer review and testing.*
