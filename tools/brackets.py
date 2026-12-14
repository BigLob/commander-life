"""Commander bracket reference: the card lists to compare a deck against.

Writes brackets/: index.html (searchable page), lists.json (the same, for scripts) and one .txt per list.
Sources: Wizards' December 14, 2026 announcements (Game Changers and their categories, the banned list),
Scryfall (cards, its otag:tutor, otag:extra-turn and otag:mass-land-denial tags) and Commander Spellbook
(two-card combos, tutor marks). Run: python tools/brackets.py  (BRACKETS_CACHE=<folder> reuses downloads).
After a bracket or ban update: edit GC, BANNED, SNAPSHOT and RULES here, then rerun.
"""
import html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'brackets')
CACHE = os.environ.get('BRACKETS_CACHE')
SNAPSHOT = 'December 14, 2026'

# Game Changers by Wizards' own five categories (Dec 14, 2026). Checked against Scryfall on every run.
GC = {
    'Disruption': ['Aura Shards', 'Braids, Cabal Minion', 'Cyclonic Rift', 'Drannith Magistrate', 'Farewell',
                   'Fierce Guardianship', 'Force of Will', 'Glacial Chasm', 'Grand Arbiter Augustin IV', 'Humility',
                   'Narset, Parter of Veils', 'Notion Thief', 'Opposition Agent', 'Orcish Bowmasters',
                   "Teferi's Protection", 'Tergrid, God of Fright', 'The Tabernacle at Pendrell Vale'],
    'Tutors': ['Crop Rotation', 'Demonic Consultation', 'Demonic Tutor', 'Enlightened Tutor', 'Entomb', 'Gamble',
               'Gifts Ungiven', 'Imperial Seal', 'Intuition', 'Mystical Tutor', 'Natural Order',
               'Survival of the Fittest', 'Tainted Pact', 'Vampiric Tutor', 'Worldly Tutor'],
    'Resource Advantage': ["Bolas's Citadel", 'Field of the Dead', 'Griselbrand', "Jeska's Will", 'Mana Drain',
                           'Necropotence', 'Rhystic Study', 'Seedborn Muse', 'Smothering Tithe', 'Sylvan Primordial',
                           'The One Ring'],
    'Permanent Fast Mana': ['Ancient Tomb', 'Chrome Mox', "Gaea's Cradle", 'Gemstone Caverns', 'Grim Monolith',
                            "Lion's Eye Diamond", 'Mana Vault', "Mishra's Workshop", 'Mox Amber', 'Mox Diamond',
                            'Mox Opal', "Serra's Sanctum"],
    'Combo Pieces': ['Ad Nauseam', 'Displacer Kitten', "Thassa's Oracle", 'Underworld Breach'],
}
ADDED = ['Griselbrand', 'Sylvan Primordial', 'Entomb', 'Demonic Consultation', 'Tainted Pact', 'Displacer Kitten',
         'Mana Drain', 'Mox Opal', 'Mox Amber', 'Gemstone Caverns']
REMOVED = ['Biorhythm', 'Coalition Victory', 'Consecrated Sphinx', 'Panoptic Mirror']
UNBANNED = ['Griselbrand', 'Sylvan Primordial']  # Scryfall may lag: still marked banned there for now

# Wizards' banned page names these; the rest of the banned list is whole groups (read from Scryfall).
BANNED = ['Ancestral Recall', 'Balance', 'Black Lotus', 'Channel', 'Chaos Orb', 'Dockside Extortionist',
          'Emrakul, the Aeons Torn', 'Erayo, Soratami Ascendant', 'Falling Star', 'Fastbond', 'Flash',
          'Golos, Tireless Pilgrim', 'Hullbreacher', 'Iona, Shield of Emeria', 'Jeweled Lotus', 'Karakas',
          'Leovold, Emissary of Trest', 'Library of Alexandria', 'Limited Resources', 'Mana Crypt', 'Mox Emerald',
          'Mox Jet', 'Mox Pearl', 'Mox Ruby', 'Mox Sapphire', 'Nadu, Winged Wisdom', 'Paradox Engine',
          'Primeval Titan', 'Prophet of Kruphix', 'Recurring Nightmare', 'Rofellos, Llanowar Emissary', 'Shahrazad',
          'Sundering Titan', 'Time Vault', 'Time Walk', 'Tinker', 'Tolarian Academy', 'Trade Secrets', 'Upheaval',
          "Yawgmoth's Bargain"]
