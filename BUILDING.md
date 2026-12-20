# Building the H700 aarch64 port

This describes the exact build used for `th07.aarch64` in release 2.3 (`english`
branch, tag `v2.3`; based on the hardware-validated `h700-port` release 1.0, tag `v1.0`).
The source archive is generated with `git archive` from the release tag and contains no
game data, generated build products or generated `english/` translation tree.

## Upstream base and port changes

- Upstream: <https://github.com/some100/th07>, branch `portable`, base commit
  `13fca73f728f8c9dfa8cb86786d267ba326324e3`.
- Upstream was re-checked on 2026-12-19: `portable` had no newer commits; `main` is the
  decompilation branch and `reallyportable` is the SDL3 / high-refresh branch. The
  genuinely portable-relevant cleanup fix `7f16bd4` (`fix free/delete mismatches`) was
  backported and adapted; SDL3-specific features were not imported.
- See [README.md](README.md) for the complete list of H700 changes (GLES3 letterboxing,
  Noto fallback, exit hotkeys, Back mapping, build fixes, GL init cleanup, backported
  `delete`/audio teardown fixes).

## Dependencies

The CMake build requires:

| Dependency | Requirement | Release build tested |
|---|---|---|
| CMake | ≥ 3.20 | 3.22.1 (Ubuntu 22.04) |
| C++ compiler | C++17 | GCC 11.4.0 (`aarch64-linux-gnu-g++` cross, native `g++` for smoke tests) |
| pkg-config | any | 0.29.2 |
| SDL2 | ≥ 2.0.16 (`SDL_SoftStretchLinear`) | 2.0.20 dev headers; runtime 2.28.5 on NextUI, 2.30.9 in the muOS stack |
| SDL2_ttf | ≥ 2.0.18 (`TTF_SetFontSize`) | 2.0.18 dev headers; runtime 2.22.0 in the bundled stack |
| SDL2_image | supported by the link API | 2.0.5 dev headers; runtime 2.8.2 in the bundled stack |
| OpenGL ES | 3.0+ headers and `libGLESv2` (`glesv2.pc`) | Mesa glesv2.pc 3.2; Mali GLES 3.2 on device |

The build uses pkg-config for GLES (`pkg_check_modules(GLES REQUIRED IMPORTED_TARGET
glesv2)`), because CMake 3.22 (Ubuntu 22.04) does not implement
`find_package(OpenGL COMPONENTS GLES3)`.

`SDL_ResetKeyboard` was added in SDL 2.24, so `src/Controller.cpp` guards that call with
`SDL_VERSION_ATLEAST(2, 24, 0)` and builds cleanly against the 2.0.20 headers shipped by
Ubuntu 22.04. It is only invoked once at startup before the event loop; the older-SDL
fallback is a no-op because the keyboard state is already clear.

Ninja is optional but was used for the release build. A little-endian target is
required. `msgothic.ttc` is optional at runtime: `NotoSansJP-Regular.ttf` (included in
the release packages) is the fallback font.

## Cross-build on Ubuntu 22.04 (release build)

The release binary was cross-compiled inside an Ubuntu 22.04.5 `aarch64` multiarch WSL
environment (`h700-build`, GCC 11.4.0). Ubuntu 22.04 is important: it keeps the maximum
required symbol version at `GLIBC_2.34`. Do not use Ubuntu 24.04 for a release binary;
its toolchain raises the floor to `GLIBC_2.38`.

Enable arm64 packages (Ubuntu ports) and install the cross toolchain and arm64
development packages:

```sh
dpkg --add-architecture arm64
# Ensure arm64 ports entries exist for jammy main/updates/security, e.g.:
#   deb [arch=arm64] http://ports.ubuntu.com/ubuntu-ports jammy main restricted universe multiverse
#   deb [arch=arm64] http://ports.ubuntu.com/ubuntu-ports jammy-updates main restricted universe multiverse
#   deb [arch=arm64] http://ports.ubuntu.com/ubuntu-ports jammy-security main restricted universe multiverse
apt-get update
apt-get install -y --no-install-recommends \
  cmake ninja-build pkg-config ca-certificates \
  g++-aarch64-linux-gnu binutils-aarch64-linux-gnu \
  libsdl2-dev:arm64 libsdl2-image-dev:arm64 libsdl2-ttf-dev:arm64 libgles-dev:arm64
```

