#!/usr/bin/env python3
"""Minimal PBG4 archive reader for TH07's th07.dat.

Ported from the H700 port's src/pbg4/Pbg4Archive.cpp and Lzss.cpp so the
English asset generator can extract the user's original msg*.dat and
end*.end files without Touhou Toolkit.
"""

import struct

LZSS_DICT_SIZE = 1 << 13


class _BitReader:
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0
        self.cur = 0
        self.mask = 0x80

    def _fetch(self):
        self.cur = self.data[self.pos] if self.pos < len(self.data) else 0
        self.pos += 1
        self.mask = 0x80

    def flag(self) -> bool:
        if self.mask == 0x80:
            self._fetch()
        bit = bool(self.cur & self.mask)
        self.mask >>= 1
        if self.mask == 0:
            self.mask = 0x80
        return bit

    def read(self, count: int) -> int:
        value = 0
        for _ in range(count):
            value = (value << 1) | (1 if self.flag() else 0)
        return value


def lzss_decompress(src: bytes, dst_len: int) -> bytes:
    br = _BitReader(src)
    dictionary = bytearray(LZSS_DICT_SIZE)
    out = bytearray()
    head = 1
    while True:
        if br.flag():
            b = br.read(8)
            dictionary[head] = b
            head = (head + 1) & (LZSS_DICT_SIZE - 1)
            out.append(b)
        else:
            offset = br.read(13)
            if offset == 0:
                break
            length = br.read(4) + 2
            for i in range(length + 1):
                b = dictionary[(offset + i) & (LZSS_DICT_SIZE - 1)]
                dictionary[head] = b
                head = (head + 1) & (LZSS_DICT_SIZE - 1)
                out.append(b)
    if len(out) < dst_len:
        out.extend(b"\0" * (dst_len - len(out)))
    return bytes(out[:dst_len])


class Archive:
    """Read-only view of a TH07 PBG4 archive."""

    def __init__(self, path):
        self.path = str(path)
        with open(self.path, "rb") as f:
            self.data = f.read()
        magic, count, header_size, decomp_size = struct.unpack_from("<4sIII", self.data, 0)
        if magic != b"PBG4":
            raise ValueError(f"{self.path}: not a PBG4 archive")
        header = lzss_decompress(self.data[header_size:], decomp_size)
        self.entries = []
        pos = 0
        for _ in range(count):
            end = header.index(0, pos)
            name = header[pos:end].decode("cp932", errors="replace")
            pos = end + 1
            offset, size, magic_thing = struct.unpack_from("<III", header, pos)
            pos += 12
            self.entries.append(
                {
                    "name": name,
                    "offset": offset,
                    "size": size,
                    "magic": magic_thing,
                }
            )
        for i, entry in enumerate(self.entries):
            entry["next"] = (
                self.entries[i + 1]["offset"] if i + 1 < len(self.entries) else header_size
            )

    def find(self, name: str):
        lname = name.lower()
        for entry in self.entries:
            if entry["name"].lower() == lname:
                return entry
        return None

    def read_entry(self, entry) -> bytes:
        raw = self.data[entry["offset"]:entry["next"]]
        return lzss_decompress(raw, entry["size"])

    def read(self, name: str) -> bytes:
        entry = self.find(name)
        if entry is None:
            raise KeyError(name)
        return self.read_entry(entry)

    def read_optional(self, name: str):
        entry = self.find(name)
        return self.read_entry(entry) if entry is not None else None
