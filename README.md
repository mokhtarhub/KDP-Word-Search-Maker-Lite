# KDP Word Search Maker (Lite)

A small, free Python tool that turns a list of words into a complete **word search book** you can upload to **Amazon KDP**:
the inside pages (`interior.pdf`) and the full-wrap cover (`cover.pdf`).

## What it makes
- Title page, copyright page and a "How to Play" page
- One puzzle per page, with the word list under the grid
- Solution pages at the back (4 per page, every word highlighted) and page numbers
- A full-wrap cover (back + spine + front), sized for your page count
- Every puzzle is checked: each word appears in its grid exactly once

## Easiest way: with Claude
1. Click the green **Code** button above, then **Download ZIP**, and extract it.
2. Open the Claude app, start a new chat and choose the extracted folder.
3. Ask: *"Make me a word search book about food, 25 puzzles, medium level, using the tool in this folder."*
4. You get a new folder with `interior.pdf` and `cover.pdf`.

## Free way: with Python
```
pip install -r requirements.txt
python make_book.py my_book.json
```
Copy `examples/animals.json`, rename it, and change the title, words and settings. Full details are in **README.txt**.

## KDP settings
Paperback · Black & white interior · White paper · 8.5 x 11 in · No bleed · Matte or Glossy cover.
Always check the cover size with KDP's cover calculator. If AI wrote your word lists, answer **Yes** to KDP's AI question.
Don't use brand names, cartoon characters or famous people.

## License
Free to use for your own books. Fonts: DejaVu Sans (license in `fonts/`).
