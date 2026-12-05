"""v1.118: cut the Borat turn-button clips from myinstants uploads (fetched into SRC, one <slug>.bin each) into
sounds/ (5 s or less) and sounds/long/ (over 5 s), 10 s at most, -16 LUFS mono 64 kbps, and add them to
sounds/clips.json (group 'Borat'). Run tools/sounds/make_list.py after.
Usage: python3 tools/sounds/borat_clips.py <dir with the .bin files>"""
import json, os, subprocess, sys
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
# name: (myinstants slug, title, quote or None, who, note)
B = 'Borat'
CLIPS = {
 'borat-great-success': ('borat-great-success', 'Borat - Great success', 'Great success!', B, ''),
 'borat-great-success-short': ('borat-great-success-clipped-96083', 'Borat Great Success clipped', 'Great success!', B, 'short cut'),
 'borat-a-great-success': ('a-great-success-81471', 'A great success', 'A great success!', B, ''),
 'borat-very-nice-1': ('borat-very-nice-10406', 'Borat - Very Nice', 'Very nice!', B, ''),
 'borat-very-nice-2': ('borat-very-nice-15722', 'Borat very nice', 'Very nice!', B, ''),
 'borat-very-nice-3': ('very-nice-borat-23504', 'Very Nice! Borat', 'Very nice!', B, ''),
 'borat-very-nice-how-much': ('very-nice-borat-289', 'very nice borat', 'Very nice! How much?', B, ''),
 'borat-whoa-very-nice': ('borat-82918', 'borat', "Whoa, whoa, whoa, he's a very nice!", B, ''),
 'borat-why-is-it-very-nice': ('borat-its-a-very-nice', "Borat - It's a very NICE", 'Whoa, whoa, whoa, why is it very nice?', B, ''),
 'borat-whoa-whoa': ('borat-wawaweewa-60719', 'Borat - Wawaweewa', 'Wawaweewa!', B, ''),
 'borat-wawawiwa': ('borat-wawawiwa-83558', 'borat wawawiwa', 'Wawawiwa!', B, ''),
 'borat-my-name-is': ('my-name-is-borat-46029', 'My name is Borat', 'My name is Borat. I come from Kazakhstan.', B, ''),
 'borat-jagshemash': ('borat-jagshemash-36656', 'Borat - Jagshemash', 'Jagshemash!', B, ''),
 'borat-big-testicles': ('borat-big-testicles-64163', 'BORAT - Big Testicles', 'We have very big testicles!', B, ''),
 'borat-smell-sheep': ('borat-smell-like-a-shit-94393', 'Borat - Smell like a shit', 'There is a smell. It smells like a sheep.', B, ''),
 'borat-smell-sometimes': ('sometimes-borat-smell-like-sh-t-61052', 'sometimes borat smell like sh^t', 'Sometimes it may be good, sometimes it may be cheap... there is a smell.', B, ''),
 'borat-never-get-this': ('borat-you-will-never-get-this-74835', 'Borat - You will never get this', 'You will never get this. La la la la la.', B, ''),
 'borat-bilo': ('borat-bilo-15640', 'Borat Bilo', None, B, 'sung'),
 'borat-kazakhstan-bomb': ('kazakhstan-20011', 'kazakhstan', None, B, 'Kazakhstan anthem'),
 'borat-kazakhstan-will-bomb-you': ('kazakhstan-will-bomb-you-94727', 'KAZAKHSTAN WILL BOMB YOU', None, B, 'Kazakhstan anthem'),
 'borat-dance-1': ('borat-dance-1-53263', 'Borat Dance 1', None, None, 'dance music'),
 'borat-dance-2': ('borat-dance-2-64005', 'Borat Dance 2', None, None, 'dance music'),
 'borat-dance-music': ('borat-dance-music-1249', 'Borat Dance Music', None, None, 'dance music'),
 'borat-magic-mamaliga': ('borat-magic-mamaliga-41708', 'Borat Magic Mamaliga', None, None, 'music'),
 'borat-theme': ('borat-theme-73199', 'borat theme', None, None, 'theme music'),
}
data = json.load(open(os.path.join(ROOT, 'clips.json')))
have = {c['f'] for c in data}
for name, (slug, title, quote, who, note) in CLIPS.items():
    src = os.path.join(SRC, slug + '.bin')
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    d = min(dur, 10.0)
    sub = 'long/' if d > 5 else ''
    out = os.path.join(ROOT, sub + name + '.mp3')
    af = f'atrim=0:{d},loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st={max(0, d - 0.2)}:d=0.2'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '44100', '-af', af, '-c:a', 'libmp3lame', '-b:a', '64k', out], check=True)
    key = sub + name
    if key in have: continue
    c = {'f': key, 'src': 'myinstants: ' + title, 'url': 'https://www.myinstants.com/en/instant/' + slug + '/', 'grp': 'Borat',
         'kind': 'talk' if quote else 'sound', 'lic': 'Borat film audio', 'note': note}
    if quote: c.update(quote=quote, who=who)
    data.append(c)
json.dump(data, open(os.path.join(ROOT, 'clips.json'), 'w'), indent=0, ensure_ascii=False)
print(len(CLIPS), 'clips')
