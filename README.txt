KDP WORD SEARCH MAKER (LITE)
============================

A small, free Python tool that turns a list of words into a complete word search
book you can upload to Amazon KDP: the inside pages (interior.pdf) and the cover
(cover.pdf).


WHAT IT MAKES
-------------
- A title page, a copyright page and a "How to Play" page
- One word search puzzle per page, with the word list under the grid
- Solution pages at the back (4 per page, every word highlighted)
- Page numbers
- A simple full-wrap cover (back + spine + front) in one color, sized for your
  page count, with your title, subtitle, author name and back text
- Every puzzle is checked: each word appears in its grid exactly once


WHAT YOU NEED
-------------
1. Python 3.9 or newer (python.org)
2. Two free libraries. Open a terminal in this folder and run:

       pip install -r requirements.txt


HOW TO USE IT
-------------
1. Copy examples/animals.json and rename it, for example my_book.json
2. Open it in any text editor and change:
     "title", "subtitle", "author", "year"
     "difficulty":  "easy"   = words go right or down only
                    "medium" = right, down and diagonal
                    "hard"   = any direction, including backwards
     "grid_size":   15 means a 15 x 15 grid (words must fit inside it)
     "cover_color": any color code, for example "#2E5A88"
     "back_text":   the paragraphs printed on the back cover
     "puzzles":     each puzzle has a "title" and a list of "words"
3. Run:

       python make_book.py my_book.json

4. Your files appear in a new folder called my_book_output:
       interior.pdf  ->  upload in KDP as the Manuscript
       cover.pdf     ->  upload in KDP with "Upload a cover you already have"


KDP SETTINGS TO CHOOSE
----------------------
- Ink and paper: Black & white interior, white paper
- Trim size: 8.5 x 11 in
- Bleed: No bleed
- Cover finish: Matte or Glossy


RULES AND TIPS
--------------
- KDP paperbacks need at least 24 pages. 25 puzzles make about 36 pages.
- Use 10 to 16 words per puzzle, 3 letters or longer.
- A word can't sit inside another word in the same puzzle (CAT and CATERPILLAR):
  it would be found twice. The tool tells you which word to change.
- Spine text is only added from 80 pages, because KDP doesn't allow it on thin books.
- Always compare the cover size the tool prints with KDP's cover calculator
  before uploading.
- KDP asks if you used AI. If AI helped you write the word lists, answer Yes.
- Don't use brand names, movie or cartoon characters, or famous people in your
  titles, word lists or keywords.


FILES IN THIS FOLDER
--------------------
make_book.py          run this
wordsearch.py         builds and checks the puzzles
book_pdf.py           draws the interior and the cover PDFs
requirements.txt      the two libraries to install
fonts/                DejaVu Sans (free font, license included)
examples/animals.json an example book with 25 puzzles
examples/animals_output/  the PDFs made from the example
