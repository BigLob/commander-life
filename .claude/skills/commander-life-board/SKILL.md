---
name: commander-life-board
description: "Notes for the Commander Life game board (index.html), its remote.html, soundboard, clip list and sounds/. Use before changing or answering questions about seats, layouts, life totals, the turn button, sound clips, announcer lines, the deck picker, Spotify, Archenemy mode, results, or sounds for tonight's decks."
---

# Commander Life board

Version notes, newest first, are in `history.md` in this folder. They hold how most current features work and why, so
search it for the feature (`grep -n`) before changing one. Each release adds its note at the top of that list.

### `index.html`: Commander Life (current v1.165; the user reset the version number from 3.41 to 1.0 at this release, so v3.x notes below are the old numbering)
- **Pool ratios follow the content.** Since v1.17 there's no ratio to keep up: each tap is weighted by the clips each pool has left, so adding sounds or dialogue shifts the mix by itself. What matters is tagging each new clip's `kind` right (`talk` for anything with words) and giving talk clips `quote`, `who` and, when known, `from`.
- **Soundboard** (`sounds/soundboard.html`, live at https://biglob.github.io/commander-life/sounds/soundboard.html; claude.ai artifact copy https://claude.ai/artifact/9NNymZFnYgRqhgqrFGhEe9, which plays because its clips are embedded, 7 MB): a big gold button per kind of sound, each dealing a random clip from its own shuffled bag, with the words and speaker shown. Only **Presidents** (all 138 Presidents-group clips) so far. Built by `python3 tools/sounds/make_soundboard.py [artifact-out.html]` from `tools/sounds/soundboard-template.html` and `sounds/clips.json`; to add a kind, add it to `KINDS` in the script and a `data-k` button in the template, rebuild, and republish the artifact from the embedded output. Rebuild it after adding clips.
- **Clip list** (`sounds/index.html`, live at https://biglob.github.io/commander-life/sounds/): every clip with length, pool and source, filters, search and a play button. Built by `python3 tools/sounds/make_list.py` from `sounds/clips.json` (one entry per clip: file, pool, length, kind, source and link, group, and the words for quotes); the same run writes the turn button's `TURN_POOLS` into `index.html`. After adding clips, run it, fill in the new entries' sources and check their `kind` in `clips.json`, and run it again. Seven older clips (`castle-fanfare`, `squishpop`, `squishsplat-impact`, `stage-clear-1` to `-4`) have no recorded source page. A **Random president** button at the top plays one random quote from the Presidents group (Bush, Obama, Trump, Biden, Clinton, Nixon, Reagan, JFK), dealt from a shuffled bag so all of them play before any repeats, and shows its words and speaker. Its claude.ai artifact copy (no playback there) is https://claude.ai/artifact/XKDkaimq128iz5n91fBda4.
- Names (v3.23, v3.24): a name box left blank, or holding another player's default name (v3.24:
  the shared table once had "Lenn" in Trent's box and a blank in Lenn's), goes back to that player's
  default (`badName()`). Such names are fixed on load, rejected from other phones, and each phone
  writes the fix back to the table when it sees one.
- 4-player totals are bigger (v3.23), and the top and bottom rows got more height (rows 1.2fr 1.6fr
  1.2fr). v3.24 trimmed them a little: up to 52% of the seat's height or 56% of its width. v3.30
  moved totals nearer the middle of each seat. v3.33 makes them 10% bigger (`fitLife()` takes 1.1×
  the smallest seat's size) and centers each one by measurement (`centerLife()`): the readout gets
  padding so its middle is halfway between the bottom of the seat's name and the top of its turn
  symbol, in the face's unturned layout (padding, not top/bottom, because the name sits inside the
  readout). `.life { top: .09em }` corrects for Beleren's digits riding high in their line box. The
  CSS readout lifts are only the starting point now.
- **One size for every total** (v3.26, `fitLife()`): each seat's own largest size comes from the
  styles, and all totals on the board take the smallest of them (`.board.fitted`, `--life`), so the
  iPad's side seats no longer dwarf the top and bottom ones. 3 or 4 digits shrink (`--ls`). Side
  seats place theirs differently: upright ones lower (clear of the name), turned ones (Center) off
  the menu button.
- **No − or + on the seats** (v3.26; the user asked to drop them). The tap zones are unchanged: the
  left half of a seat, as its player sees it, loses life and the right half gains it.
- 1 to 6 players (5 and 6 have their own layouts, see v1.115 and v1.121). Up to 4, seats sit on the phone's edges, clockwise from the bottom: edge 0 bottom, 1 left,
  2 top, 3 right. Default names are Rand, Andrew, Trent, Lenn. Each person is known by their default
  edge (names and colors are stored by it).
  - Who plays (`PEOPLE`): 2 players Rand and Lenn (v3.19; it was Trent before); 3 players Rand, Andrew and Trent by default (v3.18; it was
    Lenn before; since v1.5 picked in Sitting out); 4 everyone. Where they sit (`EDGES`) is separate: 2 players use bottom and top, 3 players bottom, left, right.
- **Seating** (v3.32): around the real table, Lenn is on Rand's left, Trent across and Andrew on his
  right. `posOf()` turns the table so this phone's player is at the bottom and swaps left and right
  (`flipSide()`) on every phone. Before v3.32 Rand's phone and Center skipped the swap, so they
  showed Andrew and Lenn the other way round from everyone else's phone.
- **This phone is**: each phone picks its owner (kept on that phone only).
  - A named player: their seat goes at the bottom and every seat faces them, upright.
  - **Center**: the phone lies in the middle of the table and each seat faces its own edge.
    Center has no seat of its own, so its colors and Concede are hidden.
- Picking a player count sets starting life to its default (v3.6): 2 players 20, 3 players 30,
  4 players 40. Starting life can still be changed by hand afterwards.
- **Layout** (menu, 3 and 4 players, kept on that phone as `layout4`): **Spotlight** (v3.35, the
  default), **Table** (seats on the phone's edges), **Quadrants** (v3.34, 4 players only) or **Big button** (v1.22, 4 players only).
  `layoutOf()` picks the one actually used: Quadrants at 3 players falls back to Spotlight, and a
  Center phone or 1v1 ×2 can't use Spotlight, so they get Table.
  - Spotlight (`.board.spot`, seats `sp-main`, `sp-1`..`sp-3`): whoever has the turn takes the bottom
    half (v3.36; v3.35 had it on top), the others share the top in turn order after them, all upright. Before anyone has the
    turn, this phone's player is in it (`spotPlayer()`). When the turn moves, `paintTurn()` rebuilds
    the board. `fitLife()` and `fitNames()` size the big seat apart from the rest (`groupBy()`), and
    the bottom row's names leave room for the spotlight player's name, so they keep one size as
    turns pass.
  - Big button (v1.22, `.board.n4.hub`): Table with a huge turn button over the middle, see v1.23.
  - Quadrants (`.board.n4.quad`, a quarter each). Quadrants reuses the edge
  classes in a 2×2 grid (`"left top" "bottom right"`), so the seating order holds, going clockwise
  from this phone's player at bottom left, and each quadrant faces its owner: all upright on a
  player's phone, each turned to its owner's side on a Center phone. Shown for 4 players, and for a
  Center phone in 1v1 ×2.
- **1v1 layout** (v3.6, menu, 2 players only, kept on that phone): **Side by side** (default) or **Classic**.
  Side by side is a 2×2 grid. The bottom half faces this phone's player, the top half is turned to the
  opponent, and each half shows both totals with its viewer's own on the left, so each player's
  colors run down one side of the phone. Each player then has two seat elements (`seats[i]` is a list).
  - v3.7: − and + split each box left and right (the signs themselves were dropped in v3.26).
  - v3.7: each player's own box has a white flag in its bottom-left corner to concede or rejoin
    (two taps), since both players share the phone. The menu's Concede still works too.
- **1v1 ×2** (v3.16, the fifth Players option): all four play two 1v1s at once, starting at 20.
  "Rand plays" in the menu sets the pairs (default Rand v Lenn, Andrew v Trent since v3.20); once either 1v1
  has started, changing it takes two taps and starts both over. Each 1v1 is its own game, synced as
  `games/a` (Rand and his opponent) and `games/b` (the other two), with its own `meta`, `turns` and
  `clock` under the same keys, so each is timed and logged on its own as a 2-player result.
  - A player's phone shows only their own 1v1, in the 1v1 layout (side by side or classic).
  - A Center phone shows all four seats at their edges, each with only its opponent's chip;
    Pick who goes first picks for both 1v1s.
  - New game restarts only the 1v1s this phone shows, so the other pair plays on.
  - Code: `players` (built by `viewPlayers()`) maps each seat on screen to `{ k: game key, j: seat
    in that game, e: edge }`; `SIZE` lists every game key and its player count.
- Tap a side for ±1, hold for ±10. Commander damage: the dagger button opens the attacker chips;
  while one is marked, life lost also counts as their commander damage. 21 from one commander is lethal.
  Since v3.29 each attacker chip (and each player in Results) is marked with a round crop of their
  commander's art (`swatch()`) instead of the old two-color dot.
- Each player picks a deck, and their seat always shows that deck's commander art (v3.25: the only
  background; the 50 pattern masks and the deck-card picker were removed from Commander Life.
  `patterns/` stays for `archenemy.html`). Seat colors still paint the seat while the art loads.
- **Decks** (v3.21): the group plays the five Starter Commander Decks (2022, set code SCD), and each is
  exactly one of the seat color pairs, so picking a deck ("Rand's deck" in the menu) sets the seat's
  colors: First Flight `uw` (Isperia, Supreme Judge), Grave Danger `bu` (Gisa and Geralf), Chaos
  Incarnate `rb` (Kardur, Doomscourge), Draconic Destruction `gr` (Atarka, World Render), Token
  Triumph `gw` (Emmara, Soul of the Accord). `DECKS` holds each deck's name, commander, the
  commander's collector number in SCD, and its 99 other cards (from Forge's
  `forge-gui/res/quest/commanderprecons/*.dck` on GitHub). Since v3.28 tapping a deck only opens it
  (`openDeck`, one at a time): its commander card, a **Play <deck>** button, and its decklist folded
  under "Decklist · 100 cards". Only Play changes this player's deck, so anyone can look at every
  commander without switching. The current deck has the white border (no "Playing" label), and each
  row ends with one mana symbol per color, like a card's mana cost (`manaOf()`, symbols in `MANA`
  from the Mana font's SVGs on its cost-circle colors). The yin-yang tried before was dropped. Since v3.22 the images are saved in `art/` (`<pair>.jpg` is
  Scryfall's art_crop, `<pair>-card.jpg` the normal card image), fetched once from
  `api.scryfall.com/cards/scd/<n>?format=image&version=art_crop|normal`.
  - Commander art background (v3.22 as an option, v3.25 the only one): `.face::before` shows
    `art/<pair>.jpg`, turned with the face and dimmed slightly. v3.23's deck-card wallpaper (any card's
    top half, from `cards.scryfall.io`) was removed in v3.25; `patterns/<n>` and `cards/<n>` are no
    longer synced. The log saves each seat's `deck`, and Results
  shows deck names (older results map their colors to the deck).
