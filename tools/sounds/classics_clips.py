"""v1.168: cut the movie, TV, game show, wrestling, video game, cartoon and meme clips from myinstants
uploads (fetched into SRC, one <slug>.mp3 each) into sounds/, about -16 LUFS mono 64 kbps, and add them
to sounds/clips.json. Each is cut to its good part, 3 s or less where it can be, since longer clips
rarely come up; cuts also drop swearing. Run tools/sounds/make_list.py after.
Usage: python -X utf8 tools/sounds/classics_clips.py <dir with the .mp3 files>"""
import concurrent.futures as cf, json, os, subprocess, sys
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
# group | name | slug | start-end in s (blank: all, silence trimmed) | quote (blank: a sound) | who | from
CLIPS = '''
Game shows|show-price-ding|price-is-right-ding-86634||||The Price Is Right
Game shows|show-wheel-bankrupt|bankruptcy-wheel-of-fortune||||Wheel of Fortune
Game shows|show-wheel-solved|puzzle-solved-wheel-of-fortune-21728|0-3|||Wheel of Fortune
Game shows|show-feud-ding|family-feud-yes-ding-24818||||Family Feud
Game shows|show-feud-buzzer|family-feud-wrong-answer-buzzer-69882||||Family Feud
TV shows|tv-seinfeld-riff-1|seinfeld-sitcom-transition-bass-riff-67-35338|0.05-3|||Seinfeld
TV shows|tv-seinfeld-riff-2|seinfeld-sitcom-transition-bass-riff-16-62775|0-2.9|||Seinfeld
TV shows|tv-seinfeld-riff-3|seinfeld-sitcom-transition-bass-riff-42-66260||||Seinfeld
TV shows|tv-spongebob-fail|spongebob-fail-11236|0-3|||SpongeBob SquarePants
TV shows|tv-spongebob-boowomp|spongebob-boowomp-96031||||SpongeBob SquarePants
TV shows|tv-futurama-lets-go|futurama-lets-go-already-25994|0.1-3|Let's go already!||Futurama
TV shows|tv-futurama-zoidberg|hooray-for-zoidberg-32284||Hooray for Zoidberg!|Zoidberg|Futurama
TV shows|tv-futurama-calculon|calculon-noooooooo-6990|0.37-3.3|Noooooo!|Calculon|Futurama
TV shows|tv-rick-wubba|wubba-lubba-dub-dub-2-23931||Wubba lubba dub dub!|Rick|Rick and Morty
TV shows|tv-rick-my-man|my-man||My man!||Rick and Morty
TV shows|tv-rick-pickle|im-pickle-riiiick-3729||I'm Pickle Rick!|Rick|Rick and Morty
TV shows|tv-koth-dang-it-bobby|dang-it-bobby-41871||Dang it, Bobby.|Hank Hill|King of the Hill
TV shows|tv-koth-boy-aint-right|boy-aint-right-63027||That boy ain't right.|Hank Hill|King of the Hill
TV shows|tv-koth-loser|hank-hill-loser|0-1.65|Loser! You're a loser!|Hank Hill|King of the Hill
The Simpsons|simpsons-come-again|apu-thank-you-come-again-89925||Thank you, come again!|Apu|The Simpsons
The Simpsons|simpsons-krusty-what|krusty-what-the-hell-was-that-69480|1.33-2.6|What the hell was that?|Krusty|The Simpsons
The Office|office-parkour|parkour-parkour-95959|3.3-4.75|Parkour! Parkour!||The Office
The Office|office-how-dare-you|the-office-how-dare-you-62513||How dare you!||The Office
The Office|office-stay-calm|the-office-stay-calm-44855|0-3.02|Oh my god! Okay, it's happening! Everybody stay calm!|Michael Scott|The Office
TV shows|tv-huge-mistake|ive-made-a-huge-mistake-iso-99267||I've made a huge mistake.|Gob Bluth|Arrested Development
TV shows|tv-its-raw|its-raw-87371|0-1.6|It's raw!|Gordon Ramsay|Hell's Kitchen
TV shows|tv-lamb-sauce|wheres-the-lamb-sauce-60694||Where's the lamb sauce?|Gordon Ramsay|Hell's Kitchen
TV shows|tv-judy-too-bad|judge-judy-too-bad-91712||Well, that comes under the category of too bad.|Judge Judy|Judge Judy
TV shows|tv-crikey|crikey-steve-irwin-3328||Crikey!|Steve Irwin|The Crocodile Hunter
TV shows|tv-la-dee-da|well-la-dee-freaking-dah-31685|0.08-3.1|Well, la-dee-freakin'-da!|Chris Farley|Saturday Night Live
Movies|movie-how-about-no|how-about-noooooo-70866||How about no?|Dr. Evil|Austin Powers
Movies|movie-yeah-baby|yeah-baby-yeah-austin-powers-63868||Yeah, baby, yeah!|Austin Powers|Austin Powers
Movies|movie-why-wont-you-die|why-wont-you-die||Why won't you die?|Austin Powers|Austin Powers
Movies|movie-loud-noises|loud-noises-anchorman||Loud noises!|Brick Tamland|Anchorman
Movies|movie-best-friends|did-we-just-become-best-friends-65883||Did we just become best friends? Yup!||Step Brothers
Movies|movie-prestige|prestige-worldwide-59817|3.7-6.4|Prestige Worldwide.||Step Brothers
Movies|movie-alrighty-then|alrighty-then-ace-ventura-21008||Alrighty then!|Ace Ventura|Ace Ventura
Movies|movie-ace-loser|ace-ventura-loser-95280||Loser!|Ace Ventura|Ace Ventura
Movies|movie-shikaka|shikaka-ace-ventura-96239|0-2.6|Shikaka!||Ace Ventura
Movies|movie-inconceivable|inconceivable-button-4645||Inconceivable!|Vizzini|The Princess Bride
Movies|movie-storm-castle|have-fun-storming-the-castle-tpb-29757|1.8-3.5|Have fun storming the castle!|Miracle Max|The Princess Bride
Movies|movie-prepare-to-die|prepare-to-die-tpb-47554|8-9.98|Prepare to die.|Inigo Montoya|The Princess Bride
Movies|movie-no-roads|we-dont-need-roads-20658|1.1-4.05|Where we're going, we don't need roads.|Doc Brown|Back to the Future
Movies|movie-be-back|terminator-ill-be-back-74922||I'll be back.|The Terminator|The Terminator
Movies|movie-hasta-la-vista|hastala-vista-baby-terminator-2-62071|0.3-2.6|Hasta la vista, baby.|The Terminator|Terminator 2
Movies|movie-choppa|get-to-da-choppa|3.9-5.9|Get to the chopper!|Dutch|Predator
Movies|movie-stop-whining|stop-whining-19694||Stop whining!|Arnold Schwarzenegger|Kindergarten Cop
Movies|movie-museum|it-belongs-in-a-museum-91104||That belongs in a museum!|Indiana Jones|Indiana Jones and the Last Crusade
Movies|movie-hey-you-guys|hey-you-guys-goonies-6482|0.05-3|Hey, you guys!|Sloth|The Goonies
Movies|movie-kronk|pull-the-lever-kronk-84523|0-2.35|Pull the lever, Kronk!|Yzma|The Emperor's New Groove
Movies|movie-wrong-lever|wrong-lever-57347||Wrong lever!|Yzma|The Emperor's New Groove
Movies|movie-no-touchy|no-touchy-55076|0-2.25|Whoa! No touchy!|Kuzco|The Emperor's New Groove
Lord of the Rings|lotr-fool-of-a-took|fool-of-a-took-35362||Fool of a Took!|Gandalf|The Fellowship of the Ring
Movies|movie-entertained|gladiator-are-you-not-entertained-short-3771||Are you not entertained?|Maximus|Gladiator
Movies|movie-filthy-animal|merry-christmas-ya-filthy-5959|0.1-2.6|Merry Christmas, ya filthy animal!||Home Alone 2
Movies|movie-marv-yell|home-alone-marvs-yell-54227|2.2-4.3|||Home Alone: Marv
Movies|movie-tps|tps-reports-32662|5.8-7.4|That would be great.|Bill Lumbergh|Office Space
Movies|movie-whats-happening|whats-happening-72724||What's happening?|Bill Lumbergh|Office Space
Movies|movie-napoleon-idiot|idiot-napoleon-38770||Idiot!|Napoleon|Napoleon Dynamite
Movies|movie-napoleon-gosh|napoleon-gosh-25432||Gosh!|Napoleon|Napoleon Dynamite
Wrestling|wwe-bell|wwe-ringbell-23571|0-2.7|||the ring bell
Wrestling|wwe-macho-oh-yeah|oh-yeah-macho-man-randy-savage-92311||Oh yeah!|Randy Savage|WWE
Wrestling|wwe-macho-cream|cream-of-the-crop-87348||The cream of the crop!|Randy Savage|WWE
Wrestling|wwe-austin-hell-yeah|hell-yeah-stone-cold-65406|0-2.4|Give me a hell yeah!|Stone Cold Steve Austin|WWE
Wrestling|wwe-austin-what|stone-cold-what-99735||What?|Stone Cold Steve Austin|WWE
Video games|game-pacman-death|pac-man-death-71069||||Pac-Man
Video games|game-pacman-ghost|pac-man-ghost-eat-65847||||Pac-Man
Video games|game-crash-woah|woah-crash-bandicoot-53169||Woah!|Crash|Crash Bandicoot
Video games|game-invincible|i-am-invincible-goldeneye-88527|0.1-2.05|I am invincible!|Boris|GoldenEye
Video games|game-kirby-poyo|poyo-kirby-40426||||Kirby: poyo
Video games|game-kirby-falling|kirby-falling-59921||||Kirby
Video games|game-runescape-level|runescape-attack-level-up-66715||||RuneScape
Video games|game-runescape-death|runescape-death-tune-21319|0-3|||RuneScape
WarCraft|wc-level-up|wow-level-up|0.65-3.6|||World of Warcraft
WarCraft|wc-quest-complete|wow-quest-complete-59771|0.6-3.55|||World of Warcraft
Video games|game-aoe-horn|age-of-empires-horn||||Age of Empires
Video games|game-aoe-gold|aoe2-en-taunt-05-gold-please-9931||Gold, please.||Age of Empires II
Video games|game-aoe-all-hail|aoe2-en-taunt-08-all-hail-44139||All hail! King of the losers!||Age of Empires II
Video games|game-sims-sul-sul|sul-sul-82979||Sul sul!|a Sim|The Sims
Video games|game-sims-bad|sims-bad-interaction-79691|0.1-3|||The Sims
Video games|game-tf2-pan|tf2-frying-pan||||Team Fortress 2
Video games|game-tf2-crit|tf2-critical-hit-33843||||Team Fortress 2
Video games|game-re4-welcome|welcome-mercador-re4-20742||Welcome!|The Merchant|Resident Evil 4
Video games|game-amongus-role|among-us-role-reveal-sound-effect-3925|0-2.95|||Among Us
Video games|game-amongus-meeting|among-us-emergency-meeting-5844|0-3|||Among Us
Video games|game-lol-defeat|lol-defeat-95029||Defeat!|Announcer|League of Legends
Video games|game-lol-slain|lol-an-ally-has-been-slain-76284||An ally has been slain.|Announcer|League of Legends
Memes and old tech|meme-xp-startup|windows-xp-startup-sound-58970|0.1-3.1|||Windows XP
Memes and old tech|meme-xp-shutdown|windows-xp-shutdown|0-2.6|||Windows XP
Memes and old tech|meme-xp-error|windows-xp-error-sound-download-8853||||Windows XP
Memes and old tech|meme-aol-mail|aol-youve-got-mail||You've got mail!|AOL|AOL
Memes and old tech|meme-aol-dialup|aol-dial-up-39094|4-6.95|||AOL dial-up
Memes and old tech|meme-airhorn|dj-airhorn||||
Memes and old tech|meme-vine-boom|vine-boom-sound-70972||||
Memes and old tech|meme-bruh|bruh||Bruh.||
Memes and old tech|meme-goat-scream|screaming-goat-best||||
Memes and old tech|meme-kool-aid|oh-yeah-kool-aid-man-35548||Oh yeah!|Kool-Aid Man|Kool-Aid ads
Memes and old tech|meme-taco-bell|tacobellsound-94551||||Taco Bell ads
Cartoons and toys|toon-morphin-time|its-morphin-time-power-rangers-80009||It's morphin time!||Power Rangers
Cartoons and toys|toon-time-to-duel|its-time-to-duel-92654||It's time to duel!|Yugi|Yu-Gi-Oh!
Cartoons and toys|toon-life-points|yu-gi-oh-life-points-counter-80135|0-2.9|||Yu-Gi-Oh! life points
Cartoons and toys|toon-transform|transformers-transforming-3503||||Transformers
Cartoons and toys|toon-have-the-power|i-have-the-power|0-4.9|I have the power!|He-Man|He-Man
Cartoons and toys|toon-thundercats-ho|thundercats-howwwwww-95049|7.6-10.5|ThunderCats, ho!|Lion-O|ThunderCats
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
