"""Render qualitative training schematics, not reconstructed training logs.

Run with: python -m pip install matplotlib
          python scripts/render_training_trends.py
Only the marked checkpoint values come from data/training-experiments.json.
Polyline vertices and fluctuations are artistic choices and have no empirical meaning.
"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / 'data/training-experiments.json').read_text())['efficiency']['profiles']
OUT = ROOT / 'static/images'
GREEN, GRAY, GRID, LABEL = '#18497d', '#8495a6', '#e4e8ec', '#606c78'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.fonttype': 'none', 'svg.hashsalt': 'xinghe-schematic-v1', 'font.size': 12})

def curve(ax, points, color, dash=False):
    # Explicit schematic vertices: no smoothing or inferred training observations.
    x, y = zip(*points)
    ax.plot(x, y, color=color, lw=2.3, solid_capstyle='round',
        solid_joinstyle='round', linestyle=(0, (4, 3)) if dash else '-')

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
        shared=[(0,start),(.04,57.1),(.08,59.5),(.12,60.6),(.16,60.1),
                (.20,63.1),(.24,64.5),(.28,64.1),(.32,67.0),(.36,68.5)]
        grpo=shared+[(.40,69.1),(.44,68.8),(.48,70.2),(.52,70.0),(.56,71.2),
                     (.60,70.8),(.64,71.6),(.68,71.3),(.72,72.0),(.76,71.8),
                     (.80,72.5),(.84,72.1),(.88,72.6),(.92,72.2),(.96,72.5),(1,baseline)]
        ours=shared+[(.40,68.7),(.44,69.4),(.48,69.1),(.52,70.2),(.56,69.8),
                     (.60,70.5),(.64,70.2),(.68,71.0),(.72,70.7),(.76,71.5),
                     (.80,71.1),(.84,71.8),(.88,71.3),(.92,71.9),(.96,71.5),(1,cge)]
    else:
        shared=[(0,start),(.04,2.94),(.08,2.88),(.12,3.08),(.16,2.99),
                (.20,3.22),(.24,3.14),(.28,3.39),(.32,3.27),(.36,3.50)]
        grpo=shared+[(.40,3.78),(.44,4.43),(.48,4.29),(.52,5.12),(.56,5.74),
                     (.60,5.59),(.64,6.38),(.68,6.90),(.72,6.74),(.76,7.42),
                     (.80,7.80),(.84,7.71),(.88,8.10),(.92,8.04),(.96,8.18),(1,baseline)]
        ours=shared+[(.40,3.29),(.44,3.48),(.48,3.31),(.52,3.44),(.56,3.22),
                     (.60,3.37),(.64,3.18),(.68,3.32),(.72,3.12),(.76,3.28),
                     (.80,3.10),(.84,3.22),(.88,3.08),(.92,3.24),(.96,3.12),(1,cge)]
    curve(ax,grpo,GRAY,True); curve(ax,ours,GREEN)
    ax.plot(0,start,'o',ms=5,color='#99a4b0',mec='white',mew=1.5,zorder=5)
    for value,color,offset,label in [(baseline,GRAY,15 if accuracy else 0,f'{baseline:.2f}%' if accuracy else f"{D['grpo303']['text_tokens_mean']:,.0f}"),(cge,GREEN,-18 if accuracy else 0,f'{cge:.2f}%' if accuracy else f"{D['eff100']['text_tokens_mean']:,.0f}")]:
        ax.plot(1,value,'o',ms=7.5,color=color,mec='white',mew=2,zorder=5)
        ax.annotate(label,(1,value),xytext=(9,offset),textcoords='offset points',ha='left',va='center',fontsize=12.5,fontweight='semibold',color=color)
    suffix='-mobile' if mobile else ''
    fig.savefig(OUT / f'training-{metric}{suffix}.svg',transparent=True,metadata={'Date':None,'Description':'Schematic trajectories. Only marked checkpoint values are measured; horizontal positions are not matched training steps or compute.'})
    asset = OUT / f'training-{metric}{suffix}.svg'
    svg = asset.read_text().replace("font-family: 'DejaVu Sans'", "font-family: Arial, Helvetica, sans-serif")
    asset.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")
    plt.close(fig)

for metric in ['accuracy','length']:
    for mobile in [False,True]:render(metric,mobile)
