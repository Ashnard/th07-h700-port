# TH07 English translation (branch `english`, release 2.3)

This branch brings the Touhou Patch Center English TH07 translation to the
native H700 port without requiring thcrap at runtime. It is based on the
hardware-validated Japanese 1.0 branch (`h700-port`, tag `v1.0`); the port code
remains CC0 1.0 and the translation assets keep their own upstream licence.

## How it works

The port keeps loading the user's own Japanese v1.00b `th07.dat` and
`thbgm.dat`. When an `english/` directory is present next to the binary, it
overrides the matching resources from the archives:

```text
english/data/msg*.dat       English dialogue overrides
english/data/end*.end       English ending scripts
english/data/musiccmt.txt   English Music Room comments
english/data/title/*.png    English ANM textures (including title/select/result)
english/data/title/th07logo.jpg, phantasm.jpg
english/spells.dat          Enemy spell-card names by ID (0..140)
english/ui.dat              Menu, option, key-config, bomb, stats and result labels
```

- `FileSystem::OpenFile` checks `english/<path>` (and a basename fallback)
  before opening archive entries, so messages, endings, Music Room comments
  and standalone images are replaced without modifying `th07.dat`.
- `AnmManager::LoadAnm` alpha-blends the translated PNG overlay onto the matching
  embedded ANM texture at the original texture dimensions, keeping sprite boundaries
  from the original ANM. The embedded background artwork (including character
  portraits on the selection screens) stays visible under transparent pixels of the
  translated PNG, and the original Japanese text remains visible underneath the
  English overlay. Starting with 2.1 this overlay method is used instead of the 2.0
  pixel-overwrite pass, which had erased the selection-screen characters.
- `EclManager::BeginSpellcard` keeps the decrypted Japanese name in the saved
  `Catk` record for score.dat/replay compatibility, but displays the English
  name from `spells.dat` on the boss bar and Result screen. Bomb names, menu
  descriptions, option/key-config help, Music Room titles/comments, stats and
  Result labels are looked up in `ui.dat` (Japanese fallbacks stay compiled in).
- A few hardcoded values are English-only display views: the unknown spell
  placeholder, Result character name, stats column labels, and Music Room
  numbered title use `ui.dat` while the Japanese strings remain the fallback.

If `english/` is absent, the game behaves like the Japanese 1.0 build. To play
in Japanese from an English package, delete or rename `english/` inside the
game folder; no rebuild is needed.

## Generating the override tree

The English tree is generated offline from the user's own `th07.dat` and the
THPatch `lang_en` patch data. The generated files are git-ignored and are not
included in the source archive; clean release packages ship a pre-generated
copy with attribution/licence notices.

```sh
python3 tools/th07_english.py \
  --game-dir "/path/to/Touhou 7 - Perfect Cherry Blossom" \
  --patch-dir "/path/to/thcrap/lang_en-snapshot" \
  --out "/path/to/th07/english"
```

`--patch-dir` is a snapshot of `thpatch/lang_en` containing `th07/`,
`stringdefs.js` and `themes.js`. The 2.3 release uses the same generated files
first produced for 2.0 on 2026-12-19 from `https://srv.thpatch.net/lang_en/`
(`th07/` plus `stringdefs.js` and `themes.js`); the snapshot has 52 files and its
own `SHA256SUMS.txt` in the build environment.

What the generator does:

1. Extracts original `msg1.dat`..`msg8.dat` and all nine `end*.end` files from
   `th07.dat` via a built-in PBG4/LZSS reader (`tools/th07_pbg4.py`).
2. Applies the THPatch `.jdiff` files using the same msg06/end06 state machine
   as thcrap's `th06_msg.cpp`, writing UTF-8 English lines into the native
   override files. THPatch tags (`<c$...>`, `<i$...>`) are reduced to their
   display text and `\x14NOTE:` translator notes are omitted.
3. Builds `data/musiccmt.txt` from `musiccmt.js` and `themes.js`, wrapping
   comment lines to fit `TrackDescriptor::description[8][66]`.
4. Converts `spells.js` to `spells.dat` (141 spell-card IDs, 0..140) and
   `stringdefs.js` to `ui.dat` (menus, options, key config, nine lang_en bomb
   names, character/stats/result strings).
5. Copies the 29 translated image overrides (title/select/result/front/ascii/
   text/stage images plus `th07logo.jpg` and `phantasm.jpg`), and the optional
   `ti_bossname.png`/`ti_bosstitle.png` custom boss-title sprites.

The three bomb names missing from `lang_en/stringdefs.js` at generation time
were added manually using the standard English spell-card names:
`Dream Sign "Evil-Sealing Circle"` (Reimu B unfocused), `Magic Sign "Stardust
Reverie"` (Marisa A unfocused) and `Love Sign "Master Spark"` (Marisa B
focused).

## Current status and limits

