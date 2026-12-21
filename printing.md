# Printing proxies: buy, proxy at a shop, or print at home

Reference for the proxy-printing decision, started Dec 2, 2026. Numbers are as of that day; rerun
`python tools/buy_or_proxy.py [cutoff] [file]` for current counts (defaults: $0.50, `buylist.txt`; pass
`buylist-cubes.txt` for the cubes).

## The print shop quote

Legacy Print Group (Richardson, TX), estimate **#22446**, Dec 2, 2026. COD, prices before sales tax
(8.25% in Richardson). Cards 2.5 × 3.5 in, color on the front only (blank backs).

| Order (as quoted: "set of 500 originals") | 14 pt C1S cardstock | 100# Gloss Book |
|---|---|---|
| 1 set (500 cards) | $168.28 (36.5¢ a card with tax) | $155.86 (33.8¢) |
| 2 sets (1,000) | $201.16 (21.8¢) | $184.63 (20.0¢) |
| 3 sets (1,500) | $226.32 (16.3¢) | $206.60 (14.9¢) |

- An "original" is one distinct image. The 1/2/3 rows are almost surely 1, 2 or 3 copies of every image; the
  quote doesn't say so outright.
- 14 pt C1S is stiff card stock (a real Magic card is about 12 pt), coated on the printed face. Works as a card on
  its own. 100# Gloss Book is thin magazine-like paper, only for sleeving in front of a real card. The cardstock
  costs only $12 to $20 more, so it's the pick.
- Each extra set is cheap (about 5 to 7¢ a card), so most of the cost looks like setup and file handling.
- The sales rep quoted 500 *unique* cards, which isn't what we need (see "What to ask the shop").

## Buy or proxy: the cutoff

Buy a card when it costs less than a proxy; proxy it when it costs more. On paper that line is the shop's
33 to 36¢, but real cards are worth a little more (real back, feel, resale), and cheap singles carry shipping
(about $1 per seller under $5; use TCGplayer's optimizer with Direct, or Card Kingdom).

Dec 2 run on the priced decks-and-singles plus cube lines: buying everything up to $1 cost about the same as
proxying it ($221 vs $232 for 702 copies); from $1 to $2 buying cost over four times as much. The user then
asked for the **$0.50** line on decks and singles.

**Decks and singles at $0.50** (`buylist.txt`, recounted after the land bank cut, Dec 2, 2026):
- Buy: 120 copies (63 cards), about $32 before shipping and tax.
- Proxy: **510 copies from 202 images** (60 copies of 41 images have no price: tokens, sell-list cards).
  Copies per image: 69 × 1, 109 × 2 (land bank), 2 × 4, 1 × 5, 21 × 10 (shocks, original duals, Sol Ring).
- At the shop's 36.5¢ that's about $186 to proxy.

**Cubes at $0.50** (`buylist-cubes.txt`): cube lists aren't priced (the user's call), so the cutoff only sorts the
few old priced lines: 443 copies to buy (about $106), 2,775 copies from 2,016 images left, 2,292 of them unpriced.

**The real cart, Dec 6, 2026.** The $0.50 line was a guess until real prices and shipping showed up. A TCGplayer cart
of every precon, Dandân and other-deck card under it (360 copies, optimized) came to $126.47 in cards plus $42.43
shipping across 32 packages: $168.90, about 47¢ a card, against $126 to proxy them at the shop's 35¢. Shipping is
per seller ($1.49 a package, free over $5 at some, TCGplayer Direct free over $50 but every Direct card is at least
$0.40), so the test is per package: buy a seller's cheapest cards only while cards plus shipping stay under 35¢ each.
That leaves 127 copies from 8 sellers, about $36 with shipping, saving only about $8 over proxying them
(`archive/cheap-buys.txt`, archived Dec 10, 2026); the other 233 get proxied. So at 35¢ a proxy, buying real cards barely saves anything.

The art to print for each card is in `buylist-print.txt` (`tools/buylist_print.py`). (The real-buys list, `buylist-real.txt`, was archived
Dec 10, 2026.)

## Home printer instead

A printer is a fixed cost, then each card is cheap. Break-even cards = printer and supplies ÷ savings per card.

**Home cost per card** (estimates from typical supply prices, not quotes; Letter, 9 cards a sheet):

| Item | Per sheet | Per card |
|---|---|---|
| Ink, ink-tank printer (Epson EcoTank, Canon MegaTank; a bottle set is $60 to $80, card art is near full coverage, 4 to 5× a normal page) | 5 to 12¢ | 0.5 to 1.5¢ |
| 110 lb cardstock (about $20 for 250 sheets) | about 8¢ | about 1¢ |
| or matte photo paper ($15 to $25 for 100) | 15 to 25¢ | 2 to 3¢ |
| **Total** | 15 to 35¢ | **about 2 to 4¢** |