`cmake/linux-aarch64-toolchain.cmake` configures the cross compiler and points
`PKG_CONFIG_LIBDIR` at `/usr/lib/aarch64-linux-gnu/pkgconfig:/usr/share/pkgconfig`, so
the host `pkg-config` binary finds the arm64 `.pc` files instead of x86_64 libraries.
The CMake project also adds the parent of SDL2's include directory
(`/usr/include/SDL2` → `/usr/include`) so the source's `<SDL2/...>` includes resolve
with custom prefixes.

Configure and build from the repository root:

```sh
cmake -S . -B build-aarch64 -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE=cmake/linux-aarch64-toolchain.cmake
cmake --build build-aarch64 -j"$(nproc)"
```

The result is `build-aarch64/th07`. The release packages rename this binary to
`th07/th07.aarch64` (unchanged, not stripped):

- ELF64 AArch64 PIE, 3,095,488 bytes
- SHA-256 `edcb632bde54961bbd71ed4453ecf07c859dd46ec424ab3f0dafc59e823dfb80`
- max `GLIBC_2.34` (3,084,112 bytes / `c1d3755a...` was the Japanese 1.0 binary;
  3,095,488 bytes / `e62347d0...` was the 2.0 English binary; 3,091,224 bytes /
  `181eabe6...` was the 2.1 English binary; 3,107,928 bytes / `ad03fb8c...` was the
  2.2 English binary)
- `NEEDED`: `libSDL2_ttf-2.0.so.0`, `libSDL2_image-2.0.so.0`, `libSDL2-2.0.so.0`,
  `libGLESv2.so.2`, `libm.so.6`, `libc.so.6` (and the AArch64 ELF interpreter);
  libstdc++ and libgcc are linked statically via `-static-libstdc++ -static-libgcc`.

Verify the binary:

```sh
file build-aarch64/th07
aarch64-linux-gnu-readelf -d build-aarch64/th07 | grep NEEDED
aarch64-linux-gnu-objdump -T build-aarch64/th07 | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -1
# expected last line: GLIBC_2.34
sha256sum build-aarch64/th07
```

From the workspace root, `tools/build_th07_aarch64.sh` wraps the same Ubuntu 22.04
cross-build for Docker
(`docker run --rm --mount "type=bind,source=$PWD,target=/src" -w /src ubuntu:22.04 bash /src/tools/build_th07_aarch64.sh`,
output `th07-h700-port/build-aarch64/th07`). The 2026-12-19 release binaries were built
with the equivalent commands inside the WSL Ubuntu 22.04 distro `h700-build`.

## Native build and smoke tests

A native build is useful for data/font/GL checks without a device:

```sh
cmake -S . -B build-native -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build-native -j"$(nproc)"
```

