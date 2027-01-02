"""The photos' two tools, on made-up pictures: no location in any of them, none over 2400px, and the day one was taken stays."""
import io
import os

import pytest
from PIL import Image, PngImagePlugin

import photos_resize
import strip_gps

DAY = '2019:07:04 12:00:00'


def photo(path, size=(60, 40), gps=True, turned=1, **save):
    im = Image.new('RGB', size, (200, 30, 30))
    exif = im.getexif()
    exif[photos_resize.DATETIME], exif[photos_resize.ORIENTATION] = DAY, turned
    exif.get_ifd(photos_resize.EXIF_IFD).update({36867: DAY, 36868: DAY})
    if gps:
        exif.get_ifd(photos_resize.GPS_IFD).update({1: 'N', 2: (41.0, 52.0, 30.5), 3: 'W', 4: (87.0, 37.0, 12.5)})
    im.save(path, 'JPEG', exif=exif, **save)
    return path


def gps(path):
    with Image.open(path) as im:
        return {k: v for k, v in im.getexif().get_ifd(photos_resize.GPS_IFD).items() if k in (2, 4)}


def test_the_location_goes_and_everything_else_stays(tmp_path, capsys):
    f = photo(tmp_path / 'a.jpg')
    photo(tmp_path / 'b.jpeg', gps=False)
    before = f.read_bytes()
    with Image.open(f) as im:
        dots = im.tobytes()
    assert gps(f) and strip_gps.has_gps(before)
    assert strip_gps.main([str(tmp_path), '--check']) == 1 and f.read_bytes() == before, 'a check changes nothing'
    assert 'a.jpg' in capsys.readouterr().err
    assert strip_gps.main([str(tmp_path)]) == 0 and 'from 1 photo(s)' in capsys.readouterr().out
    after = f.read_bytes()
    assert not strip_gps.has_gps(after) and gps(f) == {} and len(after) == len(before)
    with Image.open(f) as im:
        assert im.tobytes() == dots and im.getexif()[photos_resize.DATETIME] == DAY
    assert strip_gps.main([str(f), '--check']) == 0


def test_the_coordinates_are_gone_from_the_file_too(tmp_path):
    """Not only unlinked: a forgotten number could still be read."""
    import struct
    f = photo(tmp_path / 'a.jpg')
    raw = bytearray(f.read_bytes())
    north = [struct.pack(e + 'II', 41, 1) + struct.pack(e + 'II', 52, 1) for e in '<>']
    assert any(n in raw for n in north)
    strip_gps.strip_jpeg(raw)
    assert not any(n in raw for n in north)


@pytest.mark.parametrize('data', [b'', b'\xff\xd8', b'not a photo', b'\xff\xd8\xff\xff\xff\xe1\0\x0aExif\0\0MM', b'\xff\xd8\xff\xd9\0\0', b'\xff\xd8\xff\xe1\0\x12Exif\0\0II*\0\xff\xff\xff\x7f'])
def test_a_broken_photo_is_left_alone(data):
    assert not strip_gps.has_gps(data) and strip_gps.strip_jpeg(bytearray(data)) is False


def test_an_empty_location_block_is_no_location():
    import struct
    block = bytearray(b'II*\0' + struct.pack('<I', 8) + struct.pack('<HHHII', 1, strip_gps.GPS_POINTER, 4, 1, 26) + b'\0\0\0\0' + struct.pack('<H', 0))
    assert strip_gps.strip_tiff(memoryview(block)) is False and not strip_gps.has_gps_tiff(memoryview(block))


def test_a_photo_that_cannot_be_written_is_listed(tmp_path, capsys, monkeypatch):
    f = photo(tmp_path / 'a.jpg')
    real = open
    monkeypatch.setattr('builtins.open', lambda p, mode='r', *a, **k: (_ for _ in ()).throw(PermissionError(13, 'locked')) if 'w' in mode else real(p, mode, *a, **k))
    assert strip_gps.main([str(f)]) == 1 and 'a.jpg (locked)' in capsys.readouterr().out


# ------------------------------------------------------------------ 2400px at most

def size(path):
    with Image.open(path) as im:
        return im.size


def test_which_size_fits():
    assert photos_resize.fit(4800, 2400) == (2400, 1200) and photos_resize.fit(3, 9000) == (1, 2400)


