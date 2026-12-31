# Commander Life: project notes

Life counters for a Magic: The Gathering Commander group, played on everyone's phones and kept in
sync live. Plain HTML pages, no build step, no framework.

## Replies

End every reply about anything in this repo with two icon-only links, on one line:

[🃏](https://biglob.github.io/commander-life/) [🗂️](https://biglob.github.io/commander-life/links.html)

🃏 is the Commander Life board. 🗂️ is `links.html`, a tappable list of every page, carousel, guide and
claude.ai artifact we've made (the user dropped the per-page icons, sounds included, for this). The Xenagos
editable artifact is https://claude.ai/artifact/D3rxfusL2qGunJxamxqMa2 (private; listed in
`links.html` under claude.ai artifacts, which only open for the account that made them).

## Discretion: the FG surprise (always)

The user is building a surprise deck for someone in the group (the user, Dec 6, 2026: "I don't want the surprise spoiled,
and you're not very discreet"). This repo and the site are public, and the group reads them. Everywhere (pages, file
names, commit messages, notes here, replies):
- The deck is **FG**, the precon it draws on is **SA**. Never write its commander, its creature type, the precon's real
  name, or who it's for. Never pair a player's name with it.
- Card names stay only where they're data that has to be exact (print lists, card grids); no label or heading may
  describe what they're for beyond FG or SA.
- No page about it on the site. Its brew pages, its creature-type carousel and the SA carousels (cuts, adds, theme,
  angles) were deleted Dec 6, 2026; `decks/sa.html` stays (unlisted) because `proxy_master.py` and `exclude.py` read it
  (`make.py`'s `HIDDEN`, kept out of `decks.json` and every index). Anything older is in git history only.
- Announcer lines and sounds: nothing that hints at it.


The user's rule: **call out or mark any card that isn't Commander-legal**, everywhere.

- In replies: **the check is silent** (the user's call, Nov 22, 2026). Whenever a card comes up (a suggestion,
  a list, a price check), check Scryfall's `legalities.commander` rather than memory, but say nothing when
  every card is legal. Speak up only for a card that isn't (banned, an Un-card or playtest card, Arena/MTGO
  only, or not released yet), and name just that card. Never write "all Commander-legal" or similar.
- On pages: every card page marks such cards. The rodent pages show a red "Not Commander-legal" chip
  (and the legends page only lists legal ones); `make.py` and `brew.py` set the card's note to
  "Not Commander-legal"; the lands page says "not Commander-legal yet (not out)" for unreleased lands.
  Any new card page must do the same.
- Pages that list cards meant to be played (decks, brews, commander lists) default to legal cards only,
  unless the user asks for everything.

## Commander brackets (rules of Dec 14, 2026)

