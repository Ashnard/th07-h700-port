# TH07 H700 port — release documentation, requirements and steps

This repository is the H700 port of **Touhou 7: Perfect Cherry Blossom**
v1.00b (CC0 1.0), based on `some100/th07` `portable` commit
`13fca73f728f8c9dfa8cb86786d267ba326324e3` with an optional native THPatch
`lang_en` English translation layer.

- **Current release:** 2.3 English in the workspace release folder
  `releases/th07-2.3/` (release notes and package hashes:
  `releases/th07-2.3/README.md`, `SHA256SUMS.txt`).
- **Port branch/tag:** `english`; annotated tag `v2.3` (`11c70e9`, commit
  `812f415f2309320b41b4455095f2af9cefea41bd`). Earlier English releases
  `th07-2.0`, `th07-2.1` and `th07-2.2` remain in `releases/` unchanged; the
  hardware-validated Japanese 1.0 release is `releases/th07-1.0/` (`h700-port`
  tag `v1.0`).
- **Source archive:** `th07-2.3-source.tar.gz` — `git archive` of tag `v2.3`
  (105 tar entries including directories; no game data and no generated
  `english/` tree).
- **Release binary:** `th07.aarch64`, 3,095,488 bytes, ELF64 AArch64 PIE, max
  `GLIBC_2.34`, SHA-256
  `edcb632bde54961bbd71ed4453ecf07c859dd46ec424ab3f0dafc59e823dfb80`.
- Related docs: [README.md](README.md) (H700 changes, release status,
  controls), [BUILDING.md](BUILDING.md) (exact build/toolchain details),
  [ENGLISH.md](ENGLISH.md) (translation layer/generator), and
  [PROGRESS.md](PROGRESS.md) (validation history and status).

## 1. Player requirements

- Anbernic H700 handheld (Allwinner H700, Mali-G31 MP2, 640×480; e.g. RG35XX H).
- **NextUI / BaseOS:** clean `th07-nextui.zip`. It intentionally does **not**
  bundle `libSDL2-2.0.so.0`; NextUI supplies its own SDL2 2.28.5 (`mali`
  driver). Bundled support libraries: SDL2_image, SDL2_ttf, FreeType, libpng,
  zlib, Brotli.
- **muOS / Knulli:** clean `th07-muos.zip`, bundling the clean KMSDRM/Wayland
  SDL2 2.30.9 stack plus the same support libraries. The muOS/Knulli package is
  **not device-validated**.
- **Original Japanese v1.00b data (not distributed):** copy `th07.dat` and
  `thbgm.dat` into the `th07/` game folder. Do **not** copy `th07.exe` (the
  port uses hardcoded v1.00b checksum values for replays/scores). Clean
  packages contain **no game data, BGM or MS Gothic**.
- **English translation:** clean packages include the pre-generated `english/`
  override tree from THPatch `lang_en` (CC BY-SA 4.0); no thcrap runtime is
  needed. Keep `english/` for English; delete or rename `th07/english/` for
  Japanese (no rebuild needed). Saved score/replay `Catk` names remain
  decrypted Japanese; English names are applied at display time by spell ID.
- **Fonts:** bundled `NotoSansJP-Regular.ttf` (SIL OFL 1.1). An optional
  `msgothic.ttc` placed in the game folder takes priority for the Japanese
  path. No Fontconfig runtime library is required.
- **Translation/image notes:** translated ANM image overrides are alpha-blended
  over the embedded originals so selection-screen characters and background
  art remain visible; the original Japanese text remains underneath the English
  overlay by design. Keep `licenses/TH07-English-NOTICE.txt` and
  `licenses/TH07-English-CC-BY-SA-4.0.txt` when redistributing.
- **Internal test packages:** `th07-nextui-test.zip` and `th07-muos-test.zip`
  include copyrighted `th07.dat`/`thbgm.dat` for local device tests only.
  **Never publish, share or redistribute them.**

## 2. Install and update steps

Clean package layout: package-root `README.md`, `Touhou 7.sh`, `port.json`,
`gameinfo.xml`, `screenshot.jpg`; `th07/` contains `th07.aarch64`, `th07.ini`,
`NotoSansJP-Regular.ttf`, `BUILDING.md`, `ENGLISH.md`, `english/`, `licenses/`
and `libs.aarch64/`. `README.md`, `port.json`, `gameinfo.xml` and
`screenshot.jpg` are duplicated inside `th07/` so NextUI's `.ports/` artwork
scan finds them.

### NextUI / BaseOS

1. Extract `Touhou 7.sh` and the `th07/` folder into
   `Roms/Ports (PORTS)/.ports/` (giving `.ports/Touhou 7.sh` and
   `.ports/th07/`).
2. Copy `Touhou 7.sh` to `Roms/Ports (PORTS)/Touhou 7.sh`; NextUI scans that
   folder for Port entries and refreshes the copy from `.ports/` when starting.
