"""Build the confound-correction paragraphs, numbers read from the result JSON."""
import json, os, pathlib, glob
# Results directory: set GENOME_JEPA_RESULTS, or drop the result JSONs next to this file.
R = pathlib.Path(os.environ.get('GENOME_JEPA_RESULTS', pathlib.Path(__file__).resolve().parent))


def flat(p):
    d = json.load(open(p)); out = {}
    if isinstance(d.get('runs'), dict):
        for k, v in d['runs'].items():
            if isinstance(v.get('rounds'), dict): out.setdefault(k, {}).update(v['rounds'])
    else:
        for k, v in d.items():
            if k != 'seconds': out.setdefault(k, {}).update(v)
    return out


dev, own = {}, {}
for f in glob.glob(str(R / 'd15_dev_*.json')): dev.update(flat(f))
for f in glob.glob(str(R / 'own_d15_*.json')): own.update(flat(f))
dev.update(flat(str(R / 'k1_dev_k1_C_s0.json'))); own.update(flat(str(R / 'own_k1_C_s0.json')))
dev.update(flat(str(R / 'd23_dev_kl000.json')))

a = lambda run, r: dev[run][str(r)]['oracle1_median']
n = dict(
    d15_r5=a('d15_C_s0', 5), k1_r5=a('k1_C_s0', 5), k1_r3=a('k1_C_s0', 3), k1_r4=a('k1_C_s0', 4),
    d15_r3=a('d15_C_s0', 3), d23_r3=a('d23_kl000_C_s0', 3),
    k1_dup_r3=own['k1_C_s0']['3']['exact_duplicate_frac'],
    d15_dup_max=max(own['d15_C_s0'][r]['exact_duplicate_frac'] for r in own['d15_C_s0']),
    d15_zero_through=max(int(r) for r in own['d15_C_s0']
                         if all(own['d15_C_s0'][str(q)]['exact_duplicate_frac'] == 0
                                for q in range(int(r) + 1))),
    target=5.560, seq_per_s=20000 / 125.9, minutes_750k=750000 / (20000 / 125.9) / 60,
    gpuh=750000 / (20000 / 125.9) / 60 * 6 / 60,
)
json.dump(n, open('numbers-confound.json', 'w'), indent=1)

html = f"""<h3>A mistake in that experiment, and what it leaves open</h3>
<p>The run above changed <em>two</em> things at once, and I did not notice until I went back to the
trajectories. To make the loop five times more selective I shrank the kept set from 600 sequences to
120, holding the pool at 150,000. Selectivity and kept-set size moved together — and they pull in
opposite directions.</p>
<p>Pulled apart, the picture reverses. <strong>Selectivity does what it was supposed to do.</strong>
At an identical gradient budget, the selective loop reaches {n['k1_r3']:.2f} activity by round&nbsp;3
and <strong>{n['k1_r5']:.2f} by round&nbsp;5</strong>, passing the published DRAKES figure of
{n['target']:.2f}; the ordinary loop is at {n['d15_r3']:.2f} and {n['d15_r5']:.2f} over the same
rounds and needs roughly ten to approach it. The acceleration is real and large.</p>
<p><strong>And the collapse is not caused by selectivity at all.</strong> It is caused by the kept
set being too small to constrain the fine-tuning: 600 sequences over 5 epochs produce
<em>no duplicate at all through round&nbsp;{n['d15_zero_through']}</em>, while 120 over 25 epochs —
the same number of gradient steps — reach {n['k1_dup_r3']*100:.1f}% duplicates by round&nbsp;3. The
less selective loop does narrow eventually, but only past round&nbsp;10, long after the rounds that
matter here.</p>
<p>So the configuration that matters was never run: <strong>high selectivity with a kept set already
known to be safe</strong>. That needs a bigger generation pool rather than a smaller kept set —
750,000 generated, 600 kept — and it is the one setting where the loop might reach DRAKES-level
activity <em>before</em> the baseline has caught up, which is the only way both targets can hold at
once.</p>
<p>Profiling the sampler to cost this out turned up a real inefficiency — it synchronised GPU to
CPU once per generated sequence per token instead of once per step — and fixing it made generation
<strong>1.7× faster with bit-identical output</strong>, so no earlier number moves. That brings the
run to {n['minutes_750k']:.0f} minutes per round and about {n['gpuh']:.0f} GPU-hours, and
<strong>it is now running</strong>.</p>
<p>So the honest status of the second target is <strong>unresolved, and under test</strong> — not
closed. The earlier claim that it was out of reach at any setting of this knob was my own
over-reading of a confounded experiment, and it is withdrawn.</p>"""
open('section-confound.html', 'w').write(html)
print(json.dumps(n, indent=1)); print('\nwrote section-confound.html')