def test_a_big_photo_is_made_smaller_upright_and_keeps_its_day(tmp_path, capsys):
    f = photo(tmp_path / 'big.jpg', (3000, 1000), turned=6, icc_profile=b'colours')
    small = photo(tmp_path / 'small.jpg')
    same = small.read_bytes()
    assert photos_resize.main([str(tmp_path), '--check']) == 1 and size(f) == (3000, 1000)
    assert photos_resize.main([str(tmp_path)]) == 0
    assert '1 picture(s) resized to 2400px' in capsys.readouterr().out
    with Image.open(f) as im:
        exif = im.getexif()
        assert im.size == (800, 2400), 'it was lying on its side'
        assert exif[photos_resize.ORIENTATION] == 1 and photos_resize.dates(exif) == (DAY, (DAY, DAY)) and im.info['icc_profile'] == b'colours'
    assert gps(f) == {} and small.read_bytes() == same
    assert photos_resize.main([str(tmp_path), '--check']) == 0


def test_a_maker_note_that_is_too_long_goes(tmp_path):
    im = Image.new('RGB', (2500, 10))
    raw = io.BytesIO()
    im.save(raw, 'JPEG')
    im = Image.open(raw)
    exif = im.getexif()
    exif[photos_resize.DATETIME] = DAY
    exif.get_ifd(photos_resize.EXIF_IFD).update({36867: DAY, photos_resize.MAKERNOTE: b'x' * 70000})
    with Image.open(io.BytesIO(photos_resize.resize_jpeg(im, raw.getvalue()))) as out:
        sub = out.getexif().get_ifd(photos_resize.EXIF_IFD)
        assert out.size == (2400, 10) and sub[36867] == DAY and photos_resize.MAKERNOTE not in sub


@pytest.mark.parametrize('mode', ['P', '1', 'L', 'RGB', 'RGBA'])
def test_a_drawing_stays_what_it_was(tmp_path, mode):
    f, words = tmp_path / 'map.png', PngImagePlugin.PngInfo()
    words.add_text('Author', 'somebody')
    Image.new(mode, (2500, 100)).save(f, pnginfo=words, dpi=(72, 72))
    assert photos_resize.main([str(f)]) == 0
    with Image.open(f) as im:
        assert im.size == (2400, 96) and im.format == 'PNG' and im.text == {'Author': 'somebody'} and round(im.info['dpi'][0]) == 72
        assert im.mode == {'1': 'L'}.get(mode, mode)


def test_what_is_see_through_stays_see_through(tmp_path):
    for mode, clear in (('RGB', (1, 2, 3)), ('P', 0)):
        f = tmp_path / f'{mode}.png'
        Image.new(mode, (2500, 100), clear).save(f, transparency=clear)
        photos_resize.main([str(f)])
        with Image.open(f) as im:
            assert im.convert('RGBA').getpixel((5, 5))[3] == 0


@pytest.mark.parametrize('lossless', [True, False])
def test_a_webp_stays_as_it_was_saved(tmp_path, lossless):
    f = tmp_path / 'a.webp'
    Image.new('RGB', (100, 2500), (9, 99, 9)).save(f, lossless=lossless, icc_profile=b'colours')
    photos_resize.main([str(f)])
    assert size(f) == (96, 2400) and photos_resize.is_lossless_webp(f.read_bytes()) is lossless


def test_what_cannot_be_made_smaller_is_listed(tmp_path, capsys, monkeypatch):
    (tmp_path / 'broken.png').write_bytes(b'nothing')
    Image.new('RGB', (2500, 5)).save(tmp_path / 'moving.webp', save_all=True, append_images=[Image.new('RGB', (2500, 5), (9, 9, 9))])
    (tmp_path / 'notes.txt').write_text('not a picture')
    assert photos_resize.main([str(tmp_path)]) == 0
    said = capsys.readouterr().out
    assert 'broken.png (unreadable' in said and 'moving.webp (animated)' in said and 'notes' not in said
    Image.new('RGB', (2500, 5)).save(tmp_path / 'odd.png')
    monkeypatch.setitem(photos_resize.RESIZE, 'PNG', lambda im, data: 1 / 0)
    assert photos_resize.main([str(tmp_path / 'odd.png')]) == 1 and 'odd.png (not resized: division by zero)' in capsys.readouterr().out


def test_the_tracking_map_stays_at_full_size(tmp_path):
    assert photos_resize.full_size(os.path.join(photos_resize.ROOT, *next(iter(photos_resize.FULL_SIZE)).split('/')))
    assert not photos_resize.full_size(tmp_path / 'World Map Metadata.png')
