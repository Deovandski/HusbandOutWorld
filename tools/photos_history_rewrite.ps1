<#
.SYNOPSIS
  #156: strips GPS from the photos in Legacy/, shrinks every picture over 2400px, moves the art programs' source
  files to Deo's home server, then drops all the old versions (and every copy with a location) from git history.
  One run, step by step, with a check and a typed confirmation before anything changes.

.DESCRIPTION
  Works in a folder of its own (a fresh clone and a mirror), never in your working copy.
    1. Checks the tools: git, Python with Pillow, git-filter-repo 2.47+ (offers to install it with pip), free space,
       and lists open pull requests and other branches with gh when gh is installed.
    2. Checks the art backup folder (-ArtBackup): it must exist and take a test file.
    3. Clones main in full (about 5 GB today) and, in that clone: strips GPS (tools/strip_gps.py), shrinks
       pictures over 2400px (tools/photos_resize.py), backs up the art source files to -ArtBackup and checks every
       SHA-256 against content/art-sources.json (tools/art_sources.py), then removes them (git rm). Two commits,
       pushed to main or to a branch for a pull request.
    4. Mirrors the whole history (about 3.7 GB today) and reports what would go (tools/photos_history_rewrite.py).
       With -ArtBackupHistory, it also copies every older version of an art source file to -ArtBackup\_history.
    5. Rewrites the mirror. main's files must come out identical, or it stops.
    6. Force-pushes the new history, checks that GitHub has it on every branch, and tells you what's left:
       turning force push back off, refreshing every clone, and the GitHub Support request (written for you).
  Without -ArtBackup, the art source files are left alone: nothing is deleted, and they stay in history.
  A log of the run is kept in the work folder (run.log).

.PARAMETER ArtBackup
  A folder on (or mapped to) the home server for the art source files, for example \\homeserver\share\HusbandOutWorld-art
  or Z:\HusbandOutWorld-art. Copies already there are kept when their SHA-256 matches.

.PARAMETER ArtBackupHistory
  Also copy each older version of an art source file found in history to <ArtBackup>\_history\<date>_<commit>\<path>
  before the rewrite (needs -ArtBackup).

.PARAMETER ReportOnly
  Check and report only: nothing is changed, copied, rewritten or pushed. Start with this.

.PARAMETER IncludeDeleted
  Also drop every picture that's no longer on main (removed or renamed), not only the ones with a location.

.PARAMETER SkipResize
  Don't shrink pictures; only strip GPS, move the art sources and clean up history.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\tools\photos_history_rewrite.ps1 -ArtBackup Z:\HusbandOutWorld-art -ReportOnly

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\tools\photos_history_rewrite.ps1 -ArtBackup Z:\HusbandOutWorld-art
#>
[CmdletBinding()]
param(
  [string]$Repo = 'https://github.com/Deovandski/HusbandOutWorld.git',
  [string]$WorkDir = (Join-Path ([IO.Path]::GetTempPath()) 'hoow-photo-cleanup'),
  [string]$ArtBackup = '',
  [switch]$ArtBackupHistory,
  [switch]$ReportOnly,
  [switch]$IncludeDeleted,
  [switch]$SkipResize
)

Set-StrictMode -Version 2
# git writes its progress to stderr, so errors are judged by exit codes, checked by hand below.
$ErrorActionPreference = 'Continue'
$RepoSlug = 'Deovandski/HusbandOutWorld'
$RepoPage = "https://github.com/$RepoSlug"
$Transcript = $false

function Write-Step([string]$Text) { Write-Host ''; Write-Host "== $Text" -ForegroundColor Cyan }
function Write-Ok([string]$Text) { Write-Host "   $Text" -ForegroundColor Green }
function Write-Note([string]$Text) { Write-Host "   $Text" -ForegroundColor Yellow }
function Stop-Run([string]$Text, [int]$Code = 1) {
  Write-Host ''
  if ($Code -eq 0) { Write-Host $Text -ForegroundColor Green } else { Write-Host $Text -ForegroundColor Red }
  if ($script:Transcript) { try { Stop-Transcript | Out-Null } catch { } }
  exit $Code
}
function Confirm-Word([string]$Word, [string]$Question) {
  $answer = Read-Host "$Question Type $Word to go on (anything else stops)"
  if ($answer -cne $Word) { Stop-Run 'Stopped. Nothing past this point was changed.' }
}
# Runs a program, shows its output, and returns its exit code (stops the run on failure unless -AllowFail).
function Invoke-Tool {
  param([string]$Exe, [string[]]$ArgList, [switch]$AllowFail)
  & $Exe @ArgList | Out-Host
  $code = $LASTEXITCODE
  if ($code -ne 0 -and -not $AllowFail) { Stop-Run "Failed (exit $code): $Exe $($ArgList -join ' ')" }
  return $code
}
function Get-FreeGB([string]$Path) {
  try {
    $full = [IO.Path]::GetFullPath($Path)
    $root = [IO.Path]::GetPathRoot($full)
    $drive = New-Object IO.DriveInfo($root)
    return [math]::Round($drive.AvailableFreeSpace / 1GB, 1)
  } catch { return -1 }
}

