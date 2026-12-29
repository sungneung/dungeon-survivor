"""Original looping soundtrack for Dungeon Survivor. Procedural score + installed GM soundfont."""
import ctypes as C, ctypes.util, math, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
SR=32000; BPM=105; B=60/BPM; BARS=16; DUR=B*4*BARS; N=round(SR*DUR)
lib=C.CDLL(ctypes.util.find_library('fluidsynth'))
def fn(n,restype,argtypes):
    f=getattr(lib,n);f.restype=restype;f.argtypes=argtypes;return f
new_settings=fn('new_fluid_settings',C.c_void_p,[])
setting_num=fn('fluid_settings_setnum',C.c_int,[C.c_void_p,C.c_char_p,C.c_double])
setting_int=fn('fluid_settings_setint',C.c_int,[C.c_void_p,C.c_char_p,C.c_int])
new_synth=fn('new_fluid_synth',C.c_void_p,[C.c_void_p])
sfload=fn('fluid_synth_sfload',C.c_int,[C.c_void_p,C.c_char_p,C.c_int])
prog=fn('fluid_synth_program_select',C.c_int,[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int])
note_on=fn('fluid_synth_noteon',C.c_int,[C.c_void_p,C.c_int,C.c_int,C.c_int])
note_off=fn('fluid_synth_noteoff',C.c_int,[C.c_void_p,C.c_int,C.c_int])
cc=fn('fluid_synth_cc',C.c_int,[C.c_void_p,C.c_int,C.c_int,C.c_int])
write=fn('fluid_synth_write_float',C.c_int,[C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_int])
settings=new_settings();setting_num(settings,b'synth.sample-rate',SR);setting_num(settings,b'synth.gain',.65)
setting_int(settings,b'synth.reverb.active',1);setting_int(settings,b'synth.chorus.active',0)
synth=new_synth(settings);sid=sfload(synth,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1);assert sid>=0
# 0: warm strings, 1: lute-like nylon guitar, 2: bass cello, 3: returning flute motif, 4: French horn, 5: dulcimer, 9: drums.
for ch,program,bank,volume,pan,reverb in [(0,48,0,82,52,45),(1,24,0,78,42,35),(2,42,0,80,66,27),(3,73,0,68,75,64),(4,60,0,60,55,42),(5,15,0,52,83,44),(9,0,128,80,64,22)]:
    assert prog(synth,ch,sid,bank,program)>=0
    cc(synth,ch,7,volume);cc(synth,ch,10,pan);cc(synth,ch,91,reverb)
# Original chord sequence and melody, interval and rhythmic variations designed for a seamless loop.
# Dm(add9), Bbmaj7, Gm(add9), Asus, Dm, F/A, C(add9), A7, Gm, Dm/F, Bb, A, Dm, C, Bb, A7.
harmony=[
(38,[53,57,62,64]),(34,[53,57,58,62]),(43,[55,58,62,69]),(45,[52,57,62,64]),
(38,[53,57,62,64]),(45,[53,60,65,69]),(36,[55,60,62,64]),(45,[55,61,64,69]),
(43,[55,58,62,67]),(41,[53,57,62,65]),(34,[53,58,62,65]),(45,[52,57,61,67]),
(38,[53,57,62,64]),(36,[52,55,60,62]),(34,[53,58,62,65]),(45,[52,55,61,64])]
melodies={
0:[(.75,69,.7),(1.75,65,.5),(2.5,67,.7),(3.5,64,.35)],
1:[(.25,65,1.10),(1.75,62,.6),(2.75,60,.75)],
2:[(.5,67,.65),(1.5,70,.7),(2.5,69,.7),(3.5,67,.35)],
3:[(.5,64,.8),(1.75,62,.6),(2.75,61,.8)],
4:[(.5,69,.7),(1.5,74,.6),(2.5,72,.5),(3.25,69,.55)],
5:[(.25,72,.75),(1.25,69,.8),(2.75,65,.9)],
6:[(.25,67,.65),(1.25,64,.7),(2.25,62,.65),(3.2,60,.55)],
7:[(.5,61,.6),(1.5,64,.65),(2.5,67,1.1)],
8:[(.5,70,.90),(1.75,74,.65),(2.75,72,.8)],
9:[(.5,69,.6),(1.5,65,.65),(2.5,62,.8),(3.5,64,.3)],
10:[(.5,65,.75),(1.5,70,.7),(2.5,69,.8)],
11:[(.25,67,.75),(1.5,64,.75),(2.75,61,.8)],
12:[(.5,74,1.0),(1.75,72,.6),(2.5,69,.75),(3.5,65,.3)],
13:[(.25,67,.75),(1.3,64,.8),(2.6,60,.8)],
14:[(.25,65,.9),(1.5,62,.8),(2.75,58,.85)],
15:[(.5,61,.7),(1.5,64,.7),(2.5,67,.65),(3.25,64,.6)]}
events=[]
def n(ch,beat,key,length,vel):
    a=round(beat*B*SR);b=round((beat+length)*B*SR)
    events.extend([(a,1,ch,key,vel),(b,0,ch,key,0)])
