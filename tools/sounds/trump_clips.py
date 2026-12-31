"""v1.173: cut 75 more real Donald Trump lines into sounds/ (about -16 LUFS mono 64 kbps) and add them to
sounds/clips.json. Sources: myinstants uploads (mi/<slug>.mp3) and YouTube compilations of real footage
(yt/<id>.mp3) in SRC. Nearly all are 3 s or less, since longer clips rarely come up. Left out: AI or
impression uploads, song edits, and anything already on the button. Run tools/sounds/make_list.py after.
Usage: python -X utf8 tools/sounds/trump_clips.py <SRC>"""
import concurrent.futures as cf, json, os, subprocess, sys
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
# name (after trump-) | source: YouTube id or myinstants slug | start-end in s (blank: all) | words
CLIPS = '''
i-love-it|5-trump-i-love-it-18831||I love it! I love it!
bad-dudes|trump-load-it-up-w-bad-dudes-39682||We're gonna load it up with some bad dudes.
big-massive-dumps|big-massive-dumps-trump-19280||They call them dumps. Big, massive dumps.
political-bullshit|trump-its-political-bullshit-2||It's political bullshit!
cuckoo|trump-cockoo-71307||There's something wrong with them. They're cuckoo.
congratulations|trump-congratulations-57072||Congratulations!
do-you-understand|trump-do-you-understand-92119||You understand what that means?
doesnt-exist-folks|trump-doesnt-exist-folks-76167||It doesn't exist, folks.
dont-want-it|trump-dont-want-it-13432||I don't want it!
always-blaming-me|trump-everybodys-always-blaming-me-55539||Everybody's always blaming me for everything.
dirty-rotten-traitor|trump-dirty-rotten-traitor-802||Dirty, rotten traitor.
mexico|trump-mexico-84119||Mexico.
nvidia|trump-nvidia-97500||I said, what the hell is Nvidia? I've never heard of it before.
okay-too|trump-ok-too-98706|0-2.6|Come back if you want. Don't come back, it's okay too.
only-good-happen|trump-only-good-21054||Nothing bad can happen. It can only good happen.
thank-you-fellas|trump-thank-you-fellas-293||Thank you, fellas.
thank-you-very-much|trump-thank-you-very-much-4296||Thank you very much.
wheres-mike|trump-wheres-mike-72168||Where's Mike? Mike?
no|trump-saying-no-4834||No.
golden-showers|trump-golden-showers-2572||Golden showers.
i-said-way|i-said-way-trump-75906||And he said, no way. And I said, way.
build-the-wall|trump-build-the-wall-53191||We're going to build the wall.
mr-kurd|trump-mr-kurd-26029||Yes, please, Mr. Kurd.
dont-give-a-damn|trump-i-dont-give-a-damn-4741||I don't give a damn.
quiet-angry|trump-quiet-angry-95274||Quiet!
all-over-the-place|trump-came-all-over-67197||They came all over the place.
a-little-trolling|trump-a-little-trolling-1144||We do a little trolling. It's called, we do a little trolling.
bye|donaldtrump-bye-bing-10153||Bye!
tim-apple|056BohXx6zg|894.5-896.25|We appreciate it very much, Tim Apple.
terrible-reporter|056BohXx6zg|159.1-161.85|I say that you're a terrible reporter, that's what I say.
what-a-stupid-question|056BohXx6zg|16.6-18.2|What a stupid question.
lot-of-stupid-questions|056BohXx6zg|19.55-21.2|You ask a lot of stupid questions.
sorry-pocahontas|056BohXx6zg|141.6-144.75|So to Pocahontas, I would like to apologize to you.
run-the-country|056BohXx6zg|263.2-266.4|I think you should let me run the country, you run CNN.
put-down-the-mic|056BohXx6zg|290.65-292.15|That's enough. Put down the mic.
not-a-big-fan|056BohXx6zg|385.6-387.1|I'm not a big fan of yours either.
rude-terrible-person|056BohXx6zg|365.6-368.05|You are a rude, terrible person.
young-vibrant-man|056BohXx6zg|219.2-221.9|I am a young, vibrant man.
youngest-person|056BohXx6zg|216.65-218.9|I can't believe it. I'm the youngest person.
the-word-smart|056BohXx6zg|812.4-814.25|Don't ever use the word smart with me.
nothing-smart-about-you|056BohXx6zg|816.5-818.95|Because you know what? There's nothing smart about you, Joe.
go-down-as-a-president|056BohXx6zg|910.65-913.9|At least I will go down as a president.
complicated-business|056BohXx6zg|917.75-920.75|Sorry to keep you waiting. Complicated business.
poorly-educated|Bws2iIBjWSk|87.1-88.75|I love the poorly educated.
television-darling|Bws2iIBjWSk|98.85-100.8|I'd like to watch television, darling.
look-how-handsome|Bws2iIBjWSk|218.65-221.9|Look at that guy, how handsome he is. I'll kiss him.
whats-going-on|Bws2iIBjWSk|282.85-284.2|What's going on?
name-of-pennsylvania|Bws2iIBjWSk|143.95-145.9|They're going to change the name of Pennsylvania.
person-woman-man|Bws2iIBjWSk|160.0-163.4|Person, woman, man, camera, TV.
big-water|_84UwGzbNPM|173.0-177.7|Surrounded by water. Big water. Ocean water.
moon-everybody|_84UwGzbNPM|19.3-22.4|He would take his pants off and moon everybody.
father-of-fertilization|_84UwGzbNPM|24.6-28.95|I'm like the father. I consider myself to be the father of fertilization.
cant-do-it-disgusting|_84UwGzbNPM|188.4-190.15|You can't do it. It's disgusting.
good-stuff|_84UwGzbNPM|205.1-208.55|It's all good stuff. Great American food.
good-question|_84UwGzbNPM|112.9-114.75|I said, I think it's a good question.
crappy-contractor|mXL7qoooAUI|58.2-61.4|What a crappy contractor this was.
place-is-falling-down|mXL7qoooAUI|38.1-41.15|This is... the frickin' place is falling down.
who-put-this-stage-up|mXL7qoooAUI|36.1-38.1|Who put this stage up?
win-more|mXL7qoooAUI|28.3-30.7|We have to win more. We're gonna win more!
bomb-on-your-head|mXL7qoooAUI|102.65-105.15|What if a bomb drops on your head right now?
knows-what-he-said|mXL7qoooAUI|11.85-13.45|I don't think he knows what he said either.
surprise-japan|wWGuS-TyLc0|66.7-69.05|Who knows better about surprise than Japan?
pearl-harbor|wWGuS-TyLc0|70.6-72.8|Why didn't you tell me about Pearl Harbor?
i-know-what-it-means|wWGuS-TyLc0|264.6-268.15|Nobody knows what it means. I know what it means.
tough-cookies|wWGuS-TyLc0|397.9-399.3|Tough, tough cookies.
whale-psychiatrist|QpsyVQ_0yDY|782.25-784.15|I want to be a whale psychiatrist.
not-sitting-in-that|QpsyVQ_0yDY|806.25-807.8|So I'm not sitting in that sucker.
booby-trap|QpsyVQ_0yDY|807.85-810.6|I think it's a booby trap that was put there by Kamala.
hard-time-tonight|QpsyVQ_0yDY|104.55-105.75|You're having a hard time tonight.
cant-understand-a-word|QpsyVQ_0yDY|971.25-974.15|The only problem is, I can't understand a word you're saying.
wheres-my-jacket|QpsyVQ_0yDY|617.45-619.05|And I say, where's my jacket?
garbage-truck|QpsyVQ_0yDY|596.05-598.35|How do you like my garbage truck?
get-the-hell-out|QpsyVQ_0yDY|771.3-774.15|Kamala, you're fired. Get the hell out of here!
nasty-person|QpsyVQ_0yDY|502.55-505.6|It's very simple. You are a nasty person, I'll tell you.
50-yards|yZPSF1Co3ck|112.35-113.65|He can't hit a ball 50 yards.
'''
YT = {'056BohXx6zg', 'Bws2iIBjWSk', '_84UwGzbNPM', 'mXL7qoooAUI', 'wWGuS-TyLc0', 'QpsyVQ_0yDY', 'yZPSF1Co3ck'}
P = os.path.join(ROOT, 'clips.json')
data = json.load(open(P, encoding='utf-8'))
have = {c['f'].split('/')[-1] for c in data}
rows = [l.split('|') for l in CLIPS.strip().split('\n')]
assert all(len(r) == 4 for r in rows) and len({r[0] for r in rows}) == len(rows)
TRIM = 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
def cut(r):
    name, src, span, _ = r
    a, b = span.split('-') if span else ('0', '30')
    path = os.path.join(SRC, 'yt' if src in YT else 'mi', src + '.mp3')
    af = f'asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,{TRIM},afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', a, '-t', str(float(b) - float(a)), '-i', path, '-ac', '1', '-af', af,
                    '-c:a', 'libmp3lame', '-b:a', '64k', os.path.join(ROOT, f'trump-{name}.mp3')], check=True)
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(cut, rows))
for name, src, span, quote in rows:
    if 'trump-' + name in have: continue
    yt = src in YT
    data.append({'f': 'trump-' + name, 'src': f'youtu.be/{src}' if yt else 'myinstants: ' + src,
                 'url': f'https://youtu.be/{src}' if yt else f'https://www.myinstants.com/en/instant/{src}/',
                 'grp': 'Presidents', 'kind': 'talk', 'quote': quote, 'who': 'Donald Trump'})
json.dump(data, open(P, 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False)
print(len(rows), 'clips')