$UseArt = $ArtBackup -ne ''
if ($ArtBackupHistory -and -not $UseArt) { Stop-Run '-ArtBackupHistory needs -ArtBackup <folder>.' }

# ------------------------------------------------------------------------------------------------- 1. tools
Write-Step '1. Checking the tools'
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Stop-Run "git isn't installed, or isn't on PATH." }
Write-Ok (& git --version)

$Python = $null
foreach ($candidate in @('python', 'py', 'python3')) {
  if (Get-Command $candidate -ErrorAction SilentlyContinue) {
    & $candidate --version *> $null
    if ($LASTEXITCODE -eq 0) { $Python = $candidate; break }
  }
}
if (-not $Python) { Stop-Run 'Python 3 is needed. Install it from python.org (tick "Add python.exe to PATH"), then run this again.' }
Write-Ok ((& $Python --version) -join ' ')

function Test-FilterRepo {
  $help = (& git filter-repo -h 2>$null) -join "`n"
  if ($help -match 'sensitive-data-removal') { return $true }
  $help = (& $script:Python -m git_filter_repo -h 2>$null) -join "`n"
  if ($help -match 'sensitive-data-removal') { return $true }
  return $false
}
if (-not (Test-FilterRepo)) {
  Write-Note 'git-filter-repo 2.47 or newer is missing (it does the history rewrite).'
  $yes = Read-Host 'Install it now with pip? [y/N]'
  if ($yes -notmatch '^[Yy]') { Stop-Run 'Install it with "pip install --upgrade git-filter-repo", then run this again.' }
  Invoke-Tool $Python @('-m', 'pip', 'install', '--upgrade', 'git-filter-repo') | Out-Null
  if (-not (Test-FilterRepo)) { Stop-Run 'git-filter-repo still not found after installing. Open a new PowerShell window and try again.' }
}
Write-Ok 'git-filter-repo 2.47+ found.'

$RepoGB = 4.0
if (Get-Command gh -ErrorAction SilentlyContinue) {
  $kb = (& gh api "repos/$RepoSlug" --jq '.size' 2>$null)
  if ($LASTEXITCODE -eq 0 -and $kb) { $RepoGB = [math]::Round([double]$kb / 1MB, 1) }
  $open = @(& gh pr list --repo $RepoSlug --state open --json number,title --jq '.[] | "#\(.number) \(.title)"' 2>$null)
  if ($LASTEXITCODE -eq 0) {
    if ($open.Count -gt 0) {
      Write-Note 'Open pull requests (a rewrite breaks them; merge or close them first):'
      foreach ($line in $open) { Write-Note "  $line" }
      if (-not $ReportOnly) { Confirm-Word 'OK' 'Go on anyway?' }
    } else { Write-Ok 'No open pull requests.' }
  } else { Write-Note "Couldn't list pull requests with gh. Check $RepoPage/pulls yourself: merge or close them first." }
} else { Write-Note "gh isn't installed: check $RepoPage/pulls yourself and merge or close open pull requests first." }
$branches = @(& git ls-remote --heads $Repo 2>$null | ForEach-Object { ($_ -split "\s+")[1] } | Where-Object { $_ -ne 'refs/heads/main' })
if ($branches.Count -gt 0) {
  Write-Note 'Branches other than main (they get rewritten too: allow them a force push, or delete them first):'
  foreach ($b in $branches) { Write-Note "  $b" }
}

# A folder left from an earlier run goes first, so its space counts as free.
if (Test-Path -LiteralPath $WorkDir) {
  Write-Note "$WorkDir is left from an earlier run."
  Confirm-Word 'DELETE' 'Delete it and start fresh?'
  Remove-Item -LiteralPath $WorkDir -Recurse -Force
}
New-Item -ItemType Directory -Path $WorkDir | Out-Null
Start-Transcript -Path (Join-Path $WorkDir 'run.log') | Out-Null
$Transcript = $true
Write-Ok "Working in $WorkDir"

