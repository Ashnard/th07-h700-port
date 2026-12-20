# th07 — H700 port (Touhou 7: Perfect Cherry Blossom)

A cross-platform port of 東方妖々夢 ～ Perfect Cherry Blossom 1.00b using SDL2 and
OpenGL ES 3, based on the upstream `portable` branch of
[some100/th07](https://github.com/some100/th07). This repository is the **H700 port**
branch (`english`, release `v2.3`), based on the hardware-validated `h700-port`
release `v1.0` with an optional THPatch English translation layer.

## What you need to bring

- Your own Japanese **Touhou 7 v1.00b** game data: copy `th07.dat` and
  `thbgm.dat` into the `th07/` game folder.
- Do **not** copy the original `th07.exe`; it is not needed (the port uses
  hardcoded v1.00b checksum values for replays and scores).
- Use the clean package for your platform: `th07-nextui.zip` (NextUI / BaseOS)
  or `th07-muos.zip` (muOS / Knulli). Clean packages do **not** include game
  data, music or MS Gothic. Internal `*-test.zip` packages are local-only test
  builds and are not distributed.
- Bundled font: `NotoSansJP-Regular.ttf` (SIL OFL 1.1). An optional
  `msgothic.ttc` placed in the game folder takes priority for the Japanese path.
  No Fontconfig runtime library is required.

English is enabled by the bundled `english/` folder in the clean package. Delete
or rename `th07/english/` to play with the original Japanese text/resources; no
rebuild is needed and no thcrap runtime is required. Keep the licence notices in
`th07/licenses/` when redistributing.

## Setup on NextUI / BaseOS

1. Download the clean **`th07-nextui.zip`** package.
2. Extract `Touhou 7.sh` and the `th07/` folder into
   `Roms/Ports (PORTS)/.ports/` (giving `.ports/Touhou 7.sh` and
   `.ports/th07/`).
3. Copy `Touhou 7.sh` to `Roms/Ports (PORTS)/Touhou 7.sh` so it appears in the
   Ports menu.
4. Copy your own Japanese v1.00b `th07.dat` and `thbgm.dat` into
   `Roms/Ports (PORTS)/.ports/th07/`.
5. Launch **Touhou 7** from the Ports menu. Keep `english/` for English or
   delete/rename it for Japanese.

## Setup on muOS / Knulli

1. Download the clean **`th07-muos.zip`** package (bundles the KMSDRM/Wayland
   SDL2 stack).
2. Copy `Touhou 7.sh` to `/roms/ports/`.
3. Copy the contents of `th07/` into `/roms/ports/th07/`.
4. Copy `th07.dat` and `thbgm.dat` into `/roms/ports/th07/`.
5. Launch **Touhou 7** from the Ports menu. The muOS/Knulli package is not
   device-validated; delete/rename `th07/english/` for Japanese.

More documentation: [RELEASE.md](RELEASE.md) (release notes/changelog),
[PROGRESS.md](PROGRESS.md) (validation history), [BUILDING.md](BUILDING.md)
(build steps), [ENGLISH.md](ENGLISH.md) (translation layer/generator).

The upstream base is `portable` commit `13fca73f728f8c9dfa8cb86786d267ba326324e3`.
Upstream was checked again on 2026-12-19: `portable` had not advanced past that commit,
`main` remains the decompilation branch, and `reallyportable` is the SDL3 / high-refresh
branch; it targets SDL3 (plus touch and high-refresh modes), which NextUI/PortMaster
do not provide, so `portable` remains the H700 base. Two relevant cleanup fixes from
`reallyportable` (`7f16bd4`) were backported into the H700 port (see below).

## H700 changes on top of upstream portable

- **GLES3 scaling and letterboxing.** The game renders to the real drawable
  (`SDL_WINDOW_FULLSCREEN_DESKTOP`, `SDL_GL_GetDrawableSize`) and scales the logical
  640×480 image to the largest centered 4:3 rectangle, using `glScissor` and a full
  black clear so pillarbox/letterbox bars stay black. On a 640×480 panel the image fills
  the screen; 720×480 gets 40 px side bars and 720×720 gets 90 px top/bottom bars.
- **Japanese font fallback.** `TextHelper` tries `msgothic.ttc` first (optional), then
  `NotoSansJP-Regular.ttf`/`NotoSansJP-Regular.otf`. Noto Sans JP Regular (SIL OFL 1.1)
  is bundled with the release packages so no Windows font is required.
- **Controller defaults and clean exit.** Native SDL controller defaults were adjusted
  for the H700 layout, and the main loop exits cleanly on Menu (Guide)+Start
  (`F12+Esc` under gptokeyb2), native controller Guide/Back+Start when SDL sees the
  controller, or SIGINT/SIGTERM. A clean exit saves `th07.cfg`, writes `score.dat` and
  flushes `log.txt`.
- **Back/Select mapping.** `th07.ini` maps `back = "esc"` (pause/menu) rather than Home,
  because TH07's Home key handler writes `snapshot/thNNN.bmp` files. No controller
  button is mapped to Home.
- **Build system.** `CMakeLists.txt` uses pkg-config imported targets for SDL2,
  SDL2_ttf, SDL2_image and GLESv2, and builds a PIE binary with
  `-static-libstdc++ -static-libgcc`. The cross toolchain is in
  `cmake/linux-aarch64-toolchain.cmake`; see [BUILDING.md](BUILDING.md).
- **SDL 2.0.20 compatibility.** `SDL_ResetKeyboard` (added in SDL 2.24) is compiled out
  on older headers; it is only called once at startup, before the event loop, when
  SDL's keyboard state is already clear.
- **GLES initialisation cleanup.** `GlesGraphics::Init` now checks `glLinkProgram`,
  releases shaders, VAOs, VBOs and the GL context on every failure path, and
  value-initialises its handles. `GlesGraphics::Exit` deletes the program, buffers and
  VAOs before deleting the context.
- **Upstream bug fixes backported from `reallyportable` `7f16bd4`.**
  - `src/ResultScreen.cpp`: the `ReplayFile` allocated with `new` by
    `ReplayManager::ValidateReplayData` is released with `delete`, not `free`.
  - `src/SoundPlayer.cpp`: `ma_engine_uninit` runs before the separately allocated
    `ma_device` is uninitialised. (The upstream commit removed the engine cleanup to
    avoid a use-after-free; this port keeps the cleanup in the correct order.)
- Removed the unused `src/Viewport.hpp`.
- **Optional English translation layer (2.3).** An `english/` directory overrides
  messages, endings, Music Room comments, UI/stage images, spell-card names and
  menu/result labels with the Touhou Patch Center `lang_en` TH07 translation, with no
  thcrap runtime dependency. `FileSystem::OpenFile`, `AnmManager::LoadAnm`,
  `EnglishTranslation`, and the menu/result/spell/Music Room call sites implement the
  override loader; `tools/th07_english.py` generates the tree from the user's own
  `th07.dat`. Translated ANM textures are alpha-blended over the embedded original
  so selection-screen characters/backgrounds remain visible (original Japanese text
  remains overlapped). `TextHelper` fits the complete glyph box, including outline,
  into the 17-row text slot and renders Noto at 26 px (one size smaller than the old
  28 px) so translated lines fit the original horizontal boxes. Result-screen/replay
  names use 12-byte buffers with bounded copies, fixing the replay-save crash.
  Dialogue lines are drawn through `AnmManager::DrawDialogueText`, which compresses
  glyphs horizontally by 0.72 into the 320 px dialogue sprite so the longest translated
  lines fit. Removing `english/` restores the Japanese 1.0 behavior. See
  [ENGLISH.md](ENGLISH.md).

## Release status and validation

Version 1.0 (`h700-port`, Japanese) was hardware-validated on an RG35XX H (BaseOS/NextUI
1.6.0, 640×480): title/menus and Stage 1 held ~59 fps, Japanese Noto text, audio, pad
input, pause/gameplay and clean exit saving `th07.cfg`/`score.dat`/`log.txt` worked, and
no snapshot BMPs were created with Back mapped to Escape.

Version 2.3 (`english`) is the current English release. Device testing of 2.2 found
that dialogue text was still wider than the 320 px dialogue text sprite (long lines
were cut off at the box edge). `AnmManager::DrawDialogueText` now routes the dialogue
lines through `TextHelper::RenderTextToTextureBold` with a 0.72 horizontal scale: the
2x source buffer is widened before the final horizontal downsample, preserving the
26 px Noto height, the 2.1 full glyph-box vertical fit and the original left edge while
compressing dialogue lines to fit the 320 px box. Other menu/UI text keeps its 2.2
rendering. The 2.2 fixes remain: 26 px Noto text is narrower across menus;
result-screen and replay-save names use 12-byte buffers with bounded `snprintf` copies;
the 2.1 fixes (alpha-blended selection overlays with original Japanese text visible
underneath, and complete glyph-box scaling into the 17-row slot) are unchanged.

Its aarch64 binary is:

- `th07.aarch64`: 3,095,488 bytes, ELF64 AArch64 PIE, max `GLIBC_2.34`,
  SHA-256 `edcb632bde54961bbd71ed4453ecf07c859dd46ec424ab3f0dafc59e823dfb80`
- Dependencies: `libSDL2-2.0.so.0`, `libSDL2_image-2.0.so.0`, `libSDL2_ttf-2.0.so.0`,
  `libGLESv2.so.2`, `libm.so.6`, `libc.so.6` (C++ runtime linked statically)

Native Xvfb/Mesa GLES checks of 2.3 (audio-isolated) confirmed the longest
71-character translated dialogue line renders fully inside the 320 px dialogue box
with the 0.72 horizontal compression, and that the 2.2 result-screen replay-save flow
still saves `replay/th7_01.rpy` without aborting; **2.3 device validation is pending**.
The muOS/Knulli package uses the bundled KMSDRM/Wayland SDL2 stack and is not
device-validated. Native tests also cover the GL init failure path, 720×480 /
720×720 letterboxing and missing-data startup.

## Building

See [BUILDING.md](BUILDING.md) for dependencies, the exact Ubuntu 22.04 aarch64
cross-build, runtime library notes, smoke tests and packaging layout. See
[ENGLISH.md](ENGLISH.md) for the translation generator, override format and licensing.

Dependencies at a glance: CMake ≥ 3.20, a C++17 compiler, pkg-config, SDL2 ≥ 2.0.16
(`SDL_SoftStretchLinear`), SDL2_ttf ≥ 2.0.18 (`TTF_SetFontSize`), SDL2_image,
OpenGL ES 3.0+ headers/library, and a little-endian target. The release build was
cross-compiled on Ubuntu 22.04 using GCC 11.4.0, SDL2 2.0.20 dev headers, SDL2_ttf
2.0.18 and SDL2_image 2.0.5.

## Running

Copy your own Japanese Touhou 7 v1.00b data files into the game directory:

- `th07.dat` (23,829,135 bytes)
- `thbgm.dat` (444,516,656 bytes, header `ZWAV` v1 / `0x700`)

Do not copy the original `th07.exe`; the port uses hardcoded v1.00b checksum values for
replays and scores. `NotoSansJP-Regular.ttf` is bundled; placing a `msgothic.ttc` in the
game directory makes it take priority. With the release's `english/` directory present
the game runs in English; delete or rename that directory to restore Japanese text.
When generating the tree locally, `spells.dat` and `ui.dat` live directly in `english/`
and messages/endings/images under `english/data/`.

When launched from the game directory the port creates `th07.cfg`, `score.dat` and
`replay/` as needed. `snapshot/` is only used by TH07's Home-key snapshot feature.
`launch.log` captures launcher/game stdout, and `log.txt` is written on a clean exit
(the error log is also flushed there).

## Controls

The default H700 mapping (`th07.ini` for gptokeyb2, and native keyboard/controller):

| Input | Action |
|---|---|
| D-pad / left stick | Move |
| South face (`b`) / `Z` | Shoot / confirm |
| East face (`a`) / `X` | Bomb / cancel |
| L1 / Left Shift | Focus |
| R1 / Left Ctrl | Skip dialogue |
| Start / Back/Select / Esc | Pause / menu |
| Menu (Guide) + Start | Exit cleanly and save `th07.cfg` |

gptokeyb2 maps both `start` and `back` to Escape; Back/Select therefore pauses instead
of sending Home. Physical keyboard `F12+Esc` and `Home+Esc` are still accepted by the
game's exit check, but no controller button is mapped to Home. If you prefer the east
face button to shoot, swap the `a`/`b` lines in `th07.ini`.

## Known limitations

These are inherited from the upstream `portable` branch unless noted:

- Text rendering is oversized compared with the original game.
- Big-endian machines are not supported.
- MIDI output is a stub; WAV BGM from `thbgm.dat` is supported.
- 16-bit colour mode is not implemented.
- The muOS/Knulli package is not device-validated (NextUI/BaseOS is).
- English translation/visual QA: 2.3 device validation is pending; dialogue glyphs are
  horizontally compressed to 0.72x to fit the 320 px dialogue box; on image overlays
  the original Japanese text remains visible behind the English text (kept
  intentionally so original character/background art is preserved). Long English
  stats/result labels may be tight or slightly misaligned with Noto, optional
  `ti_bossname.png`/`ti_bosstitle.png` sprites are not wired, and a few fullwidth
  ending labels from `lang_en` are preserved. See [ENGLISH.md](ENGLISH.md).

## Credits and licence

- Original game: Team Shanghai Alice / ZUN. The game data and music are not
  distributed; supply your own Japanese v1.00b `th07.dat` and `thbgm.dat`.
- Upstream TH07 portable port:
  [some100/th07](https://github.com/some100/th07) `portable` branch, licensed under
  CC0 1.0 Universal (see `LICENSE`).
- Noto Sans JP Regular: Google / Adobe, licensed under SIL OFL 1.1 (see
  `NotoSansJP-LICENSE.txt`).
- English translation and translated images: Touhou Patch Center `thpatch/lang_en`
  contributors, Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA
  4.0); see [ENGLISH.md](ENGLISH.md) and the release packages' `licenses/` notices.
- The earlier [th06](https://github.com/GensokyoClub/th06) and
  [th08](https://github.com/GensokyoClub/th08) decompilations provided shared types,
  naming and the LZSS implementation; see upstream README history.
- H700 port changes: this repository (`h700-port` branch), CC0 1.0 Universal.
