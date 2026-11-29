"""Takes the location (GPS) out of every JPEG under Legacy/ (#156, Deo's ruling: no exact places in the repo).

Only the GPS part of a JPEG's EXIF is removed, in place and without re-encoding the picture: the GPS block's entries
and the values they point to are zeroed and its entry count set to 0. Everything else stays, so the date taken (which
tools/blog.py names each Blog photo after) and the orientation keep working. A photo with no GPS is left byte for byte
alone. This is one of the two edits to Legacy/ Deo allowed (#156); the text and what the pictures show never change.

    python tools/strip_gps.py                  strip GPS from every JPEG under Legacy/
    python tools/strip_gps.py --check          change nothing; list photos with a location and exit 1 if there are any
    python tools/strip_gps.py <folder or file>...   the same, on other paths (a test copy, say)

Ported from Deovandski/Deovandski (scripts/strip-gps.mjs, #373/#404). No dependencies beyond Python.
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JPEG = ('.jpg', '.jpeg')
# bytes per value for each TIFF field type
SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8}
GPS_POINTER = 0x8825


def _tiff(t):
    """Readers and a writer for one EXIF (TIFF) block, in its byte order."""
    end = '<' if bytes(t[0:2]) == b'II' else '>'

    def u16(o):
        return struct.unpack_from(end + 'H', t, o)[0] if 0 <= o and o + 2 <= len(t) else 0

    def u32(o):
        return struct.unpack_from(end + 'I', t, o)[0] if 0 <= o and o + 4 <= len(t) else 0

    def w16(o, v):
        struct.pack_into(end + 'H', t, o, v)
    return u16, u32, w16


def _gps_ifd(t):
    """Offset of the GPS block inside one EXIF (TIFF) block, or 0."""
    if len(t) < 8:
        return 0
    u16, u32, _ = _tiff(t)
    ifd0 = u32(4)
    if ifd0 + 2 > len(t):
        return 0
    gps = 0
    for i in range(u16(ifd0)):
        e = ifd0 + 2 + i * 12
        if e + 12 > len(t):
            break
        if u16(e) == GPS_POINTER:
            gps = u32(e + 8)
    return gps if gps and gps + 2 <= len(t) else 0


def strip_tiff(t):
    """Removes the GPS block from one EXIF (TIFF) memoryview, in place. Returns True if it held any GPS entries."""
    gps = _gps_ifd(t)
    if not gps:
        return False
    u16, u32, w16 = _tiff(t)
    count = u16(gps)
    if not count:
        return False
    for i in range(count):
        e = gps + 2 + i * 12
        if e + 12 > len(t):
            break
        size = SIZES.get(u16(e + 2), 1) * u32(e + 4)
        if size > 4:
            at = u32(e + 8)
            if at + size <= len(t):
                t[at:at + size] = bytes(size)
        t[e:e + 12] = bytes(12)
    w16(gps, 0)
    return True


def has_gps_tiff(t):
    """True when one EXIF (TIFF) block holds GPS coordinates (latitude or longitude tags)."""
    gps = _gps_ifd(t)
    if not gps:
        return False
    u16, _, _ = _tiff(t)
    return any(u16(gps + 2 + j * 12) in (1, 2, 3, 4) for j in range(u16(gps)))


def _exif_blocks(buf):
    """(start, end) of each EXIF block in a JPEG, before its picture data starts."""
    if len(buf) < 4 or buf[0] != 0xFF or buf[1] != 0xD8:
        return
    i = 2
    while i + 4 <= len(buf) and buf[i] == 0xFF:
        marker = buf[i + 1]
        if marker in (0xDA, 0xD9):  # start of the picture data: no more metadata
            break
        if marker == 0xFF:  # fill byte
            i += 1
            continue
        length = struct.unpack_from('>H', buf, i + 2)[0]
        if marker == 0xE1 and bytes(buf[i + 4:i + 10]) == b'Exif\0\0':
            yield i + 10, min(i + 2 + length, len(buf))
        i += 2 + length


def strip_jpeg(buf):
    """Strips GPS from a JPEG held in a bytearray, in place. Returns True if it changed."""
    changed = False
    view = memoryview(buf)
    for a, b in list(_exif_blocks(buf)):
        changed = strip_tiff(view[a:b]) or changed
    return changed


def has_gps(data):
    """True when a JPEG's EXIF holds GPS coordinates."""
    return any(has_gps_tiff(memoryview(data)[a:b]) for a, b in _exif_blocks(data))


def jpegs(paths):
    for p in paths:
        if os.path.isfile(p):
            if p.lower().endswith(JPEG):
                yield p
            continue
        for d, dirs, files in os.walk(p):
            dirs.sort()
            for f in sorted(files):
                if f.lower().endswith(JPEG):
                    yield os.path.join(d, f)


def main(argv):
    check = '--check' in argv
    paths = [a for a in argv if not a.startswith('--')] or [os.path.join(ROOT, 'Legacy')]
    found, failed = 0, []
    for f in jpegs(paths):
        with open(f, 'rb') as fh:
            buf = bytearray(fh.read())
        if check:
            if strip_jpeg(buf):  # on the copy in memory: anything left in a GPS block counts, as in strip-gps.mjs
                found += 1
                print(f'has a location (GPS): {os.path.relpath(f, ROOT)}', file=sys.stderr)
            continue
        if not strip_jpeg(buf):
            continue
        try:
            with open(f, 'wb') as fh:
                fh.write(buf)
            found += 1
        except OSError as e:  # locked (an editor or a sync app has it open?): left as it was, listed below
            failed.append(f'{f} ({e.strerror})')
    if check:
        if found:
            print(f'{found} photo(s) still carry a location. Run: python tools/strip_gps.py', file=sys.stderr)
            return 1
        print('strip_gps: no photo carries a location.')
        return 0
    print(f'strip_gps: removed the location (GPS) from {found} photo(s).')
    if failed:
        print(f"strip_gps: {len(failed)} photo(s) couldn't be written and were left as they were "
              '(close whatever has them open, then run it again):')
        for f in failed:
            print(f'  {f}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
