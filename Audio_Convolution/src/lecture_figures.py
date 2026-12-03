"""Supplementary figures for the frequency-domain and image handoff slides."""
import numpy as np
from graphics import plt, ROOT, save, BLUE, ORANGE
OUT=ROOT/"assets/ppt_figures"
tau=140/16000
f=np.linspace(0,500,1500)
mag=np.abs(1+.5*np.exp(-2j*np.pi*f*tau))
fig,ax=plt.subplots(figsize=(8.4,3.3),constrained_layout=True)
ax.plot(f,mag)
ax.axhline(1,color="#999999",ls=":")
ax.set(xlabel="频率 / Hz",ylabel="幅度增益",title="合成短音演示 A 所用单墙模型  ·  理论频响，延迟 8.75 ms")
for i,(name,val) in enumerate([("同相增强",1.5),("反相减弱",.5)]):
    freq=(1+.5*i)/tau
    ax.scatter(freq,val,color=ORANGE)
    ax.text(freq+8,val-.13 if i==0 else val+.09,name)
ax.set_ylim(.35,1.67)
save(fig,OUT/"09_comb",True)
fig,axes=plt.subplots(1,2,figsize=(9,3.6),constrained_layout=True)
axes[0].stem([0,1,2],[.25,.5,.25])
axes[0].set(xlim=(-.5,2.5),ylim=(0,.65),xticks=[0,1,2],xlabel="时间偏移 / 样点",ylabel="权重",title="一维核")
k=np.array([[0,.2,0],[.2,.2,.2],[0,.2,0]])
axes[1].imshow(k,cmap="Blues",vmin=0,vmax=.35)
for (i,j),v in np.ndenumerate(k):
    axes[1].text(j,i,"1/5" if v else "0",ha="center",va="center")
axes[1].set(xticks=[0,1,2],xticklabels=[-1,0,1],yticks=[0,1,2],yticklabels=[-1,0,1],
            xlabel="列偏移",ylabel="行偏移",title="二维平滑核")
save(fig,OUT/"10_dimensions",True)
