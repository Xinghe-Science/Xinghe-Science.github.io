"""Render measured base/merge starts and matched 50-update multi-teacher OPD endpoints."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[1]
rows={r['id']:r for r in json.loads((ROOT/'data/training-experiments.json').read_text())['fusion']['rows']}
ids=['base','opd-fusion-baseinit-step50-dev-20261022','merge050','opd-fusion-step50-dev-20261020']
font=FontProperties(fname='/System/Library/Fonts/STHeiti Light.ttc',size=11)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'path','svg.hashsalt':'xinghe-opd-initialization','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
for lang in ['en','zh']:
 for mobile in [False,True]:
  for name,field in [('reasoning','ske_accuracy'),('agentic','world_success')]:
   fig,ax=plt.subplots(figsize=(4.4,3.3) if mobile else (5.8,3.4),dpi=160);fig.patch.set_alpha(0);ax.set_facecolor('none');fig.subplots_adjust(left=.42,right=.97,top=.97,bottom=.21)
   labels=['Base · before OPD','Base init. · 50 updates','Merge · before OPD','Merge init. · 50 updates'] if lang=='en' else ['基座起点 · 0 步 OPD','基座初始化 · 50 步','融合起点 · 0 步 OPD','融合初始化 · 50 步']
   vals=[100*rows[i][field] for i in ids];ys=[3,2,1,0];colors=['#a7b8c9','#70a0c7','#075397','#e8770b']
   ax.axhspan(-.4,.4,color='#fff4e5',zorder=0);ax.axhline(1.5,color='#dce7f1',lw=1)
   ax.barh(ys,vals,height=.4,color=colors,zorder=3)
   for y,v,c in zip(ys,vals,colors):ax.text(v+1.3,y,f'{v:.2f}%',va='center',fontsize=10,color='#b45a0d' if c=='#e8770b' else '#315d81')
   ax.set(xlim=(0,100),ylim=(-.6,3.6),xticks=[0,50,100] if mobile else [0,25,50,75,100],yticks=ys);ax.set_yticklabels(labels,fontproperties=font if lang=='zh' else None,fontsize=10)
   ax.tick_params(length=0,pad=9,labelcolor='#688196',labelsize=10);ax.grid(axis='x',color='#e5edf5');ax.set_axisbelow(True)
   label=('Accuracy (%)' if name=='reasoning' else 'Task success (%)') if lang=='en' else ('答案准确率 (%)' if name=='reasoning' else '任务成功率 (%)')
   ax.set_xlabel(label,fontproperties=font if lang=='zh' else None,color='#688196',labelpad=11)
   p=ROOT/f"static/images/opd-init-{name}-{lang}{'-mobile' if mobile else ''}.svg";fig.savefig(p,transparent=True,metadata={'Date':None});plt.close(fig);p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n')