ANTE = ['Amulet of Quoz', 'Bronze Tablet', 'Contract from Below', 'Darkpact', 'Demonic Attorney', 'Jeweled Bird',
        'Rebirth', 'Tempest Efreet', 'Timmerian Fiends']
OFFENSIVE = ['Cleanse', 'Crusade', 'Imprison', 'Invoke Prejudice', 'Jihad', 'Pradesh Gypsies', 'Stone-Throwing Devils']

# Tagged as a tutor on Scryfall but it only takes over other players' searches.
NOT_TUTORS = ['Opposition Agent']

# Land denial the Scryfall tag misses, by our reading of Wizards' definition. Kept apart and labelled.
MLD_EXTRA = {
    'Destructive Force': 'each player sacrifices five lands',
    'Natural Balance': 'caps everyone at five lands',
    'Worms of the Earth': 'nobody can play lands',
    'Sands of Time': 'replaces the untap step',
    'Tectonic Hellion': 'whoever has the most lands sacrifices two, each attack',
    'Ember Swallower': 'each player sacrifices three lands',
    'Pox': 'each player sacrifices a third of their lands (fewer than four each in many games)',
    'Planetary Annihilation': 'everyone keeps six lands; disputed (an EDHREC article argues it is not denial)',
}

RULES = [
    # bracket, name, turns, game changers, extra turns, two-card combos, land denial, what players expect
    ('1', 'Exhibition', 'about 9', 'none', '0 or 1, intentional', 'none', 'none',
     'Theme first; flexible rules as the table agrees.'),
    ('2', 'Battlecruiser', 'about 8', 'none', '0 or 1, intentional', 'none', 'none',
     'Low pressure, incremental wins you can see coming.'),
    ('3', 'Clash', 'about 7', 'up to 3, no Permanent Fast Mana', '0 or 1, intentional', 'none', 'none',
     'Consistent game plans and regular disruption; a strong board wins in a turn or two.'),
    ('4', 'High-Power', 'about 5', 'up to 6, at most 3 Permanent Fast Mana', 'no limit', 'allowed', 'none',
     'Explosive, well tuned; can win from little on board.'),
    ('5', 'Unlimited', 'any turn', 'no limit', 'no limit', 'allowed', 'allowed',
     'The strongest decks; includes cEDH. Banned list only.'),
]

SOURCES = [
    ('Wizards: Commander Brackets Beta Update, December 14, 2026',
     'https://magic.wizards.com/en/news/announcements/commander-brackets-beta-update-december-14-2026'),
    ('Wizards: Commander Banned and Restricted, December 14, 2026',
     'https://magic.wizards.com/en/news/announcements/commander-banned-and-restricted-december-14-2026'),
    ("Wizards' bracket infographic (PDF)",
     'https://media.wizards.com/2026/images/daily/Commander%20Brackets_12.14.2026_Hsdj38dhhD.pdf'),
    ('Wizards: Brackets announcement (the land denial definition)',
     'https://magic.wizards.com/en/news/announcements/introducing-commander-brackets-beta'),
    ('Wizards: banned list', 'https://magic.wizards.com/en/banned-restricted-list'),
    ('Scryfall', 'https://scryfall.com'),
    ('Commander Spellbook', 'https://commanderspellbook.com'),
    ('Commander Brackets changelog (cross-check)', 'https://commanderbrackets.com/changelog'),
    ('PodBalance Game Changers list (cross-check)', 'https://podbalance.gg/blog/commander-game-changers-list'),
    ('ScrollVault bracket guide (cross-check)', 'https://scrollvault.net/guides/commander-brackets.html'),
]


def get(url):
    for t in range(6):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'commander-ref/1.0', 'Accept': 'application/json'})
            return json.load(urllib.request.urlopen(req, timeout=90))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {}
            time.sleep(15 * (t + 1))
        except Exception:
            time.sleep(15 * (t + 1))
    sys.exit('could not read ' + url)


def cached(name, fetch):
    path = CACHE and os.path.join(CACHE, name + '.json')
    if path and os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    data = fetch()
    if path:
        os.makedirs(CACHE, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f)
    return data


