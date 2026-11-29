"""Makes the website's body font small (#155): the TeX Gyre Schola originals (site/fonts/source/*.otf, about 140 KB
each) become WOFF2 files cut down to the characters the site's text uses (site/fonts/hoow-schola-*.woff2), each with a
unicode-range in site/css/site.css, so a browser only downloads the part a page's text needs. Two parts per style:
"latin" (English and the other Latin-script languages) and "ext" (Vietnamese and other accented letters).
Ported from the Vraki West March Campaign's tools/fonts.py (its #38, a performance review of Deo's sites).
Run it again only if the site starts using new characters, and keep RANGES in step with site/css/site.css:
    pip install fonttools brotli
    python3 tools/fonts.py
The GUST Font License asks that changed fonts get new names, so the files and the fonts' own names start with
"HOOW" (#HusbandOutWorld); see site/fonts/MANIFEST-hoow.txt."""
import os
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'site', 'fonts', 'source')
OUT = os.path.join(ROOT, 'site', 'fonts')
# The characters the pages' Schola text uses, found by scanning the built site in every language (#155).
RANGES = {
    'latin': 'U+0000-00FF,U+0131,U+014C-014D,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0394,U+2000-206F,'
             'U+20AC,U+2122,U+2150-218F,U+2190-21FF,U+2212,U+2248,U+2264-2265',
    'ext': 'U+0100-0130,U+0132-014B,U+014E-0151,U+0154-024F,U+0300-036F,U+1E00-1EFF,U+20A0-20AB,U+20AD-20CF',
}
STYLES = {'regular': 'texgyreschola-regular.otf', 'bold': 'texgyreschola-bold.otf', 'italic': 'texgyreschola-italic.otf'}


def main():
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    opts.notdef_outline = True
    for style, src in STYLES.items():
        for part, unicodes in RANGES.items():
            font = TTFont(os.path.join(SRC, src))
            sub = subset.Subsetter(opts)
            sub.populate(unicodes=subset.parse_unicodes(unicodes))
            sub.subset(font)
            # New names, as the license asks: "TeX Gyre Schola" -> "HOOW Schola" (family, full and PostScript names).
            for rec in font['name'].names:
                if rec.nameID in (1, 3, 4, 6, 16, 18, 21):
                    rec.string = rec.toUnicode().replace('TeX Gyre ', 'HOOW ').replace('TeXGyre', 'HOOW').replace('texgyre', 'hoow')
            font.flavor = 'woff2'
            dst = f'hoow-schola-{style}{"" if part == "latin" else "-" + part}.woff2'
            font.save(os.path.join(OUT, dst))
            print(f'{dst}: {os.path.getsize(os.path.join(SRC, src)) // 1024} KB -> {os.path.getsize(os.path.join(OUT, dst)) // 1024} KB')


if __name__ == '__main__':
    main()
