"""Build the KL-anchor paragraphs for the blog, numbers read from the result JSON.

Run from this directory.  Writes numbers-anchor.json and section-anchor.html.
No number in the output is typed by hand.
"""
import json, os, pathlib
# Results directory: set GENOME_JEPA_RESULTS, or drop the result JSONs next to this file.
R = pathlib.Path(os.environ.get('GENOME_JEPA_RESULTS', pathlib.Path(__file__).resolve().parent))


def flat(p):
    d = json.load(open(R / p)); out = {}
    if isinstance(d.get('runs'), dict):
        for k, v in d['runs'].items():
            if isinstance(v.get('rounds'), dict): out.setdefault(k, {}).update(v['rounds'])
    else:
        for k, v in d.items():
            if k != 'seconds': out.setdefault(k, {}).update(v)
    return out


own = {s: flat(f'own_d23_{s}.json')[f'd23_{s}_C_s0'] for s in ('kl000', 'kl002', 'kl020')}
dev = {s: flat(f'd23_dev_{s}.json')[f'd23_{s}_C_s0'] for s in ('kl000', 'kl002', 'kl020')}

# best round at which the diversity safeguard still passes, per route
import glob
d15d, d15o = {}, {}
for f in glob.glob(str(R / 'd15_dev_*.json')): d15d.update(flat(f))
for f in glob.glob(str(R / 'own_d15_*.json')): d15o.update(flat(f))


def best_valid(D, O, thr=0.10):
    c = [(int(r), D[r]['oracle1_median']) for r in D
         if r in O and O[r]['pairwise_jaccard8_mean'] <= thr]
    return max(c, key=lambda t: t[1])


d15_best = [best_valid(d15d[f'd15_C_s{s}'], d15o[f'd15_C_s{s}'])[1] for s in range(3)]
n = dict(
    jac_kl0_r4=own['kl000']['4']['pairwise_jaccard8_mean'],
    jac_kl002_r4=own['kl002']['4']['pairwise_jaccard8_mean'],
    jac_kl02_r4=own['kl020']['4']['pairwise_jaccard8_mean'],
    jac_kl02_r5=own['kl020']['5']['pairwise_jaccard8_mean'],
    dup_kl0_r5=own['kl000']['5']['exact_duplicate_frac'],
    dup_kl02_max=max(own['kl020'][r]['exact_duplicate_frac'] for r in own['kl020']),
    dup_kl02_n=round(max(own['kl020'][r]['exact_duplicate_frac'] * own['kl020'][r]['n']
                         for r in own['kl020'])),
    dup_kl02_pool=max(own['kl020'][r]['n'] for r in own['kl020']
                      if own['kl020'][r]['exact_duplicate_frac'] > 0),
    act_kl02_best=best_valid(dev['kl020'], own['kl020'])[1],
    act_kl02_r5=dev['kl020']['5']['oracle1_median'],
    act_d15_mean=sum(d15_best) / len(d15_best),
    act_d15_max=max(d15_best),
)
json.dump(n, open('numbers-anchor.json', 'w'), indent=1)

html = f"""<p>One objection stands out here, and it has a name. DRAKES does not do best-of-N
distillation at all: it optimises the reward with a <em>KL penalty</em> holding the model near where
it started. A penalty like that is the textbook cure for exactly this failure. An earlier comparison
in this project had tested one and found nothing — but those runs kept 1 in 50 and never collapsed,
so there was nothing for the penalty to hold back. The cure had been tested only where the disease
was absent.</p>
<p>So it was run properly: the collapsing configuration, three times, differing only in the strength
of the anchor. It works. At the strongest setting, diversity never moves — {n['jac_kl02_r4']:.3f} at
round&nbsp;4 against the {n['jac_kl0_r4']:.3f} of the unanchored control — and the model emits
only <strong>{n['dup_kl02_n']} exact duplicates in {n['dup_kl02_pool']:,}</strong> sequences at a
single round, and none at any other, where the control reaches
{n['dup_kl0_r5']*100:.0f}%.</p>
<p>It also does not help. The anchor strong enough to stop the memorisation holds the model so close
to its starting point that the best activity it reaches, at a round that still passes the diversity
safeguard, is <strong>{n['act_kl02_best']:.2f}</strong> — against
<strong>{n['act_d15_mean']:.2f}</strong> for the ordinary, less selective loop that needs no anchor
at all. By the next round it is falling ({n['act_kl02_r5']:.2f}), so waiting does not recover it.
The anchor converts a collapse into a standstill.</p>
<p class="note">A correction worth recording: the falsifying outcome written down before this run
said <em>no anchor strength keeps diversity intact while the reward still climbs</em>, and the
strongest anchor satisfies that as written — the reward does climb, just slowly. That bar was set
too low. The bar that matters is reaching higher activity at a usable round than the method already
reaches without any anchor, and by that bar every setting fails. Read literally, the criterion as
written would have licensed calling this a rescue.</p>"""
open('section-anchor.html', 'w').write(html)
print(json.dumps(n, indent=1))
print('\nwrote numbers-anchor.json and section-anchor.html')
