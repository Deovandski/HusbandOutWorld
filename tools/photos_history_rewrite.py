"""Drops old versions of pictures, and the art programs' source files, from the repo's git history (#156).

What goes: the full-size originals tools/photos_resize.py replaced, the copies from before tools/strip_gps.py took
their location out (anyone who clones the repo can read those), and with --drop-art-sources every GIMP/Clip
Studio/TIFF/Photoshop/Krita source file in every commit (Deo's ruling 4: they live on his home server; the list is
content/art-sources.json).

THIS REWRITES HISTORY. Every commit from the first changed one gets a new hash, so it never runs on a working copy and
it never pushes. It works on a separate `git clone --mirror`, and the push is done by hand (or by the .ps1) once the
report has been read. The files on main today (and on the site) are kept byte for byte: it stops if main's files
would change.

Steps (Deo runs them, after the scripts' pull request merges; tools/photos_history_rewrite.ps1 does all of it on
Windows, step by step, with checks and a typed word before each change):
  0. Merge or close every open pull request. Strip GPS, resize and remove the art sources on main first
     (tools/strip_gps.py, tools/photos_resize.py, git rm), or only the older versions go.
  1. git clone --mirror https://github.com/Deovandski/HusbandOutWorld.git hoow-rewrite.git
  2. python tools/photos_history_rewrite.py ../hoow-rewrite.git --drop-art-sources            (report only)
  3. python tools/photos_history_rewrite.py ../hoow-rewrite.git --drop-art-sources --apply    (rewrites the mirror)
  4. Let main take a force push for a moment (Settings > Rules or Branches), then from the mirror:
       git push --force --mirror origin
     Pushes to refs/pull/* are refused: GitHub keeps those read-only. That's expected (see 6).
  5. Everywhere the repo is cloned (Deo's computer, any Claude session), delete the old clone or refresh it in place
     (CLAUDE.md, "Photos"). Never push from an old clone: one pull and push brings everything dropped back.
  6. Ask GitHub Support to purge the cached views and pull request refs that still point at the old commits
     (location data counts as sensitive): the request is written to github-support-request.txt in the mirror.

Options:
  --apply                    rewrite the mirror (without it: report only, nothing changes)
  --include-deleted          also drop every picture that's no longer on main, with or without a location
  --drop-art-sources         also drop every art source file (.xcf .clip .tif .tiff .psd .kra) in every commit; they
                             must be off main already (with --apply)
  --export-art-history DIR   before anything else, copy each older version of an art source file (one whose SHA-256
                             isn't in main's content/art-sources.json) to DIR/_history/<date>_<short sha>/<path>
                             (date and commit where that version first appeared), checking each copy's hash

Needs git-filter-repo 2.47 or newer (pip install --upgrade git-filter-repo) and Pillow (tools/requirements.txt).
Ported from Deovandski/Deovandski (scripts/photos-history-rewrite.mjs, #404).
"""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strip_gps import has_gps  # noqa: E402
from photos_resize import FULL_SIZE  # noqa: E402

MAIN = 'refs/heads/main'
MAX = 2400
PICTURE = re.compile(r'\.(jpe?g|png|gif|webp|heic|heif|avif)$', re.I)
JPEG = re.compile(r'\.jpe?g$', re.I)
ART = re.compile(r'\.(xcf|clip|tiff?|psd|kra)$', re.I)
ART_GLOBS = ['*.xcf', '*.clip', '*.tif', '*.tiff', '*.psd', '*.kra', '*.XCF', '*.CLIP', '*.TIF', '*.TIFF', '*.PSD', '*.KRA']
MANIFEST = 'content/art-sources.json'


def die(msg):
    print(f'photos_history_rewrite: {msg}', file=sys.stderr)
    sys.exit(2)


