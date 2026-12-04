"""Render qualitative training schematics, not reconstructed training logs.

Run with: python -m pip install matplotlib
          python scripts/render_training_trends.py
Only the marked checkpoint values come from data/training-experiments.json.
Bezier control points are artistic choices and have no empirical meaning.
"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / 'data/training-experiments.json').read_text())['efficiency']['profiles']
OUT = ROOT / 'static/images'
GREEN, GRAY, GRID, LABEL = '#1d7852', '#8696a4', '#e4ece6', '#61776a'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.fonttype': 'none', 'svg.hashsalt': 'xinghe-schematic-v1', 'font.size': 12})

def curve(ax, points, color, dash=False):
    codes = [MplPath.MOVETO] + [MplPath.CURVE4] * (len(points) - 1)
    ax.add_patch(PathPatch(MplPath(points, codes), fill=False, lw=2.7,
        edgecolor=color, capstyle='round', linestyle=(0, (4, 3)) if dash else '-'))

def render(metric, mobile=False):
    accuracy = metric == 'accuracy'
    start = D['base']['accuracy'] * 100 if accuracy else D['base']['text_tokens_mean'] / 1000
    baseline = D['grpo303']['accuracy'] * 100 if accuracy else D['grpo303']['text_tokens_mean'] / 1000
    cge = D['eff100']['accuracy'] * 100 if accuracy else D['eff100']['text_tokens_mean'] / 1000
    fig, ax = plt.subplots(figsize=(4.4 if mobile else 5.8, 3.7))
    fig.patch.set_alpha(0); ax.set_facecolor('none')
    fig.subplots_adjust(left=.14 if mobile else .12, right=.94, bottom=.19, top=.88)
    ax.set_xlim(-.02, 1.30); ax.set_ylim((50, 80) if accuracy else (0, 10))
    ax.set_yticks([50, 60, 70, 80] if accuracy else [0, 2, 4, 6, 8, 10])
    ax.set_yticklabels(['50', '60', '70', '80'] if accuracy else ['0', '2k', '4k', '6k', '8k', '10k'])
    ax.set_xticks([0, 1]); ax.set_xticklabels(['Base', 'Later checkpoint'])
    ax.tick_params(axis='both', length=0, colors=LABEL, labelsize=12 if mobile else 11, pad=10)
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.set_axisbelow(True); ax.grid(axis='y', color=GRID, lw=.8)
    ax.set_title('Accuracy (%)' if accuracy else 'Mean response tokens', loc='left', fontsize=12, color=LABEL, pad=16)
    ax.set_xlabel('Training progression (schematic)', fontsize=10.5, color=LABEL, labelpad=14)
    if accuracy:
        shared=[(0,start),(.10,59),(.22,65.8),(.36,68.5)]
        grpo=shared+[(.51,70.8),(.67,72.6),(1,baseline)]
        ours=shared+[(.51,70.2),(.72,72.0),(1,cge)]
    else:
        shared=[(0,start),(.11,2.85),(.23,3.2),(.36,3.5)]
        grpo=shared+[(.54,4.5),(.68,8.2),(1,baseline)]
        ours=shared+[(.52,3.6),(.75,3.05),(1,cge)]
    curve(ax,grpo,GRAY,True); curve(ax,ours,GREEN)
    ax.plot(0,start,'o',ms=5,color='#9aafa0',mec='white',mew=1.5,zorder=5)
    for value,color,offset,label in [(baseline,GRAY,15 if accuracy else 0,f'{baseline:.2f}%' if accuracy else f"{D['grpo303']['text_tokens_mean']:,.0f}"),(cge,GREEN,-18 if accuracy else 0,f'{cge:.2f}%' if accuracy else f"{D['eff100']['text_tokens_mean']:,.0f}")]:
        ax.plot(1,value,'o',ms=7.5,color=color,mec='white',mew=2,zorder=5)
        ax.annotate(label,(1,value),xytext=(9,offset),textcoords='offset points',ha='left',va='center',fontsize=12.5,fontweight='semibold',color=color)
    suffix='-mobile' if mobile else ''
    fig.savefig(OUT / f'training-{metric}{suffix}.svg',transparent=True,metadata={'Date':None,'Description':'Schematic trajectories. Only marked checkpoint values are measured; horizontal positions are not matched training steps or compute.'})
    asset = OUT / f'training-{metric}{suffix}.svg'
    asset.write_text(asset.read_text().replace("font-family: 'DejaVu Sans'", "font-family: Arial, Helvetica, sans-serif"))
    plt.close(fig)

for metric in ['accuracy','length']:
    for mobile in [False,True]:render(metric,mobile)
