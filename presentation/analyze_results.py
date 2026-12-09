import csv
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
args = [a for a in sys.argv[1:] if a != '--extra']
source = Path(args[0]) if args else root / 'DS397_experiment_summary.txt'

# read logs or the exported txt
if source.is_dir():
    blocks = {}
    for p in source.rglob('*'):
        if p.is_file() and p.name in ['summary.txt', 'runtime.csv']:
            blocks['log/' + p.relative_to(source).as_posix()] = p.read_text()
else:
    parts = re.split(r'(?m)^={20,}\n(log/[^\n]+)\n={20,}\n', source.read_text())
    blocks = dict(zip(parts[1::2], parts[2::2]))

systems = ['kosir', 'menten']
studies = ['noise', 'sampling', 'experiments']
runs = ['kosir_clean_timed', 'menten_clean']
runs += [f'{s}_{a}' for s in systems for a in studies]

# true coeffs, in species order
truth = {
    'kosir': [{'x0': -15.693, 'x2': 5.743, 'x3': 1.535},
              {'x0': 8.566}, {'x0': 1.191, 'x2': -5.743},
              {'x0': 10.219, 'x3': -1.535}],
    'menten': [{'x0*x1': -.1, 'x2': .2}, {'x0*x1': -.1, 'x2': .5},
               {'x0*x1': .1, 'x2': -.5}, {'x2': .3}]
}

rows = []
for path, body in blocks.items():
    if not path.endswith('/runtime.csv'):
        continue
    p = path.split('/')
    if p[1] not in runs:
        continue
    runtime = next(csv.DictReader(body.strip().splitlines()))
    runtime = {k: v if k in ['system', 'method'] else float(v)
               for k, v in runtime.items()}
    assert runtime['valid_models'] == 1, path

    # old runs get appened to summary.txt so use the last one
    text = blocks[path.replace('runtime.csv', 'summary.txt')]
    lines = text.rsplit('Hyperparameter Optimization Results', 1)[-1].splitlines()
    metrics = {}
    learned = None
    for header, line in zip(lines, lines[1:]):
        cols = header.strip().rstrip('\\').split()
        if not cols or not line.lstrip().startswith('0 '):
            continue
        if cols[0] in ['optimizer__threshold', 'feature_library__degree',
                       'r2_test_pred', 'r2_train_sim']:
            values = line.split()[1:]
            assert len(cols) == len(values), path
            for k, v in zip(cols, values):
                if v not in ['True', 'False']:
                    metrics[k] = float(v)
        if cols == ['coefficients']:
            learned = []
            for part in re.findall(r'\{([^}]+)\}', line):
                pairs = re.findall(r'([\w*]+):\s*([+\-\d.eE]+)', part)
                learned.append({k: float(v) for k, v in pairs})

    assert learned is not None and len(learned) == 4, path
    actual = []
    pred = []
    for a, b in zip(truth[runtime['system']], learned):
        for k in sorted(set(a) | set(b)):
            actual.append(a.get(k, 0))
            pred.append(b.get(k, 0))
    actual = np.array(actual)
    pred = np.array(pred)
    tp = sum((actual != 0) & (pred != 0))
    fp = sum((actual == 0) & (pred != 0))
    fn = sum((actual != 0) & (pred == 0))
    assert tp + fp == metrics['complexity'], path
    metrics['term_f1'] = 2 * tp / (2 * tp + fp + fn)
    metrics['coefficient_rel_error'] = np.linalg.norm(pred - actual) / np.linalg.norm(actual)
    rows.append(dict(run=p[1], study=p[4], condition=float(p[5]),
                     **runtime, **metrics, tp=tp, fp=fp, fn=fn))

df = pd.DataFrame(rows).sort_values(['system', 'run', 'condition', 'method'])
assert len(df) == 104, 'Expected 104 timed results'
df.to_csv(root / 'metrics.csv', index=False)
print(df.groupby('run').size())

# keep the same colors for each comparision
methods = ['sindy', 'unconstraint', 'massbalance', 'chemistry']
labels = ['SINDy', 'DF: unconstrained', 'DF: mass balance', 'DF: chemistry']
colors = ['#d55e00', '#0072b2', '#009e73', '#cc79a7']
markers = ['o', 's', '^', 'D']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                     'axes.titlesize': 12, 'axes.labelsize': 11,
                     'xtick.labelsize': 10, 'ytick.labelsize': 10,
                     'legend.fontsize': 10, 'axes.spines.top': False,
                     'axes.spines.right': False, 'figure.facecolor': 'white',
                     'savefig.facecolor': 'white'})
figdir = root / 'figures'
figdir.mkdir(exist_ok=True)
metrics_to_plot = {
    'complexity': ('Nonzero coefficients', False),
    'MSE_Prediction': ('Prediction MSE', True),
    'MSE_Integration': ('Simulation MSE', True),
    'AIC': ('Reported AIC', False),
    'runtime_seconds': ('Elapsed time (s)', False)
}
# extra metrics if we need them later
if '--extra' in sys.argv:
    metrics_to_plot['coefficient_rel_error'] = ('Relative coefficient error', True)
    metrics_to_plot['term_f1'] = ('Equation-term F1', False)
xlabels = ['Noise SD', 'Sampling interval', 'Number of trajectories']
for study, xlabel in zip(studies, xlabels):
    for metric, (ylabel, logscale) in metrics_to_plot.items():
        fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.25))
        for ax, system, title in zip(axes, systems, ['Kosir', 'Michaelis–Menten']):
            sub = df[df.run == f'{system}_{study}']
            levels = sorted(sub.condition.unique())
            xpos = np.arange(len(levels))
            for method, label, color, marker in zip(methods, labels, colors, markers):
                a = sub[sub.method == method].sort_values('condition')
                assert list(a.condition) == levels
                ax.plot(xpos, a[metric], color=color, marker=marker,
                        ms=4.5, lw=1.5, label=label)
            if logscale:
                ax.set_yscale('log')
            if metric == 'complexity':
                ax.axhline(8 if system == 'kosir' else 7, ls=':', lw=1, color='0.35')
                ax.set_ylim(bottom=0)
            if metric == 'term_f1':
                ax.set_ylim(0, 1.06)
            if metric == 'runtime_seconds':
                ax.set_ylim(bottom=0)
            ax.set_title(title)
            ax.set_ylabel(ylabel)
            ax.set_xlabel(xlabel)
            ax.set_xticks(xpos, [f'{x:g}' for x in levels])
            ax.grid(axis='y', alpha=.22)
        handles, legendlabels = axes[0].get_legend_handles_labels()
        fig.legend(handles, legendlabels, loc='upper center', bbox_to_anchor=(.5, .99),
                   ncol=4, frameon=False, columnspacing=1.1, handlelength=1.8)
        fig.subplots_adjust(left=.10, right=.985, bottom=.18, top=.77, wspace=.40)
        fig.savefig(figdir / f'{study}_{metric}.png', dpi=300)
        plt.close(fig)
print('Saved metrics.csv and', len(studies) * len(metrics_to_plot), 'plots to', root)
