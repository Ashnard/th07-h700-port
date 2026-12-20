# TH07 H700 port — progress and validation status

## Current status

- **Current release:** 2.3 English in workspace `releases/th07-2.3/`.
  Earlier English releases `releases/th07-2.0/`, `th07-2.1/`, `th07-2.2/` and
  the Japanese baseline `releases/th07-1.0/` remain unchanged.
- **Repository:** branch `english`; annotated tag `v2.3`
  (`9b97133959e9002762b2cb54be4dd8512d68d7b1`, commit
  `6e286ed4ad401dd7efe2040c42c476de0e94e727`); upstream `some100/th07`
  `portable` base commit `13fca73f728f8c9dfa8cb86786d267ba326324e3`. The frozen
  Japanese 1.0 baseline is tag `v1.0` on `h700-port`.
- **Source archive:** `th07-2.3-source.tar.gz` from tag `v2.3` (105 tar entries
  including directories; no game data or generated `english/` tree).
- **Binary:** `th07.aarch64`, 3,095,488 bytes, ELF64 AArch64 PIE, max
  `GLIBC_2.34`, SHA-256
  `edcb632bde54961bbd71ed4453ecf07c859dd46ec424ab3f0dafc59e823dfb80`.
- **Device validation:** Japanese 1.0 was hardware-validated on an RG35XX H
  under BaseOS/NextUI 1.6.0 (~59 fps, Noto text, audio, pad input, pause, clean
  exit, no snapshot BMPs). Device testing of 2.0/2.1/2.2 drove the fixes
  retained in 2.3. **Device validation of 2.3 is pending** in this workspace;
  the muOS/Knulli package is **not device-validated**.

## Implemented features (2.0 through 2.3)

- Native H700 aarch64 SDL2/OpenGL ES 3 port with `glBlitFramebuffer`/tagged-quad
  640×480 presentation, 4:3 letterboxing, clean exit/config save, controller
  defaults (`th07.ini`), static libstdc++/libgcc and Ubuntu 22.04/GLIBC_2.34
  floor.
- Optional native English translation layer with no thcrap runtime:
  `english/` overrides dialogue `msg1.dat`..`msg8.dat`, nine `end*.end` endings,
  Music Room comments, `spells.dat` (141 enemy spell names), `ui.dat` (menus,
  options, key config, bombs, stats/result labels), and 51 generated files of
  translated images/tables. Removing `english/` restores Japanese 1.0 behavior.
- Score/replay compatibility: saved `Catk` names stay decrypted Japanese;
  English names/owners are applied at display time by spell ID.
- 2.1 fixes: translated ANM textures alpha-blend over embedded originals so
  selection-screen characters/background art stay visible; complete painted
  glyph bounding box (including outline) fits the 17-row slot so text is not
  clipped vertically.
- 2.2 fixes: Noto at 26 px (instead of 28 px) for narrower menu text while
  retaining the 2.1 glyph-box fit; result/replay name buffers widened to 12
  bytes with bounded `snprintf` copies in `ResultScreen` and
  `ReplayManager::SaveReplay`, fixing the replay-save overflow.
- 2.3 fix: dialogue lines draw through `AnmManager::DrawDialogueText` with 0.72
  horizontal compression (`TextHelper::RenderTextToTextureBold`, wider 2x source
  buffer mapped into the 512 px texture row) so long translated lines fit the
  320 px dialogue box while keeping 26 px height, full vertical fit and the
  original left edge; non-dialogue UI keeps 2.2 rendering.

## Validation history

| Release | Status | Notes |
|---|---|---|
| `th07-1.0` | Japanese baseline; hardware-validated | RG35XX H / BaseOS/NextUI 1.6.0 (~59 fps, audio, input, pause, clean exit). |
| `th07-2.0` | Superseded | Device testing found missing selection-screen characters and vertically clipped dialogue text (fixed in 2.1). |
| `th07-2.1` | Superseded | Device testing found horizontal text width spill and replay-save buffer overflow crash (fixed in 2.2). |
| `th07-2.2` | Superseded | Device testing found dialogue lines still exceeded the 320 px box (fixed in 2.3); native checks confirmed narrower menu text and replay-save flow (`replay/th7_01.rpy`). |
| `th07-2.3` | Current English release; **device validation pending** | Native audio-isolated Xvfb/Mesa checks confirmed the longest 71-character translated dialogue line fits the 320 px box with 0.72 compression and the 2.2 replay-save flow still writes `replay/th7_01.rpy`. |

## Known limitations / backlog

- **2.3 device validation is pending**; test dialogue width/full glyph fit,
  menus/options/Music Room, selection screens, replay save after declining
  continue, audio, pause/hotkey clean exit, and preservation of `th07.cfg`/
  `score.dat`/`replay/`/logs.
- muOS/Knulli package has not been device-validated.
- Text uses bundled Noto at 26 px; long English stats/result labels may still be
  tight or slightly misaligned compared with the original Aroania font.
- Dialogue glyphs are horizontally compressed to 0.72x to fit the 320 px box;
  on translated image overlays the original Japanese text/artwork remains
  visible underneath the English overlay by design.
- Optional custom boss-title sprites (`ti_bossname.png`/`ti_bosstitle.png`) are
  carried in `english/` but not wired into `text.anm`; boss names/titles remain
  translated in dialogue.
- MIDI output is a stub; 16-bit colour mode and big-endian machines are not
  supported. A few fullwidth ending labels from `lang_en` are preserved.

## Release workflow after validation

Record new device results here and in release documentation. Fixes create a new
version folder and tag while prior release folders remain unchanged. Docs-only
updates rebuild/repack documentation as needed, refresh the repo and Git
bundle, and sync only changed files to the device preserving user data without
launching the transferred build.
