# Voice lines

Extra lines for characters who say little in the published books, written by Deovandski in each character's own voice (HusbandOutWorld-SoundAlike#28).

These lines are the author's own words, not lines from the books. Only Deovandski adds them.

## Who needs more

The [Sound-Alike](https://github.com/Deovandski/HusbandOutWorld-SoundAlike) shows its AI up to 40 real lines per character. These five have fewer (counted Dec 21, 2026):

| Character | Lines from the books | About how many more |
|---|---|---|
| Aurora | 7 | 33 |
| Maiara | 9 | 31 |
| Kaiana | 9 | 31 |
| Nina | 17 | 23 |
| Gabiro | 24 | 16 |

Everyday talk helps most: asking, refusing, teasing, complaining, at different lengths. Plot moments help less.

## How to write them

- One file per character, named by the Sound-Alike's id (`aurora.md`, `nina.md`, …).
- One line per bullet (`- ` or `* ` at the start of the line). Quote marks around a line are optional.
- Anything inside `<!-- -->` is skipped, so notes and examples can stay in the file.
- A file with no bullets adds nothing.

## Where they go

The Sound-Alike's `npm run lines -- --lore <path to HusbandOutWorld>` reads every bullet in this folder and adds it to that character's line bank. Under each answer it's labelled "Deovandski's voice notes" in place of a volume and chapter. Translated pages leave these lines out until they're translated.

This website doesn't read this folder.
