"""Turn a book file (JSON) into a KDP-ready word search book.

Usage:
    python make_book.py examples/animals.json

Creates a folder next to the JSON file with:
    interior.pdf   upload as the "Manuscript" (No bleed)
    cover.pdf      upload as the cover ("Upload a cover you already have")
"""
import json
import sys
from pathlib import Path

from wordsearch import make_puzzle
from book_pdf import build_interior, build_cover


def main(book_file):
    book_file = Path(book_file)
    book = json.loads(book_file.read_text(encoding="utf-8"))
    out = book_file.parent / (book_file.stem + "_output")
    out.mkdir(exist_ok=True)

    print(f"Building {len(book['puzzles'])} puzzles...")
    puzzles = []
    for k, item in enumerate(book["puzzles"]):
        try:
            puzzles.append(make_puzzle(item["title"], item["words"],
                                       size=book.get("grid_size", 15),
                                       difficulty=book.get("difficulty", "medium"),
                                       seed=k))
        except ValueError as e:
            print(f"Puzzle {k + 1} ({item['title']}): {e}")
            sys.exit(1)

    pages = build_interior(book, puzzles, out / "interior.pdf")
    if pages < 24:
        print(f"WARNING: {pages} pages. KDP paperbacks need at least 24 pages. Add more puzzles.")
    W, H, spine = build_cover(book, pages, out / "cover.pdf")

    print(f"Done! {pages} pages")
    print(f"Interior: {out / 'interior.pdf'}")
    print(f"Cover:    {out / 'cover.pdf'}  ({W:.3f} x {H:.3f} in, spine {spine:.3f} in)")
    print("Check the cover size with the KDP cover calculator before you upload.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python make_book.py path/to/book.json")
        sys.exit(1)
    main(sys.argv[1])