3. Copy your own Japanese v1.00b `th07.dat` and `thbgm.dat` into
   `.ports/th07/`. Do not copy `th07.exe`.
4. Launch **Touhou 7** from the Ports menu. Keep `english/` for English or
   delete/rename it for Japanese.

### muOS / Knulli

1. Copy `Touhou 7.sh` to `/roms/ports/`.
2. Copy `th07/` to `/roms/ports/th07/` (contents into `/roms/ports/th07/`).
3. Copy `th07.dat` and `thbgm.dat` into `/roms/ports/th07/`.
4. Launch **Touhou 7** from the Ports menu.

### Updating without losing user data

Copy the new clean package's `Touhou 7.sh` (to `.ports/` and the root NextUI
Ports folder) and `th07/` files over the existing install **without deleting**
the game folder. Preserve `th07.cfg`, `score.dat`, `replay/`, `snapshot/` (if
present), logs, `thbgm.dat`, `th07.dat`, optional `fonts`/`msgothic.ttc` and any
custom files. Do not disturb other ports or `.media/Touhou 7.png`. Automated
device transfers must only copy/verify hashes; do **not** launch the transferred
build for self-validation.

### Controls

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

## 3. Build requirements and steps

### Requirements

- **Ubuntu 22.04** cross-build environment (WSL distro `h700-build` in this
  workspace or Ubuntu 22.04 Docker). Do not use Ubuntu 24.04 for release builds:
  it raises the glibc floor to `GLIBC_2.38`; release binaries must stay at
  `GLIBC_2.34`.
- Packages: `ca-certificates build-essential cmake ninja-build pkg-config file`,
  `g++-aarch64-linux-gnu binutils-aarch64-linux-gnu`, arm64 multiarch
  `libsdl2-dev:arm64 libsdl2-image-dev:arm64 libsdl2-ttf-dev:arm64
  libgles-dev:arm64`.
- CMake/Ninja with `cmake/linux-aarch64-toolchain.cmake`;
  `PKG_CONFIG_LIBDIR=/usr/lib/aarch64-linux-gnu/pkgconfig:/usr/share/pkgconfig`.
  The C++ runtime is linked statically (`-static-libstdc++ -static-libgcc`).
  See [BUILDING.md](BUILDING.md) for full details and expected `NEEDED` libs.
- For native smoke tests: host CMake + SDL2/SDL2_image/SDL2_ttf/FreeType/GLES
  dev packages, Xvfb, ImageMagick, xdotool, Mesa software GLES, and the
  audio-isolation setup below.

### Cross-build

From the workspace root in Ubuntu 22.04 (Docker or native WSL):

```sh
bash tools/build_th07_aarch64.sh
# Output: th07-h700-port/build-aarch64/th07 (packaged as th07/th07.aarch64).
# When host SDL2/GLES pkg-config packages exist, the wrapper also builds the
# native smoke binary at th07-h700-port/build-native/th07.
```

Equivalent manual command from the repo root (see `BUILDING.md`):

```sh
cmake -S . -B build-aarch64 -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE=cmake/linux-aarch64-toolchain.cmake
cmake --build build-aarch64 -j"$(nproc)"
```

Verify the release binary:

```sh
file build-aarch64/th07
aarch64-linux-gnu-readelf -d build-aarch64/th07 | grep -E 'NEEDED|RPATH|RUNPATH'
aarch64-linux-gnu-objdump -T build-aarch64/th07 | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -1
# expected: GLIBC_2.34
sha256sum build-aarch64/th07
# expected: edcb632bde54961bbd71ed4453ecf07c859dd46ec424ab3f0dafc59e823dfb80
```

### Generate the English override tree (offline)

```sh
python3 tools/th07_english.py \
  --game-dir "/path/to/Touhou 7 - Perfect Cherry Blossom" \
  --patch-dir "/path/to/thcrap/lang_en-snapshot" \
  --out "/path/to/th07/english"
```

`--patch-dir` is a snapshot of `thpatch/lang_en` containing `th07/`,
`stringdefs.js` and `themes.js`. The 2.3 release uses the 2026-12-19 snapshot
(52 files); generated files are unchanged from the 2.0 build. The generator
extracts `msg1.dat`..`msg8.dat` and nine `end*.end` files from `th07.dat`
(built-in PBG4/LZSS reader), applies THPatch `.jdiff` patches, builds
`data/musiccmt.txt`, converts 141 spell names to `spells.dat` and UI/bomb/
menu/result strings to `ui.dat`, and copies the translated image overrides
(51 generated files total). Three bomb names absent from `stringdefs.js` at
generation time were added manually (see [ENGLISH.md](ENGLISH.md)). The
generated tree is git-ignored and excluded from the source archive; clean
packages ship a pre-generated copy with CC BY-SA 4.0 notices.

### Native build and smoke test (audio-isolated)

```sh
cmake -S . -B build-native -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build-native -j"$(nproc)"
# Output: build-native/th07
```

