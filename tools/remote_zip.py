# SPDX-License-Identifier: AGPL-3.0-or-later
"""Extract single entries from a remote zip with HTTP range requests (stdlib only).

Used by setup_godot.sh to take the web templates out of the 1.3 GB export template
archive without downloading all of it. Each entry is checked against its CRC32 and,
when given, a pinned sha512.

Usage: python3 tools/remote_zip.py <url> --list
       python3 tools/remote_zip.py <url> <entry> <dest> [sha512]
"""

import hashlib
import struct
import sys
import urllib.request
import zlib
from pathlib import Path


class RemoteZipError(Exception):
    pass


def _get(url, start, end):
    req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}",
                                               "User-Agent": "tapowl-setup"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        if resp.status != 206:
            raise RemoteZipError(f"server ignored range request (HTTP {resp.status})")
        size = int(resp.headers["Content-Range"].rsplit("/", 1)[1])
        return resp.read(), size


def _central_directory(url):
    tail, size = _tail(url)
    eocd = tail.rfind(b"PK\x05\x06")
    if eocd < 0:
        raise RemoteZipError("end of central directory not found")
    count = struct.unpack("<H", tail[eocd + 10:eocd + 12])[0]
    cd_size, cd_offset = struct.unpack("<II", tail[eocd + 12:eocd + 20])
    loc = tail.rfind(b"PK\x06\x07")  # zip64 locator
    if loc >= 0 or cd_offset == 0xFFFFFFFF:
        z64_offset = struct.unpack("<Q", tail[loc + 8:loc + 16])[0]
        rec, _ = _get(url, z64_offset, z64_offset + 55)
        if rec[:4] != b"PK\x06\x06":
            raise RemoteZipError("bad zip64 end record")
        count, cd_size, cd_offset = struct.unpack("<QQQ", rec[32:56])
    data, _ = _get(url, cd_offset, cd_offset + cd_size - 1)
    return _parse_entries(data, count)


def _tail(url):
    _, size = _get(url, 0, 0)
    start = max(0, size - 65600)
    return _get(url, start, size - 1)


def _parse_entries(data, count):
    entries, pos = {}, 0
    for _ in range(count):
        if data[pos:pos + 4] != b"PK\x01\x02":
            raise RemoteZipError("bad central directory entry")
        (method, crc, csize, usize, nlen, elen, clen) = struct.unpack(
            "<HxxxxIIIHHH", data[pos + 10:pos + 34])
        offset = struct.unpack("<I", data[pos + 42:pos + 46])[0]
        name = data[pos + 46:pos + 46 + nlen].decode("utf-8")
        extra = data[pos + 46 + nlen:pos + 46 + nlen + elen]
        usize, csize, offset = _zip64(extra, usize, csize, offset)
        entries[name] = {"method": method, "crc": crc, "csize": csize,
                         "usize": usize, "offset": offset}
        pos += 46 + nlen + elen + clen
    return entries


def _zip64(extra, usize, csize, offset):
    pos = 0
    while pos + 4 <= len(extra):
        tag, size = struct.unpack("<HH", extra[pos:pos + 4])
        if tag == 1:
            vals = iter(struct.unpack(f"<{size // 8}Q", extra[pos + 4:pos + 4 + size // 8 * 8]))
            if usize == 0xFFFFFFFF:
                usize = next(vals)
            if csize == 0xFFFFFFFF:
                csize = next(vals)
            if offset == 0xFFFFFFFF:
                offset = next(vals)
        pos += 4 + size
    return usize, csize, offset


def list_entries(url):
    return _central_directory(url)


def extract(url, name, dest, sha512=None, entries=None):
    entries = entries or _central_directory(url)
    if name not in entries:
        raise RemoteZipError(f"{name} not in archive")
    e = entries[name]
    header, _ = _get(url, e["offset"], e["offset"] + 29)
    nlen, elen = struct.unpack("<HH", header[26:30])
    start = e["offset"] + 30 + nlen + elen
    raw, _ = _get(url, start, start + e["csize"] - 1)
    if e["method"] == 8:
        raw = zlib.decompress(raw, -15)
    elif e["method"] != 0:
        raise RemoteZipError(f"unsupported compression {e['method']}")
    if zlib.crc32(raw) != e["crc"] or len(raw) != e["usize"]:
        raise RemoteZipError(f"{name}: CRC or size mismatch")
    if sha512 and hashlib.sha512(raw).hexdigest() != sha512:
        raise RemoteZipError(f"{name}: sha512 mismatch")
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(raw)
    tmp.replace(dest)
    return hashlib.sha512(raw).hexdigest()


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    try:
        if len(args) == 2 and args[1] == "--list":
            for name, e in sorted(list_entries(args[0]).items()):
                print(f"{e['usize']:>12} {name}")
        elif len(args) in (3, 4):
            print(extract(*args))
        else:
            print(__doc__.strip().splitlines()[-2:], file=sys.stderr)
            return 2
    except (RemoteZipError, OSError) as exc:
        print(f"remote_zip: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
