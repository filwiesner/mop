# Writes field.blood, and a quick look at it to field.svg: python3 field.py [SEED], which gives another one.
# It is 90 x 42 random cells around the small maze from maze.py, and one winding
# way through it that comes in at the bottom right and leaves at the top right.
import random, re, sys, math
from pathlib import Path
FILM=Path(__file__).resolve().parent.parent
W,H=90,42; BW,BH=5,7; GX,GY=W//BW,H//BH; EX,EY=35,14; C=9.0; FX,FY=40.0,30.0
src=(FILM/'maze.blood').read_text()
small=[tuple(int(float(v)) for v in q.split(',')) for q in re.findall(r'\(([^()]*)\)',re.search(r'const WALLS.*? = (.*)',src).group(1))]
E=lambda a,b: frozenset((a,b))
def closed_small():
    s=set()
    for a,b,c,d in small:
        if b==d:
            for x in range(a,c): s.add(E((x,b-1),(x,b)))
        else:
            for y in range(b,d): s.add(E((a-1,y),(a,y)))
    return s
shut=closed_small()
insm=lambda c: EX<=c[0]<EX+15 and EY<=c[1]<EY+7
nbs=lambda c: [(c[0]+dx,c[1]+dy) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))]
def blocks(r):
    # A random way over all blocks. It has to go straight through the three with the small maze.
    keep={E((7,2),(8,2)),E((8,2),(9,2))}
    p=[(x if y%2==0 else GX-1-x,y) for y in range(GY) for x in range(GX)]
    n=0
    while True:
        n+=1
        if r.random()<.5: p.reverse()
        q=r.choice(nbs(p[0]))
        if q in p[2:]:
            i=p.index(q)
            if E(p[i-1],p[i]) not in keep: p[:i]=p[:i][::-1]
        if n>4000 and {p[0],p[-1]}=={(GX-1,0),(GX-1,GY-1)}:
            return p if p[0][1]==GY-1 else p[::-1]
def inside(r,b,a,z):
    # A random way through one block.
    ok=lambda c: b[0]*BW<=c[0]<(b[0]+1)*BW and b[1]*BH<=c[1]<(b[1]+1)*BH
    found=[]
    for _ in range(40):
        p=[a]
        while p[-1]!=z:
            n=[c for c in nbs(p[-1]) if ok(c) and c not in p]
            if not n: break
            n.sort(key=lambda c: abs(c[0]-z[0])+abs(c[1]-z[1])+r.random()*3.2); p.append(n[0])
        if p[-1]==z: found.append(p)
    return r.choice(found) if found else None
def through(left):
    a,z=((0,3),(14,3)) if left else ((14,3),(0,3)); prev={a:None}; q=[a]
    for c in q:
        for n in nbs(c):
            if 0<=n[0]<15 and 0<=n[1]<7 and n not in prev and E(c,n) not in shut: prev[n]=c; q.append(n)
    p=[]
    while z: p.append((z[0]+EX,z[1]+EY)); z=prev[z]
    return p[::-1]
def way(r):
    bs=blocks(r); path=[]; at=(W-1,r.randrange((GY-1)*BH+2,H-1)); i=0
    while i<len(bs):
        b=bs[i]
        if b[1]==2 and b[0] in(7,9):
            s=through(b[0]==7); i+=2
            if at!=s[0]: return None
        else:
            if i+1==len(bs): z=(W-1,r.randrange(1,BH-2))
            else:
                n=bs[i+1]
                if n==(7,2) and bs[i+2]==(8,2) and b[1]==2: z=(EX-1,EY+3)
                elif n==(9,2) and bs[i+2]==(8,2) and b[1]==2: z=(EX+15,EY+3)
                elif n in((7,2),(9,2)): return None
                elif n[0]!=b[0]: z=(b[0]*BW+(BW-1 if n[0]>b[0] else 0),b[1]*BH+r.randrange(BH))
                else: z=(b[0]*BW+r.randrange(BW),b[1]*BH+(BH-1 if n[1]>b[1] else 0))
            s=inside(r,b,at,z)
            if s is None: return None
        path+=s
        if i+1<len(bs):
            n=bs[i+1]; a=bs[i]; at=(s[-1][0]+n[0]-a[0],s[-1][1]+n[1]-a[1])
        i+=1
    return path
seed=int(sys.argv[1]) if len(sys.argv)>1 else 1
r=random.Random(seed); path=None
while not path: path=way(r)
assert len(set(path))==len(path) and all(b in nbs(a) for a,b in zip(path,path[1:]))
op={E(a,b) for a,b in zip(path,path[1:])}
seen=set(path)|{(x+EX,y+EY) for x in range(15) for y in range(7)}
st=list(path); near={c:i for i,c in enumerate(path)}
while st:
    k=len(st)-1 if r.random()<.7 else r.randrange(len(st)); c=st[k]
    n=[q for q in nbs(c) if 0<=q[0]<W and 0<=q[1]<H and q not in seen]
    if not n: st.pop(k); continue
    q=r.choice(n); seen.add(q); op.add(E(c,q)); near[q]=near[c]; st.append(q)
