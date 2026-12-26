"""v1.125: cut the Blazing Saddles turn-button clips from SRC into sounds/ (5 s or less) and sounds/long/
(over 5 s), -16 LUFS mono 64 kbps, and add them to sounds/clips.json (group 'Blazing Saddles').
SRC holds: ff-NN.mp3 (filmfunnies.co.uk/media/0002-NN.mp3), rw-*.wav (rosswalker.co.uk), mi-*.bin (myinstants),
it-NN.m4a (Apple's iTunes preview of soundtrack track NN), ia-*.mp4 (archive.org). Cuts are from faster-whisper
word times. Left out: every use of the n-word, "bull dykes" and the rape jokes.
Usage: python tools/sounds/saddles_clips.py <SRC>, then make_list.py."""
import concurrent.futures as cf, json, os, subprocess, sys
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
FF, RW = 'https://www.filmfunnies.co.uk/blazing-saddles', 'http://www.rosswalker.co.uk/movie_sounds/blazing_saddles.htm'
AP = 'https://itunes.apple.com/search?term=blazing+saddles+frankie+laine&entity=song'
MI = 'https://www.myinstants.com/en/search/?name=blazing+saddles'
IA = {'ia-radio.mp4': 'https://archive.org/details/blazing-saddles-1974-vinyl-radio-spot', 'ia-tv.mp4': 'https://archive.org/details/blazing-saddles_202106'}
BA, HL, TG, LI, JI, TO = 'Bart', 'Hedley Lamarr', 'Taggart', 'Lili Von Shtupp', 'The Waco Kid', 'Rock Ridge townsfolk'
# name, file, start, end (None = the end), quote (None = sound), who, note
C = [
 ('sheriff-is-near', 'ff-12.mp3', 24.6, 26.2, 'The sheriff is near!', TO, ''),
 ('what-did-he-say', 'ff-12.mp3', 23.3, 26.2, 'What did he say? The sheriff is near!', TO, ''),
 ('sheriff-is-a-bong', 'ff-12.mp3', 19.6, 26.2, 'Hey! The sheriff is a... (bell) What did he say? The sheriff is near!', TO, 'the bell cuts off the word'),
 ('sheriff-is-near-full', 'ff-12.mp3', 19.6, 31.2, "The sheriff is near! No, gol darn it, dang blame it, the sheriff is a... (bell)", TO, 'the bell cuts off the word'),
 ('sheriffs-coming', 'ff-12.mp3', 0, 1.3, "The sheriff's coming!", TO, ''),
 ('strike-up-the-band', 'ff-12.mp3', 0, 6.0, "The sheriff's coming! Ring out the church bell! Strike up the band!", TO, ''),
 ('white-women', 'ff-14.mp3', 6.5, 9.0, 'Hey, where the white women at?', BA, ''),
 ('look-what-i-got', 'ff-14.mp3', 0, 4.8, 'Hey, boys! Look what I got here!', JI, ''),
 ('white-women-full', 'ff-14.mp3', 0, None, 'Hey, boys! Look what I got here! / Hey, where the white women at?', BA, 'with the Waco Kid'),
 ('whip-this-out', 'ff-15.mp3', 0, 2.8, 'Excuse me while I whip this out.', BA, ''),
 ('whip-this-out-scream', 'rw-whip_this_out_y.wav', 0, None, 'Excuse me while I whip this out. (screams)', BA, ''),
 ('whip-this-out-full', 'ff-15.mp3', 0, None, 'Excuse me while I whip this out. (screams)', BA, 'whole reaction'),
 ('lovely-morning', 'ff-11.mp3', 0, 6.72, "Good morning, ma'am! And isn't it a lovely morning? / Up yours!", BA, ''),
 ('guest-and-host', 'ff-03.mp3', 0, 5.3, 'Okay, Jim. Since you are my guest and I am your host, what are your pleasures?', BA, ''),
 ('play-chess', 'ff-03.mp3', 5.5, 15.8, "What do you like to do? / Oh, I don't know. Play chess? Screw? / Well, let's play chess.", BA, 'with the Waco Kid'),
 ('lets-play-chess', 'ff-03.mp3', 14.1, 15.8, "Well, let's play chess.", BA, ''),
 ('dont-do-that', 'ff-08.mp3', 9.0, 14.6, "Don't do that. Uh-uh, baby. Bart, don't do that. / I have to.", BA, ''),
 ('put-it-to-good-use', 'ff-08.mp3', 1.2, 3.9, 'Take that shovel and put it to some good use.', TG, ''),
 ('send-a-wire', 'ff-08.mp3', 19.8, None, 'Send a wire to the main office, tell them I said... Ow! / Gotcha.', TG, ''),
 ('send-a-wire-full', 'ff-08.mp3', 14.7, None, 'Send a wire to the main office and tell them that I said... Ow! / Gotcha.', TG, 'both tries'),
 ('nietzsche', 'ff-02.mp3', 0, 5.0, 'You know, Nietzsche says: out of chaos comes order.', TO, 'Howard Johnson'),
 ('blow-it-out', 'ff-02.mp3', 5.3, None, 'Oh, blow it out your ass, Howard.', TO, 'Olson Johnson'),
 ('nietzsche-full', 'ff-02.mp3', 0, None, 'Nietzsche says: out of chaos comes order. / Oh, blow it out your ass, Howard.', TO, ''),
 ('hymn-stay-or-quit', 'ff-04.mp3', 0, 10.6, "Now is a time of great decision. Are we to stay or up and quit?", TO, 'sung'),
 ('hymn-no-avoiding', 'ff-04.mp3', 13.2, 25.7, "There's no avoiding this conclusion: our town is turning into shit.", TO, 'sung'),
 ('hymn-our-town', 'ff-04.mp3', 19.6, 25.7, 'Our town is turning into shit.', TO, 'sung'),
 ('be-seated', 'ff-04.mp3', 25.8, None, '(Amen.) Be seated.', TO, ''),
 ('taggart-yes-sir', 'ff-05.mp3', 0, 1.3, 'Taggart! / Yes, sir!', HL, ''),
 ('reduce-to-ashes', 'ff-05.mp3', 2.6, 7.2, "I've decided to launch an attack that will reduce Rock Ridge to ashes!", HL, ''),
 ('round-up', 'ff-05.mp3', 9.0, 13.8, 'I want you to round up every vicious criminal and gunslinger in the West. Take this down.', HL, ''),
 ('rustlers', 'ff-05.mp3', 14.5, 23.6, 'I want rustlers, cutthroats, murderers, bounty hunters, desperados, mugs, pugs, thugs, nitwits, halfwits, dimwits...', HL, ''),
 ('vipers', 'ff-05.mp3', 23.7, 32.6, 'Vipers, snipers, con men, Indian agents, Mexican bandits, muggers, buggerers, bushwhackers, hornswogglers, horse thieves...', HL, ''),
 ('nitwits', 'ff-05.mp3', 21.9, 23.6, 'Nitwits, halfwits, dimwits!', HL, ''),
 ('and-methodists', 'ff-05.mp3', 33.55, 37.9, 'Train robbers, bank robbers, ass-kickers, shit-kickers and Methodists!', HL, ''),
 ('repeat-that', 'ff-05.mp3', 39.9, None, 'Could you repeat that, sir?', TG, ''),
 ('not-familiar', 'ff-06.mp3', 0, 1.95, "Number six? I'm afraid I'm not familiar with that one.", HL, ''),
 ('number-six', 'ff-06.mp3', 1.95, 11.3, "Well, that's where we go a-ridin' into town, a-whompin' and a-whumpin' every livin' thing that moves within an inch of its life. Except the women folks, of course.", TG, ''),
 ('raging-torrent', 'ff-09.mp3', 0, 8.4, 'My mind is a raging torrent, flooded with rivulets of thought cascading into a waterfall of creative alternatives.', HL, ''),
 ('tongue-prettier', 'ff-09.mp3', 9.4, 15.0, 'God darn it, Mr. Lamarr, you use your tongue prettier than a twenty-dollar whore.', TG, ''),
 ('tongue-short', 'rw-your_tongue2.wav', 0, None, 'You use your tongue prettier than a twenty-dollar whore.', TG, ''),
 ('shitkicker', 'ff-09.mp3', 15.7, None, 'Shitkicker.', HL, ''),
 ('raging-torrent-full', 'ff-09.mp3', 0, None, 'My mind is a raging torrent... / God darn it, Mr. Lamarr, you use your tongue prettier than a twenty-dollar whore. / Shitkicker.', HL, 'with Taggart'),
 ('youre-finished', 'ff-10.mp3', 0, 7.1, "You're finished! Fertig! Verfallen! Verlumpt! Verblunget! Verkackt!", LI, ''),
 ('teutonic-twat', 'ff-10.mp3', 12.5, None, 'Shut up, you Teutonic twat!', HL, ''),
 ('youre-finished-full', 'ff-10.mp3', 0, None, "You're finished! Fertig! Verfallen!... / Shut up, you Teutonic twat!", LI, 'with Hedley Lamarr'),
 ('french-mistake-rehearsal', 'ff-13.mp3', 1.7, 10.2, "Throw out your hands, stick out your tush, hands on your hips, give them a push. You'll be surprised, you're doing the French Mistake! Voilà!", 'Buddy Bizarre', 'the rehearsal'),
 ('more-beans', 'ff-01.mp3', 30.2, 34.2, "How about some more beans, Mr. Taggart? / I'd say you've had enough!", TG, ''),
 ('campfire-1', 'ff-01.mp3', 3.4, 6.3, None, None, 'the campfire scene'),
 ('campfire-2', 'ff-01.mp3', 9.0, 13.5, None, None, 'the campfire scene'),
 ('campfire-3', 'ff-01.mp3', 18.0, 24.5, None, None, 'the campfire scene'),
 ('campfire-full', 'ff-01.mp3', 19.0, 34.4, "(farting) How about some more beans, Mr. Taggart? / I'd say you've had enough!", TG, 'the campfire scene'),
 ('gifted-full', 'rw-gifted.wav', 0, None, "Is it true what they say about the way you people are... gifted? / Oh, it's twue! It's twue! It's twue, it's twue!", LI, ''),
 ('its-twue', 'rw-gifted.wav', 7.3, None, "Oh, it's twue! It's twue! It's twue, it's twue!", LI, ''),
 ('its-twue-short', 'rw-gifted.wav', 11.1, 13.2, "It's twue! It's twue!", LI, ''),
 ('thousands-of-men', 'rw-thousands.wav', 0, 8.3, "I've been with thousands of men, again and again. They promise the moon.", LI, 'sung'),
 ('coming-and-going', 'rw-thousands.wav', 9.0, None, "They're always coming and going, and going and coming. And always too soon.", LI, 'sung'),
 ('always-too-soon', 'rw-thousands.wav', 15.9, None, 'And always too soon.', LI, 'sung'),
 ('adjourned', 'rw-adjourned.wav', 6.3, None, 'Meeting is adjourned. / It is? / No, you say that, Governor. / What? / Meeting is adjourned. / It is?', 'Governor Le Petomane', 'with Hedley Lamarr'),
 ('adjourned-full', 'rw-adjourned.wav', 0, None, "Meeting is adjourned. / Oh, I am sorry, sir, I didn't mean to overstep my bounds. You say that. / What? / Meeting is adjourned. / It is?", 'Governor Le Petomane', 'with Hedley Lamarr'),
 ('voodoo', 'rw-voodoo.wav', 0, None, 'Now go do that voodoo that you do so well!', HL, ''),
 ('wide-world-of-sports', 'rw-wide_wide_world.wav', 0, None, 'What in the wide, wide world of sports is a-goin\' on here?', TG, ''),
 ('you-bet', 'rw-you_bet.wav', 0, None, 'You bet your ass!', None, ''),
 ('badges', 'mi-badges.bin', 0, None, "Badges? We don't need no stinking badges!", 'Bandit', ''),
 ('wrong', 'mi-blazing-saddles-wrong.bin', 0, None, 'Wrong!', None, ''),
 ('desperate', 'mi-he_2.bin', 0, None, "Oh lordy lord, he's desperate!", BA, ''),
 ('kinky', 'mi-kinky.bin', 0, None, 'Kinky!', HL, ''),
 ('cactus-head', 'mi-cactushd.bin', 0, None, 'Elementary, cactus head.', None, ''),
 ('what-is-that-shit', 'mi-wthshit.bin', 0, None, 'What the hell is that shit?', TG, ''),
 ('belch', 'mi-belch.bin', 0, None, None, None, 'Mongo-sized belch'),
 ('schnitzengruben', 'it-11.m4a', 0, None, 'Would you care for another schnitzengruben? / No, thank you. Fifteen is my limit on schnitzengruben.', BA, 'with Lili Von Shtupp'),
 ('radio-cant-ride', 'ia-radio.mp4', 23.4, 25.4, "Look, you can't ride blazing saddles.", 'Radio spot', '1974 radio spot'),
 ('radio-studio-police', 'ia-radio.mp4', 25.6, 31.9, 'Will the studio police please get this person out of here?', 'Radio spot', '1974 radio spot'),
 ('radio-rated-r', 'ia-radio.mp4', 52.7, 57.0, 'Blazing Saddles. Rated R.', 'Radio spot', '1974 radio spot'),
 ('tv-spot', 'ia-tv.mp4', 0, None, "Brooks calls it Blazing Saddles. No wonder it's rated R.", 'TV spot', '1974 TV spot'),
]
# The soundtrack album, from Apple's previews.
SONG = {1: 'Blazing Saddles (Main Title), Frankie Laine', 2: 'Ballad of Rock Ridge', 3: 'April in Paris', 4: 'Hoop-Dee-Doo', 6: 'Wagon Train Flashback', 8: 'Mongo',
        9: 'Merrily We Roll Along', 10: "I'm Tired, Madeline Kahn", 12: 'Bart Returns', 14: 'A New Rock Ridge', 16: 'Voodoo You Do / The Big Fight', 17: 'The Studio Fight',
        18: 'Noble Farewell / Finale', 22: 'French Mistake (Instrumental)', 24: 'I Get a Kick Out of You, Cleavon Little', 25: 'Hail to the Chief', 27: 'French Mistake (Extended Version)'}
