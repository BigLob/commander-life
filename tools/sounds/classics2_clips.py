"""v1.175: the second batch of movie, TV, game show, wrestling, video game and meme clips (the first is
classics_clips.py), cut from myinstants
uploads (fetched into SRC, one <slug>.mp3 each) into sounds/, about -16 LUFS mono 64 kbps, and add them
to sounds/clips.json. Each is cut to its good part, 3 s or less where it can be, since longer clips
rarely come up; cuts also drop swearing. Run tools/sounds/make_list.py after.
Usage: python -X utf8 tools/sounds/classics2_clips.py <dir with the .mp3 files>"""
import concurrent.futures as cf, json, os, subprocess, sys
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
# group | name | slug | start-end in s (blank: all, silence trimmed) | quote (blank: a sound) | who | from
CLIPS = '''
Movies|movie-over-the-line|overtheline-43578||Over the line!|Walter|The Big Lebowski
Movies|movie-aggression|aggression-will-not-stand-64492||This aggression will not stand, man.|The Dude|The Big Lebowski
Movies|movie-world-of-pain|worldofpain-44333|2.6-4.1|You're entering a world of pain.|Walter|The Big Lebowski
Movies|movie-take-it-easy-dude|takeiteasydude-97533||Take 'er easy, dude.||The Big Lebowski
Movies|movie-yes-have-some|yes-have-some-98883||Yes, have some.||Ghostbusters
Movies|movie-we-got-one|we-got-one-83212|1.4-4.4|We got one!|Janine|Ghostbusters
Movies|movie-ron-burgundy|im-ron-burgundy-49335|5.05-7|I'm Ron Burgundy?|Ron Burgundy|Anchorman
Movies|movie-glass-case|glass-case-of-emotion-61917|0.2-3.1|I'm in a glass case of emotion!|Ron Burgundy|Anchorman
Movies|movie-beard-of-zeus|beard-of-zeus-13970||By the beard of Zeus!|Ron Burgundy|Anchorman
Movies|movie-price-is-wrong|the-price-is-wrong-b-horn-18047|0-3|The price is wrong, bitch!|Happy|Happy Gilmore
Movies|movie-die-clown|youre-gonna-die-clown-65033||You're gonna die, clown!|Happy|Happy Gilmore
Movies|movie-you-people|what-do-you-mean-you-people|3-5.6|What do you mean, you people?||Tropic Thunder
Movies|movie-survive|tropic-thunder-survive||Survive!||Tropic Thunder
Movies|movie-merman|merman-merman-89711|6.2-7.7|Merman!|Derek|Zoolander
Movies|movie-case-of-mondays|case-of-the-mondays-office-space-84621|1.2-4.1|Sounds like somebody's got a case of the Mondays.||Office Space
Movies|movie-swamp|what-are-you-doing-in-my-swamp-shrek-70339|0-2.95|What are you doing in my swamp?|Shrek|Shrek
Movies|movie-snake-in-my-boot|theres-a-snake-in-my-boots-woody-toy-story-19745||There's a snake in my boot!|Woody|Toy Story
Movies|movie-the-claw|the-claw-79203||The claw!|The aliens|Toy Story
Movies|movie-good-day-sir|willy-wonka-you-lose-good-day-sir-7608|2.35-5.35|You lose! Good day, sir!|Willy Wonka|Willy Wonka
Movies|movie-stop-dont|stop-dont-come-back||Stop. Don't. Come back.|Willy Wonka|Willy Wonka
Movies|movie-behind-the-curtain|pay-no-attention-to-that-man-behind-the-curtain-29448|0-3|Pay no attention to that man behind the curtain.|The Wizard|The Wizard of Oz
Movies|movie-pull-me-back-in|just-when-i-thought-i-was-out-they-pull-me-51848|2.7-5.2|They pull me back in.|Michael Corleone|The Godfather Part III
Movies|movie-double-dare|i-double-dare-you-16898|2.8-5.05|I dare you, I double dare you, motherfucker!|Jules|Pulp Fiction
Movies|movie-need-for-speed|the-need-for-speed-top-gun-329|2.9-5.8|The need for speed!||Top Gun
Movies|movie-mr-anderson|the-matrix-mr-anderson-72274||Mr. Anderson.|Agent Smith|The Matrix
Movies|movie-not-like-this|matrix-not-like-this-29821|0-2.6|Not like this.|Switch|The Matrix
Movies|movie-game-over-man|aliens-game-over-97741|1.3-3.7|Game over, man! It's game over!|Hudson|Aliens
Movies|movie-your-move-creep|robocop-your-move-creep-34508||Your move, creep.|RoboCop|RoboCop
Movies|movie-ed-209|ed-209-20-second-to-comply-83209|0-2.95|You have 20 seconds to comply.|ED-209|RoboCop
Movies|movie-chosen-wisely|you-choose-wisely|0.6-3.4|You have chosen wisely.|The Grail Knight|Indiana Jones and the Last Crusade
Movies|movie-sparta|300-this-is-sparta-66877|0.1-3.1|This is Sparta!|Leonidas|300
Movies|movie-freedom|freedom-braveheart|1.5-4.5|Freedom!|William Wallace|Braveheart
Movies|movie-silence|dumbledore-silence-26980|0-2.4|Silence!|Dumbledore|Harry Potter
Movies|movie-troll-in-dungeon|troll-in-the-dungeon|4.4-7.3|Troll in the dungeon!|Quirrell|Harry Potter
Lord of the Rings|lotr-second-breakfast|what-about-second-breakfast-60872||What about second breakfast?|Pippin|The Fellowship of the Ring
Lord of the Rings|lotr-my-precious|gollum-my-precious|1-3.9|My precious.|Gollum|The Two Towers
Monty Python|mp-much-rejoicing|much-rejoicing-19022|0-3|And there was much rejoicing.||Monty Python and the Holy Grail
Movies|movie-ludicrous-speed|ludicrous-speed-97807|0-3|Ludicrous speed, go!|Dark Helmet|Spaceballs
Movies|movie-shirley|i-am-serious-and-dont-call-me-shirley-65196|1.4-4.3|I am serious. And don't call me Shirley.|Dr. Rumack|Airplane!
Movies|movie-its-alive|its-alive-full-78263|4.1-7.1|It's alive!|Dr. Frankenstein|Young Frankenstein
Movies|movie-doesnt-go-here|she-doesnt-even-go-here-91113||She doesn't even go here!|Damian|Mean Girls
Movies|movie-get-in-loser|get-in-loser-were-going-shopping-10005||Get in, loser, we're going shopping.|Regina George|Mean Girls
Movies|movie-its-showtime|beetlejuice-its-showtime-17520||It's showtime.|Beetlejuice|Beetlejuice
Movies|movie-avengers-assemble|avengers-assemble-by-cap||Avengers, assemble!|Captain America|Avengers: Endgame
Movies|movie-inevitable|i-am-inevitable-thanos-9349|0-2.95|I am inevitable.|Thanos|Avengers: Endgame
Movies|movie-do-it-myself|thanos-fine-ill-do-it-myself-17493|2.3-5|I'll do it myself.|Thanos|Avengers: Age of Ultron
TV shows|tv-troll-toll|troll-toll-28271|0-1.55|You gotta pay the troll toll.||It's Always Sunny in Philadelphia
TV shows|tv-dozens-of-us|dozens-of-us-76276|0-3|There are dozens of us! Dozens!|Tobias|Arrested Development
TV shows|tv-literally|literally-chris-traeger||Literally.|Chris Traeger|Parks and Recreation
TV shows|tv-how-you-doin|joey-how-you-doin-41722||How you doin'?|Joey|Friends
TV shows|tv-say-my-name|say-my-name-breaking-bad-74216|2-4|Say my name.|Walter White|Breaking Bad
TV shows|tv-better-call-saul|better-call-saul-44969||Better call Saul!|Saul Goodman|Breaking Bad
TV shows|tv-shame|shame-shame-shame-tilintilin|0-2.95|Shame.|Septa Unella|Game of Thrones
TV shows|tv-not-today|sirio-forel-not-today-s||Not today.|Syrio Forel|Game of Thrones
TV shows|tv-it-is-known|it-is-known-56268||It is known.||Game of Thrones
TV shows|tv-timmy|timmy-south-park-68899||Timmy!|Timmy|South Park
TV shows|tv-howdy-ho|howdy-hooo|0-3|Howdy ho!|Mr. Hankey|South Park
TV shows|tv-its-gone|and-its-gone-south-park-89162||And it's gone.||South Park
TV shows|tv-i-hate-you-guys|i-hate-you-guys-eric-cartman-46469|1.2-3.5|I hate you guys.|Cartman|South Park
TV shows|tv-go-away-fat-man|stewie-go-away-fat-man-63205|0.1-3.05|Go away, fat man!|Stewie|Family Guy
TV shows|tv-take-my-money|take-my-money-futurama-49474||Shut up and take my money!|Fry|Futurama
TV shows|tv-my-manwich|my-manwich-17702|2.2-4.7|My Manwich!|Hermes|Futurama
TV shows|tv-koth-tell-you-what|i-tell-you-what-55190||I tell you what.|Hank Hill|King of the Hill
TV shows|tv-koth-bobby-no|bobby-hill-noooooo-2705||Nooooo!|Bobby Hill|King of the Hill
TV shows|tv-danger-zone|archer-danger-zone-69046|7.3-9.6|Danger zone!|Archer|Archer
TV shows|tv-phrasing|hey-phrasing-21780||Hey! Phrasing!|Archer|Archer
TV shows|tv-not-my-supervisor|youre-not-my-supervisor||You're not my supervisor!|Cheryl|Archer
TV shows|tv-cornholio|i-am-the-great-cornholio-82906|0-1.75|I am the great Cornholio!|Beavis|Beavis and Butt-Head
TV shows|tv-two-hours-later|two-hours-later-87509||Two hours later.|Narrator|SpongeBob SquarePants
TV shows|tv-yabba-dabba-doo|yabba-dabba-doo||Yabba dabba doo!|Fred Flintstone|The Flintstones
TV shows|tv-stupid-dog|stupid-dog-45913|0-1.6|Stupid dog!|Eustace|Courage the Cowardly Dog
TV shows|tv-thats-rough-buddy|thats-rough-buddy-33688||That's rough, buddy.|Zuko|Avatar: The Last Airbender
TV shows|tv-secret-tunnel|secret-tunnel-22956|0-2.8|Secret tunnel!|Chong|Avatar: The Last Airbender
TV shows|tv-kobe|kobe||Kobe!||Chappelle's Show
TV shows|tv-a-a-ron|k-p-a-aron-77138||You done messed up, A-A-Ron!|Mr. Garvey|Key & Peele
TV shows|tv-insubordinate|k-p-insubordinate-4594|0-3|Insubordinate and churlish.|Mr. Garvey|Key & Peele
TV shows|tv-more-cowbell|gotta-have-more-cowbell-56858||I gotta have more cowbell!|Christopher Walken|Saturday Night Live
TV shows|tv-sure-about-that|tr-you-sure-about-that-28898|0-1.95|You sure about that?|Tim Robinson|I Think You Should Leave
TV shows|tv-pity-the-fool|pity-the-fool-99186||I pity the fool.|Mr. T|
TV shows|tv-off-and-on-again|have-you-tried-turning-it-off-and-on-again-88847||Have you tried turning it off and on again?|Roy|The IT Crowd
TV shows|tv-exterminate|exterminate-dalek-4188||Exterminate!|A Dalek|Doctor Who
TV shows|tv-allons-y|allons-y-doctor-who-32473||Allons-y!|The Doctor|Doctor Who
TV shows|tv-you-donkey|gordon-you-donkey-90239||You fucking donkey!|Gordon Ramsay|Hell's Kitchen
TV shows|tv-happy-accidents|happyaccidents-87183|1.9-3.6|We have happy accidents.|Bob Ross|The Joy of Painting
TV shows|tv-you-get-a-car|you-get-a-car-oprah-24741|0.9-3.5|You get a car! You get a car!|Oprah|The Oprah Winfrey Show
Wrestling|wwe-rock-cooking|if-you-smell-what-the-rock-is-|4.85-7.85|What the Rock is cooking!|The Rock|WWE
Wrestling|wwe-undertaker-bell|the-undertaker-bell-30938|0-3|||The Undertaker's bell
Wrestling|wwe-john-cena|and-his-name-is-john-cena|0-2.9|And his name is John Cena!||WWE
Wrestling|wwe-cena-sure|john-cena-are-you-sure-about-that-36996||Are you sure about that?|John Cena|WWE
Wrestling|wwe-flair-woo|ric-flair-woo-82894||Woo!|Ric Flair|WWE
Wrestling|wwe-youre-fired|youre-fired-vkm-69206|0.7-3.2|You're fired!|Vince McMahon|WWE
Wrestling|wwe-no-chance|vince-mcmahon-no-chance-84207|0-2.9|You've got no chance.||WWE: Vince McMahon's theme
Game shows|show-millionaire-right|correct-millionaire-82475|0-3|||Who Wants to Be a Millionaire
Game shows|show-millionaire-wrong|wrong-millionaire-93692|0-3|||Who Wants to Be a Millionaire
Game shows|show-millionaire-final|final-millionaire-97279|0-3|||Who Wants to Be a Millionaire
Game shows|show-weakest-link|you-r-the-weakest-link-63646||You are the weakest link. Goodbye.|Anne Robinson|The Weakest Link
TV shows|tv-maury-lie|lie-detector-determined-that-was-a-lie-84328|0-2.8|The lie detector test determined that was a lie.|Maury|Maury
Game shows|show-deal-or-no-deal|deal-or-no-deal-uk-theme-9015|0-3|||Deal or No Deal
Video games|game-boomshakalaka|boom-shaka-laka-39381||Boomshakalaka!|Announcer|NBA Jam
Video games|game-on-fire|hes-on-fire-nba-jam-77998||He's on fire!|Announcer|NBA Jam
Video games|game-heating-up|hes-heating-up-nba-jam-42913||He's heating up!|Announcer|NBA Jam
Video games|game-terrible-shot|terrible-shot-nba-jam-2134||Terrible shot!|Announcer|NBA Jam
Memes and old tech|meme-run|run-vine|0-3|Run!||Vine
WarCraft|wc-leeroy|leeroy-jenkins|1.4-4.4|Leeroy Jenkins!|Leeroy Jenkins|World of Warcraft
Video games|game-here-we-go-again|ah-shit-here-we-go-again-cj-28334|0-3|Ah shit, here we go again.|CJ|GTA: San Andreas
Video games|game-gta-mission-passed|gta-sa-mission-passed|0.2-3.2|||GTA: San Andreas
Video games|game-gta-wasted|gta-v-wasted|0-3|||GTA V
Video games|game-fresh-meat|diablo-1-fresh-meat-36033||Ah, fresh meat!|The Butcher|Diablo
Skyrim|skyrim-the-wind|must-have-been-the-wind-18643||Must have been the wind.|Guard|Skyrim
Skyrim|skyrim-finally-awake|skyrim-youre-finally-awake-14904|0-3|Hey, you. You're finally awake.|Ralof|Skyrim
Video games|game-criminal-scum|oblivion-guard-criminal-scum-54799||Stop right there, criminal scum!|Guard|Oblivion
Video games|game-die-monster|die-monster|0-1.7|Die, monster!|Richter|Castlevania: Symphony of the Night
Video games|game-sonic-ring|sonic-ring||||Sonic
Video games|game-too-slow|sonic-youre-too-slow||You're too slow!|Sonic|Sonic
Video games|game-smash-game|ssb4-game||Game!|Announcer|Super Smash Bros.
Video games|game-smash-challenger|smash-bros-new-challenger-43191|0-3|||Super Smash Bros.
Video games|game-groovy|earthworm-jim-groovy-25866|0-1.6|Groovy!|Earthworm Jim|Earthworm Jim
Video games|game-holy-hand-grenade|worms-holy-hand-grenade-54717||||Worms: Holy Hand Grenade
Video games|game-for-the-emperor|for-the-emperorr-60186||For the Emperor!||Warhammer 40,000
Video games|game-blood-god|bloodforthebloodgod-89034|0-2.05|Blood for the Blood God!||Warhammer 40,000
Video games|game-democracy|say-hello-to-democracy-11327||Say hello to democracy!||Helldivers 2
Video games|game-sweet-liberty|sweet-liberty-my-leg-62365|1.5-4.2|For the love of liberty! My leg!||Helldivers 2
Video games|game-maidenless|no-maidens-42447|3.4-5.6|You are maidenless.|Varré|Elden Ring
Video games|game-knockout|cuphead-knockout-4574||A knockout!|Announcer|Cuphead
Video games|game-would-you-kindly|would-you-kindly-30138||Would you kindly?|Atlas|BioShock
Video games|game-legendary-drop|borderlands-lootdrop-legendary-62197|0-3|||Borderlands
Video games|game-tf2-this-is-bad|heavy-oh-this-is-bad||Oh, this is bad!|Heavy|Team Fortress 2
Video games|game-heroes-never-die|heros-never-die-66881||Heroes never die!|Mercy|Overwatch
Video games|game-cs-win|counter-terrorist-win-60780||Counter-terrorists win.||Counter-Strike
Video games|game-cs-bomb|counter-strike-bomb-has-been-planted-10030||The bomb has been planted.||Counter-Strike
Video games|game-villager|minecraft-villager-sound||||Minecraft villager
Video games|game-minecraft-level|minecraft-level-up-sound|0-3|||Minecraft
Video games|game-undertale-hit|undertale-damage-taken||||Undertale
Metal Gear|mgs-item|metal-gear-item-pickup-44026||||Metal Gear Solid
Pokémon|pkmn-super-effective|its-super-effective-gen3-72615||||Pokémon
Cartoons and toys|toon-wryyy|wryyy||||JoJo's Bizarre Adventure: Dio
Memes and old tech|meme-crickets|awkward-crickets-18144|0.4-3.4|||
Memes and old tech|meme-chipmunk|dramatic-chipmunk|0-3|||Dramatic chipmunk
Memes and old tech|meme-sad-violin|meme-violin-sad-violin-1460|0-3|||
Memes and old tech|meme-icq|icq-uh-oh-46540||||ICQ
Memes and old tech|meme-win95|windows-95-startup-sound-again-70075|0.5-3.5|||Windows 95
Memes and old tech|meme-nokia|nokia-3310-ring-24761|0.3-3.3|||Nokia 3310
Memes and old tech|meme-inception-horn|inception-horn-54878|0-3|||Inception
Memes and old tech|meme-yahoo|yahoo-yodel||Yahoo!||Yahoo! ads
Memes and old tech|meme-oh-no|infomercials-oh-no-47189||Oh no!||Infomercials
Memes and old tech|meme-billy-mays|hi-billy-mays-here||Hi, Billy Mays here!|Billy Mays|Infomercials
Memes and old tech|meme-x-files|x-files-theme-short-49821||||The X-Files
Memes and old tech|meme-benny-hill|benny-hill-chase-75648|0-3|||Yakety Sax, The Benny Hill Show
'''
P = os.path.join(ROOT, 'clips.json')
data = json.load(open(P, encoding='utf-8'))
have = {c['f'].split('/')[-1] for c in data}
rows = [l.split('|') for l in CLIPS.strip().split('\n')]
assert all(len(r) == 7 for r in rows) and len({r[1] for r in rows}) == len(rows)
TRIM = 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
def cut(r):
    grp, name, slug, span, *_ = r
    a, b = span.split('-') if span else (0, 99)
    out = os.path.join(ROOT, name + '.mp3')
    # The fades sit on the trimmed clip's own ends (a reversed fade-in is a fade-out).
    af = (f'atrim={a}:{b},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,{TRIM},'
          f'areverse,afade=t=in:d={0.25 if span else 0.03},areverse')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(SRC, slug + '.mp3'), '-ac', '1', '-af', af,
                    '-c:a', 'libmp3lame', '-b:a', '64k', out], check=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(cut, rows))
for grp, name, slug, span, quote, who, note in rows:
    if name in have: continue
    c = {'f': name, 'src': 'myinstants: ' + slug, 'url': f'https://www.myinstants.com/en/instant/{slug}/', 'grp': grp,
         'kind': 'talk' if quote else 'sound'}
    if note: c['note'] = note
    if quote: c['quote'] = quote
    if who: c['who'] = who
    data.append(c)
json.dump(data, open(P, 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False)
print(len(rows), 'clips', sum(1 for r in rows if r[1] in have), 'already listed')