- A cartridge printer runs about 10× the ink (5 to 15¢ a card), close to the shop: only an ink-tank printer makes sense.
- Paper trimmer and corner rounder: a one-time $30 to $60, counted with the printer.
- Sleeves (5 to 10¢ a card) cost more than the printing either way; a bulk card behind a paper proxy is free.

**Break-even at about 3¢ home vs 36¢ shop (33¢ saved a card):**

| Printer and supplies | Break-even |
|---|---|
| $300 | about 1,000 cards |
| $500 | about 1,650 cards |
| $700 | about 2,300 cards |

If the shop gives its 2- or 3-set rate (16 to 22¢) on a big order, these roughly double.

**So:** decks and singles alone (about 510 proxies) favor the shop. The cubes (up to about 2,800 more) are what
would make a printer pay. Other things: hand-cutting 3,000 cards is about 330 sheets, 6 to 12 hours with a
trimmer (the shop cuts); home printers mostly can't feed 14 pt stock, so home proxies are usually paper sleeved
over a bulk card; a printer also prints one-offs, new cube cards, tokens and the sheets we've already built
(Sisko proxies, Xenagos tokens). See "Printing card sheets" in CLAUDE.md for the double-sided and margin rules.

## What to ask the shop

What we want: **one copy of each page of a print-ready PDF**, where the PDF already holds every copy, so
the shop never tracks which image needs how many. Message drafted Dec 2, 2026 (update the counts first):

> Hi, to clarify estimate 22446: I don't need 500 unique cards. I need **510 cards in total from 202 different
> images**; some images need 1 copy, some 2, a few 10. I'll send one print-ready PDF with every copy already laid
> out (510 pages, one card per page, 2.5 × 3.5 in with bleed), so it's one of each page.
>
> Same stock as the quote: 14 pt C1S, color on the front, blank back, cut to 2.5 × 3.5.
>
> Could you quote that? And:
> 1. Can you round the corners, and what does it add?
> 2. What bleed and file format do you want?
> 3. What would 1,500 and 3,000 cards cost, in case we add more later?

Question 3 settles the printer question: if the shop's price per card stays near 36¢ at 3,000, a printer wins for
the cubes; if it falls toward 15¢, the shop wins at any size.

## How the first print came back (Dec 21, 2026)

What Legacy Print Group did with our 604-page, one-card-per-page PDF:

- They printed it **15 cards to a sheet, in page order** (41 sheets; the last held 4 cards).
- They cut the sheets and stacked each **spot on the sheet** on its own: spot 1 of every sheet together (pages 1, 16,
  31...), spot 2 together, and so on. So no stack was in page order; each was every 15th page.
- They put the 15 stacks on top of each other as **one pile of 604**, counting down: spot 14 on top (pages 14, 29,
  44... 599), then spot 13 (page 13 onward, starting Grimgrin, Corpse-Born). After 13 we assumed 12 down to 1, then 15
  (not checked yet).
- We had ordered the PDF by set and mana value, so it came back mixed across all 20 decks and had to be dealt out by
  hand: `first-print-deal.pdf` (`tools/print_deal.py`) lists all 604 in the box's order with each card's pile.

**For the next batch** (the second print list), so it comes back ready to use:

1. **Order the PDF by deck, not by set.** One deck after another, so each deck's cards come back together.
2. **Ask the shop to keep the cut cards in page order** ("please collate the cut cards in PDF page order, page 1 on
   top"). If they can't, ask how many cards go on a sheet and how the cut stacks get piled, and lay the PDF out to
   match: with 15 to a sheet and stacks piled spot by spot, put each deck's cards in the same spot on consecutive
   sheets, so each spot's stack is whole decks (deck boundaries then fall where the stacks meet).
3. **Add a divider card before each deck**: a plain page with the deck's name in big letters, so the stack splits
   itself. The surprise deck's divider says only "FG".
4. **Put the FG cards last** (or in their own small order), so they sit at the bottom of the box and don't come up
   while someone is helping sort.
5. **Keep the page list**: save `order.txt` from `tools/print_shop/full.py` in the repo with the PDF build (this time
   it had to be rebuilt from Scryfall).

## Open

- The shop's answers to questions 1 and 3 above. **Bleed answered** (Dec 7, 2026): 0.125 in on every side, no cut lines.
- The print-ready PDF: one card per page, each page the card plus bleed (2.75 × 3.75 in), no cut lines. **Built Dec 7, 2026**
  from `first-print-list.txt`: 604 pages, 170 MB, pages 1–20 a mix of art styles (no specs page: the specs go in the message to the shop) (`tools/print_shop/`).
- Whether the cubes get proxied at all, and at what price line once they have prices.
