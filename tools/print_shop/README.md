# Print-shop PDF

One card per page, 2.5 × 3.5 in plus 0.125 in bleed on every side (2.75 × 3.75 in, 300 dpi), no cut lines
(Legacy Print Group's spec, Dec 7, 2026). Scryfall PNG scans at the printings in `first-print-list.txt`.

Run from an empty work folder (the scans are cached in `img/`):

    python <repo>/tools/print_shop/meta.py          # card data -> meta.json
    PYTHONPATH=<repo>/tools/print_shop python <repo>/tools/print_shop/full.py first-print-shop.pdf

- Page 1: print specs (trim, bleed, page size, dpi, color, image format) in the top-left corner.
- Pages 2–21: one copy each of 20 cards in different art styles, picked by `pick20.py` (test pages).
- Then by set code, then mana value, lands last in each set; copies together, two-sided cards' sides together.
  `order.txt` lists every page.
- Bleed: a card with a plain printed border repeats its border outward and fills the rounded corners with the
  border colour; a card whose art runs to the edge has its outer art mirrored into the bleed and its corners
  filled from the art beside them. The card is scaled the same both ways to exactly 3.5 in tall.
- The PDF (~170 MB) isn't kept in the repo (over GitHub's file limit).
