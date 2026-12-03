"""Read PCM or float WAV; select one channel explicitly, work in float64."""
from math import gcd
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile


def read_audio(base, spec, fs):
    path = Path(base)/spec["file"]
    rate, data = wavfile.read(path)
    channels = 1 if data.ndim == 1 else data.shape[1]
    channel = spec.get("channel", 0)
    if not 0 <= channel < channels:
        raise ValueError(f"声道索引 {channel} 超出范围，共 {channels} 声道")
    raw = data if data.ndim == 1 else data[:, channel]
    if not len(raw):
        raise ValueError("空 WAV")
    y = raw.astype(np.float64)
    rail = abs(y) >= 1
    if raw.dtype.kind in "iu":
        info = np.iinfo(raw.dtype)
        midpoint = (int(info.max)+1) if raw.dtype.kind == "i" else (int(info.max)+1)//2
        if raw.dtype.kind == "u":
            y -= midpoint
        y /= midpoint
        rail = (raw == info.min) | (raw == info.max)
    if not np.all(np.isfinite(y)):
        raise ValueError("音频包含无效样点")
    meta = dict(file=spec["file"], rate=rate, channels=channels, selected_channel=channel,
                duration_s=len(y)/rate, peak=float(max(abs(y))),
                near_rail_samples=int(np.sum(abs(y)>=.999)),
                digital_rail_samples=int(np.sum(rail)), dtype=str(raw.dtype))
    # Estimate baseline only from an explicitly configured quiet pre-roll.
    noise_s = spec.get("noise_s", 0)
    if not 0 <= noise_s < len(y)/rate:
        raise ValueError("噪声窗口须在有效录音内部")
    quiet = y[:round(noise_s*rate)]
    offset = float(np.mean(quiet)) if len(quiet) else 0.
    if spec.get("dc_mean",False) and not len(quiet):
        offset = float(np.mean(y))
    y -= offset
    noise = float(np.sqrt(np.mean((quiet-offset)**2))) if len(quiet) else None
    meta.update(dc_removed=offset, preroll_rms=noise)
    start = 0 if spec.get("start_s") is None else round(spec["start_s"]*rate)
    end = len(y) if spec.get("end_s") is None else round(spec["end_s"]*rate)
    if not 0 <= start < end <= len(y):
        raise ValueError("截取时间超出文件或为空")
    if spec.get("align") and spec.get("start_s") is None:
        threshold = max(5*(noise or 0), .015*np.max(abs(y[:end])))
        hits = np.flatnonzero(abs(y[:end])>threshold)
        if not len(hits):
            raise ValueError("找不到可信起点，请复核前导底噪并指定 start_s")
        start = max(0,int(hits[0])-round(.002*rate))
    y = y[start:end]
    if rate != fs:
        g = gcd(rate,fs)
        y = signal.resample_poly(y,fs//g,rate//g)
    if not np.any(y):
        raise ValueError("截取后为静音")
    meta.update(start_s=start/rate,end_s=end/rate,fs=fs,samples=len(y))
    return y, meta


def playback(path, x, fs, gain):
    samples = x*gain
    if not np.isfinite(samples).all() or np.max(abs(samples))>1:
        raise ValueError("导出增益导致越界")
    wavfile.write(path,fs,np.rint(samples*32767).astype(np.int16))
