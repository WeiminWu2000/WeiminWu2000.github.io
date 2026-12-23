"""Figures for the strengthened design loop.

Values are not typed in here: they are read from numbers-strong.json, which
tools/blog_numbers.py in the Genome_JEPA repository emits directly from the
result tables. The reported round comes from the pre-registered guard output,
not from this script.

  python plot_strong.py
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
D = json.load(open(OUT / 'numbers-strong.json'))
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.titlesize': 12, 'svg.fonttype': 'none',
                     'pdf.fonttype': 42, 'savefig.facecolor': 'white'})
COLORS = ['#566372', '#367FA3', '#8754A2']
LABELS = ['Original (A)', 'CPT (B)', 'CPT + JEPA (C)']
ORDER = ['Predicted activity', 'Predicted accessibility (%)',
         '3-mer correlation', 'JASPAR motif correlation']


def save(fig, name):
    for ext in ('svg', 'pdf', 'png'):
        fig.savefig(OUT / f'{name}.{ext}', dpi=180, bbox_inches='tight')
    plt.close(fig)


def pad(lo, hi, f=0.18):
    s = (hi - lo) * f or abs(hi) * 0.1 or 1.0
    return lo - s, hi + s


# ---- figure 1: the four metrics, same layout as the primary experiment -------
fig, axes = plt.subplots(2, 2, figsize=(10, 7.1))
fig.subplots_adjust(top=.87, bottom=.17, hspace=.52, wspace=.3)
fig.suptitle('Genome-JEPA with an honest in-loop scorer', fontsize=17, fontweight='bold', y=.98)
for letter, ax, label in zip('abcd', axes.flat, ORDER):
    m = D['metrics'][label]
    ref = m['drakes_ref']
    means = [m[a]['mean'] for a in 'ABC']
    sds = [m[a]['sd'] or 0.0 for a in 'ABC']
    ax.axhline(ref, color='#8B8377', ls='--', lw=1.3, label='DRAKES (published reference)')
    for i, (mu, sd) in enumerate(zip(means, sds)):
        ax.errorbar(i, mu, yerr=sd, fmt='o', color=COLORS[i], capsize=4, markersize=7, lw=1.6, zorder=3)
        ax.annotate(f'{mu:.1f}' if letter == 'b' else f'{mu:.3f}', (i, mu),
                    xytext=(9, 0), textcoords='offset points', va='center', fontsize=9)
    lo = min(means[i] - sds[i] for i in range(3) if True); lo = min(lo, ref)
    hi = max(means[i] + sds[i] for i in range(3) if True); hi = max(hi, ref)
    ax.set(xticks=range(3), xticklabels=LABELS, xlim=(-.5, 2.7), ylim=pad(lo, hi))
    ax.set_title(f'{letter}  {label}', loc='left', fontweight='bold')
    ax.grid(axis='y', alpha=.18); ax.tick_params(axis='x', labelsize=9)
axes[0, 0].legend(loc='upper left', frameon=False, fontsize=8)
n = len(D['seeds'])
fig.text(.09, .045,
         f"Strengthened loop: round {D['round']}; mean ± SD across {n} paired seeds. Higher is better for all four metrics.\n"
         "DRAKES is a published reference with a different model and optimizer, not a matched experimental arm.\n"
         "Activity and accessibility are model predictions; sequence correlations are resemblance measures, not functional validation.",
         fontsize=9, color='#555')
save(fig, 'strong-design-results')

# ---- figure 2: paired seeds, C vs B and C vs A -------------------------------
act = D['metrics']['Predicted activity']
a_, b_, c_ = (np.array(act[k]['per_seed']) for k in 'ABC')
seedcolors = ['#246A8B', '#947A35', '#62765C']
fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
fig.subplots_adjust(top=.78, bottom=.25, wspace=.35)
fig.suptitle('Separating the two comparisons', fontsize=13, fontweight='bold', y=.97)
for i in range(len(c_)):
    axes[0].plot([0, 1], [b_[i], c_[i]], 'o-', color=seedcolors[i % 3], lw=1.5, label=f'Seed {i}')
    axes[1].plot([0, 1], [a_[i], c_[i]], 'o-', color=seedcolors[i % 3], lw=1.5)
cb, ca = act['C-B'], act['C-A']
lo, hi = pad(min(a_.min(), b_.min(), c_.min()), max(a_.max(), b_.max(), c_.max()), .12)
for ax, names, title in zip(axes,
                            [['CPT (B)', 'CPT + JEPA (C)'], ['Original (A)', 'CPT + JEPA (C)']],
                            [f"a  C vs B: {cb['wins']} of {cb['n']} seeds improve",
                             f"b  C vs A: {ca['wins']} of {ca['n']} seeds improve"]):
    ax.set(xticks=[0, 1], xticklabels=names, xlim=(-.25, 1.25), ylim=(lo, hi), ylabel='Predicted activity')
    ax.set_title(title, loc='left', fontweight='bold'); ax.grid(axis='y', alpha=.18)
axes[0].legend(frameon=False, fontsize=9, loc='upper left')
fig.text(.09, .05,
         f"Each line connects the same seed at round {D['round']}.  "
         f"C − B: mean {cb['mean']:+.3f}" + (f", paired t-test p = {cb['p_ttest']:.3f}" if 'p_ttest' in cb else '') + ".\n"
         f"C − A: mean {ca['mean']:+.3f}" + (f", p = {ca['p_ttest']:.3f}" if 'p_ttest' in ca else '') +
         f".  {n} seeds; the two comparisons answer different questions and are reported separately.",
         fontsize=9, color='#555')
save(fig, 'strong-paired-seeds')
print('wrote strong-design-results.{svg,pdf,png} and strong-paired-seeds.{svg,pdf,png}')

# ---- figure 3: pooled across every configuration ----------------------------
# One paired unit = one (configuration, seed).  Each configuration is read at its
# own pre-registered round, taken from that configuration's guard output.
P = D['pooled']
fig, axes = plt.subplots(1, 4, figsize=(11.5, 4.3))
fig.subplots_adjust(top=.76, bottom=.27, wspace=.55)
fig.suptitle(f"JEPA vs NTP-only continued pre-training, pooled over {P['n_units']} paired units",
             fontsize=13, fontweight='bold', y=.97)
rng = np.random.default_rng(0)
for letter, ax, label in zip('abcd', axes, ORDER):
    cb = P['metrics'][label]['C-B']
    v = np.array(cb['per_unit'])
    x = rng.uniform(-.13, .13, len(v))
    ax.axhline(0, color='#8B8377', lw=1.1)
    ax.scatter(x, v, s=26, color=COLORS[2], alpha=.75, zorder=3, edgecolor='none')
    ax.errorbar(0, v.mean(), yerr=v.std(ddof=1) / np.sqrt(len(v)), fmt='_', color='#2F2A24',
                markersize=26, capsize=6, lw=2, zorder=4)
    p = cb.get('p_ttest')
    ax.set_title(f'{letter}  {label}', loc='left', fontweight='bold', fontsize=10)
    ax.set_xlim(-.35, .35); ax.set_xticks([])
    ax.set_ylabel('C − B  (paired)')
    ax.grid(axis='y', alpha=.18)
    ax.set_xlabel(f"{v.mean():+.3f}   {cb['wins']}/{cb['n']}" + (f"   p = {p:.3f}" if p is not None else ''),
                  fontsize=9.5, color='#2F2A24', labelpad=8)
fig.text(.075, .045,
         f"One point = one (configuration, seed) pair, {P['n_units']} in all across {len(P['configs'])} configurations "
         f"({', '.join(P['configs'])}).\n"
         "Each configuration is read at its own pre-registered round; the black bar is the mean ± standard error, "
         "p from a paired t-test.\nAbove zero favours CPT + JEPA.",
         fontsize=9, color='#555')
save(fig, 'strong-pooled-cb')
print('wrote strong-pooled-cb.{svg,pdf,png}')

# ---- figure 4: the two targets move in opposite directions -------------------
T = D['trajectory']
rr = np.array(T['rounds'])
act = T['metrics']['Predicted activity']
cb = [d['mean'] for d in T['C_minus_B']['Predicted activity']]
cbw = [d['wins'] for d in T['C_minus_B']['Predicted activity']]
ref = D['metrics']['Predicted activity']['drakes_ref']
R0 = D['round']
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
fig.subplots_adjust(top=.80, bottom=.24, wspace=.28)
fig.suptitle('The two targets are not reachable at the same round',
             fontsize=13, fontweight='bold', y=.97)

ax = axes[0]
for arm, lab, col in zip('ABC', LABELS, COLORS):
    ax.plot(rr, act[arm], 'o-', color=col, lw=1.8, markersize=4, label=lab)
ax.axhline(ref, color='#8B8377', ls='--', lw=1.3)
ax.annotate(f'DRAKES {ref:.3f}', (rr[-1], ref), xytext=(-4, 6), textcoords='offset points',
            fontsize=8.5, color='#6B6357', ha='right')
ax.axvline(R0, color='#B04A3C', lw=1.1, ls=':')
ax.annotate(f'reported\nround {R0}', (R0, ax.get_ylim()[0]), xytext=(4, 12),
            textcoords='offset points', fontsize=8.5, color='#B04A3C')
ax.set(xlabel='distillation round', ylabel='Predicted activity', xticks=rr[::2])
ax.set_title('a  activity climbs with rounds', loc='left', fontweight='bold', fontsize=10)
ax.legend(frameon=False, fontsize=8.5, loc='upper left'); ax.grid(alpha=.18)

ax = axes[1]
ax.axhline(0, color='#8B8377', lw=1.1)
ax.plot(rr, cb, 'o-', color=COLORS[2], lw=1.8, markersize=4)
for x, y, w in zip(rr, cb, cbw):
    if w == 3:
        ax.plot(x, y, 'o', color=COLORS[2], markersize=9, mfc='none', mew=1.6)
ax.axvline(R0, color='#B04A3C', lw=1.1, ls=':')
above = [x for x, v in zip(rr, act['C']) if v > ref]
if above:
    ax.axvspan(min(above) - .5, rr[-1] + .4, color='#C9B89A', alpha=.22)
    ax.annotate('C above DRAKES\non activity here', (min(above) + .1, max(cb) * .78),
                fontsize=8.5, color='#6B6357')
ax.set(xlabel='distillation round', ylabel='C − B  (predicted activity)', xticks=rr[::2])
ax.set_title('b  the JEPA advantage decays', loc='left', fontweight='bold', fontsize=10)
ax.grid(alpha=.18)
fig.text(.075, .035,
         'Ringed points: all three seeds improve. Best-of-N distillation against a fixed scorer converges to that '
         "scorer's optimum from any\nstarting point, so the baseline catches up; JEPA buys a head start, not a higher "
         'ceiling. The judge covered rounds 0–10 in one run.',
         fontsize=8.8, color='#555')
save(fig, 'strong-trajectory')
print('wrote strong-trajectory.{svg,pdf,png}')