class Repo:
    def __init__(self, path):
        self.dir = path
        self._batch = None

    def git(self, *args, check=True):
        r = subprocess.run(['git', '-C', self.dir, *args], capture_output=True)
        if check and r.returncode:
            die(f'git {" ".join(args)} failed: {r.stderr.decode(errors="replace").strip()}')
        return r.stdout.decode('utf-8', errors='surrogateescape')

    def blob(self, sha):
        """One blob's bytes, through a long-running `git cat-file --batch` (fast for thousands of blobs)."""
        if self._batch is None:
            self._batch = subprocess.Popen(['git', '-C', self.dir, 'cat-file', '--batch'], stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE)
        self._batch.stdin.write(sha.encode() + b'\n')
        self._batch.stdin.flush()
        header = self._batch.stdout.readline().split()
        if len(header) < 3:
            die(f'blob {sha} is missing from the mirror')
        data = self._batch.stdout.read(int(header[2]))
        self._batch.stdout.read(1)  # the newline after each object
        return data

    def close(self):
        if self._batch:
            self._batch.stdin.close()
            self._batch.wait()
            self._batch = None

    def packed(self):
        m = re.search(r'size-pack: (\d+)', self.git('count-objects', '-v'))
        return int(m.group(1)) * 1024 if m else 0


def gb(n):
    return f'{n / 1e9:.2f} GB'


def long_side(data):
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(io.BytesIO(data)) as im:
            return max(im.size)
    except Exception:
        return 0


def history_blobs(repo):
    """Every blob in history (all refs) with one path it was seen at, and its size."""
    paths = {}
    for line in repo.git('rev-list', '--objects', '--all').splitlines():
        sha, _, path = line.partition(' ')
        if path:
            paths[sha] = path
    r = subprocess.run(['git', '-C', repo.dir, 'cat-file', '--batch-check=%(objectname) %(objecttype) %(objectsize)'],
                       input=('\n'.join(paths) + '\n').encode(), capture_output=True)
    out = {}
    for line in r.stdout.decode().splitlines():
        sha, kind, size = line.split(' ')
        if kind == 'blob':
            out[sha] = (paths[sha], int(size))
    return out


def art_first_seen(repo):
    """For each art source blob: (date, short commit, path) of the oldest commit where that version appears."""
    seen = {}
    log = repo.git('log', '--all', '--reverse', '--format=C %h %cs', '--raw', '--no-abbrev', '--no-renames', '--', *ART_GLOBS)
    commit = date = None
    for line in log.splitlines():
        if line.startswith('C '):
            _, commit, date = line.split(' ', 2)
        elif line.startswith(':'):
            meta, _, path = line.partition('\t')
            new = meta.split()[3]
            if set(new) != {'0'} and new not in seen:
                seen[new] = (date, commit, path)
    return seen


def export_art_history(repo, blobs, manifest_hashes, folder):
    """Copies older versions of art sources (not in the manifest) to folder/_history/<date>_<sha>/<path>, verified."""
    first = art_first_seen(repo)
    n = size = 0
    for sha, (path, sz) in sorted(blobs.items(), key=lambda kv: kv[1][0]):
        if not ART.search(path):
            continue
        data = repo.blob(sha)
        digest = hashlib.sha256(data).hexdigest()
        if digest in manifest_hashes:
            continue  # the version on main: backed up from the work clone (-ArtBackup)
        date, commit, where = first.get(sha, ('unknown', sha[:7], path))
        dst = os.path.join(folder, '_history', f'{date}_{commit}', *where.split('/'))
        if os.path.exists(dst) and hashlib.sha256(open(dst, 'rb').read()).hexdigest() == digest:
            n += 1
            size += sz
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'wb') as fh:
            fh.write(data)
        if hashlib.sha256(open(dst, 'rb').read()).hexdigest() != digest:
            die(f"the copy of {where} at {dst} doesn't match. Nothing was rewritten; check the backup folder.")
        n += 1
        size += sz
    print(f'Exported {n} older versions of art source files ({gb(size)}) to {os.path.join(folder, "_history")}, every hash checked.')


def filter_repo_cmd():
    """git-filter-repo 2.47+ as `git filter-repo`, or through Python when pip's Scripts folder isn't on PATH."""
    for cmd in (['git', 'filter-repo'], [sys.executable, '-m', 'git_filter_repo'], ['python', '-m', 'git_filter_repo'],
                ['py', '-m', 'git_filter_repo'], ['python3', '-m', 'git_filter_repo']):
        try:
            r = subprocess.run(cmd + ['-h'], capture_output=True, text=True)
        except OSError:
            continue
        if '--sensitive-data-removal' in r.stdout:
            return cmd
    return None