def scryfall(name, q):
    def fetch():
        url = 'https://api.scryfall.com/cards/search?' + urllib.parse.urlencode({'q': q, 'order': 'edhrec'})
        out = []
        while url:
            d = get(url)
            out += d.get('data', [])
            url = d.get('next_page') if d.get('has_more') else None
            time.sleep(0.6)
        return out
    return cached(name, fetch)


def pages(url, keep):
    out = []
    while url:
        d = get(url)
        out += [k for k in (keep(x) for x in d['results']) if k]
        url = d.get('next')
        time.sleep(0.2)
    return out


def text(c):
    return c.get('oracle_text') or ' // '.join(f.get('oracle_text', '') for f in c.get('card_faces', []))


def row(c):
    """One card for the lists: name, mana value, color identity."""
    return {'n': c['name'], 'mv': int(c.get('cmc') or 0), 'ci': ''.join(c.get('color_identity') or []) or 'C'}


LAND = r'(basic )?(land|plains|island|swamp|mountain|forest|gate|desert|cave|town|locus|urza)'
NONLAND = r'card named|creature|artifact|enchantment|instant|sorcery|planeswalker|legendary|permanent|equipment|aura'


def land_only(c):
    """True when every search on the card can only find lands."""
    t = text(c).lower()
    finds = re.findall(r'search(?:es)? (?:your|their|his or her) (?:library|graveyard[^.]*?library)[^.]*? for ([^.]*)', t)
    if not finds:
        return 'landcycling' in t.replace(' ', '')
    for s in finds:
        s = re.split(r',? (?:and )?(?:reveal|put|then|and shuffle)|, ', s)[0]
        if not re.search(LAND, s) or re.search(NONLAND, s):
            return False
    return True