- **Fonts** (v3.17, from AlexandreArpin/mtg-font, served from `fonts/`): Matrix Bold (`--f-name`)
  for names and the menu title; MPlantin for everything else. Life totals and other numbers
  (`--f-num`): Matrix (v3.17, old-style digits the user disliked), Big Shoulders Display from Google
  Fonts (v3.24 to v3.30), then **Beleren Bold** (v3.31, the card-name font; the user owns the cards
  and asked for it). `fonts/Beleren-Bold-digits.woff` is Beleren2016 Bold from Card Conjurer's repo
  (github.com/Investigamer/cardconjurer, `fonts/beleren-b.ttf`), subset to space, digits, + and −
  only (4 KB), so the page doesn't carry the whole Wizards font. Both are limited by `unicode-range` to
  plain ASCII (plus Matrix's minus; since v1.47 MPlantin also covers the checked non-ASCII characters), because their other symbols are blank or wrongly mapped
  (×, ·, … fall back to Georgia). `Matrix-Bold.woff` has patched line metrics: the original's
  positive descent made the line box half height and clipped the names.
- Life totals and names are white with a black outline; names are large (v3.13: up to 34px, 13% of the seat's height). Since v3.18 a name that's too wide for
  its seat shrinks to fit (`fitNames()`, via `--fit`), so every name shows in full on one line. Since
  v3.24 every name on the board is drawn at one shared size, the largest at which all of them fit;
  an "out" line too wide for its seat shrinks on its own (`--wfit`).
  The dagger has a black outline, no ring, and sits in the seat's bottom-right corner as its player sees it.
  Since v3.38 the deck's mana symbols sit in the bottom-left corner (`.seat-mana`, from `manaOf()`;
  not in "Solo"); taps pass through them, and side by side they sit above the concede flag.
- **Game log** (v3.2; automatic since v3.14): an invisible clock starts at a game's first life change
  or first turn-tracker tap and stops the moment one player is left. The phone that made that change
  logs the game right then. If a later change brings someone back (a mistap), the entry is deleted
  until the real finish. The end time is synced (`meta/<n>/end`), so New game, which still logs
  too, writes the same entry and time. A game is logged only if:
  - the table had 2 to 4 players,
  - exactly one player was still alive,
  - and its clock ran at least 15 minutes.

  v3.15 adds an invisible turn timer (synced as `clock/<n>`: `at`, `count`, and per player `t/<i>`
  ms and `c/<i>` turns, all increments). Each turn-tracker change counts a turn and gives the time
  since the last one to whoever had it. New game clears it. The log saves `turns` (total) and per
  seat `turns` and `turnSecs`, and Results shows "N turns" and each player's turn minutes.

  The log saves the date, how long the game took, the winner, and each player's name, color pair,
  deck and final life. The Results list is hidden: tapping the version line at the foot of the
  menu shows it (tap again to hide). Each result has a two-tap Delete.
- Back to game is white like New game (v3.22). Since v3.39 the menu also has a small untap-symbol
  button beside its title (`#closeMenuTop`) that goes back to the game, so nobody has to scroll down.
- The menu button in the middle of the table shows the Planeswalker flame (v3.20), an inline PNG
  in `ICON_MENU`.
- Version shows in the menu footer (since v1.53 without the sync status, except "offline"). Bump `VERSION` on every release.


### `sounds/tonight.json`: sounds for the decks on the table (v1.75)
- The user tells Claude which decks are being played ("Borg and Revival Trance tonight"); Claude runs `python3 tools/sounds/tonight.py [--share 0.3] [--mute TERM ...] TERM ...` (a TERM is a deck in `DECKS` there, a clip group, or a word in a clip's name or quote; `--clear` resets), commits and deploys to `main`. Phones read the file (never cached) on load and whenever they come back to the app, so they pick it up without a reload once Pages republishes. Boosted clips take `share` of turn-button taps (the `tonight` pools in `buildPools()`); muted clips are removed. The script prints a term with no clips: Final Fantasy has 31 clips (v1.76, group Final Fantasy: fanfares, limit breaks, chocobos, moogles, Cloud, Tifa, One-Winged Angel, Terra's Theme; Kefka's laughs left out with all laughs) and Star Trek 66; a deck with none (Strixhaven, Starters, Aetherdrift) boosts nothing, so say so and offer to source some from myinstants. Add new decks' groups to `DECKS` in the script. Knockout and win sounds are not affected.
