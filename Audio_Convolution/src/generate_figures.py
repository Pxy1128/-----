"""Generate original lecture artwork. No room recordings are used."""
import numpy as np
from graphics import ROOT, BLUE, ORANGE, TEAL, plt, save, series
from single_wall_demo import wall_ir, synthetic_input

OUT = ROOT/"assets/diagrams"


def canvas(title):
    fig, ax = plt.subplots(figsize=(10, 4.2), constrained_layout=True)
    ax.set(xlim=(0, 10), ylim=(0, 4), title=title)
    ax.axis("off")
    return fig, ax


def node(ax, x, y, label):
    ax.text(x, y, label, ha="center", va="center", color=BLUE, fontsize=14,
            bbox=dict(boxstyle="round,pad=.6", fc="#F0F6F8", ec=BLUE))


def arrow(ax, p, q, color=TEAL):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="->", lw=2, color=color))


def paths():
    fig, ax = canvas("同一次发声沿两条路径抵达接收点")
    ax.plot([.6, 9.4], [3.4]*2, lw=5, color="#626D78")
    ax.text(7.8, 3.55, "平面反射墙")
    s, r, m = (2, 1), (5, 3.4), (8, 1)
    arrow(ax, s, m, BLUE)
    arrow(ax, s, r, ORANGE)
    arrow(ax, r, m, ORANGE)
    ax.scatter(*zip(s,m), s=85, color=BLUE)
    for x, label in [(2, "声源"), (8, "麦克风")]:
        ax.text(x, .68, label, ha="center")
    ax.text(5, 1.12, r"直达路径  $L_d$", ha="center", color=BLUE)
    ax.text(5, 2.48, r"反射折线总长  $L_r$", ha="center", color=ORANGE)
    ax.text(5, .12, r"相对延迟  $\tau=(L_r-L_d)/c$   ·   路径示意，非等比例", ha="center")
    save(fig, OUT/"02_paths", True)


def tail():
    t = np.arange(1200)/3000
    h = np.zeros(len(t))
    h[[30,72,115,160,211]] = [1,-.55,.42,.27,-.22]
    mask = t > .077
    h[mask] = np.random.default_rng(123).normal(size=mask.sum())*.105*np.exp(-(t[mask]-.077)/.083)
    return t - t[30], h  # Delay axis relative to the direct arrival.


