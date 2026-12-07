"""Render measured training curves from the published, source-hashed log extract."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.ticker import FuncFormatter
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'data/training-curves.json').read_text())
BLUE='#075397';ORANGE='#ee7808';MUTED='#658097';GRID='#e5edf5'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
zhfont=FontProperties(fname='/System/Library/Fonts/STHeiti Light.ttc',size=11)
for lang in ['en','zh']:
 for mobile in [False,True]:
  for key in ['reasoning-reward','reasoning-length','agentic-success','agentic-score']:
   fig,ax=plt.subplots(figsize=(4.1,3.0) if mobile else (6.1,3.25),dpi=160);fig.patch.set_alpha(0);ax.set_facecolor('none')
   fig.subplots_adjust(left=.17 if mobile else .115,right=.96,top=.96,bottom=.26 if mobile else .23)
   r=D['reasoning'];a=D['agentic'];selected=100 if key.startswith('reasoning') else 425
   if key=='reasoning-reward':
    x=[p['step'] for p in r['validation']];y=[p['reward'] for p in r['validation']];ax.set_ylim(0,1);ax.set_yticks([0,.25,.5,.75,1]);ylabel=('Verifier reward','验证器奖励')
   elif key=='reasoning-length':
    x=[p['step'] for p in r['training']];y=[p['response_tokens'] for p in r['training']]
    ax.plot(x,y,color=BLUE,alpha=.2,lw=1)
    y=[sum(y[max(0,i-9):i+1])/len(y[max(0,i-9):i+1]) for i in range(len(y))]
    ax.set_ylim(0,9000);ax.set_yticks([0,2000,4000,6000,8000]);ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:f'{v/1000:g}k' if v else '0'));ylabel=('Response tokens','输出 token 数')
   else:
    x=[p['step'] for p in a['validation']];field='success_rate' if key=='agentic-success' else 'environment_score';y=[p[field]*(100 if field=='success_rate' else 1) for p in a['validation']]
    ax.set_ylim(0,80 if field=='success_rate' else 100);ax.set_yticks([0,20,40,60,80] if field=='success_rate' else [0,25,50,75,100]);ylabel=('Task success (%)','任务成功率 (%)') if field=='success_rate' else ('Environment score','环境分数')
    ax.axvline(100,color='#bacad8',ls=(0,(3,4)),lw=1,zorder=0)
   ax.plot(x,y,color=BLUE,lw=2,marker=None if key=='reasoning-length' else 'o',markersize=3.5,markerfacecolor='white',markeredgewidth=1.3,zorder=3)
   if key!='reasoning-length':ax.fill_between(x,y,0,color=BLUE,alpha=.035)
   j=x.index(selected);ax.scatter([selected],[y[j]],s=42,color=ORANGE,edgecolors='white',linewidths=1.6,zorder=5)
   ax.set_xlim(0,200 if key.startswith('reasoning') else 449);ax.set_xticks(([0,100,200] if mobile else [0,50,100,150,200]) if key.startswith('reasoning') else ([0,200,400] if mobile else [0,100,200,300,400]))
   ax.grid(axis='y',color=GRID,lw=.9);ax.set_axisbelow(True);ax.tick_params(axis='both',length=0,pad=9,labelcolor=MUTED,labelsize=11)
   ax.set_xlabel(('Continuation updates' if key.startswith('reasoning') else 'Cumulative RL steps') if lang=='en' else ('续训更新步数' if key.startswith('reasoning') else '累计 RL 步数'),color=MUTED,labelpad=12,fontproperties=zhfont if lang=='zh' else None)
   ax.set_ylabel(ylabel[lang=='zh'],color=MUTED,labelpad=10,fontproperties=zhfont if lang=='zh' else None)
   fig.savefig(ROOT/f'static/images/recorded-{key}-{lang}{'-mobile' if mobile else ''}.svg',transparent=True,metadata={'Date':None});plt.close(fig)
