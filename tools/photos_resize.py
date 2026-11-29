"""Shrinks every picture under Legacy/ that's over 2400px on its long side, in place (#156, Deo's ruling "Everything").

The website never shows anything bigger than 1800px (the photo viewer), so the full-size originals only make the
repo, its clones and every cold image build heavier. This keeps 2400px on the long side, headroom over 1800px.
It's one of the two edits to Legacy/ Deo allowed (#156): paths, text and what the pictures show never change, so
content/alt-text.json, blur.json and blog-photos.json keep matching.

    python tools/photos_resize.py                  resize every picture over 2400px under Legacy/
    python tools/photos_resize.py --check          change nothing; list oversized pictures and exit 1 if there are any
    python tools/photos_resize.py <folder or file>...   the same, on other paths (a test copy, say)

- JPEG stays JPEG (quality 88, optimized). The picture is turned upright first (EXIF orientation baked in) and the
  EXIF is kept with Orientation 1, so the date taken (DateTimeOriginal, DateTime: tools/blog.py names each Blog photo
  after them) stays. Any GPS block is dropped on the way (run tools/strip_gps.py first anyway). The colour profile
  stays. A multi-picture phone JPEG (MPO) keeps its main picture.
- PNG stays PNG, lossless (it's art): transparency and the colour profile are kept; a palette PNG is resized in full
  colour and turned back into a palette of up to 256 colours.
- WebP stays WebP: lossless if the original was lossless, otherwise quality 90.
- Animated pictures are left alone and listed.
- Pictures in FULL_SIZE are never resized and don't count as oversized (Deo's request in #156).
- Each file is read into memory first and Pillow only ever sees that copy, so Windows lets the file be overwritten
  (the #405 fix on the Deovandski site). A file that can't be written is left as it was and listed; the run exits 1.
- Running it again is safe: nothing over 2400px is left, so nothing changes.
- Git history keeps the old full-size files until tools/photos_history_rewrite.py drops them.

Ported from Deovandski/Deovandski (scripts/photos-resize.mjs, #404/#405), with PNG and WebP added.
"""
import io
import os
import sys

from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None  # some of the art is huge, as in tools/build.py

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX = 2400
KINDS = {'.jpg': 'JPEG', '.jpeg': 'JPEG', '.png': 'PNG', '.webp': 'WEBP'}
ORIENTATION, DATETIME, EXIF_IFD, GPS_IFD, MAKERNOTE = 0x0112, 306, 0x8769, 0x8825, 0x927C
DATE_TAGS = (36867, 36868)  # DateTimeOriginal, DateTimeDigitized (in the Exif block)
# Kept at full size, by Deo's request (#156): paths from the repo root, with / between folders.
FULL_SIZE = {
    'Legacy/Behind The Scenes/Illustrations/World Map/World Map Metadata.png',
}


def full_size(path):
    """True for a picture that stays at full size (path relative to the repo root, or absolute inside it)."""
    try:
        rel = os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, '/')
    except ValueError:  # another drive on Windows: not in the repo
        return False
    return rel in FULL_SIZE


def pictures(paths):
    for p in paths:
        if os.path.isfile(p):
            if os.path.splitext(p)[1].lower() in KINDS:
                yield p
            continue
        for d, dirs, files in os.walk(p):
            dirs.sort()
            for f in sorted(files):
                if os.path.splitext(f)[1].lower() in KINDS:
                    yield os.path.join(d, f)


def fit(w, h):
    s = MAX / max(w, h)
    return max(1, round(w * s)), max(1, round(h * s))


def shrink(im):
    return im.resize(fit(*im.size), Image.LANCZOS, reducing_gap=3.0)


def dates(exif):
    """The dates tools/blog.py reads, to check they survive."""
    if not exif:
        return None
    sub = exif.get_ifd(EXIF_IFD)
    return exif.get(DATETIME), tuple(sub.get(t) for t in DATE_TAGS)


def exif_bytes(exif, lean=False):
    """EXIF to save: everything but GPS, Orientation 1. `lean` also drops the maker note (when it's too big for JPEG)."""
    if not exif:
        return b''
    exif.get_ifd(EXIF_IFD)  # load the Exif block so it's written back
    if GPS_IFD in exif:
        del exif[GPS_IFD]
    exif[ORIENTATION] = 1
    if lean:
        sub = exif.get_ifd(EXIF_IFD)
        sub.pop(MAKERNOTE, None)
    return exif.tobytes()


def is_lossless_webp(data):
    head = data[:4096]
    return b'VP8L' in head and b'VP8 ' not in head


