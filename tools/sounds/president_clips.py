"""v1.174: cut more Biden, Obama, Bill and Hillary Clinton, John Kerry and George W. Bush lines into sounds/
(about -16 LUFS mono 64 kbps) and add them to sounds/clips.json. Sources: myinstants uploads (<slug>.mp3) and
YouTube videos of real footage (<id>.mp3), anywhere under SRC. AI and impression uploads are left out. The
name's prefix says who is speaking. Trump's are in trump_clips.py. Run tools/sounds/make_list.py after.
Usage: python -X utf8 tools/sounds/president_clips.py <SRC>"""
import concurrent.futures as cf, glob, json, os, subprocess, sys
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
WHO = {'biden': 'Joe Biden', 'obama': 'Barack Obama', 'clinton': 'Bill Clinton', 'hillary': 'Hillary Clinton',
       'kerry': 'John Kerry', 'bush': 'George W. Bush'}
# name | source: YouTube id or myinstants slug | start-end in s (blank: all) | words
CLIPS = '''
biden-queen|1-biden-queen-20395||God save the Queen, man.
biden-chocolate-chip|biden-chocolate-chip-37140||Chocolate chocolate chip.
biden-give-me-a-break|biden-give-me-a-break-14005||Come on, man. Give me a little break here.
biden-dont-remember|biden-i-dont-remember-61027||The fact is that I don't remember.
biden-lets-go-brandon|lgb-biden-agrees-36968||Let's go Brandon, I agree.
biden-trunalimunumaprzure|biden-trunalimunumaprzure-22604||Trunalimunumaprzure.
biden-i-can-taste-it|i-can-taste-it-biden-17294||I can taste it.
biden-heres-the-deal|ice-cream-biden-78492||Look, look, here's the deal.
biden-minnesota|joe-biden-yelling-minnesota-63043||Minnesota!
biden-poor-kids|joe-biden-poor-kids-82747||Poor kids are just as bright and just as talented as white kids.
biden-sick-of-this-stuff|biden-sick-of-this-stuff-92873||I'm sick of this stuff!
biden-corn-pop-short|biden-corn-pop-bad-dude-36184||And Corn Pop was a bad dude.
biden-pony-soldier|qMbeWmSeZr0|78.55-80.55|You're a lying, dog-faced pony soldier.
biden-damn-liar|qMbeWmSeZr0|89.4-91.95|You're a damn liar, man. That's not true.
biden-why-why-why|qMbeWmSeZr0|9.1-10.4|Why, why, why, why, why, why?
biden-getting-nervous|qMbeWmSeZr0|10.65-11.95|You're getting nervous, man.
biden-punching-at-it|qMbeWmSeZr0|55.65-58.55|Punching at it, and punching at it, and punching at it.
biden-roaches|qMbeWmSeZr0|162.45-163.75|So I learned about roaches.
biden-beat-medicare|EV9Ynk7lipc|69.0-73.35|Look, if... we finally beat Medicare.
biden-carry-your-own-bag|EV9Ynk7lipc|84.45-86.6|I'm happy to play golf if you carry your own bag.
biden-get-a-life|EV9Ynk7lipc|109.25-110.35|Get a life, man.
biden-end-of-quote|EV9Ynk7lipc|126.25-127.1|End of quote.
biden-big-stick|EV9Ynk7lipc|127.7-131.9|I promise you, the President has a big stick.
biden-why-your-wife-left|EV9Ynk7lipc|41.2-43.45|I'm beginning to see why your wife left you.
biden-double-barrel|EV9Ynk7lipc|115.5-118.45|You want to protect yourself, get a double barrel shotgun.
obama-god-bless-you|obama-god-bless-you-17146||God bless you.
obama-thanks-obama|1Scu4HWyHxk|36.1-37.65|Thanks, Obama.
obama-in-my-underwear|1Scu4HWyHxk|7.5-10.45|It's not cool, generally, wandering around in my underwear.
obama-not-frank-underwood|1Scu4HWyHxk|12.6-15.5|This is not Frank Underwood, this is Barack Obama.
obama-frank-learned-it|1Scu4HWyHxk|19.05-20.55|Frank learned it from me.
obama-middle-name|1Scu4HWyHxk|71.2-72.55|I wish I could use my middle name.
obama-look-at-me-now|1Scu4HWyHxk|89.5-90.55|And look at me now.
obama-gray-grizzled|1Scu4HWyHxk|91.75-94.1|I am gray, grizzled.
obama-death-panel|1Scu4HWyHxk|95.4-97.75|Just counting down the days till my death panel.
obama-this-is-a-disaster|1Scu4HWyHxk|152.2-155.9|She says, yes, please, this is a disaster.
obama-crowd-sizes|1Scu4HWyHxk|184.5-186.65|This weird obsession with crowd sizes.
obama-sip-of-my-drink|1Scu4HWyHxk|296.25-298.25|No, man, you can't have a sip of my drink.
obama-your-saliva|1Scu4HWyHxk|308.35-310.0|Your saliva would get in the drink.
obama-serious-deadbeats|1Scu4HWyHxk|317.25-319.3|These guys were serious deadbeats.
obama-no-good-punks|1Scu4HWyHxk|320.8-323.35|They were unrepentant, no-good punks.
obama-cold-turkey|NajhG8PpC2A|53.05-55.75|No way I'm cutting this habit cold turkey.
obama-not-that-bad|NajhG8PpC2A|97.95-101.6|It's not that bad now. Come on.
obama-couldnt-believe-it|NajhG8PpC2A|127.95-129.75|Girl, I couldn't believe it.
obama-it-gets-worse|NajhG8PpC2A|162.7-163.8|It gets worse.
obama-thats-a-legacy|NajhG8PpC2A|178.05-179.1|Now that's a legacy.
obama-not-funny|NajhG8PpC2A|233.55-234.95|You don't think that's funny?
obama-love-that-man|NajhG8PpC2A|195.5-196.95|I love that man.
obama-right-back-at-you|NajhG8PpC2A|157.75-159.7|So right back at you, buddy.
obama-werent-chicken|NajhG8PpC2A|93.65-95.4|And proved that they weren't chicken.
clinton-meaning-of-is|j4XT-l-_3y0||It depends upon what the meaning of the word is is.
clinton-didnt-inhale|CeXGnSpjgNM|4.35-7.4|I didn't like it, and didn't inhale.
clinton-too-old-for-balloons|RVxDCfY6kVE|27.5-31.05|Do you think I'm too old to like balloons?
clinton-love-balloons|RVxDCfY6kVE|6.15-10.1|And she said it was okay for me to love balloons.
clinton-on-authority|RVxDCfY6kVE|34.25-35.8|I have it on authority.
clinton-still-here|PbbUYhyoWz8|40.1-41.65|Are you still here?
clinton-anybody-home|PbbUYhyoWz8|61.5-62.85|Anybody home?
clinton-forgot-your-lunch|PbbUYhyoWz8|140.95-143.4|Wait! You forgot your lunch!
clinton-sunk-my-battleship|PbbUYhyoWz8|283.9-286.3|You sunk my battleship!
clinton-thank-the-academy|PbbUYhyoWz8|297.45-300.65|I want to thank the Academy for this tremendous honor.
clinton-real-actor|PbbUYhyoWz8|303.05-307.6|Ever since I was a little boy, I wanted to be a real actor.
clinton-smoked-ham|PbbUYhyoWz8|257.4-258.65|I want to buy a smoked ham.
hillary-just-chilling|hillary-clinton||I'm just chilling in Cedar Rapids.
hillary-we-came-we-saw|hillary-we-came-we-saw-he-died-73998||We came, we saw, he died.
hillary-pokemon-to-the-polls|2Bt3Cp3-EfQ|30.15-34.15|How we get them to have Pokémon Go to the polls.
hillary-who-created-pokemon|2Bt3Cp3-EfQ|24.8-27.75|I don't know who created Pokémon Go.
hillary-force-be-with-you|2Bt3Cp3-EfQ|21.95-24.6|Good night, and may the Force be with you.
hillary-hot-sauce|2Bt3Cp3-EfQ|125.6-126.35|Hot sauce.
hillary-what-they-offered|2Bt3Cp3-EfQ|104.7-107.35|Well, I don't know. That's what they offered.
hillary-is-it-working|2Bt3Cp3-EfQ|137.4-138.25|Is it working?
hillary-allergic|2Bt3Cp3-EfQ|146.95-150.3|Every time I think about Trump, I get allergic.
hillary-deplorables|2Bt3Cp3-EfQ|155.05-157.15|What I call the basket of deplorables.
hillary-the-whole-night|2Bt3Cp3-EfQ|177.35-178.85|Well, yes, the whole night.
hillary-why-thats-funny|2Bt3Cp3-EfQ|181.2-182.75|Well, I don't know why that's funny.
hillary-not-funny-at-all|2Bt3Cp3-EfQ|185.2-186.6|I don't find it funny at all.
hillary-i-am|QdshJxKdm2k|34.8-37.35|My husband is not the Secretary of State. I am.
hillary-crush-on-me|QdshJxKdm2k|16.1-17.95|The boys always had a crush on me.
hillary-golden-girls|QdshJxKdm2k|24.05-26.5|2016 will be the return of the Golden Girls.
hillary-stream-of-consciousness|QdshJxKdm2k|93.2-95.75|I could go more stream of consciousness.
hillary-every-idiot|QdshJxKdm2k|100.75-103.65|Every idiot in the area is going to drive by honking now.
hillary-lemonade|QdshJxKdm2k|125.0-128.85|I really believe in making lemonade out of lemons.
hillary-stamina|dCH-DZooqao|128.4-130.2|He can talk to me about stamina.
kerry-voted-for-it|esUTn6L0UDU|2.9-7.75|I actually did vote for the 87 billion dollars, before I voted against it.
kerry-reporting-for-duty|VZAjyuHJe7c|42.85-45.65|Reporting for duty.
kerry-every-position|tXmtFp6X_tM|108.65-110.75|He has every position.
kerry-for-it-against-it|tXmtFp6X_tM|146.4-150.6|Talk about being for it before you were against it.
kerry-overseas-trip|tXmtFp6X_tM|180.15-184.5|An overseas trip is what you call it when you trip all over yourself overseas.
kerry-blooper-reel|tXmtFp6X_tM|190.8-192.3|It was a blooper reel.
kerry-rocky-four|tXmtFp6X_tM|209.35-212.4|He's only seen Russia by watching Rocky IV.
kerry-debate-with-yourself|tXmtFp6X_tM|173.75-176.05|You better finish the debate with yourself.
kerry-outsourcer|tXmtFp6X_tM|45.0-47.55|After all, he's the great outsourcer.
kerry-mass-deception|B4_0DR-OR5E|30.8-32.75|Campaign into a weapon of mass deception.
kerry-lost-jobs|B4_0DR-OR5E|138.45-139.55|He's lost jobs.
kerry-into-the-camera|B4_0DR-OR5E|286.1-289.3|Yes, right into the camera.
kerry-factually-incorrect|yVtCxEzF69E|188.45-190.95|That is just factually incorrect.
bush-pie-higher|Cdd8QRi_OvI|288.2-290.9|We ought to make the pie higher.
bush-taller-pie|Cdd8QRi_OvI|301.0-303.95|What this country needs is taller pie.
bush-imports-overseas|Cdd8QRi_OvI|266.1-269.95|More and more of our imports come from overseas.
bush-small-business|Cdd8QRi_OvI|222.7-226.25|I understand small business growth. I was one.
bush-slightest-idea|Cdd8QRi_OvI|251.1-253.6|I don't have the slightest idea what I was saying.
bush-got-to-preserve|Cdd8QRi_OvI|242.9-244.15|You got to preserve.
bush-who-the-they-are|Cdd8QRi_OvI|332.3-337.0|We're not so sure who the they are, but we know they're there.
bush-horspitality|Cdd8QRi_OvI|516.7-518.4|Thank you for your horspitality.
bush-terriers-and-bariffs|Cdd8QRi_OvI|472.45-474.75|I said, terriers and bariffs.
bush-boon-to-english|Cdd8QRi_OvI|441.9-445.55|The way I see it is, I am a boon to the English language.
bush-stop-and-think|Cdd8QRi_OvI|201.5-203.65|Now that makes you stop and think.
bush-life-goes-on|Cdd8QRi_OvI|479.9-481.6|Life goes on.
bush-practice-their-love|JhmdEq3JhoY|179.95-185.2|OB-GYNs aren't able to practice their love with women all across this country.
bush-heck-of-a-job|JhmdEq3JhoY|204.45-206.35|Brownie, you're doing a heck of a job.
bush-here-yesterday|JhmdEq3JhoY|330.9-335.35|It just seems like I was here yesterday. I was.
bush-say-those-words|JhmdEq3JhoY|347.6-348.95|Did I say those words?
bush-rumors-internets|L-UJ4jdUlCk|67.5-70.05|I hear there's rumors on the internets.
bush-has-been|iV4lJr6AhJA|38.9-40.7|Forget it, you're a has-been.
bush-vp-shot-someone|iV4lJr6AhJA|76.9-80.2|And my Vice President has shot someone.
bush-blame-somebody-else|limw9e-s35Q|18.7-22.85|If it feels good, do it. You got a problem, blame somebody else.
bush-like-to-fish|limw9e-s35Q|76.3-77.45|I like to fish.
bush-left-hand-right-hand|limw9e-s35Q|113.6-116.1|The left hand now knows what the right hand is doing.
'''
P = os.path.join(ROOT, 'clips.json')
data = json.load(open(P, encoding='utf-8'))
have = {c['f'].split('/')[-1] for c in data}
rows = [l.split('|') for l in CLIPS.strip().split('\n')]
assert all(len(r) == 4 for r in rows) and len({r[0] for r in rows}) == len(rows)
paths = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob(os.path.join(SRC, '**', '*.mp3'), recursive=True)}
isyt = lambda s: len(s) == 11
TRIM = 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
def cut(r):
    name, src, span, _ = r
    a, b = span.split('-') if span else ('0', '30')
    af = f'asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,{TRIM},afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', a, '-t', str(float(b) - float(a)), '-i', paths[src], '-ac', '1', '-af', af,
                    '-c:a', 'libmp3lame', '-b:a', '64k', os.path.join(ROOT, name + '.mp3')], check=True)
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(cut, rows))
for name, src, span, quote in rows:
    if name in have: continue
    data.append({'f': name, 'src': f'youtu.be/{src}' if isyt(src) else 'myinstants: ' + src,
                 'url': f'https://youtu.be/{src}' if isyt(src) else f'https://www.myinstants.com/en/instant/{src}/',
                 'grp': 'Presidents', 'kind': 'talk', 'quote': quote, 'who': WHO[name.split('-')[0]]})
json.dump(data, open(P, 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False)
print(len(rows), 'clips')
