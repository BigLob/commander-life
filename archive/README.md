# Archive

Rows taken off All our pages (links.html) and the files they pointed to. Each entry keeps what the row said.
Files moved here keep their old path under archive/. Pages here are kept as records: links to other pages and
shared files may not work from this folder.

## Archived 2026-12-10

The first print list went to the printer, and the theme-pick and cut-review carousels are done with (the user, Dec 10, 2026:
more will be made later with the same builders).

Also moved: first-print-groups.json (archive/; the rest art picker still reads it to leave the first print out).
The theme-pick answers stay on the shared table (tables/t7q2xm4k-theme), the cut-review marks on tables/t7q2xm4k-picks.

- **Art picker: first print** (`art-picker.html`): Exactly the cards on the first print list, the ones going to the printer first: 545 cards, 604 copies (the precons, Sheoldred, the Sisko sheet, FG, Jace, the top 10 Limit Break equipment), every one proxied, each heading with its copies and running count. Tap only what looks wrong to pick another art or flag it; picks save to the shared table (Dec 7, 2026)
  - file moved to archive/art-picker.html (tools/art_picker.py now builds only art-picker-rest.html)
- **Approve theme picks** (`theme/review.html`): 15 in per precon for its chosen direction, with more options: yes, maybe or no on every card in a section, two per row, scrolling down, with a running count; planeswalkers (the deck's own, then the most played in theme decks); also every tutor, Game Changer, alt win and top finisher in each deck's colors, and the 15 most-played lands not in the deck; every yes and maybe goes on the buy list; each deck links its full page and sources; plus Sheoldred, the Apocalypse (Khan): EDHREC's average deck, 30 more options, planeswalkers, tutors, Game Changers and wincons; and Jace planeswalkers (Jace, Multiverse Architect): my 100 for a Jace, Reality Sculptor build, 15 more options, then the same tabs
  - whole theme/ folder moved to archive/theme/ (approver, every deck page, its JSON, method.md, lands.md); the builders stay in tools/carousel/ and write theme/ again when run
- **Cut review** (`cutreview/`): The deck builds on the first print list, Sheoldred (98) and Jace (105), basics left out: cut what doesn't need printing (the precons' review is done)
  - folder moved to archive/cutreview/; tools/carousel/cut_review.py writes cutreview/ again when run
- **First print list** (`first-print-list.txt`): The first print, one paste-in list, "N Name (SET) number", every card proxied: the precons (409), the deck builds (Sheoldred 126, Jace 122, FG 50, Sisko 15) and the top 10 Limit Break equipment; 619 lines, 732 copies (Dec 6, 2026; the Archenemy schemes came off, they play from the scheme flip board)
  - file moved to archive/first-print-list.txt, as sent; tools/first_print.py now writes only second-print-list.txt, and tools/print_shop/ reads the archived list
- **First print list prices** (`first-print-prices.txt`): Current buy price of every card on the first print list, at its listed printing, biggest first: about $14,690 for all 604 copies (Dec 7, 2026)
  - file moved to archive/first-print-prices.txt
- **First print list, cheapest printings** (`first-print-prices-cheapest.txt`): Every card on the first print list at its cheapest paper printing, biggest first: about $4,432 for all 604 copies (Dec 7, 2026)
  - file moved to archive/first-print-prices-cheapest.txt