assert len(seen)==W*H
px=lambda c:(FX+(c[0]+.5)*C,FY+(c[1]+.5)*C)
pts=[(896.0,400.0)]+[px(c) for c in path]+[(896.0,px(path[-1])[1])]
acc=[0]
for a,b in zip(pts,pts[1:]): acc.append(acc[-1]+math.dist(a,b))
when=lambda c: acc[near.get(c,0)+1]/acc[-1]
corners=[c for i,c in enumerate(path) if i in(0,len(path)-1) or (path[i-1][0]!=path[i+1][0] and path[i-1][1]!=path[i+1][1])]
def segs():
    out=[]
    def runs(n,test,mk):
        run=None
        for i in range(n+1):
            w=test(i) if i<n else None
            if w is not None and run is None: run=i; ws=[]
            if w is not None: ws.append(w)
            if run is not None and (w is None or i-run>=7): 
                e=i+(w is not None); out.append((*mk(run,e),min(ws))); run=None
    def wall(a,b):
        if insm(a) or insm(b): return None
        if E(a,b) in op: return None
        cs=[c for c in(a,b) if 0<=c[0]<W and 0<=c[1]<H]
        if len(cs)==1 and cs[0] in(path[0],path[-1]) and a[1]==b[1]: return None
        return min(when(c) for c in cs)
    for y in range(H+1): runs(W,lambda x: wall((x,y-1),(x,y)),lambda a,b:(a,y,b,y))
    flat=len(out)
    for x in range(W+1): runs(H,lambda y: wall((x-1,y),(x,y)),lambda a,b:(x,a,x,b))
    return out,flat
s,flat=segs()
# The small maze's outer wall on both sides is its own. Five things to find, far from each other.
best=None
cand=[c for c in path[30:-30] if 5<c[0]<W-6 and 4<c[1]<H-5]
for _ in range(20000):
    f=r.sample(cand,5); d=min(math.dist(a,b) for i,a in enumerate(f) for b in f[:i]); ys=len({c[1]//4 for c in f}); v=d*0.6+ys*3+r.random()*6
    if best is None or v>best[0]: best=(v,f)
fr=sorted(best[1],key=lambda c:near[c])
sm=min(when(c) for c in path if insm(c))
F=lambda v: f'{v:.1f}'
o='''/// The big maze that the small one turns out to be in, and one way through it. Made by tools/field.py.
namespace bloodshot.mop

/// Where the small maze is in it.
pub const IN_X: f32 = %s
pub const IN_Y: f32 = %s
pub const IN_AT: f32 = %.3f
/// Walls from corner to corner, and when the mop comes past them, 0 to 1. The first `FLAT` lie, the others stand.
pub const FLAT: u64 = %d
pub const BIG: [(f32, f32, f32, f32, f32); %d] = [%s]
/// The way through, corner by corner.
pub const THROUGH: [(f32, f32); %d] = [%s]
/// What's wrong in it, and when the mop gets there.
pub const FOUND: [(f32, f32, f32); 5] = [%s]
'''%(F(EX),F(EY),sm,flat,len(s),', '.join('(%s, %.3f)'%(', '.join(map(F,q[:4])),q[4]) for q in s),len(corners),', '.join('(%s, %s)'%(F(a),F(b)) for a,b in corners),', '.join('(%s, %s, %.3f)'%(F(c[0]),F(c[1]),when(c)) for c in fr))
(FILM/'field.blood').write_text(o)
print('seed',seed,'walls',len(s),'flat',flat,'path px',round(acc[-1]),'corners',len(corners),'found',fr)
# A quick look at it.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="430"><rect width="960" height="430" fill="#d5eec0"/>']
L=lambda a,b,c,d,w,k:svg.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{k}" stroke-width="{w}" stroke-linecap="round"/>')
for q in s+[(a+EX,b+EY,c+EX,d+EY,0) for a,b,c,d in small]: L(FX+q[0]*C,FY+q[1]*C,FX+q[2]*C,FY+q[3]*C,1.5,'#a5d78a')
for a,b in zip(pts,pts[1:]): L(*a,*b,2.8,'#123524')
for c in fr: x,y=px(c); svg.append(f'<circle cx="{x}" cy="{y}" r="14" fill="#d5eec0" stroke="red" stroke-width="3"/>')
(FILM/'field.svg').write_text('\n'.join(svg+['</svg>']))