- **2.3 fix history:** device testing of 2.2 reported that dialogue text was still
  wider than the 320 px dialogue text sprite in `text.anm`, cutting off the ends of long
  translated lines. `GuiImpl::RunMsg` now draws dialogue lines through
  `AnmManager::DrawDialogueText`, which passes a 0.72 horizontal scale to
  `TextHelper::RenderTextToTextureBold`. The renderer uses a wider 2x source buffer
  mapped into the 512 px texture row so glyphs are compressed horizontally while keeping
  the 26 px Noto size, the 17-row vertical glyph-box fit and the original left edge;
  non-dialogue UI text keeps its 2.2 rendering. Native Xvfb/Mesa GLES checks of 2.3
  (audio-isolated) displayed the longest 71-character dialogue line fully inside the
  320 px box; **2.3 device validation is pending**.
- **2.2 fix history:** device testing of 2.1 reported (1) text no longer clipped
  vertically but spilling over the horizontal width, and (2) saving a replay after
  dying without continuing crashing back to the UI with glibc
  `*** buffer overflow detected ***`. `TextHelper::RenderTextToTextureBold` now renders
  Noto one size smaller (26 px instead of 28 px) while retaining the 2.1 full
  glyph-box fit, so translated lines are narrower and stay within the original boxes.
  `ResultScreen::replayName` was an 8-byte buffer that received an 8-character name
  plus its NUL terminator via `strcpy` when the result/name screen opened (and similar
  unbounded copies existed around replay name handling); it is now 12 bytes and all
  copies use bounded `snprintf` in `ResultScreen.cpp` and
  `ReplayManager::SaveReplay`. Native Xvfb/Mesa GLES checks of 2.2 confirmed narrower
  text and saved `replay/th7_01.rpy` through the full die -> decline continue ->
  result -> save flow without aborting; device testing of 2.2 then found that
  dialogue lines still exceeded the 320 px box, fixed in 2.3.
- **2.1 fix history:** device testing of 2.0 reported (1) missing selection-screen
  characters because the 2.0 overwrite pass removed embedded background artwork, and
  (2) vertically clipped dialogue glyphs because `TextHelper` copied only the top
  30 rows of the 36-row temporary buffer while Noto's 28 px line box and outline span
  about 40+ rows. 2.1 restores alpha-overlay rendering (characters visible; original
  Japanese text remains overlapped, as requested) and makes `TextHelper` find the
  painted glyph bounding box and scale the full glyph box (including outline) into
  the 17-row text slot. `CopyTextToTexture` now uploads all 17 rows of the slot with
  matching horizontal/vertical scale. Native Xvfb/Mesa GLES checks of 2.1 confirmed
  the selection characters are back and menu/dialogue text keeps full descenders and
  outlines; device testing of 2.1 then found the horizontal width spill and the
  replay-save crash that are fixed in 2.2.
- The optional custom boss-title sprites `ti_bossname.png`/`ti_bosstitle.png`
  are included in the tree but not wired into `text.anm`; boss names and titles
  are still translated in dialogue and the plaintext spell/result display.
- The port draws text with bundled Noto Sans JP rather than Aroania; long
  English stats/result labels may be tight or slightly misaligned. On image overlays
  the original Japanese text remains visible behind the English text (kept
  intentionally so original characters/background artwork are preserved).
- A handful of stylistic fullwidth labels (for example
  `ＥＮＤＩＮＧ　Ｎｏ．４`) are preserved from `lang_en` endings.
- Ending text buffers were enlarged and bounded for English lines.
- `msgothic.ttc` remains optional; Noto Sans JP Regular is bundled and used by
  default. No original game data, BGM or font is fetched at runtime.

## Credits and licensing

- Translation and translated images: Touhou Patch Center English language pack
  `thpatch/lang_en` (<https://www.thpatch.net/wiki/Patch:Lang_en>, patch server
  <https://srv.thpatch.net/lang_en/>) contributors, licensed under Creative
  Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0). The full
  licence accompanies release packages as
  `licenses/TH07-English-CC-BY-SA-4.0.txt`; see also
  `licenses/TH07-English-NOTICE.txt`.
- The generated `english/` files are modified versions of that data converted
  for the native override loader: `.jdiff` patches are applied to the user's
  own archive files, text is re-encoded as UTF-8, JSON tables are converted to
  `spells.dat`/`ui.dat`, and images are copied into the override tree.
- TH07 portable base: [some100/th07](https://github.com/some100/th07) `portable`
  branch, CC0 1.0 Universal. H700 and English-integration changes in this
  repository are CC0 1.0 Universal.
- Noto Sans JP Regular: SIL OFL 1.1. SDL2/FreeType/libpng/zlib/Brotli notices
  accompany the runtime libraries in release packages.
- Original game: Team Shanghai Alice / ZUN. Game data and music are not
  distributed; supply your own Japanese v1.00b `th07.dat` and `thbgm.dat`.
