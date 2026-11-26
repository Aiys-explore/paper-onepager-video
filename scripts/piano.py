from pathlib import Path
import os, wave
import numpy as np

def render_piano(out: Path, soundfont: Path):
    import ctypes as ct
    from ctypes import c_void_p,c_char_p,c_int,c_double
    from math import pi
    # Render an original eight-bar phrase with a sampled acoustic grand.
    fs=48000; dur=15; count=fs*dur
    fluid=ct.CDLL('libfluidsynth.so.3')
    def bind(n,r,*args):
        f=getattr(fluid,n);f.restype=r;f.argtypes=args;return f
    settings=bind('new_fluid_settings',c_void_p)()
    setnum=bind('fluid_settings_setnum',c_int,c_void_p,c_char_p,c_double)
    setint=bind('fluid_settings_setint',c_int,c_void_p,c_char_p,c_int)
    setnum(settings,b'synth.sample-rate',fs);setnum(settings,b'synth.gain',.70)
    setint(settings,b'synth.reverb.active',0);setint(settings,b'synth.chorus.active',0)
    synth=bind('new_fluid_synth',c_void_p,c_void_p)(settings)
    sf=bind('fluid_synth_sfload',c_int,c_void_p,c_char_p,c_int)(synth,os.fsencode(soundfont),1)
    assert sf>=0
    assert bind('fluid_synth_program_select',c_int,c_void_p,c_int,c_int,c_int,c_int)(synth,0,sf,0,0)==0
    noteon=bind('fluid_synth_noteon',c_int,c_void_p,c_int,c_int,c_int)
    noteoff=bind('fluid_synth_noteoff',c_int,c_void_p,c_int,c_int)
    write=bind('fluid_synth_write_float',c_int,c_void_p,c_int,c_void_p,c_int,c_int,c_void_p,c_int,c_int)
    beats=fs*60//128; assert beats*32==count
    patterns=[
     (48,55,64, [72,76,79,83,79,76,74,76]),
     (45,52,60, [72,76,81,79,76,72,71,72]),
     (41,48,57, [69,72,77,76,72,69,67,69]),
     (43,50,59, [71,74,79,81,79,74,72,71]),
     (40,48,55, [72,76,79,84,83,79,76,74]),
     (50,57,60, [74,77,81,84,81,77,76,74]),
     (41,48,57, [72,77,81,79,77,72,69,72]),
     (43,50,59, [74,79,77,74,71,74,76,71]),
    ]
    events={}
    def sched(time,n,vel,length):
        for t,v in [(time,vel),(time+length,0)]:
            k=round(t*beats)
            assert k<count
            events.setdefault(k,[]).append((n,v))
    for bar,(bass,fifth,third,melody) in enumerate(patterns):
        t=bar*4
        sched(t,bass,69,.92);sched(t+1,fifth,54,.68);sched(t+1.5,third,51,.43)
        sched(t+2,bass+12,62,.87);sched(t+3,fifth,52,.55);sched(t+3.5,third,47,.39)
        for i,pitch in enumerate(melody):sched(t+i*.5,pitch,78-(i%2)*11-(i%4==2)*3,.39)
    def play_cycle():
        buf=np.empty((count,2),dtype=np.float32); at=0
        def render(k):
            return write(synth,k-at,buf.ctypes.data,at*2,2,buf.ctypes.data,at*2+1,2)
        for k,notes in sorted(events.items()):
            if k>at:assert render(k)==0
            at=k
            for n,v in notes:
                (noteon(synth,0,n,v) if v else noteoff(synth,0,n))
        assert render(count)==0
        return buf
    play_cycle();play_cycle()
    samples=play_cycle()
    assert np.max(np.abs(samples))<2
    # The pre-roll carries tails into the first downbeat, with no pause at the seam.
    samples*=.47/np.max(np.abs(samples))
    seam=np.max(np.abs(samples[-1]-samples[0]));assert seam<.05,seam
    with wave.open(str(out),'wb') as wav:
        wav.setparams((2,2,fs,0,'NONE','not compressed'))
        wav.writeframes((samples*32767).astype('<i2').tobytes())
    print('piano 128 BPM, 8 bars, seam delta',float(seam),flush=True)
