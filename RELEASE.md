# TH07 H700 release notes (2.3 English)

Current release: **2.3 English** — workspace folder `releases/th07-2.3/`.
- Repository: branch `english`; annotated tag `v2.3`
  (`11c70e933b67af78ca4873d170fb6030c9dbfd65`, commit
  `812f415f2309320b41b4455095f2af9cefea41bd`); upstream `some100/th07`
  `portable` base `13fca73f728f8c9dfa8cb86786d267ba326324e3`.
- Earlier releases: `releases/th07-2.0/`, `2.1/`, `2.2/` (English) and
  `releases/th07-1.0/` (Japanese 1.0 baseline, tag `v1.0` on `h700-port`).
- Source archive: `th07-2.3-source.tar.gz` from tag `v2.3` (no game data or
  generated `english/` tree).
- Release binary: `th07.aarch64`, 3,095,488 bytes, ELF64 AArch64 PIE, max
  `GLIBC_2.34`, SHA-256
  `edcb632bde54961bbd71ed4453ecf07c859dd46ec424ab3f0dafc59e823dfb80`.

## In the release folder
- Clean, publishable packages: `th07-nextui.zip` (NextUI/BaseOS; no bundled
  SDL2) and `th07-muos.zip` (muOS/Knulli; bundled SDL2 stack).
- `th07-2.3-source.tar.gz`, `README.md`, `VERSION`, `screenshot.jpg`,
  `SHA256SUMS.txt`.
- Internal test packages are local-only and are not included in the release
  folder.

## Changelog
- **2.3:** Fixed long translated dialogue lines exceeding the 320 px dialogue
  sprite by adding `AnmManager::DrawDialogueText` with 0.72 horizontal
  compression while keeping 26 px Noto height, full 17-row vertical fit and the
  original left edge (non-dialogue UI keeps 2.2 rendering).
- **2.2:** Noto rendered at 26 px for narrower menu text; fixed replay-save
  buffer overflow by widening replay-name buffers to 12 bytes and using bounded
  `snprintf` copies in `ResultScreen`/`ReplayManager::SaveReplay`.
- **2.1:** Restored selection-screen characters/art with alpha-overlay rendering
  of translated ANM textures; fixed vertically clipped text by scaling the full
  painted glyph box into the 17-row slot.
- **2.0:** Added optional native THPatch `lang_en` English translation layer
  (no thcrap runtime): dialogue `msg1`..`msg8`, nine endings, Music Room
  comments, 141 enemy spell names, UI/menu/result strings, translated images,
  score/replay-compatible display-time spell names, and the later English text
  fixes listed above. English is active by default; delete/rename `english/`
  for Japanese.
- Known limits: 2.3 device validation is pending in this workspace; muOS/Knulli
  is not device-validated; text uses Noto 26 px with 0.72 dialogue compression
  and image overlays retain original artwork/Japanese text underneath;
  MIDI/16-bit-mode/big-endian support limits.

## User setup and documentation
See [README.md](README.md) for what to bring and NextUI/BaseOS/muOS/Knulli setup.
Build and toolchain details: [BUILDING.md](BUILDING.md); translation generator:
[ENGLISH.md](ENGLISH.md); validation history and limitations:
[PROGRESS.md](PROGRESS.md).
