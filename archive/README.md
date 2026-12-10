# Archive

Rows taken off All our pages (links.html) and the files they pointed to. Each entry keeps what the row said.
Files moved here keep their old path under archive/. Pages here are kept as records: links to other pages and
shared files may not work from this folder.

## Archived 2026-12-10: real-buy lists

The user, Dec 10, 2026: "kill buylist-real and cheap-buys". Cards that catch our eye now go on later.txt.

- **Buy list: real buys** (`buylist.html?list=real`): Cards to buy as real cards, not proxies (buylist-real.txt, Dec 2, 2026): Eriette of the Charmed Apple, foil
  - file moved to archive/buylist-real.txt; buylist.html's Real buys switch removed, tools/proxy_master.py reads only buylist.txt
- **Cheap buys: cards to buy as real cards** (`cheap-buys.txt`): Precon, Dandân and other-deck cards (Sheoldred, Jace) that cost less to buy than a $0.35 proxy once shipping is counted, from a real TCGplayer cart: 115 lines, 127 copies, about $36 with shipping (Dec 6, 2026). Everything else on the buy list gets proxied
  - file moved to archive/cheap-buys.txt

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

## Archived 2026-12-10

- **Archenemy Bolas guide** (`archenemy-bolas.html`): Rules, the ongoing-scheme clocks and all 20 of our schemes, with how to play and beat each
  - file moved to archive/archenemy-bolas.html
- **Scheme flip board** (`archenemy-flip.html`): The archenemy's phone as the scheme deck while the iPad keeps life in AE mode: our 82 designed schemes, shuffle 20 (or all), tap Set in motion to flip, ongoing ones stay in play until abandoned, Undo
  - file moved to archive/archenemy-flip.html; built by tools\carousel\scheme-flip-template.html, tools\carousel\scheme_flip.py, tools\first_print.py (rerunning it makes the page again)
- **Top 25 Boros commanders** (`boros/`): The 25 most-played red-white commanders on EDHREC, each with a short note on how it plays
  - folder: its files stay where they are; only the row is archived
- **Firesong and Sunspeaker: average deck** (`boros/firesong-and-sunspeaker-deck.html`): EDHREC's 100-card average deck with each card's share and synergy
  - file kept in place: still used by boros\firesong-and-sunspeaker-more.html, deckideas.txt
- **Firesong and Sunspeaker: more options** (`boros/firesong-and-sunspeaker-more.html`): The 30 most-played cards not in the average deck
  - file kept in place: still used by boros\firesong-and-sunspeaker-deck.html, deckideas.txt
- **Mabel: average deck** (`boros/mabel-heir-to-cragflame-deck.html`): EDHREC's 100-card average Mabel, Heir to Cragflame deck with each card's share and synergy
  - file kept in place: still used by boros\mabel-heir-to-cragflame-more.html, deckideas.txt
- **Mabel: more options** (`boros/mabel-heir-to-cragflame-more.html`): The 30 most-played cards not in the average deck
  - file kept in place: still used by boros\mabel-heir-to-cragflame-deck.html, deckideas.txt
- **Our precons** (`decks/`): All 14 decks we own or preordered, plus Multiverse Reforged to look over
  - folder: its files stay where they are; only the row is archived
- **We Are the Borg** (`decks/borg.html`): Star Trek Commander
  - file kept in place: still used by adds\borg.html, adds\index.html, cuts\borg.html, cuts\index.html, decks\index.html, setadds\borg.html
- **Chaos Incarnate** (`decks/chaos-incarnate.html`): Starter Commander Decks
  - file kept in place: still used by adds\chaos-incarnate.html, adds\index.html, cuts\chaos-incarnate.html, cuts\index.html, decks\angles.html, decks\index.html
- **Draconic Destruction** (`decks/draconic-destruction.html`): Starter Commander Decks
  - file kept in place: still used by adds\draconic-destruction.html, adds\index.html, cuts\draconic-destruction.html, cuts\index.html, decks\angles.html, decks\index.html
