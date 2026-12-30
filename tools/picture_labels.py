#!/usr/bin/env python3
"""The start of a novel picture's description says the volume, chapter and subchapter it opens (#626).

content/alt-text.json describes every illustration of the novel, and each description starts with where it belongs:
"Vol 2 Chapter III subchapter 1: …", "Vol 3 epilogue subchapter 1: …" (volume 1's leave the volume out). The volumes in
Legacy/ say where that is: a subchapter's heading holds its picture, under the heading of its chapter. The build compares
the two and stops on a difference, so that a list that slipped by one can't give 48 pictures the wrong chapter again.

  python tools/picture_labels.py          the same check, on its own
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOVELS = os.path.join(ROOT, 'Legacy', 'Behind The Scenes', 'Light Novel')
CHAPTER = re.compile(r'(?:#\s*)?\*\*\s*(?:(Chapter\s+[IVXL]+)\b|(Prologue|Epilogue)\b)', re.I)
PICTURE = re.compile(r'#\s*(\d+)\s*!\[[^\]]*\]\((Vol\d+/[^)]+)\)')


def expected():
    """{picture's path from the repository's root: the label its description starts with}, in the order of the books."""
    out = {}
    for path in sorted(glob.glob(os.path.join(NOVELS, 'Arc #*', 'Vol *.md'))):
        number = re.match(r'Vol (\d+)', os.path.basename(path)).group(1)
        part = None
        for line in open(path, encoding='utf-8'):
            if m := PICTURE.match(line):
                if not part:
                    raise SystemExit(f'{os.path.basename(path)}: no chapter heading before {m.group(2)}')
                src = os.path.relpath(os.path.join(os.path.dirname(path), m.group(2)), ROOT).replace(os.sep, '/')
                out[src] = f'Vol {number} {part} subchapter {m.group(1)}'
            elif m := CHAPTER.match(line):
                part = m.group(1) or m.group(2).lower()
    return out


def problems(alt):
    """What is wrong with the descriptions in `alt` (content/alt-text.json), one line each."""
    out = []
    for src, label in expected().items():
        text = alt.get(src, {}).get('alt')
        if not text:   # not described yet: the build has words of its own for that
            continue
        says = text.split(':')[0]
        # volume 1's descriptions leave the volume out
        if says.lower() not in (label.lower(), re.sub(r'^Vol 1 ', '', label).lower()):
            out.append(f'{src} says "{says}" and should say "{label}"')
    return out


def check(alt):
    """Stops the build when a description names the wrong chapter."""
    if wrong := problems(alt):
        raise SystemExit('content/alt-text.json: pictures of the novel with the wrong chapter:\n  ' + '\n  '.join(wrong))


if __name__ == '__main__':
    check(json.load(open(os.path.join(ROOT, 'content', 'alt-text.json'), encoding='utf-8')))
    print(f'{len(expected())} pictures of the novel, each described under its own chapter')