def main():
    legal = ' legal:commander'
    gc_cards = scryfall('gc', 'is:gamechanger')
    listed = {n for v in GC.values() for n in v}
    seen = {c['name'].split(' // ')[0] for c in gc_cards}
    if listed != seen:
        print('WARNING: Game Changers differ from Scryfall:', sorted(listed ^ seen))

    banned_sf = {c['name'].split(' // ')[0] for c in scryfall('banned', 'banned:commander')} - set(UNBANNED)
    conspiracy = sorted(c['name'] for c in scryfall('conspiracy', 't:conspiracy banned:commander'))
    other = banned_sf - set(BANNED) - set(conspiracy) - set(ANTE) - set(OFFENSIVE)
    missing = (set(BANNED) | set(ANTE) | set(OFFENSIVE)) - banned_sf
    if other or missing:
        print('WARNING: banned list differs from Scryfall. Only there:', sorted(other), 'only here:', sorted(missing))

    extra = [row(c) for c in scryfall('extra', 'otag:extra-turn' + legal)]
    mld_cards = scryfall('mld', 'otag:mass-land-denial' + legal)
    mld = [row(c) for c in mld_cards]
    mld_names = {c['n'] for c in mld}
    mld_more = []
    for name, why in MLD_EXTRA.items():
        if name in mld_names:
            continue
        found = scryfall('mld_' + re.sub(r'\W', '', name), f'!"{name}"' + legal)
        if not found:
            print('WARNING: not found or not legal:', name)
            continue
        mld_more.append({**row(found[0]), 'why': why})

    sb_tutor = set(cached('sb_tutor', lambda: pages(
        'https://backend.commanderspellbook.com/cards/?limit=100', lambda c: c['name'] if c['tutor'] else None)))
    nonland, lands = [], []
    # Sylvan Primordial searches for Forests but may still read as banned on Scryfall, so ask for it by name.
    for c in scryfall('tutor', 'otag:tutor (legal:commander or !"Sylvan Primordial")'):
        if c['name'] in NOT_TUTORS:
            continue
        r = row(c)
        if c['name'].split(' // ')[0] in listed:
            r['gc'] = True
        if c['name'] in sb_tutor:
            r['sb'] = True
        (lands if land_only(c) and c['name'] not in GC['Tutors'] else nonland).append(r)
    have = {r['n'] for r in nonland + lands}
    for name in GC['Tutors']:  # the official tutor category counts even where the tag missed a card
        if name not in have:
            nonland.append({**row(next(c for c in gc_cards if c['name'] == name)), 'gc': True})

    def combo(v):
        if v['requires'] or len(v['uses']) != 2:
            return None
        makes = [p['feature']['name'] for p in v['produces']]
        big = [m for m in makes if re.search(r'win the game|loses? the game|lock|draw the game|infinite turns|mass land', m, re.I)]
        rest = [m for m in makes if m not in big]
        needs = ' '.join(x for x in (v.get('easyPrerequisites'), v.get('notablePrerequisites')) if x).strip()
        return {'a': v['uses'][0]['card']['name'], 'b': v['uses'][1]['card']['name'],
                'r': '; '.join((big + rest)[:3]), 'x': ' '.join(needs.split())[:220], 'p': v.get('popularity') or 0}
    combos = cached('combos', lambda: pages(
        'https://backend.commanderspellbook.com/variants/?limit=100&q=cards%3D2%20legal%3Acommander', combo))
    combos.sort(key=lambda c: -c['p'])

    data = {
        'snapshot': SNAPSHOT,
        'rules': [dict(zip(('bracket', 'name', 'turns', 'gameChangers', 'extraTurns', 'twoCardCombos',
                            'massLandDenial', 'expect'), r)) for r in RULES],
        'gameChangers': GC, 'gameChangersAdded': ADDED, 'gameChangersRemoved': REMOVED,
        'banned': {'cards': BANNED, 'conspiracies': conspiracy, 'ante': ANTE, 'offensive': OFFENSIVE,
                   'companionOnly': ['Lutri, the Spellchaser'], 'unbanned': UNBANNED},
        'extraTurns': extra, 'massLandDenial': mld, 'massLandDenialOurAdditions': mld_more,
        'tutors': nonland, 'landTutors': lands, 'twoCardCombos': combos,
    }
    os.makedirs(OUT, exist_ok=True)

    def write(name, body):
        with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(body)

    write('lists.json', json.dumps(data, ensure_ascii=False, separators=(',', ':')))

    def txt(name, title, lines):
        write(name, f'# {title} (snapshot {SNAPSHOT}; tools/brackets.py)\n' + '\n'.join(lines) + '\n')

    txt('game-changers.txt', f'Game Changers, {len(listed)}',
        [l for k, v in GC.items() for l in [f'\n## {k} ({len(v)})', *v]])
    txt('banned.txt', 'Banned in Commander',
        ['\n## Named cards', *BANNED, '\n## Conspiracies', *conspiracy, '\n## Ante', *ANTE,
         '\n## Offensive', *OFFENSIVE, '\n## Banned as a companion only', 'Lutri, the Spellchaser'])
    txt('extra-turns.txt', f'Extra-turn cards, {len(extra)}', [c['n'] for c in extra])
    txt('mass-land-denial.txt', f'Mass land denial, {len(mld)} tagged + {len(mld_more)} of ours',
        [c['n'] for c in mld] + ['\n## Our additions (judgement calls)'] + [f"{c['n']}  # {c['why']}" for c in mld_more])
    txt('tutors.txt', f'Tutors that can find something other than a land, {len(nonland)}', [c['n'] for c in nonland])
    txt('land-tutors.txt', f'Land-only tutors, fetches included, {len(lands)}', [c['n'] for c in lands])
    txt('two-card-combos.txt', f'Two-card combos, {len(combos)}, most played first',
        [f"{c['a']} + {c['b']}  # {c['r']}" for c in combos])

    with open(os.path.join(ROOT, 'tools', 'brackets-template.html'), encoding='utf-8') as f:
        page = f.read()
    sources = ''.join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for t, u in SOURCES)
    page = page.replace('__SOURCES__', sources).replace('__SNAPSHOT__', SNAPSHOT)
    page = page.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    write('index.html', page)
    print(f'game changers {len(listed)}, banned {len(BANNED) + len(conspiracy) + len(ANTE) + len(OFFENSIVE)}, '
          f'extra turns {len(extra)}, land denial {len(mld)}+{len(mld_more)}, tutors {len(nonland)} '
          f'(land-only {len(lands)}), two-card combos {len(combos)}')


if __name__ == '__main__':
    main()
