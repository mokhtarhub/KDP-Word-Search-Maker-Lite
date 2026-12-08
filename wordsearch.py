"""Simple word search generator.

Builds a square grid, hides each word in it, fills the rest with random
letters, and checks that every word appears in the grid exactly once.
"""
import random
import re

DIRECTIONS = {
    "easy": [(0, 1), (1, 0)],                                   # right, down
    "medium": [(0, 1), (1, 0), (1, 1), (-1, 1)],                # + diagonals
    "hard": [(0, 1), (1, 0), (1, 1), (-1, 1),
             (0, -1), (-1, 0), (-1, -1), (1, -1)],              # + backwards
}
ALL_DIRECTIONS = DIRECTIONS["hard"]
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def clean(word):
    """Uppercase and remove spaces / punctuation: 'Ice Cream' -> 'ICECREAM'."""
    return re.sub(r"[^A-Z]", "", word.upper())


class Puzzle:
    def __init__(self, title, size, grid, placements):
        self.title = title
        self.size = size
        self.grid = grid              # list of rows, each a list of letters
        self.placements = placements  # (word, letters, row, col, dr, dc)

    @property
    def words(self):
        return sorted(p[0] for p in self.placements)


def count_in_grid(grid, letters):
    """How many times the letters appear in the grid, in any direction."""
    n = len(grid)
    found = set()
    for r in range(n):
        for c in range(n):
            for dr, dc in ALL_DIRECTIONS:
                cells = []
                for i, ch in enumerate(letters):
                    rr, cc = r + dr * i, c + dc * i
                    if not (0 <= rr < n and 0 <= cc < n) or grid[rr][cc] != ch:
                        break
                    cells.append((rr, cc))
                else:
                    found.add(frozenset(cells))
    return len(found)


def make_puzzle(title, words, size=15, difficulty="medium", seed=None, attempts=300):
    rng = random.Random(seed)
    dirs = DIRECTIONS[difficulty]
    entries = []
    for w in words:
        letters = clean(w)
        if len(letters) < 3:
            raise ValueError(f"'{w}' is too short (3 letters minimum)")
        if len(letters) > size:
            raise ValueError(f"'{w}' is longer than the {size}x{size} grid")
        entries.append((w.strip().upper(), letters))
    for _, a in entries:
        for _, b in entries:
            if a != b and a in b:
                raise ValueError(f"'{a}' is inside '{b}': it would be found twice, remove one")

    for _ in range(attempts):
        grid = [[None] * size for _ in range(size)]
        placements = []
        ok = True
        for word, letters in sorted(entries, key=lambda e: -len(e[1])):
            spots = [(r, c, dr, dc) for r in range(size) for c in range(size) for dr, dc in dirs]
            rng.shuffle(spots)
            for r, c, dr, dc in spots:
                cells = [(r + dr * i, c + dc * i) for i in range(len(letters))]
                if all(0 <= x < size and 0 <= y < size and grid[x][y] in (None, letters[i])
                       for i, (x, y) in enumerate(cells)):
                    for i, (x, y) in enumerate(cells):
                        grid[x][y] = letters[i]
                    placements.append((word, letters, r, c, dr, dc))
                    break
            else:
                ok = False
                break
        if not ok:
            continue
        for r in range(size):
            for c in range(size):
                if grid[r][c] is None:
                    grid[r][c] = rng.choice(LETTERS)
        # quality check: every word exactly once
        if all(count_in_grid(grid, p[1]) == 1 for p in placements):
            return Puzzle(title, size, grid, placements)
    raise ValueError(f"Could not build '{title}'. Try fewer or shorter words, or a bigger grid.")
