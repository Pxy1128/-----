"""Compare direct full convolution with explicit zero-padded FFT multiplication."""
import json
import numpy as np
from scipy import signal, fft
from graphics import ROOT, plt, save


def verify(x, h, folder, name, label):
    # Bound the direct reference cost, while checking a whole linear convolution.
    x, h = x[:4096], h[:2048]
    length = len(x) + len(h) - 1
    p = fft.next_fast_len(length)
    direct = signal.convolve(x, h, mode="full", method="direct")
    product = fft.rfft(x, p) * fft.rfft(h, p)
    freq = fft.irfft(product, p)[:length]
    error = direct - freq
    max_error = float(max(abs(error)))
    tolerance = 1e-10 * max(1., float(max(abs(direct))))
    fig, axes = plt.subplots(2, 1, figsize=(9, 4.8), constrained_layout=True)
    axes[0].plot(direct, label="直接线性卷积")
    axes[0].plot(freq,"--",label="补零后 FFT 卷积")
    axes[0].legend()
    axes[0].set_ylabel("相对幅度")
    axes[1].plot(error, lw=.7)
    axes[1].set(xlabel="样点 n",ylabel="逐点差值")
    fig.suptitle(label)
    save(fig,folder/(name+".png"))
    result = dict(N=len(x),M=len(h),P=p,length=length,max_abs_error=max_error,
                  tolerance=tolerance,passed=max_error<=tolerance)
    (folder/(name+".json")).write_text(json.dumps(result,indent=2),encoding="utf8")
    return result


if __name__=="__main__":
    rng=np.random.default_rng(46)
    print(verify(rng.normal(size=1703),rng.normal(size=271),
                 ROOT/"results/verification","fft_synthetic","固定种子合成序列 · 时频域验证"))
