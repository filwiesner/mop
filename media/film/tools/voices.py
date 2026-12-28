# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.3.5"]
# ///
# The two who hum in the film, at the times that script.blood says: uv run voices.py OUT.wav
# It also writes tune.blood, and says for everything that should be on a beat whether it is.
# The author (low) keeps making the same mistake: one sour note. The mop (high) asks "hm?", and hums it right.
import re, sys, os, numpy as np, wave
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import hum
D,OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),sys.argv[1]
C={}; src=''.join(open(f'{D}/{f}.blood').read() for f in('script','sound','main','maze','examples','score'))
defs=dict(re.findall(r'const (\w+): (?:f32|\[[^\]]+\]) = (.+)',src))
def get(n):
    if n not in C: C[n]=eval(re.sub(r'[A-Z][A-Z_]+',lambda m:f'get("{m[0]}")',defs[n]))
    return C[n]
g=get
# Seconds, and notes. Everything's in D, at 120 beats a minute, so .5 is a beat and 2 a bar.
def put(at,notes,long,v=.8,o=0): return [(at+w,n+o,l,v) for (w,l),n in zip(long,notes)]
ONE=[(0,.235),(.25,.235),(.5,.46),(1,.235),(1.25,.55)]      # the first half of the tune, and the second
TWO=[(0,.235),(.25,.235),(.5,.235),(.75,.95)]
F4=[(0,.235),(.25,.235),(.5,.235),(.75,.235)]
one=lambda at,v=.8,o=0:put(at,(50,54,57,59,57),ONE,v,o)
two=lambda at,v=.8,o=0:put(at,(54,50,52,50),TWO,v,o)
sour=lambda at,d,v=.9:[(at,53,d,v)]                          # always the same wrong note, where the last D belongs
yes=lambda at,v=.8,o=0:[(at,69+o,.235,v-.1),(at+.25,74+o,.45,v)]
what=lambda at,m,v=.8:[(at,m,.42,v,4.0)]
# Verse. The author hums it, and then gets the end wrong at every red line.
A=one(.03,.75)+put(2.25,(54,50,52),F4,.75)+sour(3,.4)+put(3.5,(50,52),F4,.7)+sour(4,.4)+put(4.5,(50,52),F4,.7)+sour(5,.8,.95)
# Every circle is a step up. They become the mop, and it comes in with the tune.
M=[(6.5,66,.235,.5),(6.75,69,.45,.55),(7.5,67,.235,.55),(7.75,71,.45,.6),(8.5,69,.235,.6),(8.75,74,.6,.65),(9.375,73,.5,.55)]
M+=one(12,.8,12)+yes(18.25)        # nobody hums while the rule is typed
# He hums it wrong again, it asks, shows him, and then he can.
A+=one(20)+put(22,(54,50,52),F4)+sour(22.75,.65)
M+=what(23.5,66)+[(24,71,.235,.7),(24.25,71,.235,.7),(24.5,74,.46,.8),(25,73,.235,.75),(25.25,71,.235,.7),(25.5,69,.42,.7)]+two(26,.85,12)
A+=two(28,.85); M+=put(28,(69,66,67,66),TWO,.6)
# Bridge: Compose, and SwiftUI.
A+=put(30,(55,59,57,55),F4)+sour(31,.55); M+=what(32,69); A+=put(32.5,(55,54),F4,.75)+[(33,52,.75,.8)]; M+=[(33.25,64,.235,.55),(33.5,61,.4,.55)]
A+=put(34.25,(54,59,57),F4)+sour(35,.45)+put(35.5,(59,57),F4,.75)+sour(36,.5); M+=what(37,67)+[(37.5,71,.235,.6),(37.75,69,.5,.6)]
A+=put(38.25,(52,54,55),F4,.75)+[(39,57,.46,.8),(39.5,49,.45,.7)]
# By hand it's another tune, on tiptoe, that doesn't get to its end. The mop has enough of it.
SNEAK=[(0,47),(.25,50),(.5,54),(.75,50),(1,52),(1.25,50),(1.5,47),(2,50),(2.25,52),(2.5,54)]
A+=[(40+w,n,.15 if n!=54 else .2,.75) for w,n in SNEAK]; M+=[(42.95,62,.85,.55,-4.0)]
# Everything at once.
A+=put(44,(52,54,57),ONE,.7); M+=put(44,(64,66,69),ONE,.75)
M+=yes(46.5,.9); A+=[(46.5,57,.235,.65),(46.75,62,.45,.75)]
# And together, a whole step higher.
UP=2
A+=put(47.25,(54,57,51),F4,.65); M+=put(47.25,(66,69,71),F4,.65)
A+=one(48,.8,UP)+two(50,.8,UP); M+=put(48,(66,69,74,71,69),ONE,.72,UP)+put(50,(69,66,67,66),TWO,.72,UP)
A+=put(52,(55,59,62,59,57),ONE,.85,UP); M+=put(52,(67,71,74,71,69),ONE,.78,UP)
A+=put(54,(57,59,57,55,52),ONE,.8,UP); M+=put(54,(69,71,73,71,69),ONE,.75,UP)
A.append((56,50+UP,1.4,.8)); M.append((56,66+UP,.95,.72)); M+=yes(57.0,.6,UP)
T=g('END'); beats=lambda ev:[(e[0]/hum.BEAT,e[1],e[2]/hum.BEAT,*e[3:]) for e in sorted(ev)]
for ev in(A,M):
    ev.sort()
    for p,q in zip(ev,ev[1:]): assert p[0]+p[2]<=q[0]+.03,(p,q)
# Size of the head, sloppiness, breath.
(sa,la,ba),(sm,lm,bm)=(.95,1.0,.055),(1.22,.2,.05)
r=np.random.default_rng(5)
x=hum.room(hum.voice(beats(A),T,sa,11,la*.3,ba),-.35,r)+.85*hum.room(hum.voice(beats(M),T,sm,23,lm,bm),.35,r)
x=x*.12; assert abs(x).max()<1
o=wave.open(OUT,'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(hum.SR); o.writeframes((x*32767).astype('<i2').tobytes()); o.close()
s=[e[0] for e in M if e[0]>12.4 and not g('SWEEP')<=e[0]<g('SWEEP')+1]
open(f'{D}/tune.blood','w').write('/// When the mop hums a note, so that it can bob to it. Made by tools/voices.py.\nnamespace bloodshot.mop\n\npub const SUNG: [f32; %d] = [%s]\n'%(len(s),', '.join(f'{q:.3f}' for q in s)))
near=lambda n,at,want: print('OFF' if abs(at-want)>.02 else 'ok',n,round(at,2))
for i,w in enumerate(g('WRONG')): near('red',(w-1)/5+1,3+i)
near('lands',g('LANDS'),12); near('tick',g('APPROVE')+.7,18); near('found',g('TRUE_AT')[2],23.5); near('ripple',g('TAPS')[0],31); near('seen',g('SPOTTED'),32); near('fixed',g('TAPS')[1],33)
near('letter',g('LOST')[0],35); near('letter',g('LOST')[1],36); near('seen',g('SEEN'),37); near('flows',g('FLOWS'),38.25); near('dash',g('SWEEP')+g('DASH')+.5,46.5); near('sits',g('NAME_FROM')+g('NAME_TAKES')+.5,56)
print('peak',abs(x).max())
