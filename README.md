# Get Up and Solve

Source and print files for a 100-page, 6 x 9 in, black-and-white activity book for US adults: 30 phone rules, 30 five-minute moves, 60 puzzles and doodles. Made for Amazon KDP paperback.

**Start with `docs/MARKET_AUDIT.md`.** It covers what threatens the project.

## What to upload

| File | Use |
|---|---|
| `interior.pdf` | KDP manuscript. 100 pages, 6 x 9 in, no bleed, fonts embedded |
| `cover_fullwrap.pdf` | KDP cover. 12.475 x 9.25 in, CMYK, barcode area clear |
| `docs/listing.md` | Title, keywords, categories, description, price |
| `docs/KDP_DISCLOSURE_NOTES.md` | Answers to KDP's AI questions |

**Not ready to upload until the author name is set.** It is a placeholder in `src/config.py`. It prints on pages 1, 2 and 100. The cover leaves it out until it is real, then adds it to the spine.

## Everything else

- `cover_front.jpg`, `cover/`: front image, concepts, mockup and inside pages for the listing
- `illustrations/`: 30 movement drawings and 30 rule icons, SVG and 300 dpi PNG
- `puzzles/`: puzzle data and `PUZZLE_VERIFICATION.csv`
- `manuscript.md`: every word, page by page
- `docs/`: market audit, review ledger, change log, assumptions, cover tournament, red team, launch notes, QA report
- `research/`: the raw market tables

## Rebuild

Needs Python 3.12, Google Chrome, Ghostscript and Poppler.

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
./build.sh
```

Set `CHROME` if Chrome is not at `/usr/local/bin/google-chrome`. The last step runs the checks and fails if any page breaks a rule.

| To change | Edit |
|---|---|
| Title, subtitle, author, year | `src/config.py` |
| Any words in the book | `src/content.py` |
| A movement drawing | `src/moves.py` |
| A puzzle | `src/puzzles.py`, then `PUZZLES=1 ./build.sh` |
| The cover | `src/cover.py` |

The big lettering on the cover and on page 1 is drawn for this title. A new title needs new lettering in `src/cover.py` and `src/book.py`. The build stops if you change only the config.

Fonts are Nunito Sans, Source Serif 4 and Atkinson Hyperlegible, all under the SIL Open Font License. The licenses are in `build/fonts/`.