- **Eternal Might** (`decks/eternal-might.html`): Aetherdrift Commander
  - file kept in place: still used by adds\eternal-might.html, adds\index.html, cuts\eternal-might.html, cuts\index.html, decks\angles.html, decks\index.html
- **Federation Fleet** (`decks/federation-fleet.html`): Star Trek Commander
  - file kept in place: still used by adds\federation-fleet.html, adds\index.html, cuts\federation-fleet.html, cuts\index.html, decks\index.html, setadds\federation-fleet.html
- **First Flight** (`decks/first-flight.html`): Starter Commander Decks
  - file kept in place: still used by adds\first-flight.html, adds\index.html, cuts\first-flight.html, cuts\index.html, decks\angles.html, decks\index.html
- **Grave Danger** (`decks/grave-danger.html`): Starter Commander Decks
  - file kept in place: still used by adds\grave-danger.html, adds\index.html, cuts\grave-danger.html, cuts\index.html, decks\angles.html, decks\index.html
- **Klingon Fury** (`decks/klingon-fury.html`): Star Trek Commander
  - file kept in place: still used by adds\index.html, adds\klingon-fury.html, cuts\index.html, cuts\klingon-fury.html, decks\index.html, setadds\index.html
- **Landing Party** (`decks/landing-party.html`): Star Trek Commander
  - file kept in place: still used by adds\index.html, adds\landing-party.html, cuts\index.html, cuts\landing-party.html, decks\index.html, setadds\index.html
- **Living Energy** (`decks/living-energy.html`): Aetherdrift Commander
  - file kept in place: still used by adds\index.html, adds\living-energy.html, cuts\index.html, cuts\living-energy.html, decks\angles.html, decks\index.html
- **Lorehold Spirit** (`decks/lorehold-spirit.html`): Secrets of Strixhaven Commander
  - file kept in place: still used by adds\index.html, adds\lorehold-spirit.html, cuts\index.html, cuts\lorehold-spirit.html, decks\angles.html, decks\index.html
- **Multiverse Reforged** (`decks/multiverse-reforged.html`): Reality Fracture Commander, Jace (alt Nissa), not owned
  - file kept in place: still used by decks\index.html
- **Revival Trance** (`decks/revival-trance.html`): Final Fantasy Commander
  - file kept in place: still used by adds\index.html, adds\revival-trance.html, cuts\index.html, cuts\revival-trance.html, decks\angles.html, decks\index.html
- **Silverquill Influence** (`decks/silverquill-influence.html`): Secrets of Strixhaven Commander
  - file kept in place: still used by adds\index.html, adds\silverquill-influence.html, cuts\index.html, cuts\silverquill-influence.html, decks\angles.html, decks\index.html
- **Token Triumph** (`decks/token-triumph.html`): Starter Commander Decks
  - file kept in place: still used by adds\index.html, adds\token-triumph.html, cuts\index.html, cuts\token-triumph.html, decks\angles.html, decks\index.html
- **Tokens in our decks** (`decks/tokens.html`): Every token, copy effect and emblem each of our 14 precons, the Archenemy deck and Xenagos makes
  - file moved to archive/decks/tokens.html; built by tools\carousel\land_bank.py, tools\carousel\tokens.py, tools\carousel\xenagos_tokens.py (rerunning it makes the page again)
- **Limit Break: top equipment** (`equipment/limit-break.html`): The 15 Equipment most played with Cloud, Ex-SOLDIER (the Final Fantasy VII precon) that aren't in the box, from EDHREC, with how often precon builds add each
  - file moved to archive/equipment/limit-break.html; built by tools\carousel\equipment.py, tools\first_print.py (rerunning it makes the page again)
- **Theme picks: the rules** (`https://github.com/BigLob/commander-life/blob/main/archive/theme/method.md`): How we pick 15 in per precon (cuts set aside for their own carousel) and the planeswalkers: theme card tests, Archidekt and EDHREC theme shares, guides, Bracket 3 check (replaces the methods brief)
  - outside link or anchor: only the row is archived
