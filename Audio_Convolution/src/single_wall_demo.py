"""Two reproducible single-wall experiments. All sounds are synthesized."""
import argparse
import json
import numpy as np
from scipy import signal
from scipy.io import wavfile
from graphics import ROOT, plt, save, series, BLUE, ORANGE, TEAL


def synthetic_input(fs):
    x = np.zeros(round(fs * 1.35))
    for start, freq in [(0.08, 310), (0.44, 420), (0.83, 350)]:
        t = np.arange(round(.14 * fs)) / fs
        tone = np.sin(2*np.pi*freq*t) + .28*np.sin(4*np.pi*freq*t)
        i = round(start * fs)
        x[i:i+len(t)] = .36 * np.hanning(len(t)) * tone
    return x


def wall_ir(fs, tau, a):
    delay = round(fs * tau)
    h = np.zeros(delay + 1)
    h[0] = 1
    h[delay] += a
    return delay, h


def simulate(x, fs, tau, a, folder, title):
    folder.mkdir(parents=True, exist_ok=True)
    delay, h = wall_ir(fs, tau, a)
    direct = np.pad(x, (0, delay))
    reflected = np.pad(a * x, (delay, 0))
    summed = direct + reflected
    convolved = signal.convolve(x, h, method="direct", mode="full")
    error = summed - convolved
    gain = min(1., .95 / max(np.max(abs(v)) for v in (x, reflected, summed, convolved)))
    for name, v in (("input", x), ("reflection", reflected), ("output", summed),
                    ("output_convolution", convolved)):
        wavfile.write(folder / (name+".wav"), fs, np.rint(v*gain*32767).astype(np.int16))
    fig, axes = plt.subplots(3, 1, figsize=(9, 5.8), sharex=True, constrained_layout=True)
    fig.suptitle(title + "  ·  合成短音演示")
    for ax, v, label, color in zip(axes, (direct, reflected, summed),
            ("直达分量", "反射分量", "合成输出"), (BLUE, ORANGE, TEAL)):
        series(ax, v, fs, label, color)
        ax.set_ylim(-max(abs(summed).max(), abs(x).max())*1.15, max(abs(summed).max(), abs(x).max())*1.15)
    axes[-1].set_xlabel("信号时间 / s（输入序列起点为 0）")
    save(fig, folder/"waveforms", True)
    fig, ax = plt.subplots(figsize=(8, 3), constrained_layout=True)
    where = np.flatnonzero(h)
    ax.stem(where*1000/fs, h[where])
    ax.set(xlabel="相对延迟 / ms（直达声到达为 0）", ylabel="离散冲激权重", title=title + "  ·  合成短音演示所用 IR",
           xlim=(-max(1, tau*130), max(1, tau*1150)))
    save(fig, folder/"ir", True)
    fig, axes = plt.subplots(2, 1, figsize=(9, 4.8), sharex=True, constrained_layout=True)
    fig.suptitle(title + "  ·  合成短音演示：两种算法对照")
    axes[0].plot(np.arange(len(summed))/fs, summed, label="延迟叠加")
    axes[0].plot(np.arange(len(summed))/fs, convolved, "--", label="直接卷积")
    axes[0].legend()
    series(axes[1], error, fs, "逐点差值", TEAL)
    axes[1].set_xlabel("信号时间 / s（输入序列起点为 0）")
    save(fig, folder/"comparison")
    return dict(fs=fs, requested_tau_s=tau, D=delay, implemented_tau_s=delay/fs,
                a=a, N=len(x), M=len(h), full_length=len(summed),
                max_abs_error=float(np.max(abs(error))), playback_gain=gain)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name, default in [("c",343.), ("ld",2.), ("lr",5.), ("a",.5), ("demo-delay",.15)]:
        p.add_argument("--"+name, type=float, default=default)
    p.add_argument("--fs", type=int, default=16000)
    args = p.parse_args()
    if not (args.fs >= 2000 and args.c > 0 and args.lr >= args.ld > 0 and args.demo_delay >= 0):
        p.error("检查采样率、声速、路径长度及延迟")
    dest = ROOT/"results/theoretical_demo"
    x = synthetic_input(args.fs)
    result = {}
    for key, tau, title in (("A", (args.lr-args.ld)/args.c, "A  路径差模型"),
                            ("B", args.demo_delay, "B  夸大延迟试听示范")):
        result[key] = simulate(x, args.fs, tau, args.a, dest/key, title)
    result["geometry_A"] = dict(c=args.c, Ld=args.ld, Lr=args.lr)
    (dest/"metrics.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result, indent=2))