# A full clone (about 5 GB), the mirror (about 1x the repo) and the rewrite's working space: about 4x the repo.
$NeedGB = [math]::Ceiling($RepoGB * 4)
$FreeGB = Get-FreeGB (Split-Path -Parent ([IO.Path]::GetFullPath($WorkDir)))
Write-Ok "The repo is about $RepoGB GB on GitHub; this run needs about $NeedGB GB free where it works ($WorkDir)."
if ($FreeGB -ge 0 -and $FreeGB -lt $NeedGB) {
  Stop-Run "Only $FreeGB GB free there. Free some space, or pick another drive with -WorkDir D:\hoow-photo-cleanup."
}
if ($FreeGB -ge 0) { Write-Ok "$FreeGB GB free." }

# ------------------------------------------------------------------------------------------------- 2. art backup
Write-Step '2. The art backup folder'
if ($UseArt) {
  if (-not (Test-Path -LiteralPath $ArtBackup -PathType Container)) {
    Stop-Run "$ArtBackup isn't there. Create the folder on the home server (or map the drive), then run this again."
  }
  $probe = Join-Path $ArtBackup ('.write-test-' + [guid]::NewGuid().ToString('N'))
  try {
    [IO.File]::WriteAllText($probe, 'test')
    Remove-Item -LiteralPath $probe -Force
  } catch { Stop-Run "Can't write to $ArtBackup. Check the share's permissions, then run this again." }
  Write-Ok "Art source files will be backed up to $ArtBackup, every SHA-256 checked, before any is removed."
  if ($ArtBackupHistory) { Write-Ok "Older versions found in history go to $(Join-Path $ArtBackup '_history')." }
} else {
  Write-Note 'No -ArtBackup folder: the art source files are left alone (nothing is deleted, and they stay in history).'
}

