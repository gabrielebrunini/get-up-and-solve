# QA report

**The files pass every automated check. The book is not ready to publish.** The author name is a placeholder, nobody has done the 30 moves with the book in hand, no qualified person has reviewed them, and no proof copy exists.

## Automated checks

Run on the finished PDFs by `src/qa.py`, December 27, 2026.

| Check | Result | Detail |
|---|---|---|
| Interior has exactly 100 pages | PASS | 100 |
| Every page is 6 x 9 in | PASS | {(432.0, 648.0)} |
| No ink outside the margins (150 dpi pixel scan, tolerance 0.012 in) | PASS | 100 pages clean |
| All interior fonts embedded | PASS | ['AtkinsonHyperlegible-Bold', 'AtkinsonHyperlegible-Regular', 'NunitoSans-Normal', 'NunitoSans-NormalBlack', 'NunitoSans-NormalBold', 'NunitoSans-NormalExtraBold', 'NunitoSans-NormalSemiBold', 'SourceSerif4Italic-11ptItalic', 'SourceSerif4Roman-11pt', 'SourceSerif4Roman-11ptBold'] |
| No raster images in the interior (vector art, so 300 dpi rule is met) | PASS | 0 |
| Smallest text is 9 pt or more | PASS | smallest 9.0 pt |
| Strokes are 1 pt or more | PASS | none thinner |
| Pure black and white, no gray fills | PASS | {(0.0, 0.0, 0.0), (1.0, 1.0, 1.0)} |
| Day number matches on pages A, B and C | PASS | 30 of 30 |
| Page numbers present on pages 2 to 100 | PASS | 99 of 99 |
| Every answer reference points to the page that holds the answer | PASS | 54 references |
| All 60 puzzle and drawing pages passed their independent check | PASS | 60 of 60 |
| Every movement fits in five minutes | PASS | 225 to 300 seconds |
| Word limits: rule 20, why 25, step 15, puzzle note 25 | PASS |  |
| Reading level is Grade 8 or below (Flesch-Kincaid) | PASS | days 1.3, front and back matter 3.8, hardest day page 3.6 (Day 2) |
| No banned words, brands, URLs or statistics in the interior | PASS | clean |
| No emoji and no exclamation marks in the interior | PASS | 0 exclamation marks |
| Cover is 12.475 x 9.25 in, one page | PASS | 12.475 x 9.250 |
| Cover fonts embedded | PASS |  |
| Cover claims clean | PASS | clean |
| Cover text at least 0.25 in inside trim, barcode box empty | PASS | all lines inside |
| Spine text stays inside the 0.1 in safe strip (within 0.01 in) | PASS | 0.080 in from left fold, 0.060 in from right fold |
| Barcode area is blank white | PASS | 255 |
| Background reaches all four bleed edges | PASS |  |
| Cover title and subtitle match the KDP fields | PASS |  |
| Title page carries the same title and subtitle | PASS |  |
| The old title is gone from the interior and cover | PASS |  |
| Description under 4,000 characters with tags | PASS | 1957 |
| Description claims clean | PASS | [] |
| Seven keyword slots, 50 characters or fewer, no title words | PASS | [42, 40, 46, 44, 47, 46, 43] |
| No word repeated across keyword slots | PASS | [] |

Layout was also checked in the browser before printing: no overflow, no overlaps, nothing outside the text block.

## Checked by reading

| Item | Result |
|---|---|
| Every page makes sense alone | Yes. Day 7 mentions page 4 and Day 30 mentions page 99. Neither needs the facing page |
| Each phone rule can be done in one day | Yes. Days 8, 11, 18, 22 and 25 change a setting or a habit that then stays, unless you undo it |
| No journaling | One optional word a day, and titles for the Day 21 doodles |
| Tone | One reading by me. Needs a human ear |
| Page appearance | All 100 pages viewed as images, most at small size |

## Things to know

- **The text scores far below the Grade 7 to 8 target.** The formula gives Grade 1 to 4, because steps are short and words are plain. I left it. Harder words would not help anyone do a stretch.
- **The movement checks are about time, not safety.** I wrote and drew the moves from general knowledge. I am not a qualified professional.
- **Cryptograms and scrambles** were checked against word lists. A reader with a rare word could still find a second answer.
- **The Day 23 round maze answer** is readable but tight. Look at it on the proof.
- **Puzzle times and stars** are estimates.
- **Cover sizes** match the KDP calculator output for 100 pages. KDP's own previewer has not seen the files. That needs an account.

## A person must check

1. **All 30 movements**, done with the book open, timed.
2. **The movement pages, by a physical therapist or certified trainer.** Ask about these first:
   - Day 1: chin tucks
   - Day 2: doorway chest stretch
   - Day 7: standing back lift
   - Day 10: leaning back over a chair
   - Day 16: single-leg balance
   - Day 19: dead bug
   - Day 25: split squat
   - Day 27: hip hinge
3. **A printed proof**: coral, spine text, answer pages, 9-point captions, show-through.
4. **KDP's previewer**, for both files.
5. **At least five puzzles of different kinds**, solved by hand on paper.
6. **The safety text on page 2**, ideally by a lawyer.
7. **A trademark search** for "get up and solve" on the USPTO site. ESPN holds a live mark for GET UP alone.
8. **Category names** inside KDP.
9. **The author name** on pages 1, 2 and 100, and in the copyright line.
