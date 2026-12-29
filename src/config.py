"""The only file to edit for names, title and price. Rebuild with ./build.sh"""
TITLE = "Get Up and Solve"
SUBTITLE = "The 30-Day Screen-Free Activity Book for Adults: 5-Minute Movement Breaks & Brain Puzzles"
AUTHOR = "Eugene Garcia"
YEAR = "2027"
PAGES = 106
PRICE = 11.99

# Page plan. Everything that prints a page number reads it from here.
CONTENTS, WELCOME, HOW, ONE_DAY, START, SWAPS = 3, 5, 6, 7, 8, 9
DAY1 = 10                      # an even page, so the rule and the puzzle face each other
KEEPERS = DAY1 + 90            # Day 31 and After, then the tracker, then Congratulations
TRACKER, CLOSING = KEEPERS + 1, KEEPERS + 2
SOLUTIONS = CLOSING + 1        # four pages, after the closing page
assert DAY1 % 2 == 0 and SOLUTIONS + 3 == PAGES and PAGES % 2 == 0


def first_page(day):
    """Page of the rule and movement. The puzzle is on the next page and the check-in on the one after."""
    return DAY1 + 3 * (day - 1)