`brackets/` (live at https://biglob.github.io/commander-life/brackets/) is the reference to check any deck or
suggestion against: `lists.json` for scripts, one `.txt` per list, and the page. Built by `python tools/brackets.py`
(`tools/brackets-template.html`); after a ban or bracket update edit `GC`, `BANNED`, `SNAPSHOT`, `RULES` in the
script and rerun. Wizards' check-ins: Mar 8, Jun 21, Oct 4, Dec 13, 2027.

- Bracket 3 (Clash, the one we build for): up to 3 Game Changers, **none from Permanent Fast Mana**, at most one
  intentional extra-turn card, **no two-card combos at any point**, no mass land denial. Older notes below (Bracket 3
  with fast mana allowed, combos after turn six) are history.
- Griselbrand and Sylvan Primordial were unbanned that day (both Game Changers). Scryfall's
  `legalities.commander` may still say banned for them for a while: they're legal.

## Keep `links.html` current (always)

`links.html` is the group's table of contents. Every time we build or gather something, update it in
the same commit, without being asked:

- a new page, carousel, guide or tool on the site: add a row in the right section;
- a new claude.ai artifact (even a preview or a copy): add it under claude.ai artifacts;
- new info gathered into a file (a price list, primer, deck list, research notes): add or update its row;
- something renamed, moved or deleted: fix or remove its row; a changed count (say "All 13 decks"): update it.

Never add icons to the reply footer for these; the footer stays 🃏 and 🗂️.

## Where things live

| What | Where |
| --- | --- |
| Live site (what the phones open) | https://biglob.github.io/commander-life/ |
| Archenemy page | https://biglob.github.io/commander-life/archenemy.html |
| Hosting | GitHub Pages, repo `BigLob/commander-life`, branch `main`, root folder |
| Source and history | repo `BigLob/Mtg` (see Branches below) |
| Live sync | Firebase Realtime Database `https://commander-life-39708-default-rtdb.firebaseio.com` |

**Cards for later** (`later.txt`, Dec 10, 2026, the user's ask): the open list for cards that catch the user's eye, one line
each (date | card | earmarked for a deck or "open" | what it does | status), newest at the bottom. Not a buy or print list:
nothing reads it. Add to it whenever the user flags a card for later, and keep its `links.html` row current.

**Buying cards:** `buying-guide.md` holds the group's price reference (booster packs, precons, the
Foundations beginner decks, precon win rates). When the user asks whether a price is good, check it
there, and update it when newer prices turn up. Its "Decks we own" table is the group's precon
collection (owned and preordered). Keep it current when the user mentions buying a deck.

**Printing proxies:** `printing.md` holds the buy-or-proxy decision: the print shop's quote (Legacy Print Group
#22446), the price cutoff (the user's $0.50 line), home printer costs per card and break-even, and the message to
the shop. `python tools/buy_or_proxy.py [cutoff] [file]` recounts what to buy and what to proxy. Read it when
printing, proxies or the shop come up, and update it when a new quote or decision arrives.

**claude.ai artifact links can't sync.** Artifact pages block connections to Firebase, so they always
show "Offline, this phone only". The Commander Life artifact (claude.ai/artifact/LzFGUh29B93Zb2sjM7uEGU)
and the old Archenemy Table artifact (claude.ai/artifact/RuiCBfVWbVowusRFS4D5zc) are previews only.
Never send the group an artifact link to play on.

## Standing rules (always)

The details and reasons are in the skills below; these hold even when no skill is loaded.

- **Board**: the turn button is always at the exact middle of the screen, in every layout; move the other thing.
  The one exception is 3-player Tilt, where the user moved it into the bottom bar (v1.170).
  Player names are changeable everywhere. A new background needs a `FACES` entry, a new deck a `PICK_DECKS` row.
- **Sounds**: no laughing clips, no slurs, no scripture over 3 s. Nothing in `sounds/life/` may contain words or music.
  Announcer lines are for Trent, plus Lenn about having no mana (the user's ask, Dec 31, 2026); they start with the player's name, never name a commander, and never hint at FG. Real-life
  jokes are allowed for Trent only.
- **Gowpardy**: never copy a real game show's logo, font, look, music or clues. The user is a player: never mention the
  11/26 clues or answers in replies.
- **Printing**: sheets print double-sided, so mirror even pages left to right (`tokens-custom.pdf` is the exception),
  and keep outlines 0.25 in inside the paper's edge. Traditional art, or a Star Trek printing for a Star Trek precon.
  Black-and-white proxy cards use the low-ink format.
- **Print lists**: tokens never go on one. A card with two physical sides gets one line per side, never " // "; split
  cards and Rooms keep "A // B". Every deck of 3 or more colors gets its own Chromatic Lantern.
- **Suggesting cards**: never shock lands or lands that always enter tapped (the Lands tab's most-played 15 is the
  exception). A deck with a counter doubler must also run a strong planeswalker. Don't price cube lists.
- **Card pages**: a new carousel needs the picks backup (`tools/add_sync.py`) and mana costs (`manacost.py`); a new
  review page uses `tools/carousel/review-template.html`. Don't rebuild the deleted Thanos pages, or put back rows the
  user cut from `links.html`.

## Notes by area (load the skill before working there)

| Skill (`.claude/skills/<name>/SKILL.md`) | Covers |
| --- | --- |
| `commander-life-board` | `index.html`, `remote.html`, `sounds/`; version notes in its `history.md` |
| `print-lists` | proxies, print lists and orders, the art picker, tokens, schemes |
| `card-pages` | every carousel and its builder, theme picks, buy list, lands, brews |
| `gowpardy` | `quiz.html` |

Put new notes in the matching skill, not here. Only a rule that must hold in every session belongs in this file.

## Deploying

**Always deploy, never ask.** Once a change is tested, commit it, push it to the session's branch
and push the same commit to `main` (`git push origin HEAD:main`) in the same turn, without asking
first. The user always wants changes live. This standing permission covers pushing to `main`.

The site only changes when files land on `main` of `BigLob/commander-life`:

1. Make and test the change (in `BigLob/Mtg` or directly here).
2. Copy `index.html`, `archenemy.html`, `patterns/`, `fonts/`, `art/` and `sounds/` into this repo, commit, push to `main`.
   `decks/` and `lands/` are built here by `tools/carousel/make.py` and `lands.py`, and `links.html` is kept here (no copy from `BigLob/Mtg`).
3. GitHub Pages republishes in a minute or two. Phones may need a reload.

The cloud sandbox can't reach firebaseio.com or github.io (the proxy returns 403), so test in
Playwright with the network mocked (route `firebaseio` requests, replace `EventSource`).
`index.html` loads all its fonts from `fonts/` (since v3.31), so route the page's own files to the
local checkout. `archenemy.html` uses Google Fonts, which is reachable: launch Chromium with
`proxy: { server: process.env.HTTPS_PROXY }` and `ignoreHTTPSErrors: true` so text is measured in the
real fonts (the fallbacks are much wider).
After a deploy, ask the user to check the version in the menu footer.
Run test scripts from the scratchpad, not the repo: screenshots saved with a relative path land in
the repo and `git add -A` picks them up (v3.17 to v3.29 shipped 21 test PNGs this way; v3.30 removed
them and `.gitignore` now ignores PNGs at the root).

## Pages

### Every other page in the app
- Every page but `index.html` and `archenemy.html` links `app/manifest.json` and, when opened inside the installed app (display-mode fullscreen/standalone), shows a gold **🃏 Board** button bottom-left back to the board (snippet marked `app-board-link`, right after `<title>`, also in every template under `tools/`). Why: the app has no address bar, and the deck pages had no way back; installing from a deck page without a manifest also made the icon open that page. New pages need the same snippet.

### `links.html`: all our pages
- **Recent box** (Dec 6, 2026): the last 5 rows tapped, newest first, from this browser's localStorage (`links-recent`), above an "Up top" section that holds the Art picker.
- **Review page** (`links-review.html`, the user's ask, Dec 6, 2026; linked as "Review this page" at the foot of links.html): a replica of links.html, read from it at load, with a checkbox on each row (and "check all" per section) and Delete buttons top and bottom (two taps). Delete writes each row to Firebase `tables/t7q2xm4k-links/del/<href %-escaped>` = `{h, t, d, at}`; links.html drops those rows on load, and the review page lists them under "Deleted, waiting to be archived" with Restore. **When the user says "archive the deletions"**: `python tools/links_archive.py` (`--dry` first) takes each row out of links.html, writes what it said to `archive/README.md`, `git mv`s its page file to `archive/<path>` unless another served page still uses it (folders, anchors, queries and outside links: row only), and clears the table. Read its output, fix anything it kept in place by hand (a builder under tools/ would remake a moved page; drop it from CLAUDE.md's notes too), commit and deploy.
- Live at https://biglob.github.io/commander-life/links.html, the 🗂️ footer link. Hand-kept list in sections: Play, Card carousels (with every deck, each with small mana symbols for its colors, `<symbol>`s from `index.html`'s `MANA`), Guides, Sounds, claude.ai artifacts. The user cut Marrow-Gnawer, Vren, the Xenagos buy list, print list and proxies, the bar-height chairs and the two old preview artifacts from the list; their pages are still on the site. On Nov 17, 2026 the user also cut Archenemy (old page), Most cut (`cuts/`), Most added (`adds/`), Top adds from each precon's set (`setadds/`), the Nonbasic lands carousel and the lands primer: they won't use them, so don't add them back, but keep the pages and their scripts. On Nov 20, 2026 the user cut Colorless staples (`staples/`) and the Starter deck upgrades guide (`upgrades.md`) the same way: no rows in `links.html`, pages and files kept. Only the newest comparison carousel stays listed: "Approve theme picks" (`theme/review.html`); "Where people take our precons" (`decks/angles.html`) came off with the rest.

### `archenemy.html`: Archenemy (v1.2)
- Separate page, because its interface differs a lot from Commander Life.
- Rules:
  - One archenemy at 40 life against three heroes at 20 each, with no shared total.
  - The archenemy goes first.
  - Heroes take commander damage only from the archenemy; the archenemy takes it from each hero.
- Scheme deck: 102 schemes with full card text, Set in Motion, ongoing schemes, Abandon, and Undo.
- Same seat styling as Commander Life: large white names with a black outline (the archenemy's is
  gold), and the dagger in each seat's bottom-right corner.
- Built in the "Archenemy page development" chat, branch `ccr-b9949e35-ihpa80` of `BigLob/Mtg`
  (v1.0). From v1.1 on it lives with Commander Life on `ccr-d009fee8-fnaynu`.

## Firebase layout

| Path | Used by |
| --- | --- |
| `tables/t7q2xm4k` | Commander Life live table (Archenemy mode too, since v1.25: `ae`, `schemes`, `scheme`, `games/6`) |
| `tables/t7q2xm4k-ae` | the old `archenemy.html` page's live table |
| `tables/t7q2xm4k-results/<gameId>` | Commander Life game log |
| `tables/t7q2xm4k-theme/<slug>` | `theme/review.html` answers (yes/maybe/no per card) |

The REST API is used directly: an EventSource stream comes in, and PATCH writes go out with
server-side increments so taps on two phones both count.

The database rules only open `tables/` to the pages. v3.2 to v3.4 kept the log under `results/`, and
the log failed with "Couldn't reach the shared log", so keep every new node under `tables/`.

## Code conventions (both pages)
- **Every carousel backs up its Fav, Bench and Trash marks to the shared table** (Nov 20, 2026; the user's call after a "take my selections" request failed because the marks lived in one browser's localStorage). Each page carries the `picks-sync` snippet right after `</title>` (`tools/add_sync.py` inserts it into every page that keeps `favs`/`marks` in localStorage and into the templates `template.html`, `cuts-template.html`, `brew-template.html`, `lands-template.html`, `rodents-template.html`; run it again after adding any new carousel page or template, and a new carousel must carry it). On load it uploads whatever that browser already has (only if non-empty, so a fresh browser never wipes the table); every later change uploads again. Where: Firebase `tables/t7q2xm4k-picks/<page path with / and . as _>` (for example `commander-life_staples`), one raw localStorage string per key (`pc-staples-favs` is a JSON object of card names). Read them with `curl https://commander-life-39708-default-rtdb.firebaseio.com/tables/t7q2xm4k-picks.json` (works from the cloud sandbox as of Nov 20, 2026, but the CLAUDE.md note above says firebaseio.com can be blocked). Every page uploads all marks its browser holds, since localStorage is shared across the site, so the same key may appear under several pages. A page's marks only reach the table after that browser opens the page once after this deploy.
- **Every carousel shows the card's mana cost and price right-aligned on its name line** (the user's ask, Nov 24, 2026, with a screenshot circling that spot). Cost is drawn with Scryfall's symbol SVGs (`svgs.scryfall.io`). Card data carries `mc` (the mana cost string; front face for double-faced cards, both halves for split cards). `tools/carousel/manacost.py` holds `mana(c)`, `fill()`/`fill_tree()`, the page JS (`manaCost()`) and the Python-side `html()`. Template pages put cost then price in the `.pr` column; `theme/review.html`, `final.html`, `theme/<slug>.html` and `angles.html` put the name and a `.rt` (cost, price) in `.nl` (on the narrow theme tiles `.rt` drops to its own right-aligned line when the name leaves no room). Every builder runs `manacost.fill()`/`fill_tree()` on its data; a new carousel must too. `add_mana_costs.py` patches pages built before this (safe to rerun). Pages are written as UTF-8 explicitly: a Windows run of `theme_picks.py` once mixed cp1252 bytes into `theme/revival-trance.html` (fixed Nov 24, 2026).
- Anything new we build or gather gets a row in `links.html` (see "Keep `links.html` current").
- Single file, inline CSS and JS, and comments that explain why.
- Every synced path must be in `allPaths()` and checked in `validValue()`.
- A new synced field must tolerate older phones that don't send it (see the `conceded` and `meta`
  handling in `adopt()`).
