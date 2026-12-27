# Review ledger

Retrieved December 27, 2026.

**Limit:** Amazon hid review text behind sign-in, so none was read there. This ledger uses Amazon star breakdowns (FACT), plus reader comments on Goodreads, StoryGraph, Reddit and other retailer pages, mostly read as search excerpts. "Frequency" is therefore how often the theme came up in what I could reach, not a share of all reviews. A person with an Amazon login should read the 1 to 3 star reviews of the first five books below before launch.

## The ten most relevant books

| Book | Stars (ratings) | 5 / 4 / 3 / 2 / 1 star share | What readers said, where text was reachable |
|---|---|---|---|
| [The Brain Stack](https://www.amazon.com/dp/B0HPWM21F6) | 4.7 (65) | 79 / 19 / 0 / 0 / 2 | Text not accessible |
| [The Screen-Free Activity Book for Adults](https://www.amazon.com/dp/B0HM3Q8MZK) | 4.7 (23) | 88 / 6 / 0 / 0 / 6 | Text not accessible |
| [How to Break Up with Your Phone](https://www.amazon.com/dp/0593837169) | 4.6 (3,730) | 70 / 20 / 9 / 1 / 0 | "Common sense", too much journaling, repetitive, some days have nothing to do |
| [Brass Monkey Beyond Bored](https://www.amazon.com/dp/0735379556) | 4.2 (139) | 64 / 11 / 14 / 3 / 8 | A retailer review objected to crude language |
| [The Big Activity Book for Digital Detox](https://www.amazon.com/dp/0593085906) | 4.4 (33) | 70 / 16 / 9 / 0 / 5 | Humor too region-specific |
| [The Phone Addiction Workbook](https://www.amazon.com/dp/1612439039) | 4.2 (55) | 62 / 15 / 15 / 4 / 4 | Text not accessible |
| [Life Unplugged](https://www.amazon.com/dp/1631066730) | 4.6 (38) | 67 / 29 / 4 / 0 / 0 | Text not accessible |
| [Move More At Your Desk](https://www.amazon.com/dp/1786786079) | 4.7 (38) | 83 / 7 / 5 / 5 / 0 | Pictures not helpful, flipping between pages, padding, embarrassing to do at work |
| Chair yoga and senior strength titles (B0F27N4189, B0BRZ68DC4, B0C9S99PJH, Goodreads 137119142) | varies | not collected | Pictures do not match the words, dose missing, instructions split over pages |
| Self-published sudoku and puzzle titles (B0DKTMJ1KC, B0DBZMSLXG and r/sudoku threads) | varies | not collected | Puzzles with several solutions, tiny grids, unreadable answers |

## Complaints and what we did about them

| # | Complaint | Frequency | Severity | Our answer | Where |
|---|---|---|---|---|---|
| 1 | Puzzle has more than one solution, or none | High | Critical | Every puzzle is made and checked by code. Result for each is on file | Pages B and C, `puzzles/PUZZLE_VERIFICATION.csv` |
| 2 | Pictures do not match the instructions | High | Critical | One figure model draws all 30 moves. Three numbered panels match the numbered steps | Every page A |
| 3 | Could not tell where the arms and legs go | High | High | Same camera angle in all panels, near limb drawn solid over the far limb, arrows only where something moves | Every page A |
| 4 | "Minutes or seconds?" The dose is missing | Medium | High | Each page has a printed Dose line with seconds or counts, and all doses fit five minutes | Every page A |
| 5 | Had to flip pages to follow one exercise | Medium | High | Rule, picture, steps, dose and safety cue share one page | Every page A |
| 6 | Too much journaling, "so many feelings" | High | High | No prompts. The only writing is one optional word and optional screen-time numbers | Every page C |
| 7 | Common sense, padded | High | High | Rule in one sentence, reason in one line, two bullets. No theory chapters | Every page A |
| 8 | Some days give you nothing to do | Medium | Medium | Every day has a rule, a move and two puzzles | Pages 6 to 95 |
| 9 | Repetitive | Medium | Medium | 30 rules, 16 kinds of puzzle or drawing page, 30 different encouragement lines | Pages 6 to 95 |
| 10 | Filler pages | High | High | The half-empty tracker page was cut to half a page and a second puzzle was added | Every page C |
| 11 | Grids and answers too small | High | High | Big grids, digits at 14 points or more, and three solution pages instead of two | Pages B, 96 to 98 |
| 12 | Being compared to an addict felt insulting | Medium | High | The word is not used anywhere. No shame in the voice | Whole book, checked by script |
| 13 | Falling behind made me quit | Medium | High | Undated. "Missed a day? Resume at today, not at the start" | Page 3 |
| 14 | Awkward to do at work | Medium | Medium | Each move has a Where tag. Floor moves carry a chair or standing version | Every page A |
| 15 | Humor crude, or too local | Low | Medium | Mild jokes about phones and thumbs. No swearing. No references that need a US childhood | Whole book |
| 16 | "Kind of giving AI" | Medium | High | Consistent drawings from one model, checked puzzles, no stock phrases. Use of AI is disclosed to KDP | `docs/KDP_DISCLOSURE_NOTES.md` |
| 17 | "NOT large print" | Medium | High | We never say large print | Cover, listing |

## The one complaint we cannot design out

Some readers will say that they expected more pages. The book has 100 because the brief locks it. The listing states the page count and the number of puzzles so nobody is surprised.