def main():
    fig, ax = canvas("一次录音，怎样预测另一处的接收声？")
    for x, label in [(1.35,"输入语音\n"+r"$x(t)$"),(5,"固定声源与接收点\n房间声学系统"),(8.65,"接收语音\n"+r"$y(t)$")]:
        node(ax, x, 2, label)
    arrow(ax,(2.3,2),(3.62,2))
    arrow(ax,(6.38,2),(7.7,2))
    save(fig, OUT/"01_system", True)
    paths()
    fig, ax = plt.subplots(figsize=(8, 3.2), constrained_layout=True)
    for x,y,c in [(0,1,BLUE),(1,.5,ORANGE)]:
        ax.annotate("",xy=(x,y),xytext=(x,0),arrowprops=dict(arrowstyle="-|>",lw=3,color=c))
    ax.text(.05,1, "直达声 · 权重 1",color=BLUE)
    ax.text(1.05,.5, "反射声 · 权重 a",color=ORANGE)
    ax.axhline(0,color="#666666",lw=1)
    ax.set(xlim=(-.2,1.7),ylim=(-.04,1.24),xticks=[0,1],xticklabels=["0",r"$\tau$"],
           yticks=[],xlabel="相对延迟（直达声到达为 0）",title="单墙连续时间冲激响应  ·  箭头表示面积权重")
    save(fig, OUT/"03_impulses",True)
    fs=16000
    x=synthetic_input(fs)
    d,h=wall_ir(fs,.15,.5)
    u=np.pad(x,(0,d))
    v=np.pad(.5*x,(d,0))
    fig,axes=plt.subplots(3,1,figsize=(9,5.4),sharex=True,constrained_layout=True)
    fig.suptitle("合成短音演示 · 延迟副本逐点叠加  ·  课堂夸大延迟 150 ms")
    for ax,z,label,color in zip(axes,(u,v,u+v),("原始输入","延迟衰减副本","逐点相加"),(BLUE,ORANGE,TEAL)):
        series(ax,z,fs,label,color)
        ax.set_ylim(-.5,.5)
    axes[-1].set_xlabel("信号时间 / s（输入序列起点为 0）")
    save(fig, OUT/"04_copies",True)
    rows=np.array([[1,.5,0,0],[0,2,1,0],[0,0,-1,-.5]])
    fig,axes=plt.subplots(4,1,figsize=(8,6.3),sharex=True,constrained_layout=True)
    fig.suptitle(r"输入 $[1,2,-1]$ 的三次激励   ·   $h=[1,0.5]$")
    for ax,row,label in zip(axes,[*rows,rows.sum(axis=0)],[r"$h[n]$",r"$2h[n-1]$",r"$-h[n-2]$",r"$y[n]$"]):
        ax.axhline(0,color="#999999",lw=.7)
        ax.stem(np.arange(4),row)
        ax.set(ylim=(-1.35,2.95),yticks=[-1,0,1,2],ylabel=label,xticks=range(4))
    axes[-1].set_xlabel("观察时刻 n / 样点")
    save(fig,OUT/"05_discrete",True)
    t,h=tail()
    fig,axes=plt.subplots(1,3,figsize=(11,3.5),constrained_layout=True)
    for ax,times,amps,title in [(axes[0],[0,9],[1,.5],"① 一面墙"),(axes[1],[0,9,18,32,47],[1,.5,-.33,.27,.13],"② 多条理想路径")]:
        ax.stem(times,amps)
        ax.set(xlim=(-4,55),title=title,xlabel="相对时间 / ms",ylim=(-.7,1.2))
    axes[2].plot(t*1000,h,lw=.7)
    axes[2].set(title="③ 房间响应形态示意",xlabel="相对时间 / ms",ylim=(-.7,1.2))
    axes[0].set_ylabel("相对幅度或冲激权重")
    fig.suptitle("从离散路径到密集反射  ·  理论示意，直达声到达为 0 ms")
    save(fig,OUT/"06_multipath",True)
    fig,ax=plt.subplots(figsize=(9,3.4),constrained_layout=True)
    ax.plot(t*1000,h,color=BLUE,lw=1)
    ax.axvspan(8,66,color=ORANGE,alpha=.10)
    ax.axvspan(66,t[-1]*1000,color=TEAL,alpha=.09)
    for xx,yy,ss in [(0,1.04,"直达声"),(39,.72,"早期反射"),(215,.46,"后期密集反射与衰减尾部")]:
        ax.text(xx,yy,ss,ha="center")
    ax.set(ylim=(-.7,1.28),xlabel="相对延迟 / ms（直达声到达为 0）",ylabel="相对幅度",title="房间 IR 的典型组成  ·  理论示意，非本组实测")
    save(fig,OUT/"07_room_ir",True)
    fig,ax=canvas("四个空间使用同一段干声")
    node(ax, 1.2, 3.15, "教室、楼道\n单拍截取")
    node(ax, 1.2, 1.8, "礼拜堂、隧道\n公开 IR")
    node(ax, 3.85, 2.45, "四组空间响应\n" + r"$h_i[n]$（预处理后）")
    node(ax, 3.85, .68, "统一输入语音\n" + r"$x[n]$")
    node(ax, 6.22, 1.58, "线性卷积\n" + r"$x*h_i$")
    node(ax, 8.62, 1.58, "空间输出\n" + r"$y_i[n]$")
    for start,end in [((2.05,3.1),(2.9,2.7)),((2.05,1.85),(2.9,2.23)),
                      ((4.85,2.4),(5.67,1.83)),((4.65,.78),(5.67,1.34)),
                      ((6.85,1.58),(7.94,1.58))]:
        arrow(ax,start,end)
    ax.text(6.22,.40,"直接法与 FFT 核对",ha="center",color=TEAL)
    ax.text(8.62,.85,"试听 · 波形 · 句尾",ha="center",color=BLUE)
    save(fig,OUT/"08_workflow",True)


if __name__=="__main__":
    main()
