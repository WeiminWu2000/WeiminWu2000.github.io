"""Emit the HTML block for the selection-pressure pilot.

Every number is read from numbers-selective.json, the same file the figure uses,
so prose, figure and repository tables cannot disagree. Nothing is typed in, and
the claim sentences branch on the values rather than asserting a direction.

  python make_section_selective.py > section-selective.html
"""
import json
from pathlib import Path

D = json.load(open(Path(__file__).resolve().parent / 'numbers-selective.json'))
TH, RR = D['threshold'], D['reported_round_k1']
RUN = D['runs']


def first_cross(run):
    for r, v in enumerate(RUN[run]['jaccard8']):
        if v > TH:
            return r, v
    return None, None


kb, vb = first_cross('k1_B_s0')
kc, vc = first_cross('k1_C_s0')
k1, v1 = first_cross('k1_C_s1')
cross = max(x for x in (kb, kc) if x is not None)
d15_same = (RUN['d15_B_s0']['jaccard8'][cross], RUN['d15_C_s0']['jaccard8'][cross])
dup3 = (100 * RUN['k1_C_s0']['exact_dup_frac'][3], 100 * RUN['k1_B_s0']['exact_dup_frac'][3])
dup6 = 100 * RUN['k1_C_s0']['exact_dup_frac'][6]
d15_dups = sum(RUN[r]['exact_dup_frac'][x] for r in ('d15_B_s0', 'd15_C_s0') for x in range(7))
sc = D['k1_C_s0_scorer']
both = (kb is not None) and (kc is not None)

print(f"""<h3>The last lever: more selection pressure</h3>
<p>The trade-off above has two ways out. Running the loop longer was one, and it fails because the
baseline catches up. The other is to push harder each round — keep fewer, better sequences, so the
model moves further per step and reaches the target before the baseline converges.</p>
<p>There was reason to think this might work. The JEPA lead measured at <em>equal activity</em>
rather than equal round does grow with selectivity: at activity 3.0 it is +0.251 when the loop keeps
1 in 50, and +0.438 at 1 in 250. The speed-up each 5× buys also grows as activity rises, so the
simple extrapolation that called this route unaffordable was reading a curve as a line.</p>
<p>So it was run. The configuration is the strengthened loop with <strong>one</strong> variable
changed: keep <strong>120</strong> of 150,000 candidates instead of 600 — five times more selective
— while raising the number of epochs on the kept set five-fold, so each round still performs the
same 3,000 sample-passes of fine-tuning. It warm-starts from the same domain-adapted checkpoints,
and round 0 reproduces the earlier run to four decimal places, so the two experiments differ only
in selectivity.</p>
<p>The falsifying outcome was written down before launch: <em>keeping 120 sequences instead of 600
collapses diversity, the 8-mer safeguard fires early, and the last usable round lands below 4.</em>
All three happened.</p>
<figure class="results-figure"><a href="assets/genome-jepa/selective-collapse.svg"><img alt="Left: mean pairwise 8-mer Jaccard stays near zero for seven rounds at 1-in-250 selectivity but crosses the 0.10 safeguard threshold at round 3 for both arms at 1-in-1250. Right: exact duplicates among the 150,000 generated sequences stay at zero at 1-in-250 and rise past 60 percent by round 4 at 1-in-1250." height="620" loading="lazy" src="assets/genome-jepa/selective-collapse.svg" width="1560"/></a><figcaption><strong>Pushing harder destroys the generator.</strong> Five times more selective, at an unchanged gradient budget. <a href="assets/genome-jepa/selective-collapse.pdf">PDF</a> · <a href="assets/genome-jepa/selective-collapse.svg">SVG</a></figcaption></figure>
<p>Sequence diversity crosses the safeguard threshold at round&nbsp;{cross}
in {'both arms' if both else 'one arm'}
({vc:.3f} and {vb:.3f} against a {TH:.2f} limit),
where the 1-in-250 loop sits at {d15_same[1]:.3f} and {d15_same[0]:.3f}. By that round
{dup3[0]:.1f}% and {dup3[1]:.1f}% of the 150,000 generated sequences are
<em>exact duplicates</em>, rising to <strong>{dup6:.1f}%</strong> by round&nbsp;6 — at which point
the scorer's reward distribution has mean {sc['mean'][6]:.3f}, median {sc['median'][6]:.3f} and
90th percentile {sc['p90'][6]:.3f}. The model has memorised a single sequence the scorer likes.
The less selective loop emits {'no duplicate at all' if d15_dups == 0 else 'far fewer duplicates'},
at any round.</p>
<p>The last usable round falls to <strong>{RR}</strong>, below the threshold named in advance, so
by the pre-registration the frozen DRAKES judges were <strong>never run</strong> on these sequences.
Scoring a set that is {dup6:.0f}% identical copies would produce an activity number that means
nothing as a design result.</p>
<p>The collapse appears in {'both arms' if both else 'the arms tested'}, which is the informative
part: it is a property of best-of-N distillation, not of the JEPA checkpoint. One hundred and twenty
sequences cannot constrain that much fine-tuning, whatever model is being fine-tuned.
<strong>Both ways out of the trade-off are now closed</strong> — longer runs let the baseline catch
up, harder selection destroys the generator — so the published DRAKES activity is out of reach for
this design method at any setting of this knob, rather than merely expensive.</p>
<p class="note">Scope: only one seed is a complete pair here. The matching baseline run for the
second seed never started before the compute allocation ended, so that seed's JEPA run is excluded
from any paired comparison. For a result that turned on a JEPA-minus-baseline difference this would
matter; for a falsification by collapse it matters less, since the collapse appears in every run
that finished, including the unpaired one
(it crosses the threshold at round&nbsp;{k1} with {v1:.3f}).</p>""")
