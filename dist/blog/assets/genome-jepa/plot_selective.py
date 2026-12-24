"""Figure for the selection-pressure pilot (k1).

Values are read from numbers-selective.json, which is emitted directly from the
stored per-round metric JSON in the Genome_JEPA repository. Nothing is typed in.

  python plot_selective.py
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
D = json.load(open(OUT / 'numbers-selective.json'))
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.titlesize': 12, 'svg.fonttype': 'none',
                     'pdf.fonttype': 42, 'savefig.facecolor': 'white'})
BLUE, PURPLE, GREY = '#367FA3', '#8754A2', '#566372'
R = list(range(7))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3))
fig.subplots_adjust(top=.80, bottom=.20, wspace=.28)
fig.suptitle('Five times more selective: the generator collapses instead of climbing',
             fontsize=14.5, fontweight='bold', y=.985)

# ---- left: 8-mer Jaccard, the pre-registered diversity safeguard -------------
th = D['threshold']
ax1.axhline(th, color='#B03A2E', ls='--', lw=1.3)
ax1.annotate(f'safeguard threshold {th:.2f}', (6, th), xytext=(0, -13),
             textcoords='offset points', ha='right', fontsize=8.5, color='#B03A2E')
for run, color, ls, lab in [
        ('d15_B_s0', BLUE, '-', 'CPT (B), 1 in 250'),
        ('d15_C_s0', PURPLE, '-', 'CPT + JEPA (C), 1 in 250'),
        ('k1_B_s0', BLUE, '--', 'CPT (B), 1 in 1250'),
        ('k1_C_s0', PURPLE, '--', 'CPT + JEPA (C), 1 in 1250')]:
    ax1.plot(R, D['runs'][run]['jaccard8'], ls, color=color, marker='o', ms=4.2, lw=1.8, label=lab)
rr = D['reported_round_k1']
ax1.axvline(rr, color=GREY, lw=1.1, alpha=.55)
ax1.annotate(f'last usable round ({rr})', (rr, .34), xytext=(6, 0), textcoords='offset points',
             fontsize=8.5, color=GREY, rotation=90, va='center')
ax1.set(xlabel='distillation round', ylabel='mean pairwise 8-mer Jaccard', ylim=(-.04, 1.03))
ax1.set_title('(a) Sequence diversity', loc='left', fontsize=11)
ax1.legend(frameon=False, fontsize=8.3, loc='upper left')

# ---- right: exact duplicates among the 150,000 generated sequences ----------
# the two 1-in-250 runs are both flat at zero and would plot on top of each
# other, so they share one legend entry rather than hiding one behind the other
for run, color, ls, lab in [
        ('d15_C_s0', PURPLE, '-', None),
        ('d15_B_s0', BLUE, '-', 'both arms, 1 in 250'),
        ('k1_C_s0', PURPLE, '--', 'CPT + JEPA (C), 1 in 1250'),
        ('k1_B_s0', BLUE, '--', 'CPT (B), 1 in 1250')]:
    ax2.plot(R, [100 * x for x in D['runs'][run]['exact_dup_frac']], ls, color=color,
             marker='o', ms=4.2, lw=1.8, label=lab)
ax2.set(xlabel='distillation round', ylabel='exact duplicates (% of 150,000)', ylim=(-4, 104))
ax2.set_title('(b) Memorisation', loc='left', fontsize=11)
ax2.legend(frameon=False, fontsize=8.3, loc='upper left')
ax2.annotate('the 1-in-250 loop never emits\na single duplicate, at any round',
             (4.1, 3), xytext=(0, 26), textcoords='offset points', fontsize=8.5,
             color=GREY, ha='center',
             arrowprops=dict(arrowstyle='->', color=GREY, lw=1))

for ext in ('svg', 'pdf', 'png'):
    fig.savefig(OUT / f'selective-collapse.{ext}', dpi=180, bbox_inches='tight')
plt.close(fig)
print('wrote selective-collapse.{svg,pdf,png}')