# Render two consecutive loops; capture the second so reverb and instrumental tails cross the seam.
for rep in range(2):
 for i,(root,notes) in enumerate(harmony):
    k=(rep*BARS+i)*4
    for u,key in enumerate(notes[:3]):
        n(0,k+.06*u,key,3.7-.06*u,36+(i%4)*2)
    n(2,k,root,1.62,64);n(2,k+2,root+12 if i%4==2 else root+7,1.45,54)
    pattern=[0,2,1,3,0,1,2,3] if i%4 in (0,2) else [0,1,2,1,0,3,1,2]
    for j,ind in enumerate(pattern):n(1,k+j*.5,notes[ind]+(12 if j in (3,7) else 0),.36,55+(j%4==0)*5+(i%3))
    # Airy flute lets the bass and picked strings remain foreground.
    for j,key,d in melodies[i]:n(3,k+j,key,d,56+(i>=8)*6)
    if i in (3,7,8,11,12,15):
        n(4,k+.13,notes[1]-12,2.65,47);n(4,k+2.85,notes[2]-12,.8,42)
    if i>=8 and i!=15:
        n(5,k+1.5,notes[3]+12,.32,32);n(5,k+3.5,notes[1]+12,.4,31)
    # Restrained war drum and wood rim pulse, no modern dance beat.
    n(9,k,41,.22,53);n(9,k+2,45,.23,48);n(9,k+3.5,37,.12,33)
    if i%4==3:n(9,k+3,43,.18,44);n(9,k+3.75,41,.16,37)
events.sort(key=lambda a:(a[0],a[1]))
out=np.zeros((N*2+64,2),np.float32);cursor=0
for at,typ,ch,key,vel in events:
    at=min(at,N*2)
    if at>cursor:
        q=out[cursor:at];ptr=q.ctypes.data
        write(synth,at-cursor,ptr,0,2,ptr,1,2)
        cursor=at
    if typ:note_on(synth,ch,key,vel)
    else:note_off(synth,ch,key)
if cursor<N*2:
 q=out[cursor:N*2];ptr=q.ctypes.data;write(synth,N*2-cursor,ptr,0,2,ptr,1,2)
# Mono mix for mobile speakers; gentle highpass, gain staging and 15 ms seam crossfade.
x=out[N:N*2].mean(1);x=sosfilt(butter(2,42,btype='highpass',fs=SR,output='sos'),x)
fade=round(.018*SR);x[:fade]=x[:fade]*np.linspace(0,1,fade)+x[-fade:]*np.linspace(1,0,fade)
x[-1]=x[0];x=np.tanh(x*1.25);x=x/max(1e-6,np.max(np.abs(x)))*.78
p=Path(__file__).parent/'dungeon-pulse.wav'
with wave.open(str(p),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((x*32767).astype('<i2').tobytes())
print('Original 16-bar loop:',DUR,'seconds, rms:',float(np.sqrt(np.mean(x*x))))