def resize_jpeg(im, data):
    exif = im.getexif()
    before = dates(exif)
    icc = im.info.get('icc_profile')
    im.seek(0)  # an MPO keeps its main picture
    up = ImageOps.exif_transpose(im)
    if up.mode not in ('RGB', 'L', 'CMYK'):
        up = up.convert('RGB')
    small = shrink(up)
    opts = dict(format='JPEG', quality=88, optimize=True)
    if icc:
        opts['icc_profile'] = icc
    for lean in (False, True):
        out = io.BytesIO()
        try:
            small.save(out, exif=exif_bytes(exif, lean), **opts)
            break
        except ValueError:  # "EXIF data is too long" (over 64 KB): try again without the maker note
            if lean:
                raise
    result = out.getvalue()
    with Image.open(io.BytesIO(result)) as check:
        if dates(check.getexif()) != before and before is not None:
            raise RuntimeError('the date taken would change')
    return result


def resize_png(im, data):
    info = im.info
    mode = im.mode
    if mode == 'P':
        work = im.convert('RGBA' if 'transparency' in info else 'RGB')
    elif mode == '1':
        work = im.convert('L')
    else:
        work = im
    small = shrink(work)
    if mode == 'P':  # back to a palette, as it was
        small = small.quantize(256, method=Image.Quantize.FASTOCTREE if small.mode == 'RGBA' else Image.Quantize.MEDIANCUT,
                               dither=Image.Dither.NONE)
    opts = dict(format='PNG', optimize=True)
    for key in ('icc_profile', 'dpi', 'gamma'):
        if key in info:
            opts[key] = info[key]
    if 'transparency' in info and small.mode in ('RGB', 'L') and mode != 'P':
        opts['transparency'] = info['transparency']
    text = getattr(im, 'text', None)
    if text:
        from PIL.PngImagePlugin import PngInfo
        meta = PngInfo()
        for k, v in text.items():
            meta.add_text(k, v)
        opts['pnginfo'] = meta
    out = io.BytesIO()
    small.save(out, **opts)
    return out.getvalue()


def resize_webp(im, data):
    small = shrink(im)
    opts = dict(format='WEBP')
    opts.update(lossless=True, quality=100, method=6) if is_lossless_webp(data) else opts.update(quality=90, method=6)
    for key in ('icc_profile', 'exif'):
        if im.info.get(key):
            opts[key] = im.info[key]
    out = io.BytesIO()
    small.save(out, **opts)
    return out.getvalue()


RESIZE = {'JPEG': resize_jpeg, 'PNG': resize_png, 'WEBP': resize_webp}


def main(argv):
    check = '--check' in argv
    paths = [a for a in argv if not a.startswith('--')] or [os.path.join(ROOT, 'Legacy')]
    count = before = after = 0
    failed, skipped = [], []
    for f in pictures(paths):
        rel = os.path.relpath(f, ROOT)
        if full_size(f):
            continue
        try:  # the size alone first (only the header is read, and the file is closed again)
            with Image.open(f) as peek:
                if max(peek.size) <= MAX:
                    continue
        except Exception:
            pass  # unreadable: the full read below lists it
        with open(f, 'rb') as fh:
            data = fh.read()
        try:
            im = Image.open(io.BytesIO(data))
        except Exception as e:  # not a picture Pillow can read: leave it, list it
            skipped.append(f'{rel} (unreadable: {e})')
            continue
        with im:
            if max(im.size) <= MAX:
                continue
            kind = KINDS[os.path.splitext(f)[1].lower()]
            animated = getattr(im, 'is_animated', False) and im.format != 'MPO'
            if check:
                count += 1
                before += len(data)
                print(f'{rel}  {im.size[0]}x{im.size[1]}  {len(data) / 1e6:.1f} MB' + ('  (animated: left alone)' if animated else ''))
                continue
            if animated:
                skipped.append(f'{rel} (animated)')
                continue
            try:
                out = RESIZE[kind](im, data)
            except Exception as e:
                failed.append(f'{rel} (not resized: {e})')
                continue
        try:
            with open(f, 'wb') as fh:
                fh.write(out)
        except OSError as e:  # still locked (an editor or a sync app has it open?): left as it was
            failed.append(f'{rel} ({e.strerror})')
            continue
        count += 1
        before += len(data)
        after += len(out)
    if check:
        print(f'photos_resize: {count} picture(s) over {MAX}px ({before / 1e6:.0f} MB). Run: python tools/photos_resize.py'
              if count else f'photos_resize: no picture over {MAX}px')
        return 1 if count else 0
    print(f'photos_resize: {count} picture(s) resized to {MAX}px, {before / 1e6:.0f} MB -> {after / 1e6:.0f} MB.')
    for line in skipped:
        print(f'  left alone: {line}')
    if failed:
        print(f"photos_resize: {len(failed)} picture(s) couldn't be written and were left as they were "
              '(close whatever has them open, then run it again):')
        for line in failed:
            print(f'  {line}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