def main(argv):
    flags = {a for a in argv if a.startswith('--')}
    rest = [a for a in argv if not a.startswith('--')]
    export_dir = None
    if '--export-art-history' in argv:
        i = argv.index('--export-art-history')
        if i + 1 >= len(argv):
            die('--export-art-history needs a folder')
        export_dir = argv[i + 1]
        rest.remove(export_dir)
    if len(rest) != 1:
        print('Usage: python tools/photos_history_rewrite.py <path to a fresh `git clone --mirror`> [--apply] '
              '[--include-deleted] [--drop-art-sources] [--export-art-history <folder>]', file=sys.stderr)
        return 2
    apply, deleted, art = '--apply' in flags, '--include-deleted' in flags, '--drop-art-sources' in flags
    repo = Repo(os.path.abspath(rest[0]))

    # Only ever a bare mirror: never the working copy you edit in.
    if repo.git('rev-parse', '--is-bare-repository', check=False).strip() != 'true':
        die(f"{repo.dir} isn't a bare mirror. Make one with: git clone --mirror https://github.com/Deovandski/HusbandOutWorld.git")
    main_tree = repo.git('rev-parse', f'{MAIN}^{{tree}}').strip()

    # Every blob on main today stays, wherever else it appears.
    head = {}
    for line in repo.git('ls-tree', '-r', '-l', '-z', MAIN).split('\0'):
        if not line:
            continue
        meta, _, path = line.partition('\t')
        _, kind, sha, size = meta.split()
        if kind == 'blob':
            head[path] = (sha, int(size))
    keep = {sha for sha, _ in head.values()}
    art_on_main = {p: s for p, s in head.items() if ART.search(p)}

    manifest_hashes = set()
    if MANIFEST in head:
        try:
            manifest_hashes = {f['sha256'] for f in json.loads(repo.blob(head[MANIFEST][0]))['files']}
        except Exception:
            print(f'Note: {MANIFEST} on main could not be read.')

    print('Reading the whole history (this takes a few minutes on a repo this size)...')
    blobs = history_blobs(repo)
    drop, size = [], 0
    older = gone = gone_gps = with_gps = 0
    gps_before = 0
    art_all = art_older = art_off_main = 0
    art_all_size = art_older_size = 0
    for sha, (path, sz) in blobs.items():
        if ART.search(path):
            art_all += 1
            art_all_size += sz
            is_main = sha in keep
            if manifest_hashes:
                is_older = hashlib.sha256(repo.blob(sha)).hexdigest() not in manifest_hashes
            else:
                is_older = not is_main
            if is_older:
                art_older += 1
                art_older_size += sz
            art_off_main += not is_main
            if art and not is_main:
                drop.append(sha)
                size += sz
            continue
        if not PICTURE.search(path):
            continue
        gps = bool(JPEG.search(path)) and has_gps(repo.blob(sha))
        gps_before += gps
        if sha in keep:
            continue
        if path in head:
            older += 1
        elif gps:
            gone_gps += 1
        elif deleted:
            gone += 1
        else:
            continue
        with_gps += gps
        drop.append(sha)
        size += sz

    # What's still to do on main (photos_resize.py / strip_gps.py / git rm before the rewrite).
    big_on_main = gps_on_main = 0
    for path, (sha, _) in head.items():
        if not path.startswith('Legacy/') or not PICTURE.search(path):
            continue
        data = repo.blob(sha)
        if path not in FULL_SIZE and long_side(data) > MAX:
            big_on_main += 1
        if JPEG.search(path) and has_gps(data):
            gps_on_main += 1

    total = repo.packed()
    print(f'Mirror: {repo.dir} ({gb(total)} packed, main at {repo.git("rev-parse", "--short", MAIN).strip()})')
    print(f'Pictures in history holding GPS coordinates (every version): {gps_before}')
    print(f'To drop: {len(drop)} blobs, {gb(size)} before compression')
    print(f'  {older} older versions of pictures still on main (resized originals, copies from before GPS was stripped)')
    print(f'  {gone_gps} pictures no longer on main that still hold GPS coordinates')
    if deleted:
        print(f'  {gone} other pictures no longer on main')
    else:
        print('  (other pictures no longer on main are kept; add --include-deleted to drop them too)')
    print(f'  {with_gps} of those pictures hold GPS coordinates')
    print(f'Art source files (.xcf .clip .tif .tiff .psd .kra) in history: {art_all} distinct versions, {gb(art_all_size)}')
    print(f'  on main now: {len(art_on_main)} files, {gb(sum(s for _, s in art_on_main.values()))} (identical files count once above)')
    print(f'  older versions (not the ones listed in {MANIFEST}): {art_older}, {gb(art_older_size)}')
    if art:
        print(f'  to drop from every commit: {art_off_main} versions (every version not on main)')
    else:
        print('  (kept; add --drop-art-sources to drop them)')
    print(f'Kept: every file on main as it is today ({len(head)} files).')
    if big_on_main:
        print(f'Note: {big_on_main} pictures on main are still over {MAX}px. Resize them first (tools/photos_resize.py) '
              'if you want their full-size versions out of history too.')
    if gps_on_main:
        print(f'Note: {gps_on_main} photos on main still hold GPS coordinates. Strip them first (tools/strip_gps.py).')
    if art and art_on_main:
        print(f'Note: {len(art_on_main)} art source files are still on main. Remove them from main first (after backing '
              'them up); --apply refuses until then.')

    if export_dir:
        export_art_history(repo, blobs, manifest_hashes, export_dir)

    listfile = os.path.join(repo.dir, 'blobs-to-drop.txt')
    with open(listfile, 'w') as fh:
        fh.write('\n'.join(drop) + '\n')
    repo.close()
    if not apply:
        print(f'\nReport only: nothing changed. The list is in {listfile}. Run again with --apply to rewrite this mirror.')
        return 0
    if art and art_on_main:
        die('art source files are still on main. Back them up, remove them from main, push, and mirror again.')
    if not drop:
        print('Nothing to drop.')
        return 0

    cmd = filter_repo_cmd()
    if not cmd:
        die('git-filter-repo 2.47 or newer not found. Install it with: pip install --upgrade git-filter-repo')
    print('\nRewriting the mirror with git-filter-repo...')
    r = subprocess.run(cmd + ['--sensitive-data-removal', '--strip-blobs-with-ids', listfile], cwd=repo.dir)
    if r.returncode:
        die('git-filter-repo failed; the mirror may be half-done. Delete it and clone a fresh one before trying again.')
    if repo.git('rev-parse', f'{MAIN}^{{tree}}').strip() != main_tree:
        die("main's files changed in the rewrite. Don't push this mirror; delete it and report the problem.")

    # Check the result: nothing with GPS left in history, no art sources left.
    left_gps = left_art = 0
    for sha, (path, _) in history_blobs(repo).items():
        if ART.search(path):
            left_art += 1
        elif JPEG.search(path) and sha not in keep and has_gps(repo.blob(sha)):
            left_gps += 1
    repo.close()
    after = repo.packed()
    print(f"\nDone. main's files are identical. Packed size {gb(total)} -> {gb(after)}.")
    kept = '' if art else ' (kept: --drop-art-sources not given)'
    print(f'Pictures with GPS left in history (outside main): {left_gps}. Art source files left in history: {left_art}{kept}.')

    # The request for GitHub Support (step 6), filled in from what git-filter-repo wrote.
    def fr(name):
        try:
            return open(os.path.join(repo.dir, 'filter-repo', name), encoding='utf-8').read()
        except OSError:
            return ''
    firsts = [l.split(' ')[0] for l in fr('first-changed-commits').split('\n') if l.strip()]
    prs = len([l for l in fr('changed-refs').split('\n') if re.match(r'^refs/pull/\d+/head$', l)])
    request = os.path.join(repo.dir, 'github-support-request.txt')
    with open(request, 'w', encoding='utf-8') as fh:
        fh.write('Subject: Remove cached views and pull request references after a sensitive data removal '
                 '(Deovandski/HusbandOutWorld)\n\n'
                 'I rewrote the history of github.com/Deovandski/HusbandOutWorld with git-filter-repo --sensitive-data-removal\n'
                 'to remove old versions of photos that carried GPS location data, and force-pushed the result.\n'
                 'Please remove the cached views and the pull request references that still point at the old commits, and\n'
                 'run garbage collection, so the location data is no longer reachable.\n\n'
                 f'First Changed Commit(s): {", ".join(firsts) or "(see filter-repo/first-changed-commits)"}\n'
                 f'Pull requests whose refs point at rewritten commits: {prs}\n')
    print(f'The request for GitHub Support is ready in {request} (step 6).')
    print('Nothing is pushed yet. Next: steps 4 to 6 at the top of tools/photos_history_rewrite.py.')
    if left_gps or (art and left_art):  # art sources only count as "should be gone" when asked to drop them
        die('something that should be gone is still in history. Don\'t push; report the problem.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
