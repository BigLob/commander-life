"""v1.178: Alberta and the rest of Canada, late 80s to mid 90s (the user's ask): Calgary and Edmonton TV, hockey,
Stampede Wrestling and the Stampede (alta-*), Canadian TV, ads and nature (can-*), and Canadian rock and country with a
small-town lean (canrock-*). Group "Canada"; the remote's Alberta, Canada and Canadian rock buttons deal them.
Sources in SRC: YouTube audio (<id>.mp3), Apple's 30 s song previews (it<track id>.m4a), myinstants (mi_<slug>.mp3).
About -16 LUFS mono 64 kbps, 5 s or less. Laughs are left out. Run tools/sounds/make_list.py after.
Usage: python -X utf8 tools/sounds/canada_clips.py <SRC>"""
import concurrent.futures as cf, json, os, subprocess, sys
import numpy as np
SRC = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sounds')
# name | source file | start-end in s (blank: all) | quote (blank: a sound) | who | what it is
CLIPS = '''
alta-flames-89-winners|ID8Yl5207PY|48.75-50.7|We're the winners! We're the winners!|Peter Maher|Calgary Flames win the 1989 Stanley Cup, radio call
alta-flames-89-yeah-baby|ID8Yl5207PY|51.0-53.3|Yeah baby, yeah baby, yeah baby!|Flames radio booth|Calgary Flames win the 1989 Stanley Cup, radio call
alta-flames-89-five-seconds|ID8Yl5207PY|11.9-15.9|Five seconds before Calgary will have its biggest celebration.|Peter Maher|Calgary Flames, 1989 Stanley Cup final
alta-fleury-seventh-heaven|m-P3gA3lkNQ|22.7-25.85|And Theoren Fleury and the Flames are in seventh heaven.|Hockey Night in Canada|Fleury's overtime goal against Edmonton, 1991
alta-oilers-klima|C_RxYF-xCy8|50.3-54.3|He scores! Klima!|Hockey broadcast|Petr Klima's triple-overtime goal, Oilers, 1990 final
alta-oilers-miracle-comeback|HQ0NVGDy5QY|25.1-29.0|And the Oilers pull off a third-period miracle comeback.|ITV Edmonton news|ITV Edmonton news opening, 1985
alta-itv-watch-us-now|HQ0NVGDy5QY|4.9-9.3|You and ITV, watch us now!|ITV Edmonton|ITV Edmonton jingle, 1985
alta-red-hot|f9eF6DVI0tk|121.7-125.2|You can't touch a Flame when it's red hot|Calgary Flames|The team's "Red Hot" music video, 1980s
alta-stampede-wrestling-away-we-go|ZgfcPU5WiE4|19.3-24.6|And away we go with another edition of the Stampede Wrestling show!|Ed Whalen|Stampede Wrestling, Calgary
alta-whalen-hands-off|HGLturuHW64|9.2-11.1|Listen, don't get your hands off me.|Ed Whalen|Stampede Wrestling, Calgary
alta-whalen-disgusting-scene|HGLturuHW64|17.8-20.95|You know, this is a disgusting scene, and it could get out of hand.|Ed Whalen|Stampede Wrestling, Calgary
alta-whalen-get-out-of-here|HGLturuHW64|39.0-42.4|Get out of here! Get out of here! Get out of here!|Stampede Wrestling|Stampede Wrestling, Calgary
alta-stampede-everybodys-fighting|5pDgs-oomKg|26.9-29.4|Everybody's fighting everybody!|Ed Whalen|Stampede Wrestling promo
alta-stampede-karate-crunch|5pDgs-oomKg|38.3-41.7|There's a karate crunch on Johnny Smith!|Ed Whalen|Stampede Wrestling promo
alta-stampede-smell-the-coffee|s6ssD28W0Ck|18.1-20.7|You got to open your eyes and smell the coffee, baby.|Stampede Wrestling|A wrestler to Ron Ritchie, Stampede Wrestling
alta-bret-best-there-is|ojQ-ED0gnL8|0-4.3|The best there is, the best there was, and the best there ever will be.|Bret Hart|Calgary's Bret "Hitman" Hart
alta-bret-wipe-you-out|iDDyRgnFwyw|36.2-38.85|I am gonna wipe you out. I am gonna destroy you.|Bret Hart|WWF promo, July 1993
alta-bret-bullshit|mi_bret-hart-rage-76801||This is bullshit!|Bret Hart|WWF
alta-olympics-feel-it|Fl0mRcTs8Kc|51.5-55.0|Can't you feel it?|Calgary 1988 chorus|Opening ceremony, Calgary Winter Olympics, 1988
alta-olympics-winter-games|it40582292|0-4||David Foster|Winter Games, theme of the 1988 Calgary Olympics
alta-stampede-party-on|SyrHNA3uEb0|0-4.8|Come on back, world, the party's on in Calgary!|Stampede promo|Calgary Stampede ad, 1988
alta-stampede-western-wildness|SyrHNA3uEb0|13.3-15.6|Ten days of western wildness.|Stampede promo|Calgary Stampede ad, 1988
alta-stampede-cowboy-in-you|SyrHNA3uEb0|15.75-17.9|Sure to bring out the cowboy in you.|Stampede promo|Calgary Stampede ad, 1988
alta-stampede-parade-best|ravIERUUdCQ|6.7-9.0|The Calgary Stampede Parade is the best!|Stampede Parade fan|Stampede Parade promo, 1988
alta-stampede-greatest-outdoor-show|ravIERUUdCQ|17.0-19.4|The greatest outdoor show ever!|Stampede Parade fan|Stampede Parade promo, 1988
alta-stampede-1984|mkOntFtMvso|0.5-4.5|||Calgary Stampede promo music, 1984
alta-hog-calling|kodulO_tTd8|14.6-17.5|Exciting contests like pancake eating and hog calling.|Market Mall ad|Market Mall Stampede Breakfast, Calgary, 1985
alta-hello-calgary|jJrRTbefHYA|38.7-43.3|Hello Calgary! Hello Calgary!|Channel 2 & 7|"Hello Calgary" station jingle, 1988
alta-cfcn-cutting-edge|VYEo7Q_oIKo|18.8-21.2|CFCN, the cutting edge of journalism.|CFCN Calgary|CFCN News promo, 1986
alta-k97-number-one|_vCnnpTE5Zo|0-2.8|Five reasons why K-97 is number one.|K-97 Edmonton|K-97 FM rock radio ad, 1980s
alta-k97-most-listened|_vCnnpTE5Zo|12.0-14.8|The most listened-to FM radio station in Alberta.|K-97 Edmonton|K-97 FM rock radio ad, 1980s
alta-buckshot-mayor-klein|7-rNbfasAD0|27.4-30.1|Hello, Buck. Mayor Klein here.|Ralph Klein|Calling The Buck Shot Show, CFCN Calgary, 1980s
alta-buckshot-hello-your-honor|7-rNbfasAD0|30.3-32.0|Oh, hello, Your Honour.|Buck Shot|The Buck Shot Show, CFCN Calgary, 1980s
alta-buckshot-truck|7-rNbfasAD0|77.3-79.1|Ben, come back! Don't go with the truck!|Buck Shot|The Buck Shot Show, CFCN Calgary, 1980s
alta-buckshot-what-in-the-world|7-rNbfasAD0|83.9-86.6|What in the world is going on now?|Buck Shot|The Buck Shot Show, CFCN Calgary, 1980s
alta-buckshot-oh-yeah-were-back|bhtQS-aVeD4|10.1-12.3|Oh, yeah, we're back, we sure are.|Buck Shot|The Buck Shot Show, CFCN Calgary, 1991
alta-buckshot-fort-macleod|bhtQS-aVeD4|57.1-59.1|Sounds like a lot of fun down at Fort Macleod.|Benny the Bear|The Buck Shot Show, CFCN Calgary, 1991
alta-calaway-park|SvKdQVKFI2Q|6.3-9.5|Great entertainment all summer long at Calaway Park.|Calaway Park ad|Calaway Park, Calgary, 1987
alta-calaway-more-fun|SvKdQVKFI2Q|15.3-16.5|More fun!|Calaway Park ad|Calaway Park, Calgary, 1987
alta-coop-feel-so-good|OqAji3JLPs0|1.9-4.4|We make you feel so good|Calgary Co-op|Calgary Co-op ad, 1987
alta-coop-so-glad|9Qvh8WwM_ig|24.0-27.1|So glad you came to Co-op|Co-op|Co-op ad, January 1988
alta-nicky-sells-for-less|o0oa9awpd-M|0-2.9|Why pay more when Nicky Fordinsky sells for less?|City Ford|City Ford ad, Edmonton, 1986
alta-nicky-ten-bucks|o0oa9awpd-M|54.9-59.4|I always buy ten bucks worth of gas. When the price goes up, I still only go to buy ten bucks worth.|City Ford|City Ford ad, Edmonton, 1986
alta-agt-one-gift|JsIuIsjCUx0|14.45-16.3|Only one gift really talks.|AGT|Alberta Government Telephones ad, 1989
alta-agt-never-out|SIUEJjL4jVY|26.0-29.8|You're really never out of the office with business long distance from AGT.|AGT|Alberta Government Telephones ad, 1988
alta-wem-jingle|HBn7ZRRsyGY|2.5-4.8|West Edmonton Mall|West Edmonton Mall|West Edmonton Mall ad, 1990
alta-wem-get-wet|fb4912njkyE|0-5.0|Get set to get wet in West Edmonton Mall's World Waterpark.|West Edmonton Mall|West Edmonton Mall ad, 1987
alta-wem-change-your-life|Fi5A5hWRo10|19.6-22.7|Unbelievable! West Edmonton Mall. It could change your life.|West Edmonton Mall|West Edmonton Mall ad, 1980s
alta-wem-think-thats-funny|Fi5A5hWRo10|26.9-28.7|I suppose you think that's funny.|West Edmonton Mall|West Edmonton Mall ad, 1980s
can-hnic-theme|Xobm5SPFdIE|0.4-4.4|||Hockey Night in Canada theme, 1989
can-coachs-corner|V11rRdxYQDU|9.5-12.1|Coach's Corner with Don Cherry.|Hockey Night in Canada|Coach's Corner opening, 1994
can-he-shoots-he-scores|mi_he-shoots-he-scores-52765||He shoots, he scores!|Hockey broadcast|Hockey call
can-hockey-organ|mi_hockey-arena-organ-1-17126|0-4|||Hockey arena organ
can-touch-em-all-joe|LIWXEYRBUgA|18.2-22.1|Touch 'em all, Joe! You'll never hit a bigger home run in your life!|Tom Cheek|Joe Carter's home run, Blue Jays, 1993 World Series
can-great-white-north|3D7C5OsK490|11.9-14.6|Good day. Welcome to the Great White North.|Bob McKenzie|SCTV, made in Edmonton
can-coo-loo-coo-coo|bifK3m-60HU|0-3.3|Coo loo coo coo, coo coo coo coo!|Doug McKenzie|SCTV's Great White North
can-pull-your-toque|3D7C5OsK490|108.3-109.95|I'll pull your toque right off your head.|Bob McKenzie|SCTV's Great White North
can-hosed-me|3D7C5OsK490|117.6-119.15|You hosed me out there, eh?|Doug McKenzie|SCTV's Great White North
can-worst-show|0pPRaD6TKLc|115.5-119.1|I think that was like the worst show we ever had.|Doug McKenzie|SCTV's Great White North
can-taught-by-a-genius|OJE3EgTGg9k|93.3-97.5|You could go tell your teachers to take off, because you've been taught by a genius.|Bob McKenzie|SCTV's Great White North
can-beginning-middle-end|OJE3EgTGg9k|99.4-101.9|You forgot the beginning, the middle and the end.|Doug McKenzie|SCTV's Great White North
can-take-off-eh|mi_take-off-eh||Take off, eh!|Bob and Doug McKenzie|Strange Brew
can-dont-wreck-our-show|mi_take-off-dont-wreck||Take off, will you? We're doing our movie! Don't wreck our show, you hoser!|Bob and Doug McKenzie|Strange Brew
can-no-point-in-steering|mi_no-point-in-steering-now|0-2.75|No point in steering now.|Bob and Doug McKenzie|Strange Brew
can-out-of-gas|mi_outta-gas|0-1.85|Maybe, uh, it's out of gas, eh?|Bob and Doug McKenzie|Strange Brew
can-red-green-handy|dI4sIgcZ22o|13.5-17.0|So remember, if the women don't find you handsome, they should at least find you handy.|Red Green|The Red Green Show
can-red-green-stick-on-the-ice|C4IL5uUDcfg|20.6-21.8|Keep your stick on the ice.|Red Green|The Red Green Show
can-crushing-your-head|8t4pmlHRokg|79.0-83.0|I'm crushing your head! I'm crushing your head!|The Head Crusher|The Kids in the Hall
can-daves-i-know|mi_daves-i-know-94345|0-2.7|I'd like to tell you about the Daves I know.|Bruce McCulloch|The Kids in the Hall
can-kids-in-the-hall-theme|TVQQE5goiSE|0-4|||The Kids in the Hall theme
can-burnt-toast|pUOG2g4hj8s|44.9-47.75|Dr. Penfield, I can smell burnt toast!|Mrs. Gold|Heritage Minute, 1991
can-no-pistols|r00yaFwZ5bc|16.1-18.1|Men don't wear pistols in Canada.|Sam Steele|Heritage Minute
can-klondike-is-canada|r00yaFwZ5bc|20.6-22.1|The Klondike is Canada.|Sam Steele|Heritage Minute
can-speeding-bullet|ScFwRoLhR2s|28.8-31.1|He's faster than a speeding bullet!|Joe Shuster|Heritage Minute, 1991
can-winnie|MlA6oEs3C18|45.1-47.7|I don't know. Just Winnie the Pooh.|Christopher Robin|Heritage Minute
can-hinterland-flute|mi_hinterland-whos-who-theme-75203|0-4.5|||Hinterland Who's Who theme
can-hinterland-contact|LwWHk8azaAc|55.9-59.5|Why not contact the Canadian Wildlife Service in Ottawa?|Hinterland Who's Who|Hinterland Who's Who, the loon
can-loon|mi_loon-call-42715|8.9-12.2|||Loon call
can-loon-short|mi_loon-bird-calling-92983||||Loon call
can-coyote|mi_coyote-howl-15725|1.0-5.4|||Coyote howl
can-tractor|mi_starting-tractor-74140|0-3|||Tractor starting
can-cn-train|mi_canadian-national-sd70ace-k5la-30579|0-4|||Canadian National train horn
can-body-break|A1iBiDbe92k|79.3-82.0|So until next time, keep fit and have fun!|Hal Johnson and Joanne McLeod|BodyBreak, 1993
can-body-break-intro|A1iBiDbe92k|1.2-5.5|It's BodyBreak with Hal Johnson and Joanne McLeod.|BodyBreak|BodyBreak, 1993
can-dont-put-it-in-your-mouth|kQCJoOVWiLU|7.1-10.1|Don't you put it in your mouth! Don't you put it in your mouth!|Concerned Children's Advertisers|Public service ad, 1992
can-mr-dressup|07u0_2TOpio|1.6-5.6|||Mr. Dressup theme, CBC, 1985
can-friendly-giant|2Vm2-JUldNw|7.5-11.5|||The Friendly Giant theme, CBC
can-polkaroo|eIbAkuGZw5c|29.8-34.75|The Polkaroo was here? And I missed him again!|Polka Dot Door|Polka Dot Door, TVO
can-umbrella-tree|EU49iLOBsiU|27.6-30.2|Under the umbrella tree|Under the Umbrella Tree|Under the Umbrella Tree theme, CBC
can-littlest-hobo|aUu3q4p6df4|20.1-24.4|Maybe tomorrow, I'll want to settle down|Terry Bush|The Littlest Hobo theme
can-degrassi|Mt95rcnGrS8|28.1-31.3|Everybody can succeed, all you need is to believe|Degrassi Junior High|Degrassi Junior High theme
can-pj-katie-circus|gAQA5AYyp2A|20.5-23.0|Everybody, I'm going to the circus!|PJ Katie|PJ Katie's Farm, YTV
can-beachcombers|XDDSwvQ--QE|0.5-4.5|||The Beachcombers theme, CBC, 1988
can-danger-bay|URQ2g4T8Jd8|0.3-4.3|||Danger Bay theme, CBC, 1990
can-north-of-60|zEfy6cbXTe8|0.2-4.2|||North of 60 theme, CBC, filmed in Alberta
can-ytv|mi_ytv-originals-29081|0.5-3.5|||YTV Originals ident
can-this-is-cbc|MiAwqbP0hs4|0-4.7|This is CBC.|CBC|CBC's "exploding pizza" ident, 1980s
can-this-is-muchmusic|rH8SiRg1nUQ|117.3-119.6|This is MuchMusic.|MuchMusic|MuchMusic ident, 1980s
can-o-canada-sign-off|l2JvT7zeuU0|4.7-9.0|||CBC sign-off, O Canada
can-cat-came-back|it1704055618|15.6-18.8|The cat came back the very next day|Fred Penner|The Cat Came Back
can-baby-beluga|it1440799185|13.7-18.1|Baby Beluga, oh, Baby Beluga|Raffi|Baby Beluga
can-skinnamarink|it1097263929|23.5-26.5|I love you in the morning and in the afternoon|Sharon, Lois & Bram|Skinnamarink
can-canadian-tire-scrooge|whzjt7QtDfc|25.3-29.5|Canadian Tire lets you give like Santa and save like Scrooge.|Canadian Tire|Canadian Tire ad, 1988
can-canadian-tire-hey-boy|kjj9vXkEdbQ|42.1-45.4|Hey, boy, I got a couple new tires you can help me unload.|Canadian Tire|Canadian Tire's bike ad, 1990
can-canadian-tire-hockey|mi_canadian-tire-94432|0-3.4|At Canadian Tire, we carry the best names in hockey.|Canadian Tire|Canadian Tire ad
can-tims-always-got-time|vnvtWoQ5ZY8|10.9-14.6|Always got time for Tim Hortons|Tim Hortons|Tim Hortons ad, 1988
can-tims-blizzard|HlTFiW8dTko|10.2-12.6|I'll never get through in this blizzard.|Tim Hortons|Tim Hortons ad, 1990
can-tims-always-fresh|HlTFiW8dTko|12.8-16.2|At Tim Hortons, always fresh means always fresh.|Tim Hortons|Tim Hortons ad, 1990
can-zellers|Ed1z8Ev7cqw|25.6-29.6|The lowest price is the law, every day.|Zellers|Zellers ad, 1980s
can-speedy|sG9pj1duE5k|24.5-27.1|At Speedy, you're a somebody.|Speedy Muffler King|Speedy Muffler King ad, 1989
can-labatt-blue|0jk7XZ4rYv4|15.9-20.0|So when you call, then you call for the Blue|Labatt Blue|Labatt Blue ad, 1986
can-molson-genuine|oq47bi2CEj0|21.5-24.5|And genuine Canadian beer.|Molson Canadian|Molson Canadian ad, 1990
can-kokanee-himalayas|GTarUs4TWUw|18.75-20.8|No, can't get 'em in the Himalayas, you know.|The Sasquatch|Kokanee beer ad, 1984
can-option-sir|U9zMgAUeVmk|106.4-108.9|Well, you had an option, sir.|Brian Mulroney|Leaders' debate against John Turner, 1984
can-pepper-on-my-plate|n9UQOOiuv5k|109.4-111.8|For me, pepper, I put it on my plate.|Jean Chrétien|On the APEC protests, 1997
canrock-hip-new-orleans-riff|it1440843126|0.2-4.2||The Tragically Hip|New Orleans Is Sinking, 1989
canrock-hip-little-bones|it1440818083|17.2-20.7|It gets so sticky down here|The Tragically Hip|Little Bones, 1991
canrock-hip-hockey-card|it1422704117|22.6-26.7|I stole this from a hockey card|The Tragically Hip|Fifty-Mission Cap, 1992
canrock-hip-wheat-kings|it1422704118|24.0-28.9|Sundown in the Paris of the prairies|The Tragically Hip|Wheat Kings, 1992
canrock-hip-38-years-old|it1440843312|19.8-24.05|He's thirty-eight years old, never kissed a girl|The Tragically Hip|38 Years Old, 1989
canrock-hip-courage|it1440817613|0-4.9|Courage, my word, it didn't come, it doesn't matter|The Tragically Hip|Courage, 1992
canrock-life-is-a-highway|it714666882|1.9-4.9|Life is a highway|Tom Cochrane|Life Is a Highway, 1991
canrock-ride-it-all-night-long|it714666882|4.7-9.0|I wanna ride it all night long|Tom Cochrane|Life Is a Highway, 1991
canrock-big-league|it714813758|13.0-16.7|Not many ways out of this cold northern town|Tom Cochrane & Red Rider|Big League, 1988
canrock-lunatic-fringe|it725282420|0-4||Red Rider|Lunatic Fringe
canrock-raise-a-little-hell|it1443405932|1.7-4.8|Raise a little hell, raise a little hell|Trooper|Raise a Little Hell
canrock-good-time|it1443405207|23.5-26.4|We're here for a good time|Trooper|We're Here for a Good Time
canrock-not-a-long-time|it1443405207|27.9-29.9|Not a long time|Trooper|We're Here for a Good Time
canrock-santa-maria|it1527158028|0-3.6|And we shall be the Santa Maria|Trooper|Santa Maria
canrock-turn-me-loose|mi_turn-me-loose-by-loverboy-83265||Turn me loose|Loverboy|Turn Me Loose, by a band formed in Calgary
canrock-start-from-the-start|it1809209397|20.6-22.9|You better start from the start|Loverboy|Working for the Weekend, by a band formed in Calgary
canrock-takin-care-of-business|it1434872823|14.4-17.15|And I've been takin' care of business|Bachman-Turner Overdrive|Takin' Care of Business
canrock-american-woman|it207168751|14.7-18.5|American woman, get away from me|The Guess Who|American Woman
canrock-patio-lanterns|it1459652828|13.7-16.7|Those patio lanterns|Kim Mitchell|Patio Lanterns, 1986
canrock-go-for-soda|it1440620491|0-4.4|Might as well go for a soda, nobody hurts|Kim Mitchell|Go for Soda
canrock-summer-of-69|it1676125928|13.7-17.4|Was the summer of '69|Bryan Adams|Summer of '69
canrock-rush-open-road|it1504991925|2.2-5.6|Off on your way, hit the open road|Rush|The Spirit of Radio
canrock-black-velvet|it217503142|12.5-16.5|Black velvet and that little boy's smile|Alannah Myles|Black Velvet, 1989
canrock-new-girl-now|it299805475|7.3-9.9|I got a new girl now|Honeymoon Suite|New Girl Now
canrock-pikes-jeans-and-mink|it714411757|8.6-12.3|I wore my jeans and she wore a mink|The Northern Pikes|She Ain't Pretty, 1990, Saskatoon
canrock-pikes-teenland|it712763794|17.9-21.7|Here in Teenland|The Northern Pikes|Teenland, 1987, Saskatoon
canrock-something-to-live-for|it979299846|8.9-12.9|Gotta have something to live for|Barney Bentall|Something to Live For, 1988
canrock-blue-rodeo-myself-again|it567021209|9.7-13.4|Till I am myself|Blue Rodeo|Til I Am Myself Again, 1990
canrock-home-for-a-rest|it1799167787|8.9-13.9|I need home for a rest|Spirit of the West|Home for a Rest, 1990
canrock-superman-no-money|it288534691|12.9-17.3|Superman never made any money|Crash Test Dummies|Superman's Song, 1991
canrock-once-there-was|it309226521|6.6-9.9|Once there was this girl|Crash Test Dummies|Mmm Mmm Mmm Mmm, 1993
canrock-million-dollars|it283790065|9.4-12.5|If I had a million dollars|Barenaked Ladies|If I Had $1000000, 1992
canrock-k-car|it283790065|14.2-18.1|A K-car, a nice Reliant automobile|Barenaked Ladies|If I Had $1000000, 1992
canrock-cemetery|it1440297826|2.3-5.8|Went down to the cemetery, looking for love|Headstones|Cemetery, 1993
canrock-moist-push|it714874624|0-3.3|Is this what you want? What you need?|Moist|Push, 1994
canrock-smalls-payload|it167993590|0-3.6||The Smalls|Payload, 1992, an Edmonton band from rural Alberta
canrock-jr-gone-wild|it1799260473|0-3.4||Jr. Gone Wild|Poet's Highway, 1990, Edmonton
canrock-snfu|it1485038916|18.0-21.6||SNFU|Painful Reminder, 1993, Edmonton
canrock-hockey-song|it1442260218|11.4-16.3|Oh, the good old hockey game is the best game you can name|Stompin' Tom Connors|The Hockey Song
canrock-girls-are-out-to-bingo|it1442212081|6.3-10.6|The girls are out to bingo and the boys are gettin' stinko|Stompin' Tom Connors|Sudbury Saturday Night
canrock-bud-the-spud|it1442211343|6.4-10.1|Now, the Ontario Provincial Police don't think much of Bud|Stompin' Tom Connors|Bud the Spud
canrock-rolling-foothills|it1443636762|2.0-6.9|The ranch, the rolling foothills far away|Stompin' Tom Connors|Alberta Rose, 1992
canrock-songs-of-old-alberta|it1443636762|8.2-11.6|And the songs of old Alberta|Stompin' Tom Connors|Alberta Rose, 1992
canrock-alberta-bound|it1110558595|15.6-19.8|It's good to be Alberta bound|Gordon Lightfoot|Alberta Bound
canrock-tyson-out-to-alberta|it1799256070|11.8-16.5|Think I'll go out to Alberta|Ian Tyson|Four Strong Winds, 1989
canrock-tyson-weathers-good|it1799256070|16.9-20.85|Weather's good there in the fall|Ian Tyson|Four Strong Winds, 1989
canrock-tyson-navajo-rug|it1799255827|19.6-24.2|Lying next to Katie on that old Navajo rug|Ian Tyson|Navajo Rug, 1986, Longview
canrock-tyson-coyote|it1799256244|9.2-11.9|The coyote gets drunk on the moon|Ian Tyson|The Coyote and the Cowboy, 1986, Longview
canrock-kd-big-boned-gal|it302139909|24.9-29.9|She walked with grace as she entered the place, yeah, the big-boned gal|k.d. lang|Big Boned Gal, 1989, Consort
canrock-george-fox|it1565029293|14.3-17.0|I'm clearly Canadian|George Fox|Clearly Canadian, 1993, Cochrane
canrock-paul-brandt|it1799334889|5.3-10.25|My heart has a history of letting go|Paul Brandt|My Heart Has a History, 1996, Calgary
'''
P = os.path.join(ROOT, 'clips.json')
data = json.load(open(P, encoding='utf-8'))
rows = [l.split('|') for l in CLIPS.strip().split('\n')]
assert all(len(r) == 6 for r in rows) and len({r[0] for r in rows}) == len(rows)
titles = json.load(open(os.path.join(SRC, 'titles.json'), encoding='utf-8'))  # source file -> [label, page]
TRIM = 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
def src(r): return os.path.join(SRC, r[1] + ('.m4a' if r[1].startswith('it') else '.mp3'))
def span(r): return [float(x) for x in r[2].split('-')] if r[2] else [0, 99]
def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def loud(a):
    e = np.sort(np.sqrt((a[:len(a) // 2205 * 2205].reshape(-1, 2205) ** 2).mean(1)))[::-1]
    return 20 * np.log10(e[:max(2, len(e) // 5)].mean() + 1e-9)
def cut(r):
    (a, b), out = span(r), os.path.join(ROOT, r[0] + '.mp3')
    # Words get a short fade so the last one isn't swallowed; music fades longer.
    fade = 0.03 if not r[2] else 0.12 if r[4] and not r[0].startswith('canrock') and r[3] else 0.3
    af = (f'atrim={a}:{b},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,{TRIM},'
          f'areverse,afade=t=in:d={fade},areverse')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src(r), '-ac', '1', '-af', af, '-c:a', 'libmp3lame', '-b:a', '64k', out], check=True)
    was = loud(pcm(out))
    if -17 < was < -9: return
    # loudnorm misjudges very short or sparse clips: redo those from the source at a set level.
    s = pcm(src(r))[int(a * 44100):int(b * 44100)]
    s = s * 10 ** ((-13 - loud(s)) / 20)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-', '-af',
                    f'alimiter=limit=0.84:level=disabled,{TRIM},areverse,afade=t=in:d=0.05,areverse', '-c:a', 'libmp3lame', '-b:a', '64k', out],
                   input=s.astype('f4').tobytes(), check=True)
    print(f'{r[0]}: {was:.0f} -> {loud(pcm(out)):.0f} dB')
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(cut, rows))
# Rerunning replaces this script's own entries, so edited cuts and words carry through.
names = {r[0] for r in rows}
data = [c for c in data if c['f'].split('/')[-1] not in names]
for name, s, _, quote, who, note in rows:
    c = {'f': name, 'src': titles[s][0], 'url': titles[s][1], 'grp': 'Canada', 'kind': 'talk' if quote else 'sound', 'note': note}
    if quote: c['quote'] = quote
    if who: c['who'] = who
    data.append(c)
json.dump(data, open(P, 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False)
print(len(rows), 'clips')