# ------------------------------------------------------------------------------------------------- 3. Legacy on main
Write-Step "3. Legacy on main (a full clone, about 5 GB: this takes a while)"
$Work = Join-Path $WorkDir 'work'
Invoke-Tool git @('-c', 'core.longpaths=true', 'clone', '--depth', '1', $Repo, $Work) | Out-Null
foreach ($file in @('tools/strip_gps.py', 'tools/photos_resize.py', 'tools/photos_history_rewrite.py', 'tools/art_sources.py', 'content/art-sources.json')) {
  if (-not (Test-Path -LiteralPath (Join-Path $Work $file))) { Stop-Run "main doesn't have $file yet. Merge the #156 pull request first, then run this again." }
}
$PhotosDone = $false
$ArtDone = $false
Push-Location $Work
try {
  & git config core.longpaths true
  # Only Pillow is needed here (not the website build's other packages, which may have no ready-made package for a
  # brand-new Python yet and would try to compile), and only as a ready-made package.
  & $Python -c 'import PIL' *> $null
  if ($LASTEXITCODE -eq 0) {
    Write-Ok 'Pillow is installed.'
  } else {
    Write-Ok 'Installing Pillow...'
    $pil = Invoke-Tool $Python @('-m', 'pip', 'install', '--quiet', '--only-binary=:all:', 'pillow>=12,<14') -AllowFail
    if ($pil -ne 0) { Stop-Run "pip couldn't install a ready-made Pillow for $((& $Python --version) -join ' '). Install Python 3.14 from python.org and run this again." }
  }

  # GPS first, then the resize (the resize drops GPS too, but the strip is the one that's checked).
  $gps = Invoke-Tool $Python @('tools/strip_gps.py', '--check') -AllowFail
  if ($gps -eq 0) { Write-Ok 'No photo carries a location.' }
  elseif ($ReportOnly) { Write-Note 'Report only: these would have their location removed.' }
  else {
    Confirm-Word 'STRIP' 'Remove the location (GPS) from these photos, in place?'
    Invoke-Tool $Python @('tools/strip_gps.py') | Out-Null
    Invoke-Tool $Python @('tools/strip_gps.py', '--check') | Out-Null
    $PhotosDone = $true
  }

  if ($SkipResize) {
    Write-Note 'Skipping the resize (-SkipResize).'
  } else {
    $big = Invoke-Tool $Python @('tools/photos_resize.py', '--check') -AllowFail
    if ($big -eq 0) { Write-Ok 'No picture is over 2400px.' }
    elseif ($ReportOnly) { Write-Note 'Report only: these would be shrunk to 2400px.' }
    else {
      Confirm-Word 'RESIZE' 'Shrink these pictures to 2400px on the long side (same format, upright, dates kept, PNG lossless)?'
      Invoke-Tool $Python @('tools/photos_resize.py') | Out-Null
      Invoke-Tool $Python @('tools/strip_gps.py', '--check') | Out-Null
      Invoke-Tool $Python @('tools/photos_resize.py', '--check') | Out-Null
      $PhotosDone = $true
    }
  }
  if ($PhotosDone) {
    $changed = @(& git status --porcelain -- Legacy).Count
    Write-Ok "$changed pictures changed."
    Invoke-Tool git @('add', '-A', '--', 'Legacy') | Out-Null
    Invoke-Tool git @('commit', '-q', '-m', 'Legacy: strip GPS and shrink pictures over 2400px (#156)', '-m',
      'python tools/strip_gps.py, then python tools/photos_resize.py: same paths and formats, turned upright, dates kept, PNG lossless, no location. Deo''s ruling in #156.') | Out-Null
  }

  $art = @(& git -c core.quotepath=false ls-files | Where-Object { $_ -match '\.(xcf|clip|tiff?|psd|kra)$' })
  if ($art.Count -eq 0) {
    Write-Ok 'No art source files on main.'
  } elseif (-not $UseArt) {
    Write-Note "$($art.Count) art source files on main: left alone (no -ArtBackup)."
  } elseif ($ReportOnly) {
    Write-Ok "$($art.Count) art source files on main would be backed up to $ArtBackup, then removed. What's there now:"
    Invoke-Tool $Python @('tools/art_sources.py', 'check', $ArtBackup) -AllowFail | Out-Null
  } else {
    Confirm-Word 'BACKUP' "Copy the $($art.Count) art source files to $ArtBackup and check every one?"
    Invoke-Tool $Python @('tools/art_sources.py', 'backup', $ArtBackup) | Out-Null
    Confirm-Word 'REMOVE' "Every copy matches. Remove the $($art.Count) art source files from the repo (git rm)?"
    Invoke-Tool $Python @('tools/art_sources.py', 'remove', $ArtBackup) | Out-Null
    Invoke-Tool git @('commit', '-q', '-m', 'Legacy: art sources move to Deo''s home server (#156)', '-m',
      'The art programs'' source files (listed with their SHA-256 in content/art-sources.json) are backed up on Deo''s home server, every hash checked, and leave the repo. Deo''s ruling in #156.') | Out-Null
    $ArtDone = $true
  }

  if ($PhotosDone -or $ArtDone) {
    $where = Read-Host 'Push straight to main (M), or to a branch for a pull request (B)? [M/B]'
    if ($where -match '^[Mm]') {
      $pushed = Invoke-Tool git @('push', 'origin', 'HEAD:main') -AllowFail
      if ($pushed -ne 0) { Stop-Run 'GitHub refused the push to main (branch rules?). Run again and pick B for a pull request.' }
      Write-Ok 'Pushed to main.'
    } else {
      Invoke-Tool git @('push', 'origin', 'HEAD:refs/heads/photos/cleanup-156') | Out-Null
      Write-Ok "Open the pull request: $RepoPage/compare/main...photos/cleanup-156?expand=1"
      Stop-Run 'Merge it, then run this script again: it will see main is done and go on to the history.' 0
    }
  }
} finally {
  Pop-Location
}
if (-not $ReportOnly) {
  # The full clone's pictures aren't needed past this point (it's pushed); free their space for the mirror.
  Remove-Item -LiteralPath (Join-Path $Work 'Legacy') -Recurse -Force -ErrorAction SilentlyContinue
}

# ------------------------------------------------------------------------------------------------- 4. report
Write-Step "4. Mirroring the whole history (about $RepoGB GB: this takes a while)"
$Mirror = Join-Path $WorkDir 'mirror.git'
# --no-local: a freshly packed copy even from a folder, as git-filter-repo insists (ignored for a URL).
Invoke-Tool git @('clone', '--mirror', '--no-local', $Repo, $Mirror) | Out-Null
$PyArgs = @((Join-Path $Work 'tools/photos_history_rewrite.py'), $Mirror)
if ($IncludeDeleted) { $PyArgs += '--include-deleted' }
if ($UseArt) { $PyArgs += '--drop-art-sources' }

Write-Step '5. What would go'
Invoke-Tool $Python $PyArgs | Out-Null
if ($ReportOnly) { Stop-Run 'Report only: nothing was changed, copied, rewritten or pushed. Run without -ReportOnly to do it.' 0 }
if ($ArtBackupHistory) {
  Confirm-Word 'EXPORT' "Copy the older versions of art source files to $(Join-Path $ArtBackup '_history')?"
  Invoke-Tool $Python ($PyArgs + @('--export-art-history', $ArtBackup)) | Out-Null
}

