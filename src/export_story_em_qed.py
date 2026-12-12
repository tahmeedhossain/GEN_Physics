"""Story page: electromagnetism to QED, one update rule at a time.

Reads out/page/data.json (written by export_page.py) and writes out/stories/em_qed/:
  data.json   one JSON array, one record per line: meta, phases, rules, branches, nodes, edges, rule events, chapters
  index.html  the page (a copy of src/story_em_qed.html), which fetches data.json

Selection: the 18 models of the electromagnetism-to-QED story (CORE) and every node joined to one of them by an
edge, with all edges among these nodes. Rule labels and guard results are the engine's, unchanged; the page only
replays them. Every rule claim in the chapter captions (CHAPTERS) is checked against the record before writing.

Run:  cd src && python3 export_story_em_qed.py      (standard library only)
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'out', 'page', 'data.json')
TEMPLATE = os.path.join(HERE, 'story_em_qed.html')
OUT = os.path.join(ROOT, 'out', 'stories', 'em_qed')

CORE = ['m.coulomb_electrostatics', 'm.ampere_electrodynamics', 'm.faraday_fields', 'm.weber_electrodynamics',
        'm.maxwell_em', 'm.fresnel_wave', 'm.aether_theory', 'm.maxwell_lorentz', 'm.lorentz_1904', 'm.sr',
        'm.planck', 'm.rayleigh_jeans', 'm.light_quanta', 'm.bohr_model', 'm.qft_early', 'm.dirac_eq',
        'm.dirac_hole', 'm.qed']

# short names for node boxes (two lines of about 22 characters); other nodes use their title up to " (" or "; "
SHORT = {
    'm.coulomb_electrostatics': "Coulomb electrostatics", 'm.ampere_electrodynamics': "Ampère's electrodynamics",
    'm.faraday_fields': "Faraday's lines of force", 'm.weber_electrodynamics': "Weber's electrodynamics",
    'm.maxwell_em': "Maxwell's field theory", 'm.fresnel_wave': "Fresnel wave optics", 'm.aether_theory': "Stationary aether",
    'm.maxwell_lorentz': "Maxwell–Lorentz electrodynamics", 'm.lorentz_1904': "Lorentz 1904: contraction, local time",
    'm.sr': "Special relativity", 'm.planck': "Planck's quantum hypothesis", 'm.rayleigh_jeans': "Rayleigh–Jeans law",
    'm.light_quanta': "Einstein's light quanta", 'm.bohr_model': "Bohr model", 'm.qft_early': "Early quantum field theory",
    'm.dirac_eq': "Dirac equation", 'm.dirac_hole': "Dirac hole theory", 'm.qed': "Renormalized QED",
    'o.finite_c': "Finite c from Io's eclipses", 'k.charge_conservation': "Charge conservation and quantization",
    'o.arago_spot': "Arago spot", 'o.fresnel_arago_laws': "Fresnel–Arago laws", 'o.fizeau_c': "Fizeau's terrestrial c",
    'o.weber_kohlrausch': "Weber–Kohlrausch ratio equals c", 'o.balmer': "Balmer formula", 'o.fine_structure': "Fine-structure doublets",
    'o.hertz_waves': "Hertz's electromagnetic waves", 'o.rydberg_ritz': "Rydberg–Ritz combination", 'o.cathode_rays': "Cathode rays and e/m",
    'o.blackbody_spectrum': "Blackbody spectrum", 'o.photoelectric_lenard': "Photoelectric effect (Lenard)",
    'o.hydrogen_series': "Lyman and Paschen series", 'o.moseley': "Moseley's law", 'o.sagnac': "Sagnac effect",
    'o.franck_hertz': "Franck–Hertz energy losses", 'o.compton': "Compton scattering", 'o.bothe_geiger': "Bothe–Geiger coincidences",
    'o.kennedy_thorndike': "Kennedy–Thorndike null result", 'o.mass_energy_nuclear': "Nuclear mass–energy balance",
    'o.positron': "Positron", 'o.pair_production': "Pair creation and annihilation", 'o.synchrotron_radiation': "Synchrotron radiation",
    'o.hafele_keating': "Hafele–Keating clocks", 'o.grb_lorentz': "No photon-speed dispersion (GRB 090510)",
    's.newton_qv': "Point masses in absolute space", 's.aether_medium': "Stationary aether state", 's.current_elements': "Current elements",
    's.weber_particles': "Charged particles with velocities", 's.macrostate_W': "Macrostates with W microstates",
    's.fields_charges': "Field plus point charges", 's.planck_resonators': "Quantized resonators",
    's.corresponding_states': "Corresponding states (local time)", 'o.coulomb_law': "Coulomb's inverse-square law",
    'o.oersted': "Ørsted: a current deflects a needle", 'o.faraday_induction': "Faraday's induction", 'o.lamb_shift': "Lamb shift",
    'o.electron_g2': "Electron g−2", 'w.anomalous_moment': "Anomalous moment a = (g−2)/2", 's.fock_n': "Photon-number states",
    'o.alpha_tension': "α from Cs and Rb recoil differs", 'o.atom_stability': "Atoms are stable", 'o.michelson_morley': "Michelson–Morley null result",
    'e.quantization': "Energy quantization", 'e.relativistic_kinematics': "Relativistic kinematics", 'e.radiative_corrections': "QED radiative corrections",
    'o.muon_g2': "Muon g−2", 'o.proton_radius': "Proton radius puzzle", 'o.casimir_force': "Casimir force", 'o.optical_trapping': "Optical trapping",
    'o.coulomb_precision': "Coulomb's law to 1 part in 10¹⁶",
}

TOK = {'red': 'reduces an older model', 'uni': 'unifies older models', 'unify': 'motivated by unification',
       'ext': 'generalizes an older model', 'eft': 'effective theory of an older model', 'eqv': 'equivalent to an older model',
       'resolves conf': 'resolves a conceptual problem', 'no recorded motivation': 'no recorded motivation'}
WHY = {'data': 'observed no later than the model', 'unsolved': 'no full account yet', 'anomaly': 'a live model fails on it',
       'unify': 'already explained by another model'}

# (year, title, caption, rule claims (year, rule, source, target) that must be events of the record)
CHAPTERS = [
    (1785, "Coulomb: one full cycle", "The inverse-square law is recorded (U1) and selected as a problem (U3); electrostatics is abduced from it (U5), defines its own state space (U7) and accounts for the law (U14).",
     [(1785, 'U1', 'o.coulomb_law'), (1785, 'U3', 'o.coulomb_law', 'm.coulomb_electrostatics'), (1785, 'U5', 'm.coulomb_electrostatics'), (1785, 'U7', 'm.coulomb_electrostatics', 's.charge_distribution'), (1785, 'U14', 'm.coulomb_electrostatics', 'o.coulomb_law')]),
    (1820, "Three observations with no model", "Ørsted's deflection, the force between currents and the Biot–Savart law are recorded (U1). No model accounts for them, so they stand open.",
     [(1820, 'U1', 'o.oersted'), (1820, 'U1', 'o.ampere_force'), (1820, 'U1', 'o.biot_savart')]),
    (1826, "Ampère closes them", "The three open observations are selected as problems (U3); Ampère's electrodynamics is abduced from them (U5), defines current elements (U7) and accounts for all three (U14).",
     [(1826, 'U3', 'o.oersted', 'm.ampere_electrodynamics'), (1826, 'U5', 'm.ampere_electrodynamics'), (1826, 'U7', 'm.ampere_electrodynamics', 's.current_elements'), (1826, 'U14', 'm.ampere_electrodynamics', 'o.oersted')]),
    (1831, "Faraday's induction", "Induction is recorded and selected (U1, U3); a field-line model is abduced (U5) with its own state space (U7). Its account is only partial (U14).",
     [(1831, 'U1', 'o.faraday_induction'), (1831, 'U5', 'm.faraday_fields'), (1831, 'U7', 'm.faraday_fields', 's.field_lines')]),
    (1846, "Weber: a model from theory", "Weber's electrodynamics is proposed to unify accounts that already exist (U6), not from a new anomaly.",
     [(1846, 'U6', 'm.weber_electrodynamics')]),
    (1865, "Maxwell merges and unifies", "The earlier state spaces merge into one, the electromagnetic field (U9 MERGE). Coulomb, Ampère, Faraday and Fresnel's optics are unified (U11) and recovered as limits or restricted (U18, U21); electromagnetic waves are predicted (U13).",
     [(1865, 'U9', 'm.maxwell_em', 's.em_field'), (1865, 'U11', 'm.maxwell_em', 'm.fresnel_wave'), (1865, 'U18', 'm.maxwell_em', 'm.coulomb_electrostatics'), (1865, 'U21', 'm.maxwell_em', 'm.faraday_fields'), (1865, 'U13', 'm.maxwell_em', 'o.hertz_waves')]),
    (1887, "The aether fails a test", "Michelson and Morley find no drift: the aether theory's prediction of 1881 is refuted (U16).",
     [(1887, 'U16', 'm.aether_theory', 'o.michelson_morley')]),
    (1888, "Hertz: corroboration and retirement", "Electromagnetic waves are detected: Maxwell's prediction of 1865 is corroborated (U15). Weber's model fails on them (U16) and is retired (U20).",
     [(1888, 'U15', 'm.maxwell_em', 'o.hertz_waves'), (1888, 'U16', 'm.weber_electrodynamics', 'o.hertz_waves'), (1888, 'U20', 'm.maxwell_em', 'm.weber_electrodynamics')]),
    (1895, "Lorentz composes", "Lorentz adds point charges to the field (U9 COMPOSE) and generalizes Maxwell's theory (U10).",
     [(1895, 'U9', 'm.maxwell_lorentz', 's.fields_charges'), (1895, 'U10', 'm.maxwell_lorentz', 'm.maxwell_em')]),
    (1900, "The blackbody anomaly", "Rayleigh–Jeans fails on the spectrum (U16). Planck's model is abduced from the anomaly (U3, U5), defines quantized resonators (U7) and recovers Wien's law (U18).",
     [(1900, 'U16', 'm.rayleigh_jeans', 'o.blackbody_spectrum'), (1900, 'U3', 'o.blackbody_spectrum', 'm.planck'), (1900, 'U5', 'm.planck'), (1900, 'U7', 'm.planck', 's.planck_resonators'), (1900, 'U18', 'm.planck', 'm.wien_law')]),
    (1902, "Failures pile up on the live model", "Maxwell–Lorentz fails on Lenard's photoelectric data (U16), after failing on the anomalous Zeeman patterns in 1898.",
     [(1902, 'U16', 'm.maxwell_lorentz', 'o.photoelectric_lenard'), (1898, 'U16', 'm.maxwell_lorentz', 'o.zeeman_anomalous')]),
    (1905, "Einstein replaces two state spaces", "Relativity is abduced from the Michelson–Morley anomaly (U5), replaces the state space by Minkowski spacetime (U9 REPLACE) and retires the aether (U20). Light quanta are abduced from the photoelectric and blackbody anomalies (U5) and predict Millikan's linear law (U13).",
     [(1905, 'U5', 'm.sr'), (1905, 'U9', 'm.sr', 's.minkowski'), (1905, 'U20', 'm.sr', 'm.aether_theory'), (1905, 'U5', 'm.light_quanta'), (1905, 'U13', 'm.light_quanta', 'o.millikan_photoelectric')]),
    (1911, "Classical atoms collapse", "Maxwell–Lorentz fails on the stability of atoms (U16); relativity retires Lorentz's 1904 theory (U20).",
     [(1911, 'U16', 'm.maxwell_lorentz', 'o.atom_stability'), (1911, 'U20', 'm.sr', 'm.lorentz_1904')]),
    (1913, "Bohr restricts the state space", "Bohr's model is abduced from atomic stability and the Balmer series (U5) and restricts the states to a discrete set (U9 RESTRICT); it fails on helium and the anomalous Zeeman patterns (U16).",
     [(1913, 'U5', 'm.bohr_model'), (1913, 'U9', 'm.bohr_model', 's.bohr_stationary'), (1913, 'U16', 'm.bohr_model', 'o.helium_spectrum'), (1913, 'U16', 'm.bohr_model', 'o.zeeman_anomalous')]),
    (1916, "Millikan corroborates light quanta", "The linear photoelectric law is observed: the light-quantum prediction of 1905 is corroborated (U15) and the observation calibrates the model (U19).",
     [(1916, 'U15', 'm.light_quanta', 'o.millikan_photoelectric'), (1916, 'U19', 'o.millikan_photoelectric', 'm.light_quanta')]),
    (1928, "Dirac's equation", "The Dirac equation is abduced from fine structure (U5) with a spinor state space (U7); it recovers Pauli's spin and Bohr–Sommerfeld (U18), and a conceptual problem is registered within it (U4).",
     [(1928, 'U5', 'm.dirac_eq'), (1928, 'U7', 'm.dirac_eq', 's.dirac_spinor'), (1928, 'U18', 'm.dirac_eq', 'm.pauli_spin'), (1928, 'U4', 'm.dirac_eq', 'm.dirac_eq')]),
    (1931, "Hole theory predicts the positron", "Hole theory is proposed to resolve that problem (U6), restricts the states to the Dirac sea (U9 RESTRICT) and predicts the positron and pair production (U13), observed in 1932 and 1933 (U15).",
     [(1931, 'U6', 'm.dirac_hole'), (1931, 'U9', 'm.dirac_hole', 's.dirac_sea'), (1931, 'U13', 'm.dirac_hole', 'o.positron'), (1932, 'U15', 'm.dirac_hole', 'o.positron'), (1933, 'U15', 'm.dirac_hole', 'o.pair_production')]),
    (1947, "Lamb shift and g−2", "Dirac's theory fails on both (U16), and early QFT on the Lamb shift; Dirac's theory is recorded as unable to give radiative corrections (U22).",
     [(1947, 'U16', 'm.dirac_eq', 'o.lamb_shift'), (1947, 'U16', 'm.dirac_eq', 'o.electron_g2'), (1947, 'U16', 'm.qft_early', 'o.lamb_shift'), (1947, 'U22', 'm.dirac_eq', 'e.radiative_corrections')]),
    (1948, "Renormalized QED", "QED is abduced from both anomalies (U3, U5), builds on Fock space and the Dirac sea (U8), accounts for g−2 (U14), is calibrated by it (U19) and predicts the Casimir force (U13).",
     [(1948, 'U3', 'o.lamb_shift', 'm.qed'), (1948, 'U5', 'm.qed'), (1948, 'U8', 's.fock_space', 'm.qed'), (1948, 'U14', 'm.qed', 'o.electron_g2'), (1948, 'U19', 'o.electron_g2', 'm.qed'), (1948, 'U13', 'm.qed', 'o.casimir_force')]),
    (1949, "A correspondence gap", "QED refines its states to renormalized fields (U9 REFINE) and accounts for the Lamb shift (U14). Its reductions to Dirac and to Maxwell–Lorentz fail U18's guard: the record has no observation that both models fully account for.",
     [(1949, 'U9', 'm.qed', 's.renormalized_fields'), (1949, 'U14', 'm.qed', 'o.lamb_shift'), (1949, 'U18', 'm.qed', 'm.dirac_eq'), (1949, 'U18', 'm.qed', 'm.maxwell_lorentz')]),
    (1967, "Electroweak unification", "Electroweak theory unifies QED (U11).", [(1967, 'U11', 'm.electroweak', 'm.qed')]),
    (1997, "The Casimir force is measured", "QED's prediction of 1948 is corroborated (U15).", [(1997, 'U15', 'm.qed', 'o.casimir_force')]),
]

NODE_FIELDS = ['id', 'layer', 'tier', 'title', 'year', 'approx', 'branch', 'kind', 'refs', 'rule', 'guard', 'detail',
               'active_y', 'restricted_y', 'retired_y']
EDGE_FIELDS = ['kind', 'src', 'tgt', 'year', 'rule', 'guard', 'extra', 'pred', 'note', 'where', 'known']
TEST_FIELDS = ['year', 'rule', 'guard', 'src', 'tgt', 'detail']


def num(x):
    return None if x is None else int(x)


def gv(x):
    return None if x is None else bool(x)


def short(i, title):
    if i in SHORT:
        return SHORT[i]
    s = re.split(r' \(|; ', title)[0].strip()
    if len(s) <= 44:
        return s
    return s[:42].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def mdet(d):
    m = re.match(r'(\d+)/(\d+) mot pass', d or '')
    if m:
        return f"{m.group(1)} of {m.group(2)} motivating observations pass the U3 guard"
    return ', '.join(TOK.get(t.strip(), t.strip()) for t in (d or '').split(',') if t.strip())


def build(pg):
    nodes = {n[0]: dict(zip(NODE_FIELDS, n)) for n in pg['nodes']}
    edges = [dict(zip(EDGE_FIELDS, e)) for e in pg['edges']]
    tests = [dict(zip(TEST_FIELDS, t)) for t in pg['tests']]

    nset = set(CORE)
    for e in edges:
        if e['src'] in CORE or e['tgt'] in CORE:
            nset.add(e['src'])
            if e['tgt'] is not None:
                nset.add(e['tgt'])
    sub_e = [e for e in edges if e['src'] in nset and (e['tgt'] in nset or e['tgt'] is None)]
    ids = sorted(nset)
    L = {i: short(i, nodes[i]['title']) for i in ids}

    def lab(i):
        return L.get(i, i)

    def note_txt(n):
        for i in sorted(L, key=len, reverse=True):
            n = n.replace(i, L[i])
        return n

    N_out = []
    for i in ids:
        r = nodes[i]
        N_out.append(dict(id=i, L=r['layer'], t=int(r['tier']), s=L[i], f=r['title'], y=int(r['year']), a=int(r['approx']),
                          b=r['branch'], k=r['kind'], r=r['refs'], u=r['rule'], g=gv(r['guard']), d=r['detail'] or '',
                          ay=num(r['active_y']), ry=num(r['restricted_y']), xy=num(r['retired_y'])))
    E_out = [dict(k=e['kind'], s=e['src'], t=e['tgt'], y=int(e['year']), u=e['rule'], g=gv(e['guard']), x=e['extra'] or '',
                  p=int(e['pred']), n=e['note'] or '', w=e['where'], o=num(e['known'])) for e in sub_e]

    events = []
    for n in N_out:
        i, s = n['id'], n['s']
        if n['L'] == 'O' and n['t'] == 0:
            txt = f"{s} is recorded"
        elif n['L'] == 'M' and n['t'] == 0 and n['u'] == 'U5':
            txt = f"{s} is abduced ({mdet(n['d'])})"
        elif n['L'] == 'M' and n['t'] == 0 and n['u'] == 'U6':
            txt = f"{s} is proposed from theory ({mdet(n['d'])})"
        elif n['L'] == 'S':
            txt = f"{s} enters the state layer ({n['d']})" if n['d'] else f"{s} enters the state layer"
        else:
            txt = f"{s} is formed as a cluster" + (f" ({n['d']})" if n['d'] else '')
        events.append(dict(y=n['y'], u=n['u'], g=n['g'], el='n:' + i, txt=txt))
    for k, e in enumerate(E_out):
        a, b, x, kd = lab(e['s']), (lab(e['t']) if e['t'] else ''), e['x'], e['k']
        if kd == 'mot':
            txt = f"{a} is selected as a problem for {b}: {WHY.get(x, x)}"
        elif kd == 'acc':
            if e['u'] == 'U13':
                txt = f"{a} predicts {b}" + (f" (observed {e['o']})" if e['o'] and e['o'] != e['y'] else '')
            elif e['u'] == 'U16':
                txt = f"{a} fails on {b}"
            else:
                txt = f"{a} accounts for {b} ({x})"
        elif kd == 'def':
            txt = f"{a} defines {b} ({x})"
        elif kd == 'bld':
            txt = f"{b} builds on {a}"
        elif kd == 'uni':
            txt = f"{a} unifies {b}"
        elif kd == 'red':
            txt = f"{a} recovers {b} as a limit"
        elif kd == 'eft':
            txt = f"{a} is an effective theory of {b}"
        elif kd == 'ext':
            txt = f"{a} generalizes {b}"
        elif kd == 'sup':
            txt = (f"{a} retires {b}" if x == 'retire' else f"{a} restricts {b} to a domain") + (f": {e['n']}" if e['n'] else '')
        elif kd == 'eqv':
            txt = f"{a} and {b} are equivalent formulations"
        elif kd == 'conf':
            txt = (f"A conceptual problem is registered within {a}" if e['s'] == e['t'] else f"A conceptual conflict is registered: {a} against {b}") + (f" ({note_txt(e['n'])})" if e['n'] else '')
        elif kd == 'cal':
            txt = f"{a} calibrates {b}"
        elif kd == 'mem':
            txt = f"{a} joins the cluster {b}"
        elif kd == 'nogo':
            txt = f"{a} cannot produce {b} (no-go leg)"
        elif kd == 'crit':
            txt = f"{a} supplies the criterion of {b}"
        elif kd == 'cut':
            txt = f"{a} falls partly inside {b}"
        elif kd == 'test':
            txt = f"{a} is a test of {b}"
        else:
            txt = f"{a} {kd} {b}"
        events.append(dict(y=e['y'], u=e['u'], g=e['g'], el=f"e:{k}", txt=txt))
    pred_idx = {(e['s'], e['t']): k for k, e in enumerate(E_out) if e['k'] == 'acc' and e['p'] == 1}
    for t in tests:
        if t['src'] not in nset or t['tgt'] not in nset:
            continue
        m = re.match(r'pred (\d+) -> obs (\d+) \((\w+)\)', t['detail'])
        py, verdict = (m.group(1), m.group(3)) if m else ('?', '')
        k = pred_idx.get((t['src'], t['tgt']))
        if t['rule'] == 'U15':
            txt = f"{lab(t['tgt'])} is observed: the {py} prediction of {lab(t['src'])} is corroborated" + (" (partly)" if verdict == 'partial' else '')
        else:
            txt = f"{lab(t['tgt'])} is observed: the {py} prediction of {lab(t['src'])} is refuted"
        events.append(dict(y=int(t['year']), u=t['rule'], g=gv(t['guard']), el=(f"e:{k}" if k is not None else 'n:' + t['tgt']), txt=txt))

    # every rule claim of the captions must be an event of the record
    def has(y, u, s, t=None):
        if any(e['y'] == y and e['u'] == u and e['s'] == s and (t is None or e['t'] == t) for e in E_out):
            return True
        if t is None and any(n['y'] == y and n['u'] == u and n['id'] == s for n in N_out):
            return True
        return any(int(x['year']) == y and x['rule'] == u and x['src'] == s and (t is None or x['tgt'] == t) for x in tests)
    bad = [(y, c) for (y, _, _, cl) in CHAPTERS for c in cl if not has(*c)]
    if bad:
        sys.exit(f"chapter claims not in the record: {bad}")

    meta = dict(source='GEN_Physics out/page/data.json', built=pg['meta']['generated'],
                repo='https://github.com/tahmeedhossain/GEN_Physics', core=CORE,
                selection='the 18 models of the electromagnetism-to-QED story and every node joined to one of them by an edge; all edges among these nodes')
    recs = [dict(_='meta', **meta)]
    recs += [dict(_='phase', id=p, i=i) for i, p in enumerate(pg['phases'])]
    recs += [dict(_='rule', id=r['rule'], name=r['name'], ph=r['phase'], trig=r['trigger'], guard=r['guard'], src=r['source'], all=int(r['events'])) for r in pg['rules']]
    recs += [dict(_='branch', id=b[0], t=b[1]['title']) for b in pg['branches']]
    recs += [dict(_='node', **n) for n in N_out]
    recs += [dict(_='edge', i=k, **e) for k, e in enumerate(E_out)]
    recs += [dict(_='event', y=int(e['y']), u=e['u'], g=e['g'], el=e['el'], txt=e['txt']) for e in events]
    recs += [dict(_='chapter', y=y, t=t, c=c) for (y, t, c, _) in CHAPTERS]
    return recs, len(N_out), len(E_out), len(events)


def main():
    with open(SRC, encoding='utf-8') as f:
        pg = json.load(f)
    recs, nn, ne, nv = build(pg)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in recs) + '\n]\n')
    shutil.copyfile(TEMPLATE, os.path.join(OUT, 'index.html'))
    print(f"out/stories/em_qed: {nn} nodes, {ne} edges, {nv} rule events, {len(CHAPTERS)} chapters (all caption claims found)")


if __name__ == '__main__':
    main()
