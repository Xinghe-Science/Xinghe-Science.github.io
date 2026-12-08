"""Render the five measured expert / linear-fusion checkpoints; no interpolation fit."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[1]
rows={r['id']:r for r in json.loads((ROOT/'data/training-experiments.json').read_text())['fusion']['rows']}
ids=['sw425','merge025','merge050','merge075','ske100'];x=[0,25,50,75,100]
blue='#075397';orange='#e8770b';muted='#678097'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
cjk=FontProperties(fname='/System/Library/Fonts/STHeiti Light.ttc',size=11)
for lang in ['en','zh']:
 for mobile in [False,True]:
  fig,ax=plt.subplots(figsize=(4.5,3.75) if mobile else (9.4,3.8),dpi=160)
  fig.patch.set_alpha(0);ax.set_facecolor('none');fig.subplots_adjust(left=.15 if mobile else .075,right=.94,top=.95,bottom=.23)
  ax.axvspan(0,4,color=blue,alpha=.035);ax.axvspan(96,100,color=orange,alpha=.045)
  ax.axvline(50,color='#c8d8e6',lw=1,ls=(0,(3,4)),zorder=0)
  for field,color,dy in [('world_success',blue,12),('ske_accuracy',orange,-16)]:
   y=[100*rows[i][field] for i in ids]
   ax.plot(x,y,color=color,lw=2.3,marker='o',markersize=5,markerfacecolor='white',markeredgewidth=1.8,zorder=3)
   for j,(xp,yp) in enumerate(zip(x,y)):
    offset=dy
    if field=='ske_accuracy' and j==4:offset=12
    ax.annotate(f'{yp:.2f}',(xp,yp),xytext=(0,offset),textcoords='offset points',ha='center',va='center',fontsize=9 if mobile else 10,color=color)
  ax.set(xlim=(-5,105),ylim=(0,100),xticks=x,yticks=[0,25,50,75,100]);ax.set_xticklabels([f'{v}%' for v in x])
  ax.grid(axis='y',color='#e1eaf3',lw=.8);ax.set_axisbelow(True);ax.tick_params(length=0,pad=9,labelcolor=muted,labelsize=10 if mobile else 11)
  kw={'fontproperties':cjk} if lang=='zh' else {}
  ax.set_xlabel('Reasoning expert weight α' if lang=='en' else 'Reasoning 专家融合权重 α',color=muted,labelpad=13,**kw)
  ax.set_ylabel('Rate (%)' if lang=='en' else '评测结果 (%)',color=muted,labelpad=10,**kw)
  fig.savefig(ROOT/f"static/images/expert-tradeoff-{lang}{'-mobile' if mobile else ''}.svg",transparent=True,metadata={'Date':None});plt.close(fig)
  # Specialization changes relative to the common base make the first finding visible.
  fig,ax=plt.subplots(figsize=(4.5,3.2) if mobile else (9.4,2.65),dpi=160)
  fig.patch.set_alpha(0);ax.set_facecolor('none');fig.subplots_adjust(left=.17 if mobile else .09,right=.97,top=.94,bottom=.24)
  for field,color,shift in [('ske_accuracy',orange,-.16),('world_success',blue,.16)]:
   values=[100*(rows[i][field]-rows['base'][field]) for i in ['ske100','sw425']]
   xp=[v+shift for v in [0,1]]
   ax.bar(xp,values,width=.24,color=color,alpha=.9,zorder=3)
   for pos,value in zip(xp,values):
    ax.annotate(f'{value:+.2f}',(pos,value),xytext=(0,7 if value>=0 else -7),textcoords='offset points',ha='center',va='bottom' if value>=0 else 'top',fontsize=10,color=color)
  ax.axhline(0,color='#91a7bb',lw=1.1)
  ax.set(xlim=(-.5,1.5),ylim=(-20,72),xticks=[0,1],yticks=[0,20,40,60]);ax.set_xticklabels(['Reasoning Expert','Agentic Expert'] if lang=='en' else ['Reasoning 专家','Agentic 专家'],**kw)
  ax.tick_params(length=0,pad=10,labelcolor=muted,labelsize=10);ax.grid(axis='y',color='#e1eaf3',lw=.8);ax.set_axisbelow(True)
  ax.set_ylabel('Change vs base (pp)' if lang=='en' else '相对基座变化（百分点）',color=muted,labelpad=10,**kw)
  fig.savefig(ROOT/f"static/images/expert-specialization-{lang}{'-mobile' if mobile else ''}.svg",transparent=True,metadata={'Date':None});plt.close(fig)
