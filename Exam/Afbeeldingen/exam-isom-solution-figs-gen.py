# Solution figures for the exam question "Isobutane from n-butane" (Aspen Plus V14 data from Stijn, 14 Dec 2026).
# S1: Txy and xy of isobutane/n-butane at 1 and 7 bar (PENG-ROB); S2: sensitivity analysis reactor temperature;
# S3: TQ curve of the feed-effluent HeatX. Run in the folder with the *-data.txt files.
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
B='#1d8db0'; O='#e07b39'; K='#123'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'axes.edgecolor':'#555','axes.labelcolor':K,'xtick.color':K,'ytick.color':K})
def frame(fig):
    fig.patch.set_facecolor('white')
    fig.patches.append(FancyBboxPatch((0.004,0.006),0.992,0.988,boxstyle='round,pad=0,rounding_size=0.025',transform=fig.transFigure,fc='none',ec='#c8d2d8',lw=2.2))
def save(fig,name):
    frame(fig); fig.savefig(name+'.svg'); fig.savefig(name+'.png',dpi=200); fig.savefig(name+'.pdf')
def grid(ax): ax.grid(color='#e3e8eb',lw=0.8); ax.set_axisbelow(True)
# --- S1
d={1.0:[],7.0:[]}
for l in open('exam-isom-txy-data.txt'):
    P,xn,T,yn=map(float,l.split()); d[P].append((1-xn,1-yn,T))
fig,ax=plt.subplots(1,3,figsize=(11.5,3.9))
for a,P,c in [(ax[0],7.0,B),(ax[1],1.0,O)]:
    r=sorted(d[P]); x=[p[0] for p in r]; y=[p[1] for p in r]; T=[p[2] for p in r]
    a.plot(x,T,c=c,lw=2,label='bubble curve (liquid)'); a.plot(y,T,c=c,lw=2,ls='--',label='dew curve (vapour)')
    a.set_xlim(0,1); a.set_xlabel('mole fraction isobutane'); a.set_ylabel('temperature (°C)'); a.set_title(f'({"a" if P==7 else "b"}) Txy at {P:.0f} bar',fontsize=11,color=K); grid(a)
    a.legend(frameon=False,fontsize=9,loc='upper right')
for P,c in [(7.0,B),(1.0,O)]:
    r=sorted(d[P]); ax[2].plot([p[0] for p in r],[p[1] for p in r],c=c,lw=2,label=f'{P:.0f} bar (α ≈ {1.29 if P==7 else 1.51} at x = 0.5)')
ax[2].plot([0,1],[0,1],c='#999',lw=1); ax[2].set_xlim(0,1); ax[2].set_ylim(0,1); ax[2].set_aspect('equal')
ax[2].set_xlabel('x isobutane (liquid)'); ax[2].set_ylabel('y isobutane (vapour)'); ax[2].set_title('(c) xy diagram',fontsize=11,color=K); grid(ax[2]); ax[2].legend(frameon=False,fontsize=9,loc='lower right')
fig.tight_layout(pad=1.4); save(fig,'figure-exam-isom-s1')
# --- S2
T=[];I=[];Q=[]
for l in open('exam-isom-sa-data.txt'):
    t,iso,rx,ht,s=map(float,l.split()); T.append(t); I.append(iso); Q.append(s/iso)
fig,a=plt.subplots(figsize=(8,4.2)); a2=a.twinx()
a.plot(T,Q,c=B,lw=2.2,label='(heater + reactor duty) / isobutane flow')
a2.plot(T,I,c=O,lw=2,ls='--',label='isobutane at reactor outlet')
i=min(range(len(Q)),key=lambda k:Q[k]); a.plot(T[i],Q[i],'o',c=B); a.annotate(f'minimum at {T[i]:.0f} °C (≈ 190 °C)\n{Q[i]:.1f} kW per kmol/h',(T[i],Q[i]),(T[i]+14,Q[i]+14),color=K,fontsize=9.5,arrowprops=dict(arrowstyle='-',color='#777'))
a.set_xlabel('reactor temperature (°C)'); a.set_ylabel('net energy input (kW per kmol/h isobutane)',color=B); a2.set_ylabel('isobutane flow (kmol/h)',color=O)
a.set_xlim(120,260); a.set_ylim(0,120); a2.set_ylim(0,60); grid(a)
h1,l1=a.get_legend_handles_labels(); h2,l2=a2.get_legend_handles_labels(); a.legend(h1+h2,l1+l2,frameon=False,fontsize=9,loc='upper right',bbox_to_anchor=(0.99,0.66))
fig.tight_layout(pad=1.4); save(fig,'figure-exam-isom-s2')
# --- S3 (Aspen TQ table, duty in cal/s -> kW)
q=[i*1766.99675*4.184/1000 for i in range(22)]
tc=[63,61.33,59.64,57.95,56.24,54.53,52.80,51.06,49.31,47.55,45.78,44.00,42.20,40.40,38.59,36.76,34.93,33.08,31.22,29.36,27.48,25.59]
th=[190.0,188.14,186.27,184.40,182.52,180.63,178.74,176.85,174.95,173.04,171.12,169.20,167.28,165.34,163.41,161.46,159.51,157.55,155.58,153.61,151.63,149.65]
fig,a=plt.subplots(figsize=(7.5,4)); a.plot(q,th,c=O,lw=2.2,label='hot stream: reactor outlet (vapour)'); a.plot(q,tc,c=B,lw=2.2,label='cold stream: feed after pump (liquid)')
a.set_xlabel('heat transferred (kW)'); a.set_ylabel('temperature (°C)'); a.set_xlim(0,160); a.set_ylim(0,200); grid(a); a.legend(frameon=False,fontsize=9,loc='center right')
fig.tight_layout(pad=1.4); save(fig,'figure-exam-isom-s3')
