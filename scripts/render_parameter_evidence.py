"""Render measured parameter statistics; coordinate origin is not capability attribution."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[1];D=json.loads((ROOT/'data/parameter-analysis.json').read_text());g=D['global']
BLUE='#075397';ORANGE='#e8770b';GREY='#a9bdcf';MUTED='#678097'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'path','svg.hashsalt':'xinghe-parameter-evidence','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
cjk=FontProperties(fname='/System/Library/Fonts/STHeiti Light.ttc',size=11)
for lang in ['en','zh']:
 for name in ['directions','support']:
  for mobile in [False,True]:
   fig,ax=plt.subplots(figsize=(4.2,3.1) if mobile else (5.4,3.1),dpi=160);fig.patch.set_alpha(0);ax.set_facecolor('none');fig.subplots_adjust(left=.20 if mobile else .17,right=.96,top=.93,bottom=.25)
   kw={'fontproperties':cjk} if lang=='zh' else {}
   if name=='directions':
    groups=sorted((k,v) for k,v in D['groups'].items() if k.startswith('layer_'));x=[int(k.split('_')[1]) for k,v in groups];y=[v['raw_cosine'] for k,v in groups]
    ax.axhline(0,color=GREY,lw=1);ax.plot(x,y,color=BLUE,lw=2,marker='o',markersize=2.6);ax.fill_between(x,0,y,color=BLUE,alpha=.06)
    ax.set(xlim=(-.5,31.5),ylim=(-.05,.05),xticks=[0,8,16,24,31],yticks=[-.05,0,.05]);ax.grid(axis='y',color='#e2ebf4')
    ax.set_xlabel('Transformer layer' if lang=='en' else 'Transformer 层',color=MUTED,labelpad=10,**kw);ax.set_ylabel('Update cosine similarity' if lang=='en' else '更新向量余弦相似度',color=MUTED,labelpad=10,**kw)
   else:
    values=[100*g['a_only']/g['final_nonzero'],100*g['overlap']/g['final_nonzero'],100*g['b_only']/g['final_nonzero']]
    labels=['Specialist-fusion only','Both routes','Mixed-task RL only'] if lang=='en' else ['仅专家融合侧','两侧共同保留','仅混合训练侧']
    bars=ax.bar([0,1,2],values,width=.48,color=[BLUE,GREY,ORANGE],zorder=3)
    for i,v in enumerate(values):ax.text(i,v+2,f'{v:.2f}%',ha='center',color=[BLUE,MUTED,ORANGE][i],fontsize=11)
    ax.set(ylim=(0,60),yticks=[0,20,40,60],xticks=[0,1,2]);ax.set_xticklabels(labels,fontsize=9,**kw);ax.grid(axis='y',color='#e2ebf4');ax.set_axisbelow(True)
    ax.set_ylabel('Final nonzero updates (%)' if lang=='en' else '最终非零更新坐标占比 (%)',color=MUTED,labelpad=10,**kw)
   ax.tick_params(length=0,pad=9,labelcolor=MUTED,labelsize=10)
   path=ROOT/f'static/images/parameter-{name}-{lang}{'-mobile' if mobile else ''}.svg';fig.savefig(path,transparent=True,metadata={'Date':None});plt.close(fig);path.write_text('\n'.join(x.rstrip() for x in path.read_text().splitlines())+'\n')
