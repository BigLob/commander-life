"""v1.177: Furby, The Sims, Nickelodeon and other things someone born in 1988 grew up with (toys, PC and
console sounds, TV, movies, ads, music, early web), cut from myinstants uploads (fetched into SRC, one <slug>.mp3
each) into sounds/, about -16 LUFS mono 64 kbps, and added to sounds/clips.json as the group "90s kid" (the remote's
90s kid, Furby and Sims buttons). Most are 3 s or less. Laughs are left out. Run tools/sounds/make_list.py after.
Usage: python -X utf8 tools/sounds/nostalgia_clips.py <dir with the .mp3 files>"""
import concurrent.futures as cf, json, os, subprocess, sys
import numpy as np
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
# group | name | slug | start-end in s (blank: all, silence trimmed) | quote (blank: a sound) | who | from
CLIPS = '''
90s kid|furby-fanfare|furby-boom-fanfare-sfx-3298|0.05-3.05|||Furby
90s kid|furby-burp|furby-boom-burp-sfx-80865||||Furby
90s kid|furby-drink|furby-boom-drink-sfx-32107|3.85-6.85|||Furby
90s kid|furby-hi|furby-hi-26422||||Furby
90s kid|furby-where-are-you|furby-where-are-you-5893||||Furby
90s kid|furby-tatoto|furby-tatoto-54242||||Furby
90s kid|furby-speak|furby-speak-11514||||Furby
90s kid|furby-sleep|furby-sleep-79022|0-2.1|||Furby
90s kid|furby-sings|furby-sings-33781||||Furby
90s kid|furby-shock|furby-shock-46304||||Furby
90s kid|furby-nature|furby-nature-80629||||Furby
90s kid|furby-doo-doo|furby-polo-doo-doo-3378|0-2.2|||Furby
90s kid|furby-outro|furby-outro-music-77322||||Furby
90s kid|furby-intro|furby-intro-music-97555|0-2.4|||Furby
90s kid|furby-music|furby-music-3-66852||||Furby
90s kid|furby-chatter-1|furby-44437|0.25-3.25|||Furby
90s kid|furby-chatter-2|furby-44437|7.5-10.5|||Furby
90s kid|sims-burglar|sims-1-robber-music-5650|0.3-3.3|||The Sims: burglar
90s kid|sims-success|success-sims1-10634|0.1-3.1|||The Sims
90s kid|sims-womp|sims-womp-37509||||The Sims
90s kid|sims-minus|sims-minus-41974|0.35-3.35|||The Sims
90s kid|sims-naughty|naughty-sim-56535|1.1-4.1|||The Sims
90s kid|sims-birthday|sims-2-confetti-growing-up-95353||||The Sims 2: growing up
90s kid|sims-wish|sims-2-wish-fulfilled-38826||||The Sims 2: wish fulfilled
90s kid|sims-love|sims-2-falling-in-love-48733|0.45-3.45|||The Sims 2: falling in love
90s kid|sims-crush|sims-2-crush-46796|0.4-3.4|||The Sims 2: crush
90s kid|nick-logo|nickelodeon|3.05-6.05|Nickelodeon!||Nickelodeon
90s kid|nick-guts|guts-11106||Do you have it? Guts!||Nickelodeon GUTS
90s kid|nick-kenan-why|whyyyy-kenan-and-kel-22468||Why?!|Kenan|Kenan & Kel
90s kid|nick-good-burger|good-burger|0-2.65|Welcome to Good Burger, home of the Good Burger.|Ed|Good Burger
90s kid|nick-all-dudes|were-all-dudes|2.75-5.75|She's a dude, 'cause we're all dudes, hey!|Ed|Good Burger
90s kid|nick-clarissa-chord|sams-chord-from-clarissa-20414||||Clarissa Explains It All: Sam's chord
90s kid|nick-rugrats|rugrats-title-card-25371|0.25-3.25|||Rugrats
90s kid|nick-rugrats-scream|rugrats-charlotte-scream-7185||||Rugrats: Charlotte
90s kid|nick-rugrats-oh-no|drew-pickles-oh-no-37409||Oh no!|Drew Pickles|Rugrats
90s kid|nick-rugrats-mud|tastes-like-mud-26501|0-2|This coffee tastes like mud!||Rugrats
90s kid|nick-rugrats-pudding|stu-chocolate-pudding-95035|8.1-10.53|Because I've lost control of my life.|Stu Pickles|Rugrats
90s kid|nick-rugrats-4am|stu-chocolate-pudding-95035|4.1-5.95|It's four o'clock in the morning.|Didi Pickles|Rugrats
90s kid|nick-klasky-csupo|klasky-csupo-robot-logo-13150|0.05-3.05|||Klasky Csupo logo
90s kid|nick-klasky-boing|klasky-csupo-boing-sound-effect-54451||||Klasky Csupo logo
90s kid|nick-thornberrys-donnie|wild-thornberrys-donnie-58579|0.3-3.3|||The Wild Thornberrys: Donnie
90s kid|nick-arnold-chocolate|chocolate-boy-27688|0-2.9|Chocolate! Chocolate!|Chocolate Boy|Hey Arnold!
90s kid|nick-ren-hoek|ren-thats-hoek-you-idiot-59688||That's Hoek, you idiot!|Ren|The Ren & Stimpy Show
90s kid|nick-ren-listen|listen-you-idiot-whisper-49848||Listen, you idiot.|Ren|The Ren & Stimpy Show
90s kid|nick-stimpy-scream|stimpy-screaming-45931||||The Ren & Stimpy Show: Stimpy
90s kid|nick-log|ren-and-stimpy-log-song-short-1991-90571|4.05-8.1|It's log, it's log, it's better than bad, it's good!||The Ren & Stimpy Show
90s kid|nick-rocko-oh-baby|rocko-oh-baby-65922||Oh baby, oh baby, oh baby.||Rocko's Modern Life
90s kid|nick-rocko-button|rocko-push-that-button-54997|0.4-3.4|Push that button!||Rocko's Modern Life
90s kid|nick-zim-lie|lies-invader-zim|0-2.85|You lie! You lie!|Zim|Invader Zim
90s kid|nick-zim-science|not-scientifically-possible-30684||Not scientifically possible!|Zim|Invader Zim
90s kid|nick-gir-squirrel|i-saw-a-squirrel-86262|0.1-1.5|I saw a squirrel!|GIR|Invader Zim
90s kid|nick-zim-need|i-have-a-mighty-need-35939||I have a mighty need!||Invader Zim
90s kid|nick-mail-time|mail-time-blues-clues-71488|0-2.65|Mail time! Mail time! Mail time!|Steve|Blue's Clues
90s kid|nick-a-clue|a-clue-2-62894||A clue! A clue!||Blue's Clues
90s kid|nick-blue-bark|blue-bark-1-37142||||Blue's Clues: Blue
90s kid|nick-sb-ready|spongebob-im-ready-short-75952||I'm ready!|SpongeBob|SpongeBob SquarePants
90s kid|nick-sb-my-leg|my-leg-spongebob-fish-clear-95532||My leg!|Fred|SpongeBob SquarePants
90s kid|nick-sb-chocolate|chocolate-spongebob-63303|0-2.55|Chocolate!||SpongeBob SquarePants
90s kid|nick-sb-money|mr-krabs-money-89711||Money!|Mr. Krabs|SpongeBob SquarePants
90s kid|nick-poof|fairly-oddparents-poof-71007||||The Fairly OddParents
90s kid|nick-dimmadome|doug-dimmadome-owner-12702||My name is Doug Dimmadome, owner of the Dimmsdale Dimmadome.|Doug Dimmadome|The Fairly OddParents
90s kid|nick-brain-blast|have-a-brain-blast-73898|0-2.2|Have a brain blast!||Jimmy Neutron
90s kid|toy-tamagotchi|tamagotchi-attention-52472||||Tamagotchi
90s kid|toy-bop-it|bop-it-extreme-sounds-34210|0-2.5|Bop it! Twist it!||Bop It
90s kid|toy-bop-it-scream|bop-it-original-scream-and-drumoll-70664||||Bop It
90s kid|toy-bop-it-sleep|im-goin-ta-sleep-bop-it-31534||I'm going to sleep.||Bop It
90s kid|toy-nerf|its-nerf-or-nothin-65740|4.1-6.25|It's Nerf or nothin'!||Nerf ads
90s kid|toy-chia-pet|chia-pet-72109||Ch-ch-ch-chia!||Chia Pet ads
90s kid|toy-clapper|clap-on-clap-off-the-clapper-67415|0-3.9|Clap on, clap off, the Clapper!||The Clapper ads
90s kid|pc-carmen|carmen-sandiego-57599|0-3|Where in the world is Carmen Sandiego?||Where in the World Is Carmen Sandiego?
90s kid|pc-pajama-sam|pajama-sam-tada-75938||Ta-da!|Pajama Sam|Pajama Sam
90s kid|pc-lemmings|lemmings-lets-go-35349||Let's go!||Lemmings
90s kid|pc-aim-door|door-open-aim-93903||||AIM: buddy signs on
90s kid|pc-aim-message|aim-incoming-message-33364||||AIM: message
90s kid|pc-msn-nudge|msn-nudge-28023||||MSN Messenger nudge
90s kid|pc-winamp|winamp-it-really-whips-the-llamas-ass-17938|1.6-4.6|It really whips the llama's ass!||Winamp
90s kid|pc-win98|windows-98-startup-sound-30078|0.6-3.6|||Windows 98
90s kid|pc-win31-tada|windows-31-startup-tada||||Windows 3.1
90s kid|pc-win95-chord|windows-95-chord-sound-73||||Windows 95 error
90s kid|pc-mac|mac-startup-1995-1996-38155||||Mac startup, 1995
90s kid|pc-floppy|donp-copy-that-floppy-4453||Don't copy that floppy!||Don't Copy That Floppy
90s kid|con-game-boy|game-boy-startup||||Game Boy startup
90s kid|con-ps1|ps1-startup-82606|0-3|||PlayStation startup
90s kid|con-dreamcast|sega-dreamcast-startup-74407|0.1-3.1|||Dreamcast startup
90s kid|con-sega|sega-hd-11233||Sega!||Sega Genesis startup
90s kid|con-gamecube|gamecube-startup|0.35-4.85|||GameCube startup
90s kid|con-tony-hawk|tony-hawk-special-trick-86581||||Tony Hawk's Pro Skater
90s kid|con-dk64|don-don-donkey-kong-68218|0-3.95|Don, don, Donkey Kong!||Donkey Kong
90s kid|con-jiggy|jiggy-banjo-kazooie-90122|0.25-3.25|||Banjo-Kazooie jiggy
90s kid|con-mario-yahoo|mario-64-yahoo-34107||Yahoo!|Mario|Super Mario 64
90s kid|con-mario-bye|super-mario-64-ds-bye-bye-buh-bye-30016||Bye-bye!|Mario|Super Mario 64 DS
90s kid|con-mario-mamma-mia|mario-mamma-mia-67491||Mamma mia!|Mario|Mario
90s kid|con-mario-lets-go|mario-64-lets-a-go||Let's-a go!|Mario|Super Mario 64
90s kid|con-mario-party-miss|mario-party-1-miss-16100|0.85-3.85|Miss!||Mario Party
90s kid|con-barrel-roll|starfox-do-a-barrel-roll||Do a barrel roll!|Peppy|Star Fox 64
90s kid|con-yoshi|yoshi-name||Yoshi!|Yoshi|Yoshi
90s kid|con-pokemon-center|pokemon-center-22479||||Pokémon Center
90s kid|con-pokemon-low-health|low-health-critical-health-pokemon-39297|0.1-3.1|||Pokémon: low health
90s kid|con-whos-that-pokemon|whos-that-pokemon-90928|0-2|Who's that Pokémon?||Pokémon
90s kid|con-pokemon-level|pokemon-level-up-sound-44389||||Pokémon: level up
90s kid|con-spyro-gem|spyro-gem-96597||||Spyro gem
90s kid|con-crash-ooga|crash-bandicoot-ooga-booga-863||Ooga booga!|Aku Aku|Crash Bandicoot
90s kid|con-crash-fruit|crash-bandicoot-fruit-94084||||Crash Bandicoot wumpa fruit
90s kid|con-tetris|tetris-theme-83768|0.05-3.05|||Tetris
90s kid|con-duck-hunt|duck-hunt-got-one||||Duck Hunt: got one
90s kid|con-toasty|toasty-mortal-kombat-52053||Toasty!|Dan Forden|Mortal Kombat
90s kid|con-ultra-combo|ultra-combo-killer-instinct-55395|1.1-4.1|Ultra combo!|Announcer|Killer Instinct
90s kid|con-battlecruiser|battlecruiser-operational-92571||Battlecruiser operational.||StarCraft
90s kid|con-piece-of-me|wanna-piece-of-me-boy-marine-64377||You want a piece of me, boy?|Marine|StarCraft
90s kid|k-goosebumps|goosebumps-theme-song-mp3-32559|0.05-3.05|||Goosebumps
90s kid|k-power-rangers|go-go-power-rangers-41154||Go go Power Rangers!||Mighty Morphin Power Rangers
90s kid|k-communicator|communicator-power-rangers-93402||||Power Rangers communicator
90s kid|k-rita-free|ritas-free-11282|1-3.6|After 10,000 years, I'm free!|Rita Repulsa|Mighty Morphin Power Rangers
90s kid|k-bill-bill|bill-nye-the-science-guy-67659||Bill! Bill! Bill! Bill!||Bill Nye the Science Guy
90s kid|k-bill-nye|bill-nye-98829|0.1-2|Bill Nye the Science Guy!||Bill Nye the Science Guy
90s kid|k-seatbelts|seatbelts-everyone-1665||Seatbelts, everyone!|Ms. Frizzle|The Magic School Bus
90s kid|k-carlos|carlos-magic-school-bus||Carlos!||The Magic School Bus
90s kid|k-reading-rainbow|butterfly-in-the-sky-93042||Butterfly in the sky||Reading Rainbow
90s kid|k-captain-planet|i-am-captain-planet-32087||By your powers combined, I am Captain Planet!|Captain Planet|Captain Planet
90s kid|k-heart|heart-captain-planet-26556||Heart!|Ma-Ti|Captain Planet
90s kid|k-good-idea|good-idea-animaniacs-29983||Good idea.||Animaniacs
90s kid|k-bad-idea|bad-idea-animaniacs-37478||Bad idea.||Animaniacs
90s kid|k-wheel-of-morality|wheel-of-morality-76766|0-2.05|Wheel of Morality, turn, turn, turn.|Yakko|Animaniacs
90s kid|k-pinky-tonight|pinky-and-the-brain-gee-brain-|3.6-6.2|Gee, Brain, what do you want to do tonight?|Pinky|Pinky and the Brain
90s kid|k-brain-world|pinky-and-the-brain-gee-brain-|8.9-10.55|Try to take over the world!|The Brain|Pinky and the Brain
90s kid|k-darkwing|darkwing-duck|6.2-8.3|Let's get dangerous!|Darkwing Duck|Darkwing Duck
90s kid|k-ducktales|ducktales|2-3.6|DuckTales! Woo-oo!||DuckTales
90s kid|k-johnny-bravo|whosthathandsomeguy-92915||Hey, who's that handsome guy?|Johnny Bravo|Johnny Bravo
90s kid|k-courage|what-do-i-do-courage-the-cowardly-dog-94982||What do I do? What do I do?|Courage|Courage the Cowardly Dog
90s kid|k-kamehameha|kamehameha-wave-sound-effect|0.3-3.3|||Dragon Ball Z: Kamehameha
90s kid|k-dbz-teleport|teleport-sound||||Dragon Ball Z: Instant Transmission
90s kid|k-sailor-moon|moon-tiara-action|0-4.7|Moon Tiara Action!|Sailor Moon|Sailor Moon
90s kid|k-ninja-turtles|teenage-mutant-ninja-turtles|1-4|Teenage Mutant Ninja Turtles||Teenage Mutant Ninja Turtles
90s kid|k-turtle-power|teenage-mutant-ninja-turtles|10.9-11.9|Turtle power!||Teenage Mutant Ninja Turtles
90s kid|k-x-men|xmen-theme-12861|0-3|||X-Men: The Animated Series
90s kid|k-urkel|steve-urkel-did-i-do-that||Did I do that?|Steve Urkel|Family Matters
90s kid|k-tim-huh|home-improvement-huh-67362||||Home Improvement: Tim Allen
90s kid|k-tim-grunt|tim-allen-grunt-64372||||Home Improvement: Tim Allen
90s kid|k-wilson|hi-wilson-92443||Hi-ho, neighbor!|Wilson|Home Improvement
90s kid|k-so-excited|im-so-excited-saved-by-the-bell-69331|0.7-2.95|I'm so excited!|Jessie Spano|Saved by the Bell
90s kid|k-fresh-prince|fresh-prince-of-bel-air|1.8-4.5|Now this is a story all about how|Will Smith|The Fresh Prince of Bel-Air
90s kid|k-feeny|feenie-call-funny-56781|2.2-4.6|Feeny!|Eric Matthews|Boy Meets World
90s kid|k-not-the-mama|dinosaurs-baby-not-the-mama-and-again-37045|0-2.95|Not the mama! Not the mama!|Baby Sinclair|Dinosaurs
90s kid|k-teletubbies|eh-oh-from-teletubbies-9398||Eh-oh!||Teletubbies
90s kid|k-pinball-count|pinball-number-count-75429|0-4.05|One two three four five, six seven eight nine ten, eleven twelve||Sesame Street
90s kid|k-pee-wee|pee-wee-secret-word-586|0-3|||Pee-wee's Playhouse: the secret word
90s kid|mov-space-jam|welcom-to-the-space-jam-8586|6.75-8.75|Welcome to the Space Jam||Space Jam
90s kid|mov-come-on-and-slam|come-on-and-slam-121||Come on and slam, and welcome to the jam!||Space Jam
90s kid|mov-doubtfire-hello|mrs-doubtfire-hello-61198|8.1-10.4|Hello!|Mrs. Doubtfire|Mrs. Doubtfire
90s kid|mov-run-by-fruiting|run-by-fruiting-mrs-doubtfire-|7.8-10.3|It was a run-by fruiting!|Mrs. Doubtfire|Mrs. Doubtfire
90s kid|mov-forever|sandlot-forever-45423|0.4-3.4|Forever.|Squints|The Sandlot
90s kid|mov-kevin-scream|kevin-mccallister-scream-18461|0.25-3.25|||Home Alone: Kevin
90s kid|mov-keep-the-change|keep-change-98995||Keep the change, you filthy animal!||Home Alone
90s kid|mov-like-a-glove|like-a-glove||Like a glove!|Ace Ventura|Ace Ventura: When Nature Calls
90s kid|mov-bumblebee-tuna|ace-ventura-bumblebee-tuna-690|1.5-3.36|Bumblebee tuna! Bumblebee tuna!|Ace Ventura|Ace Ventura: When Nature Calls
90s kid|mov-jurassic-welcome|welcome-to-jurassic-park|0.3-4.3|Welcome to Jurassic Park.|John Hammond|Jurassic Park
90s kid|mov-t-rex|jurassic-park-t-rex-roar-45524|0.05-3.05|||Jurassic Park: T. rex
90s kid|mov-thx|thx-sound-42403|5.5-8.5|||THX
90s kid|mov-vhs|vhs-insert-and-read-disc-20581|0.25-3.25|||VHS tape
90s kid|mov-feature-presentation|paramount-feature-presentation-76822|4.5-8.5|And now we're pleased to bring you our feature presentation.||Paramount VHS tapes
90s kid|mov-wazzup|scary-movie-wazzup-67432|0-2|Wazzup!||Scary Movie
90s kid|ad-taco-bell|yo-quiero-taco-bell-77062||Yo quiero Taco Bell.|The Chihuahua|Taco Bell ads
90s kid|ad-lucky-charms|me-lucky-charms-33872||They're always after me Lucky Charms.|Lucky|Lucky Charms ads
90s kid|ad-mentos|mentos-the-freshmaker-9939||Mentos, the Freshmaker!||Mentos ads
90s kid|ad-hello-moto|hello-moto-highest-quality-38820|0-2.3|Hello, Moto!||Motorola
90s kid|ad-nextel|nextel-sound||||Nextel chirp
90s kid|ad-school-bell|school-bell-ring-54561|0.25-3.05|||School bell
90s kid|ad-ice-cream-truck|ice-cream-truck-short-5sec-684|0.1-3.1|||Ice cream truck
90s kid|ad-viacom|viacom-v-of-doom-79585|0.35-3.35|||Viacom "V of Doom"
90s kid|mus-get-ready|2-unlimited-get-ready-for-this-48209|0.35-3.35|||2 Unlimited, Get Ready for This
90s kid|mus-dogs-out|who-let-the-dogs-out|2.05-5.05|Who let the dogs out?||Baha Men
90s kid|mus-barbie-girl|barbie-girl|0.5-2.4|I'm a Barbie girl||Aqua
90s kid|mus-macarena|macarena|0-3|||Los del Río, Macarena
90s kid|mus-backstreet|everybody-backstreet-boys-51236|0.05-3.05|Everybody!||Backstreet Boys
90s kid|mus-tell-me-why|tell-me-why-backstreet-boys-64927||Tell me why||Backstreet Boys
90s kid|mus-all-star|all-star-smash-mouth-42873|0.5-3|Somebody once told me||Smash Mouth
90s kid|mus-tubthumping|chumbawamba-96437|0-2.55|I get knocked down, but I get up again||Chumbawamba
90s kid|web-hamster-dance|hamster-dance-71228|0-3|||Hampster Dance
90s kid|web-badger|badger-badger-badger-badger|0.15-3.15|||Badger Badger Badger
90s kid|web-strong-bad|its-over-strong-bad-5788||It's over!|Strong Bad|Homestar Runner
90s kid|web-pbj|peanut-butter-jelly-time|2.05-5.05|Peanut butter jelly time!||Peanut Butter Jelly Time
90s kid|web-all-your-base|all-your-base-69198||All your base are belong to us.|CATS|Zero Wing
90s kid|web-liopleurodon|magical-liopleurodon-charlie-89439|1-5.05|It's a liopleurodon, Charlie! A magical liopleurodon!||Charlie the Unicorn
90s kid|web-numa-numa|numa-numa|0-3|||Numa Numa
90s kid|web-crazy-frog|crazy-frog-ding-di-di-di-ding-ding-59969|0-3|||Crazy Frog
90s kid|web-neopets|neopets-yay-meepit-juice-break-76324||||Neopets: Meepit Juice Break
90s kid|web-sea-shanty|sea-shanty-2-963|0.3-3.3|||RuneScape, Sea Shanty 2
90s kid|k-jerry|jerry-springer-99521|0.7-3.7|Jerry! Jerry! Jerry!|The audience|The Jerry Springer Show
90s kid|k-eat-my-shorts|bart-eat-my-shorts-68723||Eat my shorts!|Bart|The Simpsons
90s kid|k-didnt-do-it|i-didnt-do-it-49345||I didn't do it.|Bart|The Simpsons
90s kid|k-beavis-fire|beavis-fire-fire-95166|0.6-3.5|Fire! Fire! Fire!|Beavis|Beavis and Butt-Head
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
def level(r):
    # loudnorm misjudges very short or sparse clips (one came out near full scale, one nearly silent), so
    # re-encode any whose loud part (the top fifth of 50 ms frames) is well off the rest's, from the source.
    out = os.path.join(ROOT, r[1] + '.mp3')
    def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    def loud(a):
        e = np.sort(np.sqrt((a[:len(a) // 2205 * 2205].reshape(-1, 2205) ** 2).mean(1)))[::-1]
        return 20 * np.log10(e[:max(2, len(e) // 5)].mean() + 1e-9)
    was = loud(pcm(out))
    if -17 < was < -9: return
    a, b = r[3].split('-') if r[3] else (0, 99)
    src = pcm(os.path.join(SRC, r[2] + '.mp3'))[int(float(a) * 44100):int(float(b) * 44100)]
    src = src * 10 ** ((-13 - loud(src)) / 20)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-', '-af',
                    f'alimiter=limit=0.84:level=disabled,{TRIM},areverse,afade=t=in:d=0.05,areverse', '-c:a', 'libmp3lame', '-b:a', '64k', out],
                   input=src.astype('f4').tobytes(), check=True)
    print(f'{r[1]}: {was:.0f} -> {loud(pcm(out)):.0f} dB')
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(cut, rows)); list(ex.map(level, rows))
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
