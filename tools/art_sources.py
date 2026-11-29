"""The art programs' source files (GIMP .xcf, Clip Studio .clip, .tif, Photoshop .psd, Krita .kra) and where they live.

Deo's ruling (#156): "purge those source files as they will remain on my home server instead". They leave this repo
and its history, and content/art-sources.json keeps a list of every one that was here (path, size and SHA-256), so a
future session knows what existed and can check a copy against it. New ones are never committed (.gitignore, and the
check below in check.yml).

    python tools/art_sources.py manifest         write content/art-sources.json from the files in this checkout
                                                 (needs a full checkout, not the website build's sparse one)
    python tools/art_sources.py backup <folder>  copy each listed file into <folder> (same folders as in the repo),
                                                 keeping a copy already there if its SHA-256 matches, and check every
                                                 hash; any mismatch stops with exit 1 (used by photos_history_rewrite.ps1)
    python tools/art_sources.py check <folder>   check a backup folder against the list, copying nothing
    python tools/art_sources.py remove <folder>  check the backup in <folder> once more (every file, every hash), then
                                                 `git rm` the listed files from this checkout; stops without deleting
                                                 anything if a single copy is missing or different
    python tools/art_sources.py check-repo       for CI: exit 1 if git tracks an art source file that isn't in the list;
                                                 a warning while the listed ones are still in the repo
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, 'content', 'art-sources.json')
ART = re.compile(r'\.(xcf|clip|tiff?|psd|kra)$', re.I)
NOTE = ("The art programs' source files (GIMP .xcf, Clip Studio .clip, .tif) that were in this repo until #156. "
        "By Deo's ruling they live on his home server instead, not in the repo or its history. Each entry is the file's "
        "path in the repo, its size in bytes and its SHA-256, to check a copy against "
        "(python tools/art_sources.py check <folder>).")


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def tracked():
    out = subprocess.run(['git', '-C', ROOT, 'ls-files', '-z'], capture_output=True, check=True).stdout.decode('utf-8')
    return sorted(p for p in out.split('\0') if p and ART.search(p))


def load():
    with open(MANIFEST, encoding='utf-8') as fh:
        return json.load(fh)


def local(base, path):
    return os.path.join(base, *path.split('/'))


def cmd_manifest():
    files = []
    for p in tracked():
        f = local(ROOT, p)
        if not os.path.isfile(f):
            sys.exit(f'art_sources: {p} is tracked but not in this checkout (a sparse checkout?). Run it from a full clone.')
        # the file on disk must be the committed one
        blob = subprocess.run(['git', '-C', ROOT, 'hash-object', '--', p], capture_output=True, text=True, check=True).stdout.strip()
        staged = subprocess.run(['git', '-C', ROOT, 'ls-files', '-s', '--', p], capture_output=True, text=True, check=True).stdout.split()
        if not staged or staged[1] != blob:
            sys.exit(f"art_sources: {p} on disk isn't the committed version. Check it out cleanly first.")
        files.append({'path': p, 'size': os.path.getsize(f), 'sha256': sha256(f)})
    data = {'note': NOTE, 'location': "Deo's home server", 'issue': 'https://github.com/Deovandski/HusbandOutWorld/issues/156',
            'count': len(files), 'bytes': sum(f['size'] for f in files), 'files': files}
    with open(MANIFEST, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write('\n')
    print(f'art_sources: listed {len(files)} files ({data["bytes"] / 1e9:.2f} GB) in {os.path.relpath(MANIFEST, ROOT)}')
    return 0


def cmd_backup(folder, copy=True):
    data = load()
    listed = {f['path'] for f in data['files']}
    unlisted = [p for p in tracked() if p not in listed]
    if unlisted:
        print(f"art_sources: {len(unlisted)} art source file(s) in the repo aren't in {os.path.relpath(MANIFEST, ROOT)} "
              '(run: python tools/art_sources.py manifest):', file=sys.stderr)
        for p in unlisted:
            print(f'  {p}', file=sys.stderr)
        return 1
    kept = copied = missing = bad = 0
    for f in data['files']:
        dst = local(folder, f['path'])
        if os.path.isfile(dst) and os.path.getsize(dst) == f['size'] and sha256(dst) == f['sha256']:
            kept += 1
            continue
        if not copy:
            if os.path.exists(dst):
                bad += 1
                print(f"doesn't match: {dst}", file=sys.stderr)
            else:
                missing += 1
            continue
        src = local(ROOT, f['path'])
        if not os.path.isfile(src) or sha256(src) != f['sha256']:
            print(f"art_sources: {f['path']} in this checkout doesn't match the list. Stopped; nothing is deleted.", file=sys.stderr)
            return 1
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        if sha256(dst) != f['sha256']:
            print(f"art_sources: the copy at {dst} doesn't match after copying. Stopped; nothing is deleted.", file=sys.stderr)
            return 1
        copied += 1
    total = len(data['files'])
    if copy:
        print(f'art_sources: {total} files backed up in {folder} ({kept} already there, {copied} copied), every SHA-256 checked.')
        return 0
    print(f'art_sources: {kept} of {total} files are in {folder} with the right SHA-256; {missing} missing, {bad} different.')
    return 0 if kept == total else 1


def cmd_remove(folder):
    if cmd_backup(folder, copy=False) != 0:
        print('art_sources: the backup is incomplete, so nothing was removed.', file=sys.stderr)
        return 1
    files = [f['path'] for f in load()['files'] if f['path'] in set(tracked())]
    if not files:
        print('art_sources: none of the listed files are in the repo any more.')
        return 0
    subprocess.run(['git', '-C', ROOT, 'rm', '-q', '--pathspec-from-file=-', '--pathspec-file-nul'],
                   input=('\0'.join(files) + '\0').encode('utf-8'), check=True)
    left = tracked()
    if left:
        print(f'art_sources: {len(left)} art source file(s) are still tracked after git rm.', file=sys.stderr)
        return 1
    print(f'art_sources: removed {len(files)} files from the repo (git rm); their backup is checked.')
    return 0


def cmd_check_repo():
    files = tracked()
    listed = set()
    if os.path.exists(MANIFEST):
        listed = {f['path'] for f in load()['files']}
    new = [p for p in files if p not in listed]
    old = [p for p in files if p in listed]
    for p in new:
        print(f'::error file={p}::Art programs\' source files are never committed: they live on Deo\'s home server (#156).')
    if old:
        print(f'::warning::{len(old)} art source file(s) listed in content/art-sources.json are still in the repo, '
              'waiting for Deo\'s run of tools/photos_history_rewrite.ps1 (#156).')
    if new:
        print(f'{len(new)} art source file(s) committed. Remove them (git rm --cached) and keep them on the home server.')
        return 1
    print('art_sources: no new art source files in the repo.')
    return 0


def main(argv):
    if argv[:1] == ['manifest']:
        return cmd_manifest()
    if argv[:1] in (['backup'], ['check']) and len(argv) == 2:
        return cmd_backup(argv[1], copy=argv[0] == 'backup')
    if argv[:1] == ['remove'] and len(argv) == 2:
        return cmd_remove(argv[1])
    if argv[:1] == ['check-repo']:
        return cmd_check_repo()
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