Run from a writable directory containing symlinks/copies of `th07.dat`,
`thbgm.dat`, `NotoSansJP-Regular.ttf` (and optional `english/`). **Never
produce host audio in tests.** Use Xvfb + WSL audio isolation:

```sh
mkdir -p /tmp/noaudio
cat > /tmp/alsa-null.conf <<'EOF'
pcm.!default { type null }
ctl.!default { type null }
EOF
unshare -m bash -c '
  mount --bind /tmp/noaudio /mnt/wslg
  export PULSE_SERVER=unix:/tmp/noaudio/pulse
  export XDG_RUNTIME_DIR=/tmp/noaudio
  export ALSA_CONFIG_PATH=/tmp/alsa-null.conf
  export SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=x11 DISPLAY=:97
  export LIBGL_ALWAYS_SOFTWARE=1
  Xvfb :97 -screen 0 640x480x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &
  sleep 1
  ./th07 >stdout.txt 2>stderr.txt &
  sleep 20
  # capture/stop as needed; kill game and Xvfb when done
'
```

Checks: English title/menus/options/Music Room/Stage 1/dialogue, long dialogue
line fit (2.3 0.72 compression), replay-save flow where applicable; Japanese
fallback with `english/` absent; no crash; clean exit. Do not launch the
transferred device build for automated validation; the user performs device
testing.

## 4. Release assembly, verification and device transfer

Create `releases/th07-<version>/` containing:

- Clean publishable packages: `th07-nextui.zip`, `th07-muos.zip`.
  - NextUI: no `th07/libs.aarch64/libSDL2-2.0.so.0`; muOS: bundled SDL2 stack;
    both include the clean SDL2_image/SDL2_ttf/FreeType/libpng/zlib/Brotli
    libraries.
  - No `th07.dat`, `thbgm.dat` or MS Gothic. Include `th07.aarch64`,
    `Touhou 7.sh`, `th07.ini`, `NotoSansJP-Regular.ttf`, `BUILDING.md`,
    `ENGLISH.md`, `english/` (51 files + `README.txt`), `licenses/` (LICENSE,
    NotoSansJP-OFL, TH07-English notice + CC BY-SA 4.0, SOURCE, library
    notices), metadata/README/screenshot at root and inside `th07/`, and the
    bundled libraries.
- Local-only test packages: `th07-nextui-test.zip`, `th07-muos-test.zip` with
  game `th07.dat`, WAV `thbgm.dat`, English tree, Noto and libraries; explicit
  `DO NOT REDISTRIBUTE` warnings. Keep them **outside** `releases/` (outside the
  release/upload tree); never publish or put them in a release folder.
- `th07-<version>-source.tar.gz`: `git archive` of the release tag, no game
  data, generated `english/` tree or build products.
- `README.md`, `VERSION`, `screenshot.jpg` (640×480), `SHA256SUMS.txt`.

Verification checklist:
- [ ] All four zips carry the same `th07/th07.aarch64` matching size/SHA-256;
      ELF64 AArch64 PIE; max `GLIBC_2.34`; no Fontconfig dependency.
- [ ] Clean packages contain no game data/MS Gothic; test packages include
      exact data/BGM hashes; NextUI has no bundled SDL2; muOS includes it.
- [ ] Exact 51-file English tree + `README.txt` in every package; source archive
      has no generated `english/`.
- [ ] Licences/attribution notices, `SOURCE.txt` tag/commit, metadata
      (`port.json`, `gameinfo.xml`) and README warnings are valid; `VERSION`,
      640×480 screenshot and `SHA256SUMS.txt` are valid.
- [ ] Release folder contains no `*-test.zip` local-only packages and no
      original game data/BGM/MS Gothic; test packages live outside `releases/`.
- [ ] Earlier release folders (`th07-1.0`, `2.0`, `2.1`, `2.2`) remain
      untouched and match their own `SHA256SUMS.txt`.
- [ ] Repo working tree clean at expected commit; tag `v2.3` and refreshed
      `git-bundles/th07-h700-port.bundle` contain the release.

Device transfer (NextUI/BaseOS via ADB, no launching):
1. Confirm device connected (`adb devices`) and no game process running.
2. Snapshot hashes of `.ports/th07/`, other ports and `.media/Touhou 7.png`.
3. Push `Touhou 7.sh` to `.ports/Touhou 7.sh` and the root NextUI Ports folder,
   and push clean `th07/` files over `.ports/th07/` without deleting user
   files; `chmod 755` binary, libraries and launcher.
4. Verify every new clean package file matches its hash, all preserved user
   files (`th07.cfg`, `score.dat`, `replay/`, logs, data, etc.) are unchanged,
   other ports/media are untouched, and no process was started. Never launch.
5. After user device testing, update [PROGRESS.md](PROGRESS.md) and release
   documentation with the result. If fixes are needed, create a new version
   folder/tag; keep prior release folders unchanged. Docs-only updates sync
   only changed files while preserving user data.