# ------------------------------------------------------------------------------------------------- 5. rewrite
Confirm-Word 'REWRITE' 'Rewrite the mirror''s history? (Nothing reaches GitHub yet.)'
Invoke-Tool $Python ($PyArgs + '--apply') | Out-Null

# ------------------------------------------------------------------------------------------------- 6. push
Write-Step '6. Pushing the new history to GitHub'
Write-Note 'This replaces the history of every branch on GitHub. Before you go on:'
Write-Note "  - In $RepoPage/settings/rules (or Settings > Branches), let main take a force push for now."
Write-Note '  - Make sure nobody (you, a Claude session) pushes anything until this is done.'
Confirm-Word 'PUSH' 'Force-push the rewritten history?'
$OutLog = Join-Path $WorkDir 'push-out.log'
$ErrLog = Join-Path $WorkDir 'push-err.log'
Start-Process -FilePath 'git' -ArgumentList "-C `"$Mirror`" push --force --mirror origin" -NoNewWindow -Wait `
  -RedirectStandardOutput $OutLog -RedirectStandardError $ErrLog | Out-Null
$lines = @(Get-Content -LiteralPath $OutLog, $ErrLog)
$lines | Out-Host
# GitHub keeps refs/pull/* read-only, so those always come back rejected. Anything else rejected is a real problem.
$rejected = @($lines | Where-Object { $_ -match '\[(remote )?rejected\]' })
$pullRefs = @($rejected | Where-Object { $_ -match 'refs/pull/' })
$problems = @($rejected | Where-Object { $_ -notmatch 'refs/pull/' })
Write-Ok "$($pullRefs.Count) pull request refs refused, as expected (GitHub keeps them read-only)."
if ($problems.Count -gt 0) {
  Write-Note 'These were refused too:'
  foreach ($line in $problems) { Write-Note "  $line" }
}
# Every branch on GitHub must now point at the rewritten commits.
$localRefs = @{}
foreach ($line in (& git -C $Mirror for-each-ref --format='%(refname) %(objectname)' refs/heads)) {
  $parts = $line -split ' '
  $localRefs[$parts[0]] = $parts[1]
}
$wrong = @()
foreach ($line in (& git ls-remote --heads $Repo)) {
  $parts = $line -split "\s+"
  if ($localRefs.ContainsKey($parts[1]) -and $localRefs[$parts[1]] -ne $parts[0]) { $wrong += $parts[1] }
}
if ($wrong.Count -gt 0 -or $problems.Count -gt 0) {
  Stop-Run ("GitHub doesn't have the new history for: $($wrong -join ', '). Allow force push on those branches, then push again from the " +
    "mirror: git -C `"$Mirror`" push --force --mirror origin")
}
Write-Ok 'GitHub has the new history on every branch.'

# ------------------------------------------------------------------------------------------------- what's left
Write-Step 'Done. Four things left for you'
Write-Host '   1. Turn force push on main back off in the repo settings.'
Write-Host '   2. Refresh the repo everywhere it lives. On this computer: rename the old folder (keep it until you''re sure),'
Write-Host "      then git clone $Repo. Never push from an old clone: it would bring everything dropped back."
Write-Host '      A Claude session with an old clone refreshes it in place (CLAUDE.md, "Photos"):'
Write-Host '        git fetch --depth=1 origin main; git checkout -B main FETCH_HEAD; delete the other branches;'
Write-Host '        git reflog expire --expire=now --all; git gc --prune=now'
$request = Join-Path $Mirror 'github-support-request.txt'
Write-Host '   3. Ask GitHub Support to purge the old pull request diffs and cached views (the old photos had locations):'
Write-Host "      https://support.github.com/request, with the text in $request"
if ($UseArt) {
  Write-Host "   4. The art source files now live only in $ArtBackup (checked against content/art-sources.json)."
  Write-Host '      Keep a second copy somewhere else if you can.'
} else {
  Write-Host '   4. The art source files are still in the repo (no -ArtBackup this time).'
}
$openIt = Read-Host 'Open the request text and the Support page now? [y/N]'
if ($openIt -match '^[Yy]') {
  Start-Process notepad.exe -ArgumentList "`"$request`""
  Start-Process 'https://support.github.com/request'
}
Stop-Run "All done. The work folder ($WorkDir) can be deleted once you're happy." 0
