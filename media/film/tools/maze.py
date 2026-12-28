# Prints the small maze for maze.blood: 15 x 7 cells, the same on both sides, without dead ends, open left and right of the middle row.
import random, collections
W,H,M=15,7,3
def make(seed):
    r=random.Random(seed); op=set()
    def join(a,b): op.add(frozenset((a,b)))
    half=(W+1)//2; seen={(0,M)}; st=[(0,M)]
    while st:
        c=st[-1]; n=[(c[0]+dx,c[1]+dy) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))]
        n=[q for q in n if 0<=q[0]<half and 0<=q[1]<H and q not in seen]
        if not n: st.pop(); continue
        q=r.choice(n); seen.add(q); join(c,q); st.append(q)
    def deg(c): return sum(1 for e in op if c in e)+(1 if c in((0,M),(W-1,M)) else 0)
    for c in [(x,y) for x in range(half) for y in range(H)]:
        while deg(c)<2:
            n=[(c[0]+dx,c[1]+dy) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))]
            n=[q for q in n if 0<=q[0]<half and 0<=q[1]<H and frozenset((c,q)) not in op]
            join(c,r.choice(n))
    for e in list(op): op.add(frozenset((W-1-x,y) for x,y in e))
    return op
def walls(op):
    segs=[]
    for y in range(H+1):
        run=None
        for x in range(W+1):
            w= x<W and (y in(0,H) or frozenset(((x,y-1),(x,y))) not in op)
            if w and run is None: run=x
            if not w and run is not None: segs.append((run,y,x,y)); run=None
    for x in range(W+1):
        run=None
        for y in range(H+1):
            w= y<H and ((x in(0,W) and y!=M) or (0<x<W and frozenset(((x-1,y),(x,y))) not in op))
            if w and run is None: run=y
            if not w and run is not None: segs.append((x,run,x,y)); run=None
    return segs
def nb(op,c): return [next(iter(e-{c})) for e in op if c in e]
best=None
for seed in range(400):
    op=make(seed); s=walls(op); r=random.Random(seed)
    longs=sum(1 for q in s if abs(q[0]-q[2])>=3)
    for _ in range(60):
        p=[(0,M)]
        while len(p)<27:
            n=[q for q in nb(op,p[-1]) if q not in p]
            if not n: break
            p.append(r.choice(n))
        if len(p)<27: continue
        prev={p[-1]:None}; dq=collections.deque([p[-1]])
        while dq:
            c=dq.popleft()
            for q in nb(op,c):
                if q not in prev and q not in p[-3:-1]: prev[q]=c; dq.append(q)
        if (W-1,M) not in prev: continue
        q=(W-1,M); back=[]
        while q: back.append(q); q=prev[q]
        back.reverse()
        if not 8<=len(back)<=10: continue
        spread=len({x for x,_ in p})+2*len({y for _,y in p}); turns=sum(1 for a,b,c in zip(p,p[1:],p[2:]) if (b[0]-a[0],b[1]-a[1])!=(c[0]-b[0],c[1]-b[1]))
        score=spread+longs-abs(turns-13)*0.7-len(set(back)&set(p[:-1]))*2
        if best is None or score>best[0]: best=(score,seed,s,p,back)
_,seed,s,p,back=best
g=[[' ']*(2*W+1) for _ in range(2*H+1)]
for a,b,c,d in s:
    for x in range(2*a,2*c+1):
        for y in range(2*b,2*d+1): g[y][x]='#'
for i,(x,y) in enumerate(p): g[2*y+1][2*x+1]=chr(97+i%26)
for x,y in back[1:]: g[2*y+1][2*x+1]='*'
print('\n'.join(''.join(q) for q in g)); print(seed,len(s))
f=lambda v:'['+', '.join('('+', '.join(f'{k}.0' for k in q)+')' for q in v)+']'
print(f'WALLS [(f32, f32, f32, f32); {len(s)}] =',f(s)); print(f'ROUTE [(f32, f32); {len(p)}] =',f(p)); print(f'LAST [(f32, f32); {len(back)}] =',f(back))
# The way through one maze, from the left opening to the right one.
prev={(0,M):None}; dq=collections.deque([(0,M)])
while dq:
    c=dq.popleft()
    for q in sorted(nb(op,c)):
        if q not in prev: prev[q]=c; dq.append(q)
q=(W-1,M); thr=[]
while q: thr.append(q); q=prev[q]
thr.reverse(); print(f'THROUGH [(f32, f32); {len(thr)}] =',f(thr))