- **Revival Trance: what r/EDH says** (`https://github.com/BigLob/commander-life/blob/main/archive/theme/revival-trance-reddit.md`): One upgrade thread: Terra toolbox vs Celes reanimator, cards for each (all legal, 3 Game Changers marked), cuts, two Terra decklists from Moxfield and the four upgrade videos it links (Guys That Magic $100 and $300, Command Zone, DeckTechsForDecks)
  - outside link or anchor: only the row is archived
- **Revival Trance: what r/EDH says** (`https://github.com/BigLob/commander-life/blob/main/theme/revival-trance-reddit.md`): One upgrade thread: Terra toolbox vs Celes reanimator, cards for each (all legal, 3 Game Changers marked), cuts, two Terra decklists from Moxfield and the four upgrade videos it links (Guys That Magic $100 and $300, Command Zone, DeckTechsForDecks)
  - row was already gone from links.html; outside link or anchor: only the row is archived
- **Star Trek 60-card decks** (`https://github.com/BigLob/commander-life/blob/main/trek-60-decks.md`): Five full lists with the Star Trek cards marked: an all-Trek Klingon deck, the World Champion's Izzet Mission, Boros Pixie (Naked Time, Kirk), and Modern's Kirk Boros Energy and Borg Affinity; plus other decks that use Trek cards (Dec 9, 2026)
  - outside link or anchor: only the row is archived
- **Star Trek draft themes** (`https://github.com/BigLob/commander-life/blob/main/trek-draft-themes.md`): The set's 10 two-color draft themes, best first by 17Lands win rate (Klingons, landfall and graveyard on top; blue-black last), each with its signposts, Planet and the commons and uncommons to take, plus the set's new words explained (Dec 9, 2026)
  - outside link or anchor: only the row is archived
- **Ninjas in black and white** (`ninja/`): Every white-black Ninja commander (plus mono-black and mono-white), and Dark Leo & Shredder builds: EDHREC's average deck and four theme builds merged, TMNT cards first
  - folder: its files stay where they are; only the row is archived
- **Rank our precons** (`rank.html`): Each of the 4 of us ranks the 14 decks we own, best first; Results tallies instant runoff, Borda points and every ballot
  - file moved to archive/rank.html
- **Sisko: current deck list** (`sisko/deck.md`): 99 cards plus Sisko as commander = 100 (63 spells, 15 nonbasic lands, 21 basics)
  - file kept in place: still used by sisko\trek-officers-spacecraft.md
- **Sisko: ramp and flyer fixes** (`sisko/fixes.html`): 50 modal cards (each one a dilemma) for more ramp and flyer defense, best first, 10 do both
  - file moved to archive/sisko/fixes.html; built by tools\carousel\sisko_fixes.py (rerunning it makes the page again)
- **Sisko proxies to print** (`sisko-proxies.pdf?v=16`): 16 low-ink cards (greyscale art, no frame) for the Captain Benjamin Sisko deck: the 2 dilemma lands, Deanna Troi, Janeway, 4 ramp creatures, 5 mana rocks, 3 modal tutors; blank backs, 2 sheets, 100%
  - row was already gone from links.html; outside link or anchor: only the row is archived
- **Sisko proxies to print** (`sisko-proxies.pdf?v=17`): 15 low-ink cards (greyscale art, no frame) for the Captain Benjamin Sisko deck: Q Continuum, Deanna Troi, Janeway, 4 ramp creatures, 5 mana rocks, 3 modal tutors; blank backs, 2 sheets, 100%
  - outside link or anchor: only the row is archived
- **Xenagos, the Party Hugger** (`xenagos.html`): Deck, suggestions, Fav, Bench, Trash
  - file kept in place: still used by xenagos-to-buy.html
- **Xenagos tokens to print** (`xenagos-tokens.pdf`): 9 double-sided tokens on 1 sheet (Copy/Plant ×4, Elephant, Lightning Rager with Wurms, Beast, emblem); print both sides, flip on long edge, 100%
  - file kept in place: still used by buylist.txt
- **Xenagos tokens, black and white** (`xenagos-tokens-bw.pdf`): 14 fold-over cards with simple line icons, no art, plus 10 quarter-size Station counters; 4 pages, cut, fold, sleeve, 100%
  - file moved to archive/xenagos-tokens-bw.pdf
