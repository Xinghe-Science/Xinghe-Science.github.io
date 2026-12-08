"""Compare the shared base, two input routes, and second-stage fusion on development sets."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[1]
rows=json.loads((ROOT/'data/training-experiments.json').read_text())['fusion']['rows']
lookup={r['label']:r for r in rows}
models=['Qwen3.5-4B','Joint RL Model','Conflict-Aware Expert Fusion','Xinghe-X1-4B']
labels={'en':['Shared base','Mixed-task RL','Specialist fusion','Second-stage fusion'],'zh':['共同基座','混合任务后训练','专家单训后融合','最终二次融合']}
colors=['#a7b8c9','#5d91bd','#075397','#e8770b']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'path','svg.hashsalt':'xinghe-two-route-results','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
cjk=FontProperties(fname='/System/Library/Fonts/STHeiti Light.ttc',size=11)
for lang in ['en','zh']:
 for field,name in [('ske_accuracy','reasoning'),('world_success','agentic')]:
  for mobile in [False,True]:
   fig,ax=plt.subplots(figsize=(4.2,3.1) if mobile else (5.6,3.25),dpi=160);fig.patch.set_alpha(0);ax.set_facecolor('none');fig.subplots_adjust(left=.37 if mobile else .34,right=.97,top=.98,bottom=.21)
   ys=[3,2,1,0];vals=[100*lookup[m][field] for m in models]
   ax.axhspan(-.4,.4,color='#fff5ea',zorder=0)
   ax.barh(ys,vals,height=.37,color=colors,zorder=3)
   for y,v,color in zip(ys,vals,colors):ax.text(v+1.5,y,f'{v:.2f}%',va='center',ha='left',fontsize=10.5,color='#365e7c' if y else '#b75700')
   ax.set(xlim=(0,100),ylim=(-.6,3.6),xticks=[0,25,50,75,100],yticks=ys)
   ax.set_yticklabels(labels[lang],fontproperties=cjk if lang=='zh' else None)
   ax.tick_params(length=0,pad=10,labelcolor='#678097',labelsize=10)
   ax.grid(axis='x',color='#e4edf5',lw=.8);ax.set_axisbelow(True)
   ax.set_xlabel(('Answer accuracy (%)' if name=='reasoning' else 'Task success (%)') if lang=='en' else ('答案准确率 (%)' if name=='reasoning' else '任务成功率 (%)'),fontproperties=cjk if lang=='zh' else None,color='#678097',labelpad=10)
   path=ROOT/f'static/images/two-route-{name}-{lang}{'-mobile' if mobile else ''}.svg';fig.savefig(path,transparent=True,metadata={'Date':None});plt.close(fig)
   path.write_text('\n'.join(s.rstrip() for s in path.read_text().splitlines())+'\n')
