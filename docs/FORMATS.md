# Sprite sheets and catalog

## File formats

The primary pack format is a transparent **PNG** in the v2 layout:
**1536 × 2288 px**, 8 columns and 11 rows, with **192 × 208 px** cells.
There are 73 occupied frames: 57 across the nine animation rows and 16
directional views across the last two rows. Unused cells stay transparent.
This is one sheet, not a stack of GIFs.

| Row (1-based) | Animation | Used frames |
| --- | --- | ---: |
| 1 | Idle | 6 |
| 2 | Run right | 8 |
| 3 | Run left | 8 |
| 4 | Wave | 4 |
| 5 | Jump | 5 |
| 6 | Failed | 8 |
| 7 | Waiting | 6 |
| 8 | Working | 6 |
| 9 | Review | 6 |
| 10–11 | Look directions | 16 |

Some web upload controls accept only the legacy **1536 × 1872 px** format.
For that control, use an explicitly labeled v1 sheet: retain the first nine
rows of the v2 art without resizing or shifting them. The 16 look poses
will not be included. If you have ImageMagick, convert a copy like this:

```sh
magick spritesheet.png -crop 1536x1872+0+0 +repage spritesheet-v1.png
```

Do not substitute a GIF or MP4 for a sprite sheet; those files are only
for previewing. See the [official Pets guide](https://learn.chatgpt.com/docs/pets)
for the current desktop and web options. The desktop app can also install
publicly hosted sheets through the official [Pets deep link](https://learn.chatgpt.com/docs/app/commands#pets).
It requires a public HTTPS image URL; include `spriteVersionNumber=2` for
a v2 sheet. Don't use it for a private file or expect a web chat to open it.

## Add a catalog entry

Put the sheet in `companions/<slug>/spritesheet.png`. Use a lower-case,
hyphenated slug and a unique English display name. Each entry has these keys:

```json
{
  "slug": "nature",
  "name": "Nature Hedgehog",
  "description": "Field notes, plants and gardening.",
  "spritesheet": "companions/nature/spritesheet.png"
}
```

The optional `preview` key, if present, must point to a real preview in the
same companion folder (`preview.png`). Only include entries whose art can be distributed
and is actually included. For offline suggestions, add weighed English and
French phrases to `topic_rules.json` and add a test for close matches.

Run `python3 scripts/check_catalog.py` to check catalog structure, relative
paths and v2 PNG headers. Play back animations and inspect the occupied
cells separately. The header check cannot spot stray pixels, a duplicated
limb, or a bad loop.
