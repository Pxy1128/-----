"""Measurements and teaching figures for the field-recording configuration."""
import json
import os
import subprocess
import numpy as np
from scipy import signal, fft
from scipy.io import wavfile
from graphics import plt, save
from review_voice import db, rms


def analyze(folder, base, config, outputs, prepared, report):
    fs=config['fs']
    x=outputs['dry']
    d=round(.156*fs)
    ideal=np.zeros(len(x)+d)
    ideal[:len(x)]=x
    ideal[d:]+=.244*x
    outputs['ideal']=ideal
    labels={'dry':'原声','ideal':'理想双路径',**{s['id']:s['label'] for s in config['scenes']}}
    keys=['dry',*prepared]
    colors=dict(dry='#333333',wall='#a94a13',corridor='#23795b',elevator='#245bb0',classroom='#984294')
    te=config['speech_end_s']
    figs=folder/'figures'
    def wave(ax,y):
        ax.plot(np.arange(len(y))/fs,y,lw=.52)
    def stack(keys,title,name):
        fig,axs=plt.subplots(len(keys),1,sharex=True,sharey=True,figsize=(10,1.35*len(keys)+.8),constrained_layout=True)
        for ax,key in zip(axs,keys):
            wave(ax,outputs[key]);ax.axvline(te,ls='--',lw=.8,color='#bd6226');ax.set_ylabel(labels[key])
        axs[-1].set_xlabel('时间 / s');fig.suptitle(title+'｜幅度为统一播放增益前的 FS')
        save(fig,figs/name)
    stack(keys,'同一语句经过四个空间','04_outputs')
    if 'wall' in outputs:
        stack(['dry','ideal','wall'],'单墙对照：原声、延迟副本与实测响应','08_wall_AB')
    fig,axs=plt.subplots(len(prepared),1,sharex=True,sharey=True,figsize=(10,6),constrained_layout=True,squeeze=False)
    for ax,(key,(h,_)) in zip(axs[:,0],prepared.items()):
        wave(ax,h);ax.set_ylabel(labels[key])
    axs[-1,0].set_xlabel('距核起点 / s（首达前保留 2 ms）')
    fig.suptitle('四个空间的单拍响应｜单位二范数，共用时间与幅度坐标')
    save(fig,figs/'03_ir')
    if 'wall' in prepared:
        wall=next(s for s in config['scenes'] if s['id']=='wall')
        _,clip=wavfile.read(base/wall['file'])
        m=json.loads((base/'results/field_claps/measurements.json').read_text(encoding='utf8'))
        m=next(s for s in m if s['scene']==wall['label'])
        buf=subprocess.check_output([os.getenv('FFMPEG','ffmpeg'),'-v','error','-i',str(base/m['source']),'-map','0:a:0','-f','f32le','-c:a','pcm_f32le','-'])
        whole=np.frombuffer(buf,dtype='<f4').reshape(-1,2)[:,wall['channel']]
        fig,axs=plt.subplots(2,1,figsize=(10,4.6),constrained_layout=True)
        wave(axs[0],whole);c=m['clips'][wall['clap']-1]
        axs[0].axvspan(c['start_s'],c['end_s'],color='#d8893a',alpha=.24,label='选取第 1 拍');axs[0].legend()
        axs[0].set(xlabel='完整 M4A 的时间 / s',ylabel='录音幅度 / FS')
        wave(axs[1],clip[:,wall['channel']]);axs[1].axvspan(wall['start_s'],wall['end_s'],alpha=.24,color='#d8893a',label='用于卷积的区间')
        axs[1].set(xlabel='第 1 拍独立 WAV 的时间 / s',ylabel='录音幅度 / FS');axs[1].legend()
        fig.suptitle('从三次拍手中取一次｜室外单面墙')
        save(fig,figs/'02_single_clap')
    fig,axs=plt.subplots(3,1,figsize=(10,8),constrained_layout=True)
    pause=config['pause_s']
    for key in keys:
        y=outputs[key]
        for ax,(lo,hi) in zip(axs,[(te-.12,te+.55),(pause[0]-.06,pause[1]+.06),(te-.12,te+.85)]):
            s,e=round(lo*fs),min(len(y),round(hi*fs))
            if ax==axs[2]:
                b=y[s:e][:((e-s)//480)*480].reshape(-1,480)
                ax.plot(s/fs+(np.arange(len(b))+.5)*.01,db(np.sqrt(np.mean(b*b,axis=1))),label=labels[key],color=colors[key])
            else: ax.plot(np.arange(s,e)/fs,y[s:e],lw=.65,alpha=.78,label=labels[key],color=colors[key])
    axs[0].set(ylabel='句尾幅度 / FS',xlim=(te-.12,te+.55))
    axs[1].set(ylabel='停顿幅度 / FS',xlim=(pause[0]-.06,pause[1]+.06))
    axs[1].axvspan(*pause,color='grey',alpha=.13)
    axs[2].set(ylabel='10 ms RMS / dB re 1 FS',xlabel='输入时间轴 / s',ylim=(-90,3))
    for ax in [axs[0],axs[2]]: ax.axvline(te,ls='--',lw=1,color='black')
    axs[0].legend(ncol=5,fontsize=9);fig.suptitle('同一末字与句内停顿｜统一幅度，虚线为干声末端')
    save(fig,figs/'05_tail')
    report['metrics']={}
    nfft=fft.next_fast_len(max(map(len,outputs.values())))
    f=fft.rfftfreq(nfft,1/fs)
    def spectrum(y): return fft.rfft(y,nfft)
    bands=[(100,500),(500,2000),(2000,6000)]
    def band_gain(y):
        X,Y=spectrum(x),spectrum(y)
        return [float(db(np.linalg.norm(Y[(f>=a)&(f<b)])/np.linalg.norm(X[(f>=a)&(f<b)]))) for a,b in bands]
    fig,axs=plt.subplots(3,1,figsize=(10,8),constrained_layout=True)
    def plot_spectrum(ax,y,key,color=None):
        hz,p=signal.welch(y,fs,nperseg=2048,noverlap=1024)
        ax.plot(hz/1000,10*np.log10(np.maximum(p,1e-16)),lw=.9,label=labels[key],color=colors[key])
    plot_spectrum(axs[0],x,'dry')
    # Welch uses a common record length to avoid duration dilution across outputs.
    for key in keys:
        y=outputs[key]
        padded=np.pad(y,(0,max(len(outputs[k]) for k in keys)-len(y)))
        plot_spectrum(axs[2],padded,key)
    for k,(h,_) in prepared.items():
        H=spectrum(h);centers=np.geomspace(45,20000,150)
        vals=[db(rms(abs(H[(f>=v/1.0443)&(f<v*1.0443)]))) for v in centers]
        axs[1].semilogx(centers/1000,vals,label=labels[k],lw=1.2,color=colors[k])
    for ax in axs:
        ax.legend(ncol=5,fontsize=9);ax.set_xlabel('频率 / kHz')
    for ax in [axs[0],axs[2]]: ax.set(xlim=(0,10),ylim=(-130,-15),ylabel='PSD / dB (FS²/Hz)')
    axs[1].set(ylabel='核幅度 / dB re 1',xlim=(.045,20))
    fig.suptitle('干声频谱、单拍核幅频响应与输出频谱｜核曲线按约 1/8 倍频程平滑')
    save(fig,figs/'06_spectra')
    fig,ax=plt.subplots(figsize=(9,4),constrained_layout=True)
    x0=round(.42*fs); xs=x[x0:x0+4096]
    for key,y in outputs.items():
        levels=[float(db(rms(y[round((te+a)*fs):round((te+b)*fs)]))) for a,b in [(0,.1),(.1,.2),(.2,.4)]]
        levels.append(float(db(rms(y[round(pause[0]*fs):round(pause[1]*fs)]))))
        metrics=report['metrics'][key]=dict(window_rms_db=levels,band_gain_db=band_gain(y))
        metrics['late_relative_to_speech_db']=levels[2]-float(db(rms(y[round(.29*fs):round(te*fs)])))
        if key not in prepared: continue
        h=prepared[key][0];direct=signal.convolve(xs,h,method='direct')
        P=fft.next_fast_len(len(direct));back=fft.irfft(fft.rfft(xs,P)*fft.rfft(h,P),P)[:len(direct)]
        delta=direct-back;err=float(max(abs(delta)))
        assert len(y)==len(x)+len(h)-1 and err<1e-10
        report['inputs'][key]['verification']=dict(speech_start=x0,N=len(xs),M=len(h),length=len(direct),P=P,max_abs_error=err,passed=True)
        metrics['kernel_energy_after_150ms']=float(np.sum(h[round(.152*fs):]**2))
        ax.plot(np.arange(len(delta))/fs,delta,lw=.55,label=labels[key],color=colors[key])
    ax.legend();ax.set(xlabel='验证片段输出时间 / s',ylabel='直接卷积 − FFT 卷积 / FS',title='真实语音 4096 点 × 各完整实测核｜逐点误差')
    save(fig,figs/'07_verification')
    report.update(speech_end_s=te,pause_s=pause,tail_windows_ms=[[0,100],[100,200],[200,400]],bands_hz=bands,
                  ideal=dict(delay_samples=d,delay_ms=156,coefficient=.244),fade_end_ms=15)

