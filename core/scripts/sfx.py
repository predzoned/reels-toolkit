"""Synthesized sound effects. Usage: uv run python core/scripts/sfx.py <out_dir>
Classic set: whoosh, pop, ding, click, riser, scribble.
Modern set (softer and shorter, the kind a clean, minimal edit uses): swish, tick, blip, hit, shutter, swell.
The reel plays swish, blip and tick wherever a scene asks for whoosh, pop or click (sound.tsx).
All made from scratch here, so they are free to use on every platform."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)
SR=44100; rng=np.random.default_rng(3)
def bp(x,lo,hi): return sosfilt(butter(2,[lo/(SR/2),hi/(SR/2)],'band',output='sos'),x)
def save(name,x):
    x=x/np.abs(x).max()*0.8; wavfile.write(f'{OUT}/{name}.wav',SR,(np.stack([x,x],1)*32767).astype(np.int16))
# whoosh: noise with moving bandpass, swell
n=int(0.55*SR); t=np.arange(n)/SR; noise=rng.standard_normal(n); out=np.zeros(n)
for i in range(0,n,512):
    c=600+3500*(i/n); seg=bp(noise[max(0,i-2048):i+512],c*0.6,min(c*1.6,20000))[-512:] if i>0 else np.zeros(512)
    out[i:i+512]=seg[:len(out[i:i+512])]
env=np.sin(np.pi*np.clip(t/0.55,0,1))**2; save('whoosh',out*env)
# pop: quick pitch-down sine
n=int(0.12*SR); t=np.arange(n)/SR; f=900*np.exp(-t/0.03)+300
save('pop',np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.035))
# ding: bell
n=int(1.2*SR); t=np.arange(n)/SR
save('ding',(np.sin(2*np.pi*1318*t)+0.5*np.sin(2*np.pi*2637*t)*np.exp(-t/0.2)+0.3*np.sin(2*np.pi*3951*t)*np.exp(-t/0.1))*np.exp(-t/0.45)*np.minimum(t/0.002,1))
# A seventh sound was made here once. It is gone, but the random numbers it used are still drawn, so every sound
# after this line comes out exactly as before.
rng.uniform(size=18); rng.standard_normal(int(0.35*SR))
# click (soft UI tap)
n=int(0.05*SR); t=np.arange(n)/SR
save('click',bp(rng.standard_normal(n),1500,6000)*np.exp(-t/0.006)+0.5*np.sin(2*np.pi*1800*t)*np.exp(-t/0.01))
# riser: rising filtered noise + tone, 1.2s
n=int(1.2*SR); t=np.arange(n)/SR; f=200+1200*(t/1.2)**2
r=np.sin(2*np.pi*np.cumsum(f)/SR)*0.4+bp(rng.standard_normal(n),2000,9000)*0.6*(t/1.2)
save('riser',r*(t/1.2)**1.5)
# pen scribble: filtered noise bursts
n=int(0.9*SR); t=np.arange(n)/SR
am=(0.5+0.5*np.sin(2*np.pi*7*t))**2
save('scribble',bp(rng.standard_normal(n),2500,7000)*am*np.minimum(t/0.05,1)*np.clip((0.9-t)/0.1,0,1))
# ---------- modern set ----------
def lowpass(x,f): return sosfilt(butter(2,f/(SR/2),'low',output='sos'),x)
def highpass(x,f): return sosfilt(butter(2,f/(SR/2),'high',output='sos'),x)
# swish: a soft, airy whoosh. Bands of noise that peak one after another, low to high, so it glides without steps
n=int(0.5*SR); t=np.arange(n)/SR; noise=rng.standard_normal(n); out=np.zeros(n)
for k,c in enumerate((700,1100,1700,2600,4000,6000,9000)):
    out+=bp(noise,c*0.75,min(c*1.35,19000))*np.exp(-((t-(0.13+0.03*k))/0.085)**2)*(700/c)**0.9  # wider bands carry more noise: turn them down, or it hisses
save('swish',highpass(out,500)*np.sin(np.pi*np.clip(t/0.5,0,1))**1.5)
# tick: a crisp, tiny UI tick (a tag or a number arriving)
n=int(0.04*SR); t=np.arange(n)/SR
save('tick',np.sin(2*np.pi*3400*t)*np.exp(-t/0.004)+0.6*bp(rng.standard_normal(n),4000,11000)*np.exp(-t/0.0025))
# blip: a small rising bubble, the friendlier cousin of pop
n=int(0.11*SR); t=np.arange(n)/SR; f=520+420*(1-np.exp(-t/0.02))
save('blip',np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(t/0.002,1)*np.exp(-t/0.03))
# hit: a deep, soft hit for the start of a new part. The low note carries on good speakers, and the knock and
# the warmth above it are what a phone speaker plays
n=int(0.7*SR); t=np.arange(n)/SR; f=42+60*np.exp(-t/0.03)
low=np.tanh(3.0*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.2))*0.42
f2=120+200*np.exp(-t/0.025)
body=np.sin(2*np.pi*np.cumsum(f2)/SR)*np.exp(-t/0.075)*1.15
knock=lowpass(rng.standard_normal(n),1600)*np.exp(-t/0.010)*0.55
save('hit',(low+body+knock)*np.minimum(t/0.002,1))
# shutter: a camera shutter, two small mechanical clicks
n=int(0.16*SR); t=np.arange(n)/SR; sh=np.zeros(n)
for off,g in ((0.0,0.8),(0.062,1.0)):
    i=int(off*SR); tt_=t[:n-i]
    sh[i:]+=g*(bp(rng.standard_normal(n-i),1500,7500)*np.exp(-tt_/0.007)+0.5*np.sin(2*np.pi*430*tt_)*np.exp(-tt_/0.012))
save('shutter',sh)
# swell: a short low swell with air on top that rises into a cut (softer and shorter than riser)
n=int(0.8*SR); t=np.arange(n)/SR; f=52+34*(t/0.8)**2
sw=np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/SR))*0.4+np.sin(2*np.pi*np.cumsum(4*f)/SR)*0.3+highpass(rng.standard_normal(n),3000)*0.45*(t/0.8)**2
save('swell',sw*(t/0.8)**2.2*np.clip((0.8-t)/0.015,0,1))
print('ok')
