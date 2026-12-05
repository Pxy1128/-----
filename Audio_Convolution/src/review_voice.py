"""Decode the submitted take and document the fixed analysis windows."""
import hashlib
import json
import os
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy import signal
from graphics import ROOT, plt, save

def db(v):
    return 20*np.log10(np.maximum(v, 1e-12))

def rms(a):
    return np.sqrt(np.mean(a*a, axis=0))

def review():
    folder = ROOT/'results/dry_speech_review'
    folder.mkdir(parents=True, exist_ok=True)
    source = ROOT/'实践/干声.m4a'
    decoded = folder/'original_stereo.wav'
    p = subprocess.run([os.getenv('FFMPEG','ffmpeg'), '-hide_banner','-y','-i',str(source),
                        '-map','0:a:0','-c:a','pcm_f32le',str(decoded)],capture_output=True,check=True)
    fs,raw = wavfile.read(decoded)
    x = raw.astype(float)
    if fs != 48000 or x.ndim!=2 or x.shape[1]!=2:
        raise ValueError('此审查的声道及时间窗仅适用于已检查的双声道原件')
    times = np.arange(len(x))/fs
    frames = x[:len(x)//480*480].reshape(-1,480,2)
    levels = db(np.sqrt(np.mean(frames**2,axis=1)))
    centers = (np.arange(len(frames))+.5)*.01
    # Voice boundaries on this take: first/last 10 ms block above -48 dBFS.
    active = np.flatnonzero(levels[:,1]>-48)
    start,end = active[0]*.01,(active[-1]+1)*.01
    def window(a,b): return x[round(a*fs):round(b*fs)]
    pre,post = window(.25,.75),window(4.05,4.35)
    speech = window(start,end)
    stats = dict(source='实践/干声.m4a',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                 stream=[line.strip() for line in p.stderr.decode(errors='replace').splitlines() if 'Audio:' in line or 'Duration:' in line],
                 fs=fs,duration=len(x)/fs,frames=len(x),speech_s=[start,end],trim_s=[.60,len(x)/fs],
                 background_windows_s=[[.25,.75],[4.05,4.35]],channels=[])
    for c in range(2):
        bg=np.concatenate([pre[:,c],post[:,c]])
        f,psd=signal.welch(bg,fs,nperseg=8192)
        stats['channels'].append(dict(peak_dbfs=db(np.max(abs(x[:,c]))),rms_dbfs=db(rms(x[:,c])),
          full_scale=int(np.sum(abs(x[:,c])>=1)),near_scale=int(np.sum(abs(x[:,c])>=.999)),
          dc=np.mean(x[:,c]),pre_dbfs=db(rms(pre[:,c])),post_dbfs=db(rms(post[:,c])),
          speech_dbfs=db(rms(speech[:,c])),snr_db=db(rms(speech[:,c])/rms(bg)),
          background_dominant_hz=f[np.argmax(psd)],background_fraction_below_100hz=psd[f<100].sum()/psd.sum()))
    fig,axs=plt.subplots(4,1,figsize=(10,8),constrained_layout=True)
    for c in range(2):
        axs[c].plot(times,x[:,c],lw=.45)
        axs[c].set(ylabel=['左声道 / FS','右声道 / FS'][c],ylim=(-.5,.5))
    axs[2].plot(centers,levels.clip(-100),label=['左','右']);axs[2].legend(ncol=2)
    axs[2].set(ylabel='10 ms RMS / dBFS',ylim=(-100,0))
    f,t,z=signal.stft(x[:,1],fs,nperseg=1024,noverlap=768)
    im=axs[3].pcolormesh(t,f/1000,db(abs(z)),shading='auto',vmin=-90,vmax=-25,rasterized=True)
    axs[3].set(ylim=(0,10),xlabel='原录音时间 / s',ylabel='频率 / kHz')
    fig.colorbar(im,ax=axs[3],label='STFT 幅度 / dB re 1')
    for ax in axs:
        ax.set_xlim(0,len(x)/fs)
        for t in (start,end): ax.axvline(t,color='#c65c26',lw=.9,ls='--')
    fig.suptitle('干声质量检查｜双声道波形、短时能量与右声道时频图')
    save(fig,folder/'01_voice_review')
    (folder/'review.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
    if stats['channels'][1]['full_scale'] or stats['channels'][1]['snr_db']<25:
        raise ValueError('原件质量已变化，请重新审查')
    wavfile.write(ROOT/'data/dry_speech/voice.wav',fs,raw[round(.60*fs):,1].copy())
    print(json.dumps(stats,ensure_ascii=False,indent=2))

if __name__=='__main__':
    review()

