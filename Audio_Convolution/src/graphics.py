"""Shared typography, export and time-axis helpers."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt, font_manager

ROOT = Path(__file__).resolve().parents[1]
BLUE, ORANGE, TEAL = "#24537C", "#B35522", "#16716B"
fonts = {f.name for f in font_manager.fontManager.ttflist}
chinese = next((n for n in ("Microsoft YaHei", "Noto Sans CJK SC", "SimHei",
                            "PingFang SC", "WenQuanYi Zen Hei") if n in fonts), None)
if not chinese:
    raise RuntimeError("请安装 Noto Sans CJK SC 或微软雅黑并刷新 Matplotlib 字体缓存。")
plt.rcParams.update({"font.family": chinese, "font.size": 12, "svg.fonttype": "path",
                     "axes.spines.right": False, "axes.spines.top": False,
                     "axes.unicode_minus": False, "lines.linewidth": 1.3,
                     "axes.prop_cycle": plt.cycler(color=[BLUE, ORANGE, TEAL])})


def save(fig, path, svg=False):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(path.with_suffix(".png"), dpi=180, bbox_inches="tight", facecolor="white")
    if svg:
        fig.savefig(path.with_suffix(".svg"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def series(ax, x, fs, label, color=BLUE):
    ax.plot(np.arange(len(x)) / fs, x, color=color, lw=0.8)
    ax.set_ylabel(label)
    ax.margins(x=.01)
    ax.grid(axis="y", alpha=.18)