The PBG4 archive loader resolves relative external paths against `SDL_GetBasePath()`
(the executable's directory), not the current working directory. For tests, copy
`build-native/th07` into a run directory containing `NotoSansJP-Regular.ttf` and
symlinks/copies of `th07.dat` and `thbgm.dat`.

Useful checks (all were run during the 1.0 bring-up):

- **Missing-data / GL init failure path:** `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy ./th07`
  writes `th07.cfg` and `log.txt`, reports the window/GL failure and exits 0 without
  crashing. `SDL_VIDEODRIVER=offscreen SDL_GL_DRIVER=invalid` likewise reaches the
  `GlesGraphics::Init` failure path and returns cleanly through `GameInit` teardown.
- **Software-GLES full run (Xvfb):**
  `SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a -s "-screen 0 640x480x24" ./th07`
  loads `th07.dat`, `thbgm.fmt`, the Noto fallback, the GLES3 shaders and the title
  screen; SIGTERM exits cleanly and writes `th07.cfg`/`log.txt`.
- **Letterboxing:** running the native binary against Xvfb screens of 720×480 and
  720×720 with `SDL_WINDOW_FULLSCREEN_DESKTOP` produces a 640×480 centered image with
  40 px black pillarbox bars at 720×480 and a 720×540 scaled image with 90 px black
  letterbox bars at 720×720. The bar pixels are exactly `RGB(0,0,0)`.
- **Device smoke test:** see Hardware validation below.

## Audio loop metadata

TH07 does not use `.pos` files. Track loop metadata is `bgm/thbgm.fmt` inside the user's
`th07.dat` (`name[16] startOffset preloadAllocSize introLength totalLength WAVEFORMATEX`
per record; 20 records). `SoundPlayer` loads it with `LoadFmt("bgm/thbgm.fmt")` from the
archive and plays each track from the start through `totalLength`, then repeats from
`introLength`. Keep `th07.dat` intact: if tracks loop the whole file, first check that
`bgm/thbgm.fmt` is present and that `th07.dat` matches the Japanese v1.00b data. The
TH06 `.pos` archive-lookup fix is not needed for TH07.

## English translation tree (2.3)

The English build adds an optional `english/` override directory; see
[ENGLISH.md](ENGLISH.md). Generate it from the user's own `th07.dat` and a THPatch
`lang_en` snapshot (`th07/`, `stringdefs.js`, `themes.js`) with:

```sh
python3 tools/th07_english.py \
  --game-dir "/path/to/Touhou 7 - Perfect Cherry Blossom" \
  --patch-dir "/path/to/th07-lang-en-snapshot" \
  --out "/path/to/th07/english"
```

The generator is pure Python 3 (standard library only) and includes a PBG4/LZSS reader
(`tools/th07_pbg4.py`) so it does not require Touhou Toolkit. The generated tree is
git-ignored and shipped pre-generated in clean release packages with
`ENGLISH.md`, `licenses/TH07-English-NOTICE.txt` and
`licenses/TH07-English-CC-BY-SA-4.0.txt`. If `english/` is absent the binary behaves as
the Japanese 1.0 build. Translated ANM textures are alpha-blended over the embedded
original (preserving selection-screen characters/background art; original Japanese
text remains overlapped), and `TextHelper` renders Noto at 26 px (one size smaller than
28 px) while scaling the full painted glyph box into the 17-row text slot, so menu text
is neither cut off vertically nor too wide for the original boxes. Dialogue lines are
drawn through `AnmManager::DrawDialogueText` with a 0.72 horizontal compression (a
wider 2x source buffer mapped into the 512 px texture row), so the longest translated
lines fit the 320 px dialogue sprite without changing their 26 px height or left edge.
Result-screen and replay-save names use 12-byte buffers with bounded `snprintf` copies
to avoid the fortified-`strcpy` buffer overflow that crashed replay saving in 2.1. The
build runs no network access and fetches no translation at runtime.

## Runtime libraries and NextUI/muOS packaging

Clean release packages contain the binary, launcher, `th07.ini`, Noto font,
`BUILDING.md`, `ENGLISH.md`, the pre-generated `english/` tree, package
README/metadata, `screenshot.jpg`, licence texts and `th07/libs.aarch64/`, with **no
game data**.

The clean packages differ only in SDL2:

| Package | SDL2 | Bundled libraries in `th07/libs.aarch64/` |
|---|---|---|
| `th07-nextui.zip` | NextUI/BaseOS's own mali SDL2 2.28.5 (do **not** bundle SDL2) | `libSDL2_image-2.0.so.0`, `libSDL2_ttf-2.0.so.0`, `libfreetype.so.6`, `libpng16.so.16`, `libz.so.1`, `libbrotlidec.so.1`, `libbrotlicommon.so.1` |
| `th07-muos.zip` | bundled KMSDRM/Wayland SDL2 stack | the same libraries plus `libSDL2-2.0.so.0` (SDL2 2.30.9) |

The bundled image/ttf/freetype stack is the clean SDL2 stack assembled for the H700
port (SDL2_image 2.8.2 PNG/JPG-only, SDL2_ttf 2.22.0 without HarfBuzz, system FreeType,
libpng, zlib, Brotli). It is ABI-compatible with NextUI's SDL2 2.28.5 and with the
bundled SDL2 2.30.9. Do not add `libSDL2-2.0.so.0` to the NextUI package's
`libs.aarch64/`: the KMSDRM/Wayland SDL2 cannot create a window under NextUI's `mali`
driver.

`Touhou 7.sh` sets `LD_LIBRARY_PATH="$GAMEDIR/libs.${DEVICE_ARCH}:$LD_LIBRARY_PATH"`,
checks for `th07.dat` and `thbgm.dat`, checks for a Japanese font, exports the
controller mapping and starts gptokeyb2 with `th07.ini`. On NextUI the Ports launcher
also appends its own system/pak library directories. The script's control-folder search
includes NextUI's H700 path (`/mnt/SDCARD/Emus/h700/PORTS.pak/PortMaster`) as well as
standard PortMaster paths.

`th07.ini` maps `start = "esc"`, `back = "esc"` and `guide = "f12"`, with gptokeyb2's
force-kill hotkey moved to L3. Back/Select therefore pauses via Escape and does not
trigger TH07's Home-key snapshot BMP creation. Menu (Guide)+Start sends F12+Esc, which
the game's main loop treats as a clean exit; native SDL Guide+Start or Back+Start is
also recognized when SDL sees the controller directly.

### Clean vs internal test packages

- **Clean** (`th07-nextui.zip`, `th07-muos.zip`): publishable; no `th07.dat`,
  `thbgm.dat` or `msgothic.ttc`. The user supplies their own v1.00b `th07.dat` and
  `thbgm.dat`.
- **Internal test** (`th07-nextui-test.zip`, `th07-muos-test.zip`): include the
  copyrighted `th07.dat` and `thbgm.dat` for local device testing. Keep local; do not
  redistribute or publish.

On NextUI/BaseOS, the launcher looks for game folders under
`Roms/Ports (PORTS)/.ports/<port>/` and copies `.ports/*.sh` into
`Roms/Ports (PORTS)/` when starting a port. `port.json` and `screenshot.jpg` are
included both at the package root and inside `th07/` so NextUI's artwork scan can find
`port.json` in the game folder and generate `.media/Touhou 7.png`.

## Hardware validation

Release 1.0 (`h700-port`, Japanese) was tested on an Anbernic RG35XX H (Allwinner H700, 4× Cortex-A53 up to 1.5 GHz, Mali-G31 MP2, 1 GB LPDDR4, 640×480) running
BaseOS/NextUI 1.6.0 (glibc 2.35) with the clean NextUI layout, launched from the NextUI
Ports menu through `PORTS.pak/launch.sh`:

- `log.txt` confirms `DirectSound は正常に初期化されました` (audio initialized) and
  `有効なパッドを発見しました` (valid pad found).
- Title screen, difficulty/character/shot selection and Stage 1 rendered with the Noto
  fallback at ~59 fps; game process had `/dev/snd/pcmC0D0p`, `/dev/mali0`, `/dev/fb0`,
  `th07.dat`, `thbgm.dat` and `NotoSansJP-Regular.ttf` open.
- User gameplay testing confirmed controls, audio and gameplay work on the device.
- After clean exit, `th07.cfg` and `score.dat` were written and the `log.txt` flush was
  complete (`scene 1 -> -1`, `Stg.PlayTimeAll = 15802` frames in the test run).
- `snapshot/` remained empty after pressing Back/Select during gameplay; no snapshot
  BMPs were generated.
- The muOS/Knulli clean/test packages use the bundled SDL2 stack and were not
  device-tested in this workspace.
- Release 2.2 (`english`) fixes the two issues reported from 2.1 device testing:
  text width spill (Noto is rendered one size smaller, 26 px, while preserving the 2.1
  vertical glyph-box fit) and the replay-save crash (result-screen/replay names use
  12-byte buffers and bounded `snprintf` copies instead of overflowing an 8-byte
  `replayName`). The 2.1 fixes remain: selection-menu characters are restored via
  alpha-overlay rendering and dialogue glyphs are no longer vertically clipped.
  Native Xvfb/Mesa GLES checks of 2.2 confirmed narrower selection/difficulty text
  and the full die -> decline continue -> result -> save-replay flow, saving
  `replay/th7_01.rpy` without aborting; device testing of 2.2 then found dialogue
  lines still exceeded the 320 px text box, fixed in 2.3.
- Release 2.3 (`english`) fixes the dialogue-width issue reported from 2.2 device
  testing: `AnmManager::DrawDialogueText` compresses dialogue glyphs horizontally by
  0.72 into the 320 px dialogue sprite while keeping the 26 px Noto height, full
  17-row vertical fit and original left edge; menu/UI text keeps the 2.2 rendering.
  Native Xvfb/Mesa GLES checks of 2.3 (audio-isolated) displayed the longest
  71-character translated line fully inside the box; **2.3 device validation is
  pending**.

## Source archive and provenance

The release source archive (`th07-2.3-source.tar.gz`) is `git archive` of the `v2.3`
tag on branch `english`. It contains the full source, build system, translation
generator, Noto font and licence but no game data or generated `english/` tree. The
exact tag/source commit and hashes are recorded in `licenses/SOURCE.txt`, `VERSION`,
and `SHA256SUMS.txt` in the release folder. The Japanese 1.0 release remains in
`releases/th07-1.0/` from tag `v1.0` (`h700-port`).
