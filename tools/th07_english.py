#!/usr/bin/env python3
"""Build a native English override tree for the TH07 H700 port.

The port reads archive resources through FileSystem::OpenFile and embedded
ANM textures through AnmManager::LoadAnm.  When an `english/` directory is
present, files in it override the corresponding data in the user's th07.dat.
This tool converts the THPatch `lang_en` TH07 translation (the same data
thcrap applies at runtime) into that override tree:

1. extracts the Japanese msg*.dat / end*.end files from the user's own
   th07.dat and applies the lang_en .jdiff patches;
2. writes the spell-card table, UI strings, Music Room comments and copied
   English image overrides used by the port.

The generated tree is git-ignored and is not part of the source archive.
Release packages that ship a pre-generated copy must include the THPatch
lang_en CC BY-SA 4.0 attribution/licence text (see ENGLISH.md and the
licenses/ directory in the release packages).
"""

import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from th07_pbg4 import Archive  # noqa: E402

MSG_TAG_RE = re.compile(r"<[^>]*>")
HARD_LINE_OPCODES = {3: None, 8: "h1"}
MSG_HARD_LINE_LIMIT = 0xFE - 1 - 4  # 249? keep full-line body length <= 255


def load_jsonish(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    # thpatch JSON-ish files use trailing commas in a few places.
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return json.loads(text)


def _tag_text(match):
    inner = match.group(0)[1:-1]
    if "$" not in inner:
        return ""
    tail = inner.rsplit("$", 1)[1]
    # Ending color tags look like <c$Reimu:$12345678>; the text follows the tag.
    if re.fullmatch(r"[0-9a-fA-F]{8}\"?", tail):
        return ""
    return tail


def clean_text(text: str) -> str:
    # Translator notes (\x14NOTE: ...) are a thcrap/vpatch display feature; the
    # native port has no tlnote renderer, so keep only the translated line.
    text = text.split("\x14", 1)[0]
    text = MSG_TAG_RE.sub(_tag_text, text)
    text = text.replace("\r", " ").replace("\n", " ")
    text = text.replace("\xa0", " ")
    return text.strip(" \t")


def cap_utf8(text: str, limit: int) -> bytes:
    data = text.encode("utf-8")
    if len(data) <= limit:
        return data
    out = []
    total = 0
    for ch in text:
        b = ch.encode("utf-8")
        if total + len(b) > limit:
            break
        out.append(ch)
        total += len(b)
    return "".join(out).encode("utf-8")


# ---------------------------------------------------------------------------
# TH06-style msg*.dat patcher (matches thcrap thcrap_tsa/src/th06_msg.cpp)
# ---------------------------------------------------------------------------

class MsgCmd:
    __slots__ = ("time", "type", "body", "pos")

    def __init__(self, time, type_, body, pos=None):
        self.time = time
        self.type = type_
        self.body = body
        self.pos = pos


def _hard_line_body(template_body: bytes, linenum: int, text: str) -> bytes:
    side = template_body[:2]
    encoded = cap_utf8(clean_text(text), 250)
    body = side + struct.pack("<H", linenum) + encoded + b"\0"
    if len(body) > 255:
        body = body[:254] + b"\0"
    return body


def patch_msg(data: bytes, diff: dict) -> bytes:
    if len(data) < 4:
        raise ValueError("msg file too short")
    count = struct.unpack_from("<I", data, 0)[0]
    header_len = 4 + 4 * count
    if header_len > len(data):
        raise ValueError("msg header out of range")
    offsets_in = list(struct.unpack_from(f"<{count}I", data, 4))

    # Parse all variable-length commands.
    cmds = []
    pos = header_len
    while pos + 4 <= len(data):
        time, typ, length = struct.unpack_from("<HBB", data, pos)
        if pos + 4 + length > len(data):
            raise ValueError(f"truncated msg command at {pos}")
        cmds.append(MsgCmd(time, typ, data[pos + 4:pos + 4 + length], pos))
        pos += 4 + length

    output = []
    entry_positions = {}
    entry_positions_set = set()

    diff_entry = None
    diff_lines = None
    entry_new = True
    time_state = 0
    ind = 0
    cur_line = 0
    last_line_cmd = None
    last_line_op_set = False
    last_line_op_type = None

    def insert_extra(insert_at, cmd):
        for key in list(entry_positions):
            if entry_positions[key] >= insert_at:
                entry_positions[key] += 1
        output.insert(insert_at, cmd)

    def box_end():
        nonlocal cur_line, diff_lines, last_line_cmd
        if not last_line_op_set:
            return
        if isinstance(diff_lines, list):
            while cur_line < len(diff_lines):
                text = diff_lines[cur_line]
                if isinstance(text, str):
                    if last_line_cmd is None:
                        break
                    template = last_line_cmd
                    new_body = _hard_line_body(template.body, cur_line, text)
                    new_cmd = MsgCmd(template.time, template.type, new_body)
                    try:
                        idx = output.index(last_line_cmd) + 1
                    except ValueError:
                        idx = len(output)
                    insert_extra(idx, new_cmd)
                    last_line_cmd = new_cmd
                cur_line += 1
        cur_line = 0
        diff_lines = None

    def replace_next_diff_line(cmd, cur_type_str):
        nonlocal ind, diff_lines, cur_line
        if not isinstance(diff_lines, list):
            ind += 1
            key = f"{time_state}_{cur_type_str}_{ind}" if cur_type_str else f"{time_state}_{ind}"
            val = diff_entry.get(key) if isinstance(diff_entry, dict) else None
            if isinstance(val, dict):
                val = val.get("lines")
            diff_lines = val if isinstance(val, list) else None
        if isinstance(diff_lines, list):
            if cur_line < len(diff_lines) and isinstance(diff_lines[cur_line], str):
                new_body = _hard_line_body(cmd.body, cur_line, diff_lines[cur_line])
                cur_line += 1
                return True, new_body, True
            cur_line += 1
            return False, None, False
        return True, cmd.body, False

    for cmd in cmds:
        if cmd.time == 0 and cmd.type == 0:
            entry_new = True
            box_end()

        if entry_new and cmd.type != 0:
            matched_entry = None
            for i in range(count):
                if cmd.pos == offsets_in[i]:
                    matched_entry = i
                    diff_entry = diff.get(str(i)) if isinstance(diff, dict) else None
                    if i not in entry_positions_set:
                        entry_positions[i] = len(output)
                        entry_positions_set.add(i)
                    break
            if matched_entry is not None:
                entry_new = False
                time_state = -1

        if cmd.time != time_state:
            time_state = cmd.time
            ind = -1

        if cmd.type in HARD_LINE_OPCODES and isinstance(diff_entry, dict):
            if len(cmd.body) < 4:
                output.append(MsgCmd(cmd.time, cmd.type, cmd.body))
                continue
            cur_type = HARD_LINE_OPCODES[cmd.type]
            linenum = struct.unpack_from("<H", cmd.body, 2)[0]
            if linenum == 0:
                box_end()
                if last_line_op_set:
                    last_type = last_line_op_type
                    if (
                        (last_type is None and last_type != cur_type)
                        or (last_type is not None and cur_type is None)
                        or (last_type is not None and cur_type is not None and last_type == cur_type)
                    ):
                        ind = -1
            cur_line = linenum
            keep, new_body, replaced = replace_next_diff_line(cmd, cur_type)
            if not keep:
                continue
            out_cmd = MsgCmd(cmd.time, cmd.type, new_body if replaced else cmd.body)
            output.append(out_cmd)
            if replaced:
                last_line_cmd = out_cmd
                last_line_op_set = True
                last_line_op_type = cur_type
        else:
            output.append(MsgCmd(cmd.time, cmd.type, cmd.body))

    # Recompute entry offsets from the final command sequence.
    offsets_out = list(offsets_in)
    cursor = header_len
    cmd_positions = []
    for out_cmd in output:
        cmd_positions.append(cursor)
        cursor += 4 + len(out_cmd.body)
    for entry_idx, out_idx in entry_positions.items():
        offsets_out[entry_idx] = cmd_positions[out_idx] if out_idx < len(cmd_positions) else cursor

    result = bytearray()
    result += struct.pack("<I", count)
    result += struct.pack(f"<{count}I", *offsets_out)
    for out_cmd in output:
        if len(out_cmd.body) > 255:
            raise ValueError("msg command body exceeds 255 bytes")
        result += struct.pack("<HBB", out_cmd.time, out_cmd.type, len(out_cmd.body))
        result += out_cmd.body
    return bytes(result)


# ---------------------------------------------------------------------------
# TH06-style end*.end patcher (matches thcrap patch_end_th06)
# ---------------------------------------------------------------------------

def _is_at_sign(data: bytes, pos: int, begin: int = 0) -> bool:
    if pos >= len(data) or data[pos] != ord("@"):
        return False
    if pos > begin:
        return (data[pos - 1] & 0x80) == 0
    return True


def patch_end(data: bytes, diff: dict) -> bytes:
    out = bytearray()
    pos = 0
    lc = 0
    begin = 0
    n = len(data)

    while pos < n:
        if not _is_at_sign(data, pos, begin):
            patched = diff.get(str(lc)) if isinstance(diff, dict) else None
            lines = patched.get("lines") if isinstance(patched, dict) else None
            if not isinstance(lines, list):
                # Copy one original NUL-terminated text line and its newline.
                nul = data.find(b"\0", pos)
                if nul < 0:
                    out += data[pos:]
                    break
                line = data[pos:nul]
                out += line + b"\0"
                pos = nul + 1
                if pos < n and data[pos] == ord("\n"):
                    out += b"\n"
                    pos += 1
                elif pos < n and data[pos] == ord("\r"):
                    out += b"\r"
                    pos += 1
                    if pos < n and data[pos] == ord("\n"):
                        out += b"\n"
                        pos += 1
                lc += 1
                continue

            for line in lines:
                if isinstance(line, str):
                    out += cap_utf8(clean_text(line), 500) + b"\0\n"

            # Skip the original text block up to the next control line '@'
            # (excluding '@' bytes that are trail bytes of Shift_JIS).
            while pos < n:
                if _is_at_sign(data, pos, begin):
                    break
                if data[pos] == ord("\n"):
                    lc += 1
                pos += 1
            continue

        # Copy one control line (through its newline if present).
        nl = data.find(b"\n", pos)
        if nl < 0:
            out += data[pos:]
            pos = n
        else:
            out += data[pos:nl + 1]
            pos = nl + 1
        lc += 1

    return bytes(out)


# ---------------------------------------------------------------------------
# Data conversion helpers
# ---------------------------------------------------------------------------

def extract_archive_entries(game_dir: Path):
    dat = None
    for candidate in sorted(game_dir.glob("*.dat")):
        if candidate.name.lower() == "th07.dat":
            dat = candidate
            break
    if dat is None:
        # Fallback to any uppercase/lowercase name containing th07.
        for candidate in sorted(game_dir.glob("*.dat")):
            if candidate.name.lower().startswith("th07"):
                dat = candidate
                break
    if dat is None:
        raise FileNotFoundError(f"th07.dat not found in {game_dir}")
    return Archive(dat)


def wrap_text(text: str, limit: int):
    """Wrap a line on spaces (or hard-split long words) to <= limit UTF-8 bytes."""
    text = clean_text(text)
    if len(text.encode("utf-8")) <= limit:
        return [text]
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        candidate = word if not cur else cur + " " + word
        if len(candidate.encode("utf-8")) <= limit:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
                cur = ""
            if len(word.encode("utf-8")) <= limit:
                cur = word
            else:
                piece = ""
                for ch in word:
                    if len((piece + ch).encode("utf-8")) > limit:
                        lines.append(piece)
                        piece = ""
                    piece += ch
                cur = piece
    if cur:
        lines.append(cur)
    return lines


def build_musiccmt(archive: Archive, patch_root: Path, themes: dict) -> bytes:
    original = archive.read("musiccmt.txt").decode("cp932", errors="replace")
    original = original.replace("\r\n", "\n").replace("\r", "\n")
    lines = original.split("\n")
    header_lines = []
    i = 0
    while i < len(lines) and not lines[i].startswith("@"):
        header_lines.append(lines[i])
        i += 1
    blocks = []
    while i < len(lines):
        if not lines[i].startswith("@"):
            i += 1
            continue
        path_line = lines[i][1:].strip()
        i += 1
        # Original block: title line, numbered title line, comment lines.
        while i < len(lines) and lines[i] == "":
            i += 1
        # Collect raw comment lines until the next @.
        raw = []
        while i < len(lines) and not lines[i].startswith("@"):
            raw.append(lines[i])
            i += 1
        blocks.append((path_line, raw))

    musiccmt = load_jsonish(patch_root / "th07" / "musiccmt.js")
    out_lines = header_lines or [""]
    for idx, (path_line, raw) in enumerate(blocks, start=1):
        key = str(idx)
        arr = musiccmt.get(key, [])
        theme_key = f"th07_{idx:02d}"
        title = clean_text(themes.get(theme_key, ""))
        if not title:
            # Fall back to the original list title if themes.js lacks the track.
            if raw:
                try:
                    title = clean_text(raw[0].encode("cp932").decode("cp932"))
                except Exception:
                    title = raw[0]
        out_lines.append("@" + path_line)
        out_lines.append(title)
        out_lines.append(f"No.{idx:>2}  {title}")
        comments = arr[1:] if isinstance(arr, list) and arr and arr[0] == "@" else (arr if isinstance(arr, list) else [])
        emitted = 0
        for comment in comments:
            for wrapped in wrap_text(comment, 60):
                if emitted < 7:  # description[0] is the numbered title; array has 8 slots
                    out_lines.append(wrapped)
                    emitted += 1
        out_lines.append("")
    out_lines.append("")
    return "\n".join(out_lines).encode("utf-8")


def build_spells(patch_root: Path) -> bytes:
    spells = load_jsonish(patch_root / "th07" / "spells.js")
    out = []
    for key, value in sorted(spells.items(), key=lambda kv: int(kv[0])):
        try:
            sid = int(key)
        except ValueError:
            continue
        if not isinstance(value, str):
            continue
        name = clean_text(value)
        out.append(f"{sid}\t{name}".encode("utf-8"))
    return b"\n".join(out) + b"\n"


BOMB_KEYS = [
    "th07 Bomb Reimu A unfocused",
    "th07 Bomb Reimu A focused",
    None,  # Reimu B unfocused
    "th07 Bomb Reimu B focused",
    None,  # Marisa A unfocused
    "th07 Bomb Marisa A focused",
    "th07 Bomb Marisa B unfocused",
    None,  # Marisa B focused
    "th07 Bomb Sakuya A unfocused",
    "th07 Bomb Sakuya A focused",
    "th07 Bomb Sakuya B unfocused",
    "th07 Bomb Sakuya B focused",
]
BOMB_FALLBACKS = {
    2: 'Dream Sign "Evil-Sealing Circle"',
    4: 'Magic Sign "Stardust Reverie"',
    7: 'Love Sign "Master Spark"',
}
MENU_KEYS = [
    "th07 Menu Start",
    "th07 Menu Extra Start",
    "th07 Menu Practice Start",
    "th07 Menu Replay",
    "th07 Menu Result",
    "th07 Menu Music Room",
    "th07 Menu Option",
    "th07 Menu Quit",
]
OPTION_KEYS = [
    "th07 Option Player",
    "th07 Option Graphic",
    "th07 Option BGM",
    "th07 Option Sound",
    "th07 Option Window Mode",
    "th07 Option Slow Mode",
    "th07 Option Reset",
    "th07 Option Key Config",
    "th07 Option Quit",
]
KEY_KEYS = [
    "th07 Key Shot",
    "th07 Key Bomb",
    "th07 Key Slow",
    "th07 Key Skip",
    "th07 Key Pause",
    "th07 Key Up",
    "th07 Key Down",
    "th07 Key Left",
    "th07 Key Right",
    "th07 Key ShotSlow",
    "th07 Key Reset",
    "th07 Key Quit",
]
CHAR_KEYS = [
    "th07 Stats ReimuA",
    "th07 Stats ReimuB",
    "th07 Stats MarisaA",
    "th07 Stats MarisaB",
    "th07 Stats SakuyaA",
    "th07 Stats SakuyaB",
]
SHORT_CHARS = ["Reimu A", "Reimu B", "Marisa A", "Marisa B", "Sakuya A", "Sakuya B"]


def build_ui(patch_root: Path) -> bytes:
    sdefs = load_jsonish(patch_root / "stringdefs.js")

    def get(key, default=""):
        val = sdefs.get(key, default)
        return clean_text(val) if isinstance(val, str) else default

    entries = []
    for i, key in enumerate(MENU_KEYS):
        entries.append((f"menu.{i}", get(key)))
    for i, key in enumerate(OPTION_KEYS):
        entries.append((f"option.{i}", get(key)))
    for i, key in enumerate(KEY_KEYS):
        entries.append((f"key.{i}", get(key)))
    for i, key in enumerate(BOMB_KEYS):
        if key is None:
            entries.append((f"bomb.{i}", BOMB_FALLBACKS[i]))
        else:
            entries.append((f"bomb.{i}", get(key)))
    for i, key in enumerate(CHAR_KEYS):
        entries.append((f"char.{i}", get(key)))
        entries.append((f"statscol.{i}", SHORT_CHARS[i]))
    entries += [
        ("stats.total", "Total"),
        ("stats.startup", "Total Time:  %.2d:%.2d:%.2d"),
        ("stats.playtime", "Total Play Time:  %.2d:%.2d:%.2d"),
        ("stats.play_header_phantasm", "Play Count       Easy  Norm  Hard  Luna  Extra Phants  Total"),
        ("stats.play_header", "Play Count       Easy  Norm  Hard  Luna  Extra  Total"),
        ("stats.clear7", "Clear Count      %6d %6d %6d %6d %6d %6d %6d"),
        ("stats.clear6", "Clear Count      %6d %6d %6d %6d %6d %6d"),
        ("stats.continue7", "Continues        %6d %6d %6d %6d %6d %6d %6d"),
        ("stats.continue6", "Continues        %6d %6d %6d %6d %6d %6d"),
        ("stats.practice7", "Practices        %6d %6d %6d %6d %6d %6d %6d"),
        ("stats.practice6", "Practices        %6d %6d %6d %6d %6d %6d"),
        ("stats.retry7", "Retries          %6d %6d %6d %6d %6d %6d %6d"),
        ("stats.retry6", "Retries          %6d %6d %6d %6d %6d %6d"),
        ("spell.unknown", "?????"),
        (
            "spell.result_header",
            "%s  Total %3d / Got %3d (Change Characters: Up/Down)",
        ),
        ("music.numbered_title", "No.%2d  %s"),
    ]
    return "".join(f"{k}={v}\n" for k, v in entries).encode("utf-8")


def build(game_dir: Path, patch_root: Path, out_dir: Path, no_images: bool = False):
    lang = patch_root / "th07"
    if not (lang / "spells.js").is_file():
        raise FileNotFoundError(f"not a THPatch lang_en patch root: {patch_root}")
    archive = extract_archive_entries(game_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir = out_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    # 1. Messages.
    msg_count = 0
    for i in range(1, 9):
        name = f"msg{i}.dat"
        source = archive.read(name)
        diff_path = lang / f"{name}.jdiff"
        diff = load_jsonish(diff_path)
        patched = patch_msg(source, diff)
        (data_dir / name).write_bytes(patched)
        print(f"  msg: data/{name} {len(source)} -> {len(patched)} bytes")
        msg_count += 1

    # 2. Endings.
    end_count = 0
    for diff_path in sorted(lang.glob("end*.end.jdiff")):
        name = diff_path.name[:-len(".jdiff")]
        source = archive.read(name)
        diff = load_jsonish(diff_path)
        patched = patch_end(source, diff)
        (data_dir / name).write_bytes(patched)
        print(f"  end: data/{name} {len(source)} -> {len(patched)} bytes")
        end_count += 1

    # 3. Music Room comments.
    themes = load_jsonish(patch_root / "themes.js")
    (data_dir / "musiccmt.txt").write_bytes(build_musiccmt(archive, patch_root, themes))
    print("  musiccmt: data/musiccmt.txt")

    # 4. Spell names and UI strings.
    (out_dir / "spells.dat").write_bytes(build_spells(patch_root))
    (out_dir / "ui.dat").write_bytes(build_ui(patch_root))
    print("  tables: spells.dat, ui.dat")

    # 5. Images.
    if not no_images:
        image_count = 0
        # The 25 data/... replacements.
        src_data = lang / "data"
        for src in sorted(src_data.rglob("*")):
            if src.is_file() and src.suffix.lower() in (".png", ".jpg", ".jpeg"):
                rel = src.relative_to(lang)
                dst = out_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
                image_count += 1
        # Root-level replacement images are loaded by the port through data/title/.
        for root_name, dst_rel in (
            ("th07logo.jpg", Path("data/title/th07logo.jpg")),
            ("phantasm.jpg", Path("data/title/phantasm.jpg")),
        ):
            src = lang / root_name
            if src.is_file():
                dst = out_dir / dst_rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
                image_count += 1
        # ti_bossname.png / ti_bosstitle.png are optional custom boss-title
        # sprites not yet rendered by the native port; copy them for
        # completeness/inspection but do not reference them at runtime yet.
        for root_name in ("ti_bossname.png", "ti_bosstitle.png"):
            src = lang / root_name
            if src.is_file():
                dst = out_dir / "data/title" / root_name
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
                image_count += 1
        print(f"  images: {image_count} copied")
    print(f"English override tree written to {out_dir}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", default=".", help="directory containing th07.dat")
    parser.add_argument(
        "--patch-dir",
        default="thcrap/repos/thpatch/lang_en",
        help="THPatch lang_en directory (contains th07/ and stringdefs.js)",
    )
    parser.add_argument("--out", default=None, help="output directory (default: <game-dir>/english)")
    parser.add_argument("--no-images", action="store_true", help="skip image overrides")
    args = parser.parse_args()
    game_dir = Path(args.game_dir).resolve()
    patch_root = Path(args.patch_dir).resolve()
    out_dir = Path(args.out).resolve() if args.out else game_dir / "english"
    build(game_dir, patch_root, out_dir, args.no_images)


if __name__ == "__main__":
    main()
