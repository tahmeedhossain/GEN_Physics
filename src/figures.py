"""
figures.py -- the four report figures of the complete epistemic network of physics (plain matplotlib).

Usage: python3 figures.py   (runs engine.run on ../data, writes ../out/figures/*.png)
Each make_* function takes the result dict of engine.run and returns (fig, title_check) so that a caller
can inspect or check the figure before saving.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

PHASES = ['observe', 'deficit', 'hypothesize', 'restructure', 'predict', 'falsify', 'calibrate',
          'reduce', 'cluster', 'descend']
INK = '#1f1f1f'
GREY = '#6a6a6a'
LAYER = {'O0': '#1b6ca8', 'M0': '#c4561d', 'S0': '#2e8b57'}


def style():
    plt.rcParams.update({
        'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
        'legend.fontsize': 8, 'axes.titlelocation': 'left', 'axes.titleweight': 'normal',
        'axes.spines.top': False, 'axes.spines.right': False, 'xtick.direction': 'out', 'ytick.direction': 'out',
        'savefig.dpi': 400, 'savefig.bbox': 'tight', 'pdf.fonttype': 42, 'ps.fonttype': 42})


def letter(ax, s, dx=-0.12, dy=1.02):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=10, fontweight='bold', va='bottom', ha='left')


def end_labels(ax, xs, ys, labels, colors):
    for x, y, lab, c in zip(xs, ys, labels, colors):
        ax.annotate(lab, (x[-1], y[-1]), xytext=(4, 0), textcoords='offset points', va='center', fontsize=9, color=c)


def strip_median(ax, names, values, color='#4d6f8f', jitter=0.12, seed=0):
    rng = np.random.default_rng(seed)
    for i, v in enumerate(values):
        v = np.asarray(v, float)
        c = color[i] if isinstance(color, (list, tuple)) else color
        ax.scatter(i + rng.uniform(-jitter, jitter, len(v)), v, s=8, color=c, alpha=0.6, lw=0, zorder=2)
        if len(v):
            ax.plot([i - 0.25, i + 0.25], [np.median(v)] * 2, color=INK, lw=2, zorder=3)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names)


LAYER_ORDER = [('S', 'State spaces'), ('M', 'Models'), ('O', 'Observables')]
TIERS_OF = {'S': [0, 1], 'M': [0, 1, 2, 3], 'O': [0, 1]}
DASH = {0: '-', 1: '--', 2: ':', 3: '-.'}


def make_growth(res):
    m = pd.DataFrame(res['metrics'])
    m = m[m.year >= 1600]
    yrs, cl = m.year.values, m.closure.values
    stay = next(int(yrs[i]) for i in range(len(yrs)) if (cl[i:] >= 0.85).all())
    # share of higher-tier nodes (tiers 1-3) of each layer that arrived after 1900
    abst = pd.DataFrame(res['abst'])
    share_after = {L: float((abst[abst.layer == L].year > 1900).mean()) for L, _ in LAYER_ORDER}
    fig = plt.figure(figsize=(7.2, 5.0))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.25, 1], hspace=0.55, wspace=0.42)
    axes = [fig.add_subplot(gs[0, i]) for i in range(3)]
    for i, (L, name) in enumerate(LAYER_ORDER):
        ax = axes[i]
        labs = []
        for t in TIERS_OF[L]:
            v = m[f'{L}{t}'].values.astype(float)
            ok = v >= 1
            ax.plot(m.year.values[ok], v[ok], color=LAYER[f'{L}0'], ls=DASH[t], lw=1.6 if t == 0 else 1.3)
            labs.append([np.log10(v[ok][-1]), f'tier {t}'])
        labs.sort()
        for j in range(1, len(labs)):
            if labs[j][0] - labs[j - 1][0] < 0.34:
                labs[j][0] = labs[j - 1][0] + 0.34
        for yv, txt in labs:
            ax.text(2032, 10 ** yv, txt, va='center', fontsize=8, color=LAYER[f'{L}0'])
        ax.set_yscale('log')
        ax.set_ylim(0.8, 1200)
        ax.set_xlim(1600, 2026)
        ax.set_xticks([1700, 1850, 2000])
        ax.set_yticks([1, 10, 100, 1000])
        ax.set_yticklabels(['1', '10', '100', '1000'] if i == 0 else [])
        ax.text(0.0, 1.03, name, transform=ax.transAxes, fontsize=9, color=LAYER[f'{L}0'], fontweight='bold', va='bottom')
        if i == 0:
            ax.set_ylabel('Nodes present')
    lo = min(share_after.values())
    fig.text(0.07, 0.985, f'Each layer by tier: at least {int(100 * lo)}% of the higher-tier nodes of every layer arrived after 1900',
             fontsize=9, va='top', ha='left')
    b = fig.add_subplot(gs[1, :])
    b.plot(m.year, m.closure, color=INK, lw=1.3)
    b.set_xlabel('Year')
    b.set_ylabel('Fraction with\na full account')
    b.set_title(f'Closure has stayed at or above 0.85 since {stay}')
    b.set_xlim(1600, 2026)
    b.set_ylim(min(0.4, float(m.closure.min()) - 0.03), 1.0)
    letter(axes[0], 'a', dx=-0.42, dy=1.12)
    letter(b, 'b', dx=-0.1)
    return fig, dict(stay=stay, closure_2026=float(m[m.year == 2026].closure.iloc[0]), share_after=share_after)


def make_phases(res):
    ev = pd.DataFrame(res['events'])
    ev = ev[ev.year >= 1600].copy()
    bins = list(range(1600, 2026, 25)) + [2027]
    labels = [f'{b0}-{b1 - 1}' if b1 != 2027 else f'{b0}-2026' for b0, b1 in zip(bins[:-1], bins[1:])]
    ev['bin'] = pd.cut(ev.year, bins=bins, right=False, labels=labels)
    H = ev.pivot_table(index='phase', columns='bin', values='rule', aggfunc='count', observed=False) \
        .reindex(PHASES).fillna(0).astype(int)
    share = H / H.sum(axis=0).replace(0, np.nan)
    full = [l for l in labels if int(l.split('-')[0]) >= 1900 and l != '2025-2026']
    nmin = min(int((H[l] > 0).sum()) for l in full)
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    vmax = float(np.nanmax(share.values))
    im = ax.imshow(share.values, aspect='auto', cmap='viridis', vmin=0, vmax=vmax)
    for i in range(H.shape[0]):
        for j in range(H.shape[1]):
            s = share.values[i, j]
            s = 0 if s != s else s
            ax.text(j, i, str(H.values[i, j]), ha='center', va='center', fontsize=7,
                    color='white' if s < 0.55 * vmax else 'black')
    ax.set_yticks(range(len(PHASES)))
    ax.set_yticklabels(PHASES)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([l.split('-')[0] for l in labels])
    ax.set_xlabel('Start of 25-year period (the last period holds 2025 and 2026 only)')
    ax.set_title(f'Since 1900 every full period has at least {nmin} of the 10 phases active')
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cb.set_label("Share of the period's events", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    for s in ax.spines.values():
        s.set_visible(False)
    return fig, dict(nmin=nmin, table=H)


def make_rules(res):
    rr = pd.DataFrame(res['rules'])
    rr['label'] = rr.rule + '  ' + rr.name + ' (' + rr.phase + ')'
    yy = np.arange(len(rr))[::-1]
    fig, (a, b) = plt.subplots(1, 2, figsize=(5.0, 5.0), sharey=True, gridspec_kw=dict(wspace=0.08, width_ratios=[1.2, 1]))
    a.barh(yy, rr.events, color='#4d6f8f', height=0.65)
    for y_, v in zip(yy, rr.events):
        if v == 0:
            a.text(2, y_, 'none', va='center', fontsize=7, color=GREY)
    a.set_yticks(yy)
    a.set_yticklabels(rr.label)
    a.set_xlabel('Events (all years)')
    a.set_title('Rule firings')
    gr = rr.guard_rate.astype(float)
    ok = gr.notna().values
    b.scatter(gr[ok], yy[ok], s=18, color=INK, zorder=3)
    for y_, g in zip(yy, gr):
        if g == g:
            b.plot([0, g], [y_, y_], color='#c8c8c8', lw=0.8, zorder=1)
        else:
            b.text(0.02, y_, 'n.d.', va='center', fontsize=7, color=GREY)
    b.set_xlim(0, 1.04)
    b.set_xlabel('Guard true (fraction of\nevents with a decidable guard)')
    b.set_title('Guard compliance')
    b.tick_params(axis='y', length=0)
    letter(a, 'a', dx=-1.35)
    letter(b, 'b', dx=-0.08)
    return fig, {}


def make_lags(res):
    pred = pd.DataFrame(res['pred'])
    expl = pd.DataFrame(res['expl'])
    abst = pd.DataFrame(res['abst'])
    pl = pred[(pred.obs_year.notna()) & (pred.status == 'full')].lag.astype(float).values
    el = expl[expl.lag.notna() & (expl.lag > 0)].lag.astype(float).values

    def ecdf(v):
        v = np.sort(v)
        return v, np.arange(1, len(v) + 1) / len(v)
    x1, y1 = ecdf(pl)
    x2, y2 = ecdf(el)
    cats = [('S', 1, 'class', 'state class (S1)'), ('M', 1, 'framework', 'framework (M1)'), ('M', 1, 'procclass', 'process class (M1)'),
            ('M', 2, 'triad', 'cross-layer concept (M2)'), ('M', 3, 'meta', 'meta-framework (M3)'), ('O', 1, 'effect', 'effect (O1)'),
            ('O', 1, 'witness', 'witness (O1)'), ('O', 1, 'quantifier', 'quantifier (O1)'), ('O', 1, 'class', 'observable class (O1)')]
    names = [c[3] for c in cats]
    vals = [abst[(abst.layer == L) & (abst.tier == t) & (abst.kind == k) & abst.lag.notna()].lag.astype(float).values for L, t, k, _ in cats]
    pcolors = [LAYER[c[0] + '0'] for c in cats]
    share_le0 = float(np.mean(np.concatenate(vals) <= 0))
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw=dict(wspace=0.38, width_ratios=[1, 1.35]))
    a.step(x1, y1, where='post', color='#1b6ca8', lw=1.5)
    a.step(x2, y2, where='post', color='#c4561d', lw=1.5)
    a.set_xscale('symlog', linthresh=1)
    a.set_xlim(-0.25, 1.4 * max(pl.max(), el.max()))
    a.set_xticks([0, 1, 10, 100, 1000])
    a.set_xticklabels(['0', '1', '10', '100', '1000'])
    a.set_xlabel('Lag (years)')
    a.set_ylabel('Cumulative fraction')
    a.set_ylim(-0.03, 1.05)
    a.text(0.02, 0.98, f'prediction to\nobservation\n(n = {len(pl)})', transform=a.transAxes, va='top', fontsize=8,
           color='#1b6ca8')
    a.text(0.98, 0.04, f'observation to\nfirst full account\n(n = {len(el)})', transform=a.transAxes, ha='right',
           va='bottom', fontsize=8, color='#c4561d')
    mp, me = float(np.median(pl)), float(np.median(el))
    a.set_title(f'Both lags have a median of {mp:.0f} years' if round(mp) == round(me)
                else f'Median lags: prediction {mp:.0f} y, explanation {me:.0f} y')
    strip_median(b, names, vals, color=pcolors)
    b.axhline(0, color='#9a9a9a', lw=0.8, zorder=0)
    b.set_ylabel('Year named minus year\nwell-formable (years)')
    b.set_title(f'{int(round(100 * share_le0))}% of higher-tier nodes are named\nno later than their legs exist')
    plt.setp(b.get_xticklabels(), rotation=35, ha='right', rotation_mode='anchor', fontsize=7)
    b.margins(y=0.04)
    letter(a, 'a')
    letter(b, 'b', dx=-0.14)
    q = lambda v: [float(np.percentile(v, p)) for p in (25, 50, 75, 90)]
    return fig, dict(n_pred=len(pl), n_expl=len(el), pred_q=q(pl), expl_q=q(el), share_le0=share_le0,
                     n_abst=int(sum(len(v) for v in vals)))


MAKERS = [('fig_growth_closure.png', make_growth), ('fig_phases.png', make_phases),
          ('fig_rules.png', make_rules), ('fig_lags.png', make_lags)]


def main():
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import engine
    _, res = engine.run(os.path.join(here, '..', 'data'), os.path.join(here, '..', 'out'))
    out = os.path.join(here, '..', 'out', 'figures')
    os.makedirs(out, exist_ok=True)
    style()
    for name, mk in MAKERS:
        fig, info = mk(res)
        fig.savefig(os.path.join(out, name))
        plt.close(fig)


if __name__ == '__main__':
    main()