- Destructive actions take two taps (New game, Concede, Delete a result, changing the archenemy).
- Commit messages: `vX.Y: <what changed, in plain words>`.

## Decisions so far
- Poison was dropped on purpose.
- 3v1 didn't belong in Commander Life (v2.9's 3v1 mode was reverted), but in v1.25 the user asked for Archenemy built in, and it is now a Players option. `archenemy.html` is the older separate page.
- Seat colors are what the game log records as each player's "color combo", and since v3.21 each
  color pair is a deck.

## Branches in `BigLob/Mtg` (history, oldest to newest)
- `claude/mtg-commander-health-counter-m75zne`, `ccr-31ae3957-dadntz`, `ccr-b66a7c9b-cywcix`:
  early versions (`ccr-b66a7c9b-cywcix` is an abandoned side branch).
- `ccr-67e82241-afli68`: v1.0 to v2.7.
- `ccr-d009fee8-fnaynu`: Commander Life v2.8 to v3.5 and Archenemy v1.1 to v1.2, the latest source for both.
- `ccr-b9949e35-ihpa80`: `archenemy.html` v1.0 (branched from v2.8).

`BigLob/Mtg` has no `main`, so a new chat may start on an old branch. Start from the newest branch
above, or work here in `BigLob/commander-life`, where `main` is always what's live.
