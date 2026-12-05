"""Process each available recording independently; each run has its own manifest."""
import argparse
import json
from datetime import datetime
from pathlib import Path
import numpy as np
from scipy import signal, fft
from graphics import ROOT, plt, save, series
from audio_preprocess import read_audio, playback
from verify_convolution import verify


def plot_ir(h, fs, dest, label):
    fig,axes=plt.subplots(2,1,figsize=(9,5.2),constrained_layout=True)
    series(axes[0],h,fs,"相对幅度")
    axes[0].set_xlabel("截取后时间 / s")
    mag=abs(fft.rfft(h))
    freq=fft.rfftfreq(len(h),1/fs)
    axes[1].plot(freq,20*np.log10(np.maximum(mag/mag.max(),1e-6)),lw=.6)
    axes[1].set(xlabel="频率 / Hz",ylabel="相对峰值 / dB",ylim=(-100,3))
    fig.suptitle(label)
    save(fig,dest)


def run(config_path, output):
    config=json.loads(config_path.read_text(encoding="utf-8-sig"))
    fs=config["fs"]
    formal=config.get("formal",False)
    folder=output if formal else output/datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True,exist_ok=formal)
    records={}
    report=dict(fs=fs,inputs=records)
    def load(key,spec):
        rec=records[key]=dict(spec=spec)
        try:
            y,rec["inspection"]=read_audio(config_path.parent,spec,fs)
            rec["status"]="ready"
            return y
        except FileNotFoundError:
            rec["status"]="missing"
        except (ValueError,OSError,EOFError,IndexError) as exc:
            rec.update(status="invalid",reason=str(exc))
        return None

    dry=load("speech",config["speech"])
    outputs={}
    if dry is not None:
        outputs["dry"]=dry
    prepared={}
    for spec in config["scenes"]:
        key=spec["id"]
        h=load(key,spec)
        if h is None:
            continue
        label=spec["label"]+" · "+spec["kind"]
        # Equal energy kernels allow a shape-oriented comparison without calibrated levels.
        if formal:
            fade=round(.015*fs)
            h[-fade:]*=.5+.5*np.cos(np.linspace(0,np.pi,fade))
        norm=float(np.linalg.norm(h))
        h=h/norm
        prepared[key]=(h,label)
        records[key]["ir_l2_before"]=norm
        if not formal:
            plot_ir(h,fs,folder/"waveform_plots"/(key+"_ir"),label)
        if dry is None:
            continue
        wet=signal.fftconvolve(dry,h,mode="full")
        outputs[key]=wet
        records[key]["output_samples"]=len(wet)
        if formal:
            from scipy.io import wavfile
            ir_dir=folder/"ir"
            ir_dir.mkdir(exist_ok=True)
            wavfile.write(ir_dir/(key+".wav"),fs,h)
            continue
        x_start=max(0,int(np.argmax(abs(dry)))-2048)
        h_start=max(0,int(np.argmax(abs(h)))-1024)
        records[key]["verification_offsets"]={"speech":x_start,"ir":h_start}
        records[key]["verification"]=verify(dry[x_start:],h[h_start:],
                                folder/"verification",key,label+" · 有限片段一致性")
        fig,axes=plt.subplots(2,1,figsize=(9,4.8),sharex=True,sharey=True,constrained_layout=True)
        series(axes[0],dry,fs,"原声")
        series(axes[1],wet,fs,"卷积输出")
        axes[1].set_xlabel("时间 / s")
        fig.suptitle(label+" · 播放增益前")
        save(fig,folder/"waveform_plots"/(key+"_output"))
    if prepared and not formal:
        fig,axes=plt.subplots(len(prepared),1,figsize=(10,1.8*len(prepared)+1),
                              sharex=True,sharey=True,squeeze=False,constrained_layout=True)
        for ax,(h,label) in zip(axes[:,0],prepared.values()):
            series(ax,h,fs,"相对幅度")
            ax.set_title(label,fontsize=11,loc="left")
        axes[-1,0].set_xlabel("相同时间标尺 / s")
        save(fig,folder/"waveform_plots"/"available_ir")
    if outputs:
        if formal and dry is not None and prepared:
            from formal_figures import analyze
            analyze(folder,config_path.parent,config,outputs,prepared,report)
        gain=min(1.,.95/max(np.max(abs(v)) for v in outputs.values()))
        report["common_playback_gain"]=gain
        audio=folder/"processed_audio"
        audio.mkdir(exist_ok=formal)
        for name,v in outputs.items():
            playback(audio/(name+".wav"),v,fs,gain)
        report["playback"]={k:dict(samples=len(v),peak_before=float(max(abs(v))),
                            peak_after_gain=float(max(abs(v)))*gain) for k,v in outputs.items()}
    (folder/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print(folder)
    for key,rec in records.items():
        print(key,rec["status"],rec.get("reason",""))
    return folder


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,default=ROOT/"config.json")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    conf=args.config.resolve()
    formal=json.loads(conf.read_text(encoding="utf-8-sig")).get("formal",False)
    run(conf,args.output or ROOT/("results/formal_convolution" if formal else "results/runs"))
