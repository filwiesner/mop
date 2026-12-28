# Someone who hums with their mouth closed. voices.py says what.
# A hum is a buzz from the throat that only gets out through the nose, so nearly all of it is low, there's a hole
# around 1000 Hz, and little bumps above. What makes it a person is that nothing in it is quite steady.
import numpy as np
SR=48000; BEAT=.6; HOP=240
def smooth(n,hz,r):
    # Slow random movement, about -1 to 1.
    k=max(2,int(n/SR*hz*2)+3); return np.interp(np.arange(n)/n*(k-3),np.arange(k),r.standard_normal(k)) if hz<8 else np.interp(np.arange(n),np.linspace(0,n,k),r.standard_normal(k))
def nose(f,size):
    # What throat and nose do to a tone, as a complex number.
    f=f/size; s=1j*f; h=np.ones_like(s)
    for c,b,g in((270,170,1),(1250,240,1),(2150,300,1),(3000,400,1)): h=h*(c*c)/(c*c-f*f+1j*b*f)
    c,b=960,320; h=h*(c*c-f*f+1j*b*f)/(c*c)
    return h
def voice(events,total,size,seed,sloppy,breath):
    r=np.random.default_rng(seed); n=int(total*SR); t=np.arange(n)/SR
    ev=[]
    for e in events:
        at=e[0]*BEAT+r.normal(0,.012+.012*sloppy); ev.append([max(at,.02),e[1],e[2]*BEAT,e[3],e[4] if len(e)>4 else 0.0])
    amp=np.zeros(n); mid=np.full(n,ev[0][1],float); air=np.zeros(n)
    for i,(at,m,d,v,slide) in enumerate(ev):
        joined=i>0 and at-(ev[i-1][0]+ev[i-1][2])<.07
        nxt=ev[i+1] if i+1<len(ev) else None
        tied=nxt is not None and nxt[0]-(at+d)<.07
        end=nxt[0] if tied else at+d
        a=int(at*SR); z=min(n,int((end+.35)*SR)); u=t[a:z]-at; L=end-at
        # From one note to the next the pitch slides, and a little too far.
        g=1/(1+np.exp(-(u-.012)/.016)) if joined else np.ones_like(u)
        prev=ev[i-1][1] if joined else m
        p=prev+(m-prev)*g
        if joined: p+=np.sign(m-prev)*.22*np.exp(-((u-.10)/.05)**2)
        else: p+=-(1.3+.5*sloppy)*np.exp(-u/.055)
        if slide: p+=-slide*(1-np.clip(u/(L*.75),0,1)**1.6)
        if not tied: p-=.9*np.clip((u-(L-.10))/.35,0,1)
        if L>.55: p+=.20*np.clip((u-.32)/.35,0,1)*np.sin(2*np.pi*(5.0+.3*r.normal())*u+r.uniform(0,6))
        mid[a:]=p[-1]; mid[a:z]=p
        # It swells and sinks. Between joined notes the throat only closes halfway.
        rise=.045 if joined else .085
        e=np.clip(u/rise,0,1); e=e*e*(3-2*e)
        e=e*(1-.30*np.clip(u/max(L,.01),0,1)**1.3)
        rel=.05 if tied else .17
        q=np.clip((u-(L-(.045 if tied else .06)))/rel,0,1); e=e*(1-q*q*(3-2*q))
        amp[a:z]=np.maximum(amp[a:z],e*v)
        if tied: amp[max(0,int(end*SR)-2400):int(end*SR)+2400]=np.maximum(amp[max(0,int(end*SR)-2400):int(end*SR)+2400],.38*v)
        if not joined:
            # The h of hm: air through the nose just before the voice.
            w=np.exp(-((t-(at-.015))/.045)**2); air=np.maximum(air,w*v)
    k=np.hanning(1200); amp=np.convolve(amp,k/k.sum(),'same')
    mid=mid+.13*(1+.6*sloppy)*smooth(n,2.2,r)+.05*smooth(n,14,r)+.035*smooth(n,60,r)
    amp=amp*(1+.07*smooth(n,3.5,r)+.045*smooth(n,45,r))
    f0=440*2**((mid-69)/12); ph=2*np.pi*np.cumsum(f0)/SR
    out=np.zeros(n); grid=np.arange(0,n,HOP); fg=f0[grid]; ag=np.clip(amp[grid],0,1)
    for h in range(1,33):
        f=h*fg
        if f.min()>5200: break
        # Louder is brighter, like in any throat.
        tilt=h**-(1.05-.35*ag); H=nose(f,size)*tilt*(f<5200)
        # The upper tones waver by themselves.
        wob=1+(.05+.012*min(h,10))*smooth(len(grid)*HOP,6,r)[::HOP][:len(grid)]
        out+=np.interp(np.arange(n),grid,H.real*wob)*np.cos(ph)-np.interp(np.arange(n),grid,H.imag*wob)*np.sin(ph) if h==1 else np.interp(np.arange(n),grid,H.real*wob)*np.cos(h*ph)-np.interp(np.arange(n),grid,H.imag*wob)*np.sin(h*ph)
    out*=amp
    # Breath goes through the same nose, and comes in puffs with every buzz.
    N=np.fft.rfft(r.standard_normal(n)); F=np.fft.rfftfreq(n,1/SR)
    shape=np.abs(nose(np.maximum(F,1),size)); shape=(shape+.10)*np.clip(F/300,0,1)*np.exp(-F/3800)
    nz=np.fft.irfft(N*shape,n); nz/=np.std(nz)
    out/=np.sqrt(np.mean(out[amp>.2]**2))
    return out+nz*breath*(amp*(.6+.4*np.cos(ph))+1.7*air)
def room(x,pan,r):
    # A small room, both sides a little different.
    L=[]
    for side in(-1,1):
        n=int(.42*SR); ir=r.standard_normal(n)*np.exp(-np.arange(n)/SR/.085); ir[:int(.011*SR)]=0
        S=np.fft.rfft(ir); F=np.fft.rfftfreq(n,1/SR); ir=np.fft.irfft(S*np.exp(-F/2600)*np.clip(F/180,0,1),n); ir/=np.sqrt(np.sum(ir**2))
        for d,g in((.0071,.22),(.0113,.17),(.0167,.13)): ir[int((d+.0009*side)*SR)]+=g
        m=len(x)+n; wet=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(ir,m),m)[:len(x)]
        L.append(x*np.sqrt(.5*(1+side*pan))+.17*wet)
    return np.stack(L,1)