M = [
 ('theme-torch', 1, 0, 5.6, 'His blazing saddle, a torch to light the way'), ('theme-outlaws', 1, 7.8, 14.6, 'When outlaws ruled the West and fear filled the land'),
 ('theme-cry-went-up', 1, 15.1, 21.8, 'A cry went up for a man with guts to take the West in hand'), ('theme-brave-and-true', 1, 21.9, 28.8, 'They needed a man who was brave and true, with justice for all as his aim'),
 ('ballad-locusts', 2, 0.7, 9.4, ''), ('april-in-paris', 3, 0, 7, ''), ('hoop-dee-doo', 4, 0, 6, ''), ('wagon-train', 6, 0, 6, ''),
 ('mongo-theme-short', 8, 0, 3, ''), ('mongo-theme', 8, 0, 8, ''), ('merrily', 9, 0, None, ''),
 ('tired-request', 10, 3.2, 7.6, 'They always hound me with one request'), ('tired-rabbit', 10, 9.0, 14.9, "Who can satisfy their lustful habits? I'm not a rabbit!"),
 ('tired-rabbit-short', 10, 13.4, 14.9, "I'm not a rabbit!"), ('tired-need-rest', 10, 13.4, 21.0, "I'm not a rabbit! I need some rest"), ('im-tired', 10, 25.0, None, "I'm tired"),
 ('bart-returns', 12, 0, 6, ''), ('new-rock-ridge', 14, 0, 6, ''), ('big-fight', 16, 0, 7, ''), ('studio-fight', 17, 0, 7, ''), ('finale', 18, 0, 8, ''),
 ('french-mistake-band', 22, 0, 6, ''), ('kick-champagne', 24, 0, 4.4, 'I get no kick from champagne'), ('kick-mere-alcohol', 24, 6.5, 13.0, "Mere alcohol doesn't thrill me at all"),
 ('kick-belt', 24, 18.6, 25.0, 'That I get a belt out of you'), ('kick-full', 24, 0, 25.0, 'I get no kick from champagne... that I get a belt out of you'),
 ('hail-to-the-chief', 25, 0, None, ''), ('french-mistake', 27, 0, 7.0, "Stick out your tush, hands on your hips... the French Mistake! Voilà!"),
 ('french-mistake-short', 27, 3.4, 7.0, "You'll be surprised, you're doing the French Mistake! Voilà!"), ('french-mistake-cant-be-wrong', 27, 7.7, 15.9, "Fifteen million Frenchmen can't be wrong"),
 ('french-mistake-full', 27, 0, 25.4, 'The French Mistake, both verses'),
]
jobs = []
for n, f, a, b, q, who, note in C:
    s, u = {'ff': ('filmfunnies.co.uk: Blazing Saddles', FF), 'rw': ('rosswalker.co.uk: Blazing Saddles', RW), 'mi': ('myinstants: Blazing Saddles (' + f[3:-4] + ')', MI),
            'it': ('Apple iTunes preview: Schnitzengruben (Dialogue)', AP), 'ia': ('archive.org: 1974 spot', IA.get(f))}[f[:2]]
    jobs.append((n, f, a, b, dict(src=s, url=u, kind='talk' if q else 'sound', note=note, **({'quote': q} if q else {}), **({'who': who} if q and who else {}))))
for n, t, a, b, lyric in M:
    jobs.append((n, f'it-{t:02d}.m4a', a, b, dict(src='Apple iTunes preview: ' + SONG[t], url=AP, kind='sound', note='soundtrack' + (': ' + lyric if lyric else ''))))
def cut(j):
    n, f, a, b, c = j
    src = os.path.join(SRC, f)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    d = min(b or dur, dur) - a
    key = ('long/' if d > 5 else '') + 'saddles-' + n
    af = f'atrim={a}:{a + d},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.02,afade=t=out:st={max(0, d - .12)}:d=0.12'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-af', af, '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '64k', os.path.join(ROOT, key + '.mp3')], check=True)
    return dict(f=key, grp='Blazing Saddles', lic='Blazing Saddles film audio', **c)
with cf.ThreadPoolExecutor(6) as ex: made = list(ex.map(cut, jobs))
P = os.path.join(ROOT, 'clips.json')
data = [c for c in json.load(open(P, encoding='utf-8')) if c['grp'] != 'Blazing Saddles'] + made
json.dump(data, open(P, 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False)
print(len(made), 'clips')
