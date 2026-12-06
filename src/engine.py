"""
engine.py -- chronological replay of the complete epistemic network of physics.

Reads the .gen files (gen_dsl.load), replays every node and edge in historical order, attributes each
event to one of 24 update rules (U1..U24, grouped in 10 phases of scientific method), evaluates the
rule's guard on the network as it stood before the event, tracks model status, checks invariants,
computes metrics and lags, discovers clusters mechanically from failing-model signatures, and writes
the 2026 census (research agenda).

Conventions (stated once, used everywhere)
* Effective edge year: the edge's own '@YEAR' if given; otherwise
    mot, bld            -> year of the model
    acc with '!'        -> year of the model (prediction date)
    every other kind    -> latest year of its endpoints.
* A prediction edge (acc ... !) is dated by its statement; it is tested when the observable is first
  observed (derived event U15 corroborate / U16 refute at the observable's year).
* "Network before an event at year t" = all items whose effective year is <= t, except the event's own
  outputs; a model counts as retired before t only if its retirement year is < t.
* Success year of a full account: max(edge year, observation year) (a prediction succeeds only once
  the observable is observed).
* Model status: proposed on arrival; active from its first full account (kinds theorem, axioms and
  ref: active on arrival); restricted from the first red/eft edge in which it is the lower model or
  sup ... restrict; retired from ret or sup ... retire.  Precedence retired > restricted > active.
"""
import os, json, csv, math
from collections import defaultdict, Counter, OrderedDict
import gen_dsl

END = 2026
PHASES = ['observe', 'deficit', 'hypothesize', 'restructure', 'predict', 'falsify', 'calibrate',
          'reduce', 'cluster', 'descend']

RULES = OrderedDict([
    ('U1', ('Record observation', 'observe', 'tier-0 observable arrives', 'none',
            'Herschel 1830, A Preliminary Discourse on the Study of Natural Philosophy')),
    ('U2', ('Colligate observables', 'observe', 'fam edge in the observable layer', 'both ends present',
            'Whewell 1840, The Philosophy of the Inductive Sciences (colligation)')),
    ('U3', ('Select problem', 'deficit', 'mot edge O > M', 'unsolved: O has no full account by a non-retired model; '
            'anomaly: as unsolved, or a non-retired model fails or partly fails on O; data: O observed no later than M; '
            'unify: O already accounted by another model',
            'Laudan 1977, Progress and Its Problems (empirical problems)')),
    ('U4', ('Register conceptual problem', 'deficit', 'conf edge', 'both models present and not retired',
            'Laudan 1977 (conceptual problems)')),
    ('U5', ('Abduce model from a deficit', 'hypothesize', 'model arrives with an observational mot edge',
            'at least one of its mot edges passes the U3 guard', 'Peirce, Collected Papers 5.189 (abduction)')),
    ('U6', ('Propose model from theory', 'hypothesize', 'model arrives without an observational mot edge',
            'resolves a conceptual problem, or reduces, generalizes, unifies or is an effective theory of an older model '
            '(red/ext/uni/eft, any date), or is equivalent to one at arrival, or is motivated by unification, '
            'or is a theorem/axiom/principle',
            'Laudan 1977; Post 1971, Stud. Hist. Phil. Sci. 2, 213 (heuristics)')),
    ('U7', ('Construct state space', 'hypothesize', 'def M > S NEW (and the arrival of S)',
            'the defining model is not later than the state space', 'atomic-graph rule of this project')),
    ('U8', ('Build on a state space', 'hypothesize', 'bld S > M', 'state space present',
            'Kuhn 1962, The Structure of Scientific Revolutions (retention of exemplars)')),
    ('U9', ('Restructure state space', 'restructure', 'def M > S with EXTEND/RESTRICT/MERGE/REPLACE/REFINE/SPLIT/RELABEL/COMPOSE',
            'the model also builds on, or defines, an earlier state space', 'Kuhn 1962; atomic-graph rule')),
    ('U10', ('Generalize', 'restructure', 'ext Mnew > Mold (and fam in the M or S layer)', 'Mold not later than Mnew',
             'Nagel 1961, The Structure of Science')),
    ('U11', ('Unify', 'restructure', 'uni M* > M', 'unified model present',
             'Whewell 1840 (consilience); Friedman 1974, J. Phil. 71, 5; Kitcher 1981, Phil. Sci. 48, 507')),
    ('U12', ('Identify equivalent formulations', 'restructure', 'eqv', 'both present', 'Duhem 1906, La theorie physique')),
    ('U13', ('Predict', 'predict', "acc M > O with '!'", 'O not observed before the prediction; M not retired',
             'Popper 1959, The Logic of Scientific Discovery; Lakatos 1970 (novel facts)')),
    ('U14', ('Explain or accommodate', 'predict', "acc M > O full or partial, no '!'", 'O observed; M not retired',
             'Hempel and Oppenheim 1948, Phil. Sci. 15, 135')),
    ('U15', ('Corroborate', 'falsify', 'observable arrives that an earlier prediction (+ or ~) concerned',
             'predicting model not retired before the observation', 'Popper 1959 (corroboration)')),
    ('U16', ('Refute', 'falsify', 'acc M > O fails (x); or a failed prediction tested at observation',
             'M not retired before the event (a live model)', 'Popper 1959')),
    ('U17', ('Subsume under a principle', 'reduce', 'acc from a theorem, principle or axioms model to an observable not '
             'younger than it, or tag #U17', 'the observable is not younger than the principle (retrodictive derivation)',
             'Hempel and Oppenheim 1948; Nagel 1961')),
    ('U18', ('Reduce (correspondence)', 'reduce', 'red Mhi > Mlo; eft Mlo > Mhi',
             'the higher model accounts for at least one observable that the lower model accounts for fully',
             'Bohr 1920, Z. Phys. 2, 423; Post 1971; Nagel 1961')),
    ('U19', ('Calibrate', 'calibrate', 'cal O > M', 'O observed and M present',
             'Kuhn 1961, Isis 52, 161 (function of measurement)')),
    ('U20', ('Retire', 'falsify', 'ret M; sup Mnew > Mold retire',
             'the retired model has a recorded failure or an unresolved conceptual problem by then', 'Popper 1959; Lakatos 1970')),
    ('U21', ('Restrict domain', 'reduce', 'sup Mnew > Mold restrict',
             'a red, eft, ext or uni edge recovers Mold as a limit, special case or component of some model',
             'Post 1971 (general correspondence principle)')),
    ('U22', ('Form cluster', 'cluster', 'tier-1 node (effect, witness, quantifier, class, framework, process class) and its legs',
             'node: three-leg well-formedness at its year; leg: ends present', 'Whewell 1840 (colligation); Carnap 1950 (explication)')),
    ('U23', ('Form or relate cross-layer concept', 'cluster', 'tier-2/3 node and its legs; sub, rel, comp, disj',
             'node: all role legs present at its year; relation: ends present', 'Whewell 1840 (consilience of inductions)')),
    ('U24', ('Descend', 'descend', 'edge joining a higher-tier node to a lower-tier node that arrives no earlier than it',
             'the higher-tier node was well-formed before the new item arrived', 'Lakatos 1970 (positive heuristic)')),
])
RULE_PHASE = {r: v[1] for r, v in RULES.items()}

ABSTRACT_KINDS = ('mem', 'cut', 'crit', 'test', 'nogo', 'pres', 'mono', 'leg')
RELATION_KINDS = ('sub', 'rel', 'comp', 'disj')
MM_KINDS = ('red', 'uni', 'eft', 'eqv', 'ext', 'sup', 'ret', 'conf')
ACTIVE_ON_ARRIVAL = ('theorem', 'axioms', 'ref')
PRINCIPLE_KINDS = ('theorem', 'principle', 'axioms')
NOT_PROBLEM_DRIVEN = ('ref', 'protocol', 'process')
TRIAD_ROLES = {
    'resource': ('free', 'resource', 'freeops', 'quantifier'),
    'noether': ('symmetry', 'charge', 'invariant'),
    'universality': ('fixedpoint', 'exponents', 'critical'),
    'phase': ('models', 'order', 'phase'),
}


def cluster_endpoints(e):
    """(cluster node, other node) for an abstraction edge"""
    k = e['kind']
    if k in ('mem', 'cut', 'crit', 'test', 'nogo'):
        return e['tgt'], e['src']
    if k in ('pres', 'leg', 'mono'):
        return e['src'], e['tgt']
    return None, None


class Replay:
    def __init__(self, net):
        self.net = net
        self.N = net.nodes
        self.E = [e for e in net.edges if e['kind'] != 'ref']
        for i, e in enumerate(self.E):
            e['_id'] = i
        self._index()
        self._status()

    # ------------------------------------------------------------------ basic indices
    def ny(self, i):
        return self.N[i]['year'] if i in self.N else None

    def eyear(self, e):
        if e.get('year') is not None:
            return e['year']
        k = e['kind']
        if k in ('mot', 'bld'):
            return self.ny(e['tgt'])
        if k == 'acc' and e.get('pred'):
            return self.ny(e['src'])
        ys = [self.ny(x) for x in (e.get('src'), e.get('tgt')) if x in self.N and self.ny(x) is not None]
        return max(ys) if ys else None

    def _index(self):
        N = self.N
        self.out = defaultdict(list)
        self.inc = defaultdict(list)
        for e in self.E:
            e['_y'] = self.eyear(e)
            self.out[e['src']].append(e)
            if e.get('tgt') is not None:
                self.inc[e['tgt']].append(e)
        self.acc_by_obs = defaultdict(list)
        self.acc_by_model = defaultdict(list)
        for e in self.E:
            if e['kind'] == 'acc':
                oy = self.ny(e['tgt'])
                e['_known'] = None if oy is None else max(e['_y'], oy)   # year the outcome is known
                self.acc_by_obs[e['tgt']].append(e)
                self.acc_by_model[e['src']].append(e)
        self.models = [i for i, n in N.items() if n['layer'] == 'M' and n['tier'] == 0]
        self.obs = [i for i, n in N.items() if n['layer'] == 'O' and n['tier'] == 0]
        self.states = [i for i, n in N.items() if n['layer'] == 'S' and n['tier'] == 0]

    # ------------------------------------------------------------------ model status
    def _status(self):
        self.active_y, self.restricted_y, self.retired_y, self.successor = {}, {}, {}, {}
        for m in self.models:
            n = self.N[m]
            ys = [e['_known'] for e in self.acc_by_model[m] if e['status'] == 'full' and e['_known'] is not None]
            if n['kind'] in ACTIVE_ON_ARRIVAL:
                self.active_y[m] = n['year']
            elif ys:
                self.active_y[m] = min(ys)
        for e in self.E:
            k, y = e['kind'], e['_y']
            if k == 'red':
                self._setmin(self.restricted_y, e['tgt'], y)
            elif k == 'eft':
                self._setmin(self.restricted_y, e['src'], y)
            elif k == 'sup':
                if e.get('mode') == 'retire':
                    self._setmin(self.retired_y, e['tgt'], y)
                    self.successor.setdefault(e['tgt'], e['src'])
                else:
                    self._setmin(self.restricted_y, e['tgt'], y)
            elif k == 'ret':
                self._setmin(self.retired_y, e['src'], y)

    @staticmethod
    def _setmin(d, k, y):
        if y is None:
            return
        if k not in d or y < d[k]:
            d[k] = y

    def status(self, m, t):
        n = self.N[m]
        if n['year'] is None or t < n['year']:
            return None
        if m in self.retired_y and self.retired_y[m] <= t:
            return 'retired'
        if m in self.restricted_y and self.restricted_y[m] <= t:
            return 'restricted'
        if m in self.active_y and self.active_y[m] <= t:
            return 'active'
        return 'proposed'

    def retired_before(self, m, t):
        return m in self.retired_y and self.retired_y[m] < t

    def live(self, m, t):
        """present at t and not retired at t"""
        s = self.status(m, t)
        return s is not None and s != 'retired'

    # ------------------------------------------------------------------ observable status
    def obs_state(self, o, t, exclude_model=None, live_only=True):
        """best account of O at year t: 'full' | 'partial' | 'fail' | 'none' (or None if not observed)"""
        oy = self.ny(o)
        if oy is None or oy > t:
            return None
        best = 'none'
        rank = {'none': 0, 'fail': 1, 'partial': 2, 'full': 3}
        for e in self.acc_by_obs[o]:
            m = e['src']
            if m == exclude_model or e['_known'] is None or e['_known'] > t:
                continue
            if live_only and not self.live(m, t):
                continue
            if rank[e['status']] > rank[best]:
                best = e['status']
        return best

    def accounted_by(self, m, t, statuses=('full',)):
        return {e['tgt'] for e in self.acc_by_model[m]
                if e['status'] in statuses and e['_known'] is not None and e['_known'] <= t}

    # ------------------------------------------------------------------ guards
    def guard_mot(self, e):
        o, m = e['src'], e['tgt']
        t = self.ny(m)
        pt = e.get('ptype') or 'unsolved'
        accs = [a for a in self.acc_by_obs[o] if a['src'] != m and a['_known'] is not None and a['_known'] <= t
                and not self.retired_before(a['src'], t) and self.ny(a['src']) <= t]
        no_full = not any(a['status'] == 'full' for a in accs)
        if pt == 'unsolved':
            return no_full
        if pt == 'anomaly':
            return no_full or any(a['status'] in ('fail', 'partial') for a in accs)
        if pt == 'data':
            return self.ny(o) is not None and self.ny(o) <= t
        if pt == 'unify':
            return any(a['status'] in ('full', 'partial') for a in accs)
        return None

    def wellformed(self, c, t):
        """three-leg well-formedness of a cluster or concept, using legs with effective year <= t
        and lower nodes present at t.  Returns (ok, missing legs)."""
        n = self.N[c]
        pre = c.split('.')[0]
        legs = defaultdict(set)
        for e in self.inc[c] + self.out[c]:
            if e['_y'] is None or e['_y'] > t:
                continue
            cl, other = cluster_endpoints(e)
            if e['kind'] in ('pres', 'mono') and e['tgt'] == c:
                legs[e['kind'] + '_in'].add(e['src'])
                continue
            if cl != c or other is None:
                continue
            oy = self.ny(other)
            if oy is None or oy > t:
                continue
            key = e['kind'] if e['kind'] != 'leg' else 'leg:' + (e.get('role') or '')
            legs[key].add(other)
        mem = legs['mem'] | legs['cut']
        need = []
        if pre == 'e':
            if len(mem) < 2: need.append('members>=2')
            if not legs['test']: need.append('witness test')
            if not legs['nogo']: need.append('no-go from a reference model')
        elif pre == 'w':
            if not mem: need.append('member observable')
            if not legs['nogo']: need.append('no-go bound')
        elif pre == 'q':
            if not legs['mono']: need.append('monotone under a process class')
        elif pre in ('k', 'c', 'f'):
            if not legs['crit']: need.append('criterion model')
            if len(mem) < 2: need.append('members>=2')
        elif pre == 'p':
            if not mem: need.append('member operation')
            if not legs['pres']: need.append('preserved class')
            if not legs['mono_in']: need.append('monotone quantifier')
        elif pre == 't':
            roles = {k.split(':', 1)[1] for k in legs if k.startswith('leg:')}
            ttype = self.triad_type(c)
            for r in TRIAD_ROLES.get(ttype, ()):
                if r not in roles: need.append('role ' + r)
        elif pre == 'T':
            if len(mem) < 2: need.append('member concepts>=2')
        return (not need), need

    def triad_type(self, c):
        roles = {e.get('role') for e in self.out[c] if e['kind'] == 'leg'}
        for k, rs in TRIAD_ROLES.items():
            if set(rs) & roles:
                return k
        return None

    def guard_true_year(self, c):
        """earliest year at which the cluster's legs (ground ingredients) would make it well-formed,
        ignoring the dates of the leg edges themselves (mechanical availability)."""
        cand = sorted({self.ny(x) for e in self.inc[c] + self.out[c] for x in (e['src'], e.get('tgt'))
                       if x in self.N and self.ny(x) is not None})
        saved = {}
        for e in self.inc[c] + self.out[c]:
            saved[e['_id']] = e['_y']
            ys = [self.ny(x) for x in (e['src'], e.get('tgt')) if x in self.N and x != c and self.ny(x) is not None]
            e['_y'] = max(ys) if ys else e['_y']
        found = None
        for t in cand:
            if self.wellformed(c, t)[0]:
                found = t
                break
        for e in self.inc[c] + self.out[c]:
            e['_y'] = saved[e['_id']]
        return found

    # ------------------------------------------------------------------ events
    def build_events(self):
        N, ev = self.N, []

        def add(year, rule, guard, itype, kind, src, tgt=None, where='', detail=''):
            ev.append(dict(year=year, rule=rule, phase=RULE_PHASE[rule], guard=guard, itype=itype, kind=kind,
                           src=src, tgt=tgt, where=where, detail=detail,
                           branch=N[src]['branch'] if src in N else ''))

        conf_resolver = {}
        for e in self.E:
            if e['kind'] == 'conf' and e.get('resolved'):
                conf_resolver.setdefault(e['resolved'], []).append(e)
        # ---- nodes
        for i, n in N.items():
            y, L, T = n['year'], n['layer'], n['tier']
            if y is None:
                continue
            if T == 0 and L == 'O':
                add(y, 'U1', True, 'node', 'O', i, where=n['where'])
            elif T == 0 and L == 'M':
                mots = [e for e in self.inc[i] if e['kind'] == 'mot']
                obs_mots = [e for e in mots if (e.get('ptype') or 'unsolved') != 'unify']
                if n['kind'] in NOT_PROBLEM_DRIVEN:
                    add(y, 'U6', None, 'node', 'M', i, where=n['where'], detail='kind ' + n['kind'])
                    continue
                obs_ok = [e for e in obs_mots if self.guard_mot(e)]
                reasons = []
                if any(self.guard_mot(e) for e in mots if (e.get('ptype') or '') == 'unify'):
                    reasons.append('unify')
                if i in conf_resolver:
                    reasons.append('resolves conf')
                for e in self.out[i] + self.inc[i]:
                    other = e['tgt'] if e['src'] == i else e['src']
                    older = other in N and N[other]['year'] is not None and N[other]['year'] <= y and other != i
                    if e['kind'] in ('red', 'ext', 'uni') and e['src'] == i and older:
                        reasons.append(e['kind'])
                    if e['kind'] == 'eft' and e['src'] == i and older:
                        reasons.append('eft')
                    if e['kind'] == 'eqv' and older and e['_y'] == y:
                        reasons.append('eqv')
                if n['kind'] in PRINCIPLE_KINDS:
                    reasons.append(n['kind'])
                if obs_ok:
                    add(y, 'U5', True, 'node', 'M', i, where=n['where'], detail=f'{len(obs_ok)}/{len(obs_mots)} mot pass')
                elif reasons:
                    add(y, 'U6', True, 'node', 'M', i, where=n['where'], detail=','.join(sorted(set(reasons))))
                elif obs_mots:
                    add(y, 'U5', False, 'node', 'M', i, where=n['where'], detail=f'0/{len(obs_mots)} mot pass')
                else:
                    add(y, 'U6', False, 'node', 'M', i, where=n['where'], detail='no recorded motivation')
            elif T == 0 and L == 'S':
                defs = [e for e in self.inc[i] if e['kind'] == 'def']
                creating = [e for e in defs if self.ny(e['src']) is not None and self.ny(e['src']) <= y]
                rule = 'U7' if any(e['op'] == 'NEW' for e in creating) or not creating else 'U9'
                add(y, rule, bool(creating), 'node', 'S', i, where=n['where'],
                    detail=','.join(sorted({e['op'] for e in creating})))
            elif T == 1:
                ok, need = self.wellformed(i, y)
                add(y, 'U22', ok, 'node', f'{L}1', i, where=n['where'], detail=';'.join(need))
            else:
                ok, need = self.wellformed(i, y)
                add(y, 'U23', ok, 'node', f'{L}{T}', i, where=n['where'], detail=';'.join(need))
        # ---- edges
        for e in self.E:
            k, y, s, t = e['kind'], e['_y'], e['src'], e.get('tgt')
            tag = next((tg[1:] for tg in e.get('tags', []) if tg.startswith('#U')), None)
            if k == 'mot':
                rule, g = 'U3', self.guard_mot(e)
            elif k == 'conf':
                rule = 'U4'
                g = self.live(s, y) and self.live(t, y)
            elif k == 'def':
                if e['op'] == 'NEW':
                    rule, g = 'U7', self.ny(s) <= self.ny(t)
                else:
                    rule = 'U9'
                    g = any(b['kind'] == 'bld' and b['src'] != t and self.ny(b['src']) is not None
                            and self.ny(b['src']) <= self.ny(t) for b in self.inc[s]) or \
                        any(d['kind'] == 'def' and d['tgt'] != t and self.ny(d['tgt']) is not None
                            and self.ny(d['tgt']) <= self.ny(t) for d in self.out[s])
            elif k == 'bld':
                rule, g = 'U8', self.ny(s) <= self.ny(t)
            elif k == 'ext':
                rule, g = 'U10', self.ny(t) <= self.ny(s)
            elif k == 'fam':
                rule = 'U2' if N[s]['layer'] == 'O' else 'U10'
                g = True
            elif k == 'uni':
                rule, g = 'U11', self.ny(t) is not None and self.ny(t) <= y
            elif k == 'eqv':
                rule, g = 'U12', True
            elif k == 'acc':
                oy = self.ny(t)
                principle = N[s]['kind'] in PRINCIPLE_KINDS
                if e.get('pred'):
                    rule = 'U13'
                    g = (oy is None or oy >= y) and not self.retired_before(s, y)
                elif e['status'] == 'fail':
                    rule, g = 'U16', not self.retired_before(s, y)
                elif tag == 'U17' or (principle and oy is not None and oy <= self.ny(s)):
                    rule, g = 'U17', oy is not None and oy <= self.ny(s)
                else:
                    rule = 'U14'
                    g = oy is not None and oy <= y and not self.retired_before(s, y)
            elif k in ('red', 'eft'):
                rule = 'U18'
                hi, lo = (s, t) if k == 'red' else (t, s)
                A_lo = self.accounted_by(lo, y)
                if not A_lo:
                    g = None
                else:
                    A_hi = self.accounted_by(hi, END, ('full', 'partial'))
                    g = bool(A_lo & A_hi)
            elif k == 'cal':
                rule, g = 'U19', True
            elif k == 'ret' or (k == 'sup' and e.get('mode') == 'retire'):
                rule = 'U20'
                m = s if k == 'ret' else t
                fails = any(a['status'] == 'fail' and a['_known'] is not None and a['_known'] <= y
                            for a in self.acc_by_model[m])
                confs = any(c['kind'] == 'conf' and (c['src'] == m or c.get('tgt') == m) and c['_y'] <= y
                            for c in self.out[m] + self.inc[m])
                g = fails or confs
            elif k == 'sup':
                rule = 'U21'
                g = any(r['kind'] in ('red', 'ext', 'uni') and r['tgt'] == t for r in self.inc[t]) or \
                    any(r['kind'] == 'eft' and r['src'] == t for r in self.out[t])
            elif k in ABSTRACT_KINDS:
                c, other = cluster_endpoints(e)
                cy, oy = self.ny(c), self.ny(other)
                low_tier = N[other]['tier'] if other in N else 0
                if y is not None and cy is not None and y > cy and oy is not None and oy >= cy and N[c]['tier'] > low_tier:
                    rule = 'U24'
                    g = self.wellformed(c, oy - 1)[0] if oy > cy else self.wellformed(c, cy)[0]
                else:
                    rule = 'U22' if N[c]['tier'] == 1 else 'U23'
                    g = True
            elif k in RELATION_KINDS:
                a, b = s, t
                ta, tb = N[a]['tier'], N[b]['tier']
                if min(ta, tb) == 0:
                    hi_, lo_ = (a, b) if ta > tb else (b, a)
                    if self.ny(lo_) is not None and self.ny(lo_) > self.ny(hi_):
                        rule, g = 'U24', self.wellformed(hi_, self.ny(lo_) - 1)[0]
                    else:
                        rule, g = 'U23', True
                else:
                    rule, g = 'U23', True
            else:
                continue
            if tag and tag in RULES and k != 'acc':
                rule = tag
            add(y, rule, g, 'edge', k, s, t, where=e['where'],
                detail=(e.get('status') or e.get('op') or e.get('mode') or e.get('ptype') or e.get('role') or ''))
            e['_rule'] = rule
            e['_guard'] = g
        # ---- derived test events for predictions
        for e in self.E:
            if e['kind'] == 'acc' and e.get('pred'):
                oy = self.ny(e['tgt'])
                if oy is None or oy > END:
                    continue
                g = not self.retired_before(e['src'], oy)
                rule = 'U16' if e['status'] == 'fail' else 'U15'
                add(oy, rule, g, 'derived', 'test', e['src'], e['tgt'], where=e['where'],
                    detail=f"pred {e['_y']} -> obs {oy} ({e['status']})")
        ev.sort(key=lambda d: (d['year'], list(RULES).index(d['rule'])))
        self.events = ev
        return ev

    # ------------------------------------------------------------------ invariants
    def invariants(self):
        N, res = self.N, OrderedDict()
        # I1: every tier-0 state has a def from a model not later than the state; no tier-0 O--S edges
        no_def = [s for s in self.states if not any(e['kind'] == 'def' and self.ny(e['src']) is not None
                                                    and self.ny(e['src']) <= self.ny(s) for e in self.inc[s])]
        os_edges = [e['where'] for e in self.E if e.get('tgt') in N and
                    {(N[e['src']]['layer'], N[e['src']]['tier']), (N[e['tgt']]['layer'], N[e['tgt']]['tier'])} ==
                    {('O', 0), ('S', 0)}]
        res['I1_states_without_def'] = no_def
        res['I1_tier0_O_S_edges'] = os_edges
        # I2: layer discipline per edge kind
        expect = {'mot': ('O', 'M'), 'acc': ('M', 'O'), 'def': ('M', 'S'), 'bld': ('S', 'M'), 'cal': ('O', 'M')}
        bad = []
        for e in self.E:
            k = e['kind']
            if k in expect:
                a, b = expect[k]
                if not (N[e['src']]['layer'] == a and N[e['src']]['tier'] == 0 and N[e['tgt']]['layer'] == b
                        and N[e['tgt']]['tier'] == 0):
                    bad.append(e['where'])
            elif k in MM_KINDS:
                if not all(N[x]['layer'] == 'M' and N[x]['tier'] == 0 for x in (e['src'], e['tgt'])):
                    bad.append(e['where'])
            elif k in ('mem', 'cut'):
                if not N[e['src']]['tier'] < N[e['tgt']]['tier'] and not e['tgt'].startswith('e.'):
                    bad.append(e['where'])
        res['I2_layer_discipline_violations'] = bad
        # I3: filtration
        filt = []
        for e in self.E:
            ys = [self.ny(x) for x in (e['src'], e.get('tgt')) if x in N and self.ny(x) is not None]
            if e['kind'] == 'acc' and e.get('pred'):
                if self.ny(e['src']) is not None and e['_y'] < self.ny(e['src']):
                    filt.append(e['where'])
                oy = self.ny(e['tgt'])
                if oy is not None and e['_y'] > oy:
                    filt.append(e['where'])
            elif e['kind'] in ('mot', 'bld', 'def'):
                a, b = self.ny(e['src']), self.ny(e['tgt'])
                if a is not None and b is not None and a > b:
                    filt.append(e['where'])
            elif ys and e['_y'] is not None and e['_y'] < max(ys):
                filt.append(e['where'])
        res['I3_filtration_violations'] = filt
        # I4: well-formedness at 2026
        gaps = OrderedDict()
        for i, n in N.items():
            if n['tier'] >= 1:
                ok, need = self.wellformed(i, END)
                if not ok:
                    gaps[i] = need
        res['I4_wellformedness_gaps'] = gaps
        # I5: golden rule -- free operations preserve the free class
        gr = []
        for t, n in N.items():
            if t.startswith('t.') and self.triad_type(t) == 'resource':
                legs = {e.get('role'): e['tgt'] for e in self.out[t] if e['kind'] == 'leg'}
                p, c = legs.get('freeops'), legs.get('free')
                ok = any(e['kind'] == 'pres' and e['tgt'] == c for e in self.out.get(p, []))
                gr.append((t, p, c, ok))
        res['I5_golden_rule'] = gr
        # I6: Post's general correspondence principle for restrictions
        res['I6_restrict_without_correspondence'] = [e['where'] for e in self.E if e['kind'] == 'sup'
                                                     and e.get('mode') == 'restrict' and not e.get('_guard')]
        # I7: problem-driven models
        und = [m for m in self.models if N[m]['kind'] not in NOT_PROBLEM_DRIVEN and
               not any(ev['guard'] for ev in self.events if ev['itype'] == 'node' and ev['src'] == m)]
        res['I7_models_without_recorded_motivation'] = und
        self.inv = res
        return res

    # ------------------------------------------------------------------ metrics
    def year_grid(self):
        ys = sorted({n['year'] for n in self.N.values() if n['year'] is not None})
        return [y for y in ys if y < 1550] + list(range(1550, END + 1)), ys

    def metrics_by_year(self, years):
        N = self.N
        rows = []
        node_y = {i: n['year'] for i, n in N.items()}
        ey = [(e['_y'], e['kind']) for e in self.E]
        T1 = [i for i, n in N.items() if n['tier'] == 1]
        members = defaultdict(set)
        for e in self.E:
            if e['kind'] in ('mem', 'cut') and N[e['tgt']]['tier'] == 1 and N[e['src']]['tier'] == 0:
                members[e['tgt']].add((e['src'], e['_y']))
        for t in years:
            r = OrderedDict(year=t)
            for (L, T) in [('O', 0), ('M', 0), ('S', 0), ('O', 1), ('M', 1), ('S', 1), ('M', 2), ('M', 3)]:
                r[f'{L}{T}'] = sum(1 for i, n in N.items() if n['layer'] == L and n['tier'] == T
                                   and n['year'] is not None and n['year'] <= t)
            r['edges'] = sum(1 for y, k in ey if y is not None and y <= t)
            obs_t = [o for o in self.obs if node_y[o] is not None and node_y[o] <= t]
            st = Counter(self.obs_state(o, t) for o in obs_t)
            r['observed'] = len(obs_t)
            r['full'] = st['full']; r['partial'] = st['partial']; r['fail_only'] = st['fail']; r['none'] = st['none']
            r['closure'] = round(st['full'] / len(obs_t), 4) if obs_t else None
            ms = Counter(self.status(m, t) for m in self.models)
            for s in ('proposed', 'active', 'restricted', 'retired'):
                r['models_' + s] = ms[s]
            r['open_conf'] = sum(1 for e in self.E if e['kind'] == 'conf' and e['_y'] <= t and
                                 (not e.get('resolved') or (e.get('resolved_year') or 9999) > t)
                                 and self.live(e['src'], t) and self.live(e['tgt'], t))
            r['open_pred'] = sum(1 for e in self.E if e['kind'] == 'acc' and e.get('pred') and e['_y'] <= t and
                                 (self.ny(e['tgt']) is None or self.ny(e['tgt']) > t))
            t1 = [c for c in T1 if node_y[c] <= t]
            cov = {o for c in t1 for (o, y) in members[c] if y is not None and y <= t}
            r['T1'] = len(t1)
            r['T0_covered'] = len(cov)
            r['compression'] = round(len(cov) / len(t1), 3) if t1 else None
            rows.append(r)
        return rows

    def lags(self):
        N = self.N
        pred = []
        for e in self.E:
            if e['kind'] == 'acc' and e.get('pred'):
                oy = self.ny(e['tgt'])
                pred.append(dict(model=e['src'], observable=e['tgt'], status=e['status'], pred_year=e['_y'],
                                 obs_year=oy, lag=None if oy is None else oy - e['_y'],
                                 branch=N[e['tgt']]['branch'], where=e['where']))
        expl = []
        for o in self.obs:
            oy = self.ny(o)
            if oy is None:
                continue
            fulls = [e for e in self.acc_by_obs[o] if e['status'] == 'full']
            if not fulls:
                expl.append(dict(observable=o, obs_year=oy, first_full_year=None, model=None, lag=None, predicted=False,
                                 branch=N[o]['branch']))
                continue
            e = min(fulls, key=lambda a: a['_y'])
            expl.append(dict(observable=o, obs_year=oy, first_full_year=e['_y'], model=e['src'], lag=e['_y'] - oy,
                             predicted=bool(e.get('pred')), branch=N[o]['branch']))
        abst = []
        for c, n in N.items():
            if n['tier'] >= 1:
                gy = self.guard_true_year(c)
                abst.append(dict(node=c, tier=n['tier'], layer=n['layer'], kind=n['kind'], year=n['year'],
                                 guard_true_year=gy, lag=None if gy is None else n['year'] - gy,
                                 wellformed_2026=self.wellformed(c, END)[0]))
        return pred, expl, abst

    def laudan(self, m, t, w_partial=0.5):
        solved = partial = anomalies = 0
        for e in self.acc_by_model[m]:
            if e['_known'] is None or e['_known'] > t:
                continue
            if e['status'] == 'full':
                solved += 1
            elif e['status'] == 'partial':
                partial += 1
            else:
                anomalies += 1
        concept = 0
        for c in self.out[m] + self.inc[m]:
            if c['kind'] == 'conf' and c['_y'] <= t and (c['src'] == m or c.get('tgt') == m):
                if not c.get('resolved') or (c.get('resolved_year') or 9999) > t:
                    concept += 1
        eff = solved + w_partial * partial - anomalies - concept
        return dict(solved=solved, partial=partial, anomalies=anomalies, conceptual=concept, effectiveness=eff)

    def laudan_supersessions(self):
        rows = []
        for e in self.E:
            if e['kind'] == 'sup':
                t = e['_y']
                new, old = e['src'], e['tgt']
                a, b = self.laudan(new, t), self.laudan(old, t)
                a10, b10 = self.laudan(new, t + 10), self.laudan(old, t + 10)
                rows.append(dict(year=t, mode=e.get('mode'), new=new, old=old,
                                 eff_new=a['effectiveness'], eff_old=b['effectiveness'],
                                 eff_new_10y=a10['effectiveness'], eff_old_10y=b10['effectiveness'],
                                 new_ge_old=a['effectiveness'] >= b['effectiveness'],
                                 new_ge_old_10y=a10['effectiveness'] >= b10['effectiveness'], where=e['where']))
        return rows

    # ------------------------------------------------------------------ mechanical discovery
    def discover_effects(self, min_members=2):
        """candidate effect clusters: observables that a model fails on and a later model accounts for"""
        groups = defaultdict(dict)   # (fail_model, succ_model) -> {obs: year both known}
        for o in self.obs:
            fails = [(e['src'], e['_known']) for e in self.acc_by_obs[o] if e['status'] == 'fail' and e['_known'] is not None]
            succ = [(e['src'], e['_known']) for e in self.acc_by_obs[o] if e['status'] in ('full', 'partial')
                    and e['_known'] is not None]
            for fm, fy in fails:
                for sm, sy in succ:
                    if sm != fm:
                        groups[(fm, sm)][o] = max(fy, sy)
        cands = {}
        for (fm, sm), d in groups.items():
            if len(d) < min_members:
                continue
            key = frozenset(d)
            yr = sorted(d.values())[min_members - 1]
            if key not in cands or yr < cands[key]['year']:
                cands[key] = dict(members=sorted(d), year=yr, pairs=[(fm, sm)])
            else:
                cands[key]['pairs'].append((fm, sm))
        cands = list(cands.values())
        # historical effects
        hist = []
        for c, n in self.N.items():
            if c.startswith('e.'):
                mem = {e['src'] for e in self.inc[c] if e['kind'] in ('mem', 'cut') and self.N[e['src']]['tier'] == 0}
                nog = {e['src'] for e in self.inc[c] if e['kind'] == 'nogo'}
                hist.append((c, n['year'], mem, nog))
        rows = []
        used = set()
        for c, y, mem, nog in hist:
            best, bj, bpair = None, 0.0, None
            for k, cd in enumerate(cands):
                s = set(cd['members'])
                j = len(s & mem) / len(s | mem) if (s | mem) else 0
                bonus = any(fm in nog for fm, _ in cd['pairs'])
                score = j + (0.001 if bonus else 0)
                if score > bj:
                    best, bj, bpair = k, score, bonus
            if best is not None:
                used.add(best)
                cd = cands[best]
                rows.append(dict(effect=c, effect_year=y, n_members=len(mem), cand_members=len(cd['members']),
                                 jaccard=round(bj, 3), nogo_match=bpair, cand_year=cd['year'],
                                 lag=y - cd['year'], fail_model=cd['pairs'][0][0], succ_model=cd['pairs'][0][1]))
            else:
                rows.append(dict(effect=c, effect_year=y, n_members=len(mem), cand_members=0, jaccard=0.0,
                                 nogo_match=False, cand_year=None, lag=None, fail_model=None, succ_model=None))
        # unmatched candidates: not a subset of / similar to any historical effect
        unmatched = []
        for k, cd in enumerate(cands):
            s = set(cd['members'])
            mj = max((len(s & mem) / len(s | mem) for _, _, mem, _ in hist if s | mem), default=0)
            if mj < 0.5:
                unmatched.append(dict(members=cd['members'], n=len(s), year=cd['year'], best_jaccard=round(mj, 3),
                                      pairs=cd['pairs']))
        unmatched.sort(key=lambda d: (-d['n'], d['year']))
        self.candidates = cands
        # variant: failing signature only (observables a common model fails on), no successor required
        fgroups = defaultdict(dict)
        for o in self.obs:
            for e in self.acc_by_obs[o]:
                if e['status'] == 'fail' and e['_known'] is not None:
                    fgroups[e['src']][o] = e['_known']
        fc = [dict(members=set(d), year=sorted(d.values())[min_members - 1], model=m)
              for m, d in fgroups.items() if len(d) >= min_members]
        for r, (c, y, mem, nog) in zip(rows, hist):
            best = max(fc, key=lambda cd: (len(cd['members'] & mem) / len(cd['members'] | mem) if cd['members'] | mem else 0,
                                           cd['model'] in nog), default=None)
            if best is None:
                r.update(failonly_jaccard=0.0, failonly_year=None, failonly_lag=None, failonly_model=None)
                continue
            j = len(best['members'] & mem) / len(best['members'] | mem) if best['members'] | mem else 0
            if j == 0:
                r.update(failonly_jaccard=0.0, failonly_year=None, failonly_lag=None, failonly_model=None)
                continue
            r.update(failonly_jaccard=round(j, 3), failonly_year=best['year'], failonly_lag=y - best['year'],
                     failonly_model=best['model'])
        return rows, unmatched

    # ------------------------------------------------------------------ census
    def census(self, unmatched):
        N, t = self.N, END
        C = OrderedDict()
        rows_un, rows_anom, rows_part = [], [], []
        for o in self.obs:
            st = self.obs_state(o, t)
            if st is None:
                continue
            fails = [e['src'] for e in self.acc_by_obs[o] if e['status'] == 'fail' and self.live(e['src'], t)]
            parts = [e['src'] for e in self.acc_by_obs[o] if e['status'] == 'partial' and self.live(e['src'], t)]
            rec = dict(observable=o, title=N[o]['title'], year=N[o]['year'], branch=N[o]['branch'],
                       failing_live_models=';'.join(fails), partial_live_models=';'.join(parts))
            if st == 'none':
                rows_un.append(rec)
            elif st == 'fail':
                rows_anom.append(rec)
            elif st == 'partial':
                (rows_anom if fails else rows_part).append(rec)
        C['unexplained'] = rows_un
        C['anomalous'] = rows_anom
        C['partially_explained'] = rows_part
        C['open_predictions'] = [dict(model=e['src'], observable=e['tgt'], title=N[e['tgt']]['title'], status=e['status'],
                                      pred_year=e['_y'], where=e['where'])
                                 for e in self.E if e['kind'] == 'acc' and e.get('pred') and
                                 (self.ny(e['tgt']) is None or self.ny(e['tgt']) > t)]
        C['pending_predictions'] = [dict(model=e['src'], model_status=self.status(e['src'], t), observable=e['tgt'],
                                         title=N[e['tgt']]['title'], status=e['status'], pred_year=e['_y'],
                                         obs_year=self.ny(e['tgt']), where=e['where'])
                                    for e in self.E if e['kind'] == 'acc' and e.get('pred') and e['status'] != 'full'
                                    and N[e['tgt']]['kind'] == 'null' and self.live(e['src'], t)]
        C['open_conflicts'] = [dict(m1=e['src'], m2=e['tgt'], year=e['_y'], note=e.get('note', ''), internal=e['src'] == e['tgt'],
                                    where=e['where'])
                               for e in self.E if e['kind'] == 'conf' and not e.get('resolved')
                               and self.live(e['src'], t) and self.live(e['tgt'], t)]
        # correspondence gaps (Post): observables fully accounted by the lower model, not accounted by the higher
        gaps = []
        for e in self.E:
            if e['kind'] in ('red', 'eft'):
                hi, lo = (e['src'], e['tgt']) if e['kind'] == 'red' else (e['tgt'], e['src'])
                A_lo = self.accounted_by(lo, t)
                A_hi = self.accounted_by(hi, t, ('full', 'partial'))
                miss = sorted(A_lo - A_hi)
                gaps.append(dict(higher=hi, lower=lo, kind=e['kind'], year=e['_y'], lower_full=len(A_lo),
                                 retained=len(A_lo & A_hi), missing=';'.join(miss), where=e['where']))
        C['correspondence_gaps'] = [g for g in gaps if g['missing']]
        self.post = gaps
        C['proposed_only_models'] = [dict(model=m, title=N[m]['title'], year=N[m]['year'], branch=N[m]['branch'],
                                          partial_accounts=len(self.accounted_by(m, t, ('partial',))),
                                          failures=sum(1 for e in self.acc_by_model[m] if e['status'] == 'fail'))
                                     for m in self.models if self.status(m, t) == 'proposed'
                                     and N[m]['kind'] not in NOT_PROBLEM_DRIVEN]
        C['wellformedness_gaps'] = [dict(node=c, title=N[c]['title'], missing='; '.join(v))
                                    for c, v in self.inv['I4_wellformedness_gaps'].items()]
        C['candidate_effects'] = [dict(members=';'.join(d['members']), n=d['n'], year=d['year'],
                                       fail_model=d['pairs'][0][0], succ_model=d['pairs'][0][1],
                                       best_jaccard_historical=d['best_jaccard']) for d in unmatched if d['n'] >= 3]
        # unification targets: live models sharing accounted observables with no linking edge or common unifier
        live = [m for m in self.models if self.status(m, t) in ('active', 'restricted')]
        acc_sets = {m: self.accounted_by(m, t, ('full', 'partial')) for m in live}
        linked = set()
        unifiers = defaultdict(set)
        for e in self.E:
            if e['kind'] in ('red', 'eft', 'uni', 'eqv', 'ext', 'sup'):
                linked.add(frozenset((e['src'], e['tgt'])))
            if e['kind'] == 'uni':
                unifiers[e['tgt']].add(e['src'])
        targets = []
        for i, a in enumerate(live):
            for b in live[i + 1:]:
                ov = acc_sets[a] & acc_sets[b]
                if len(ov) >= 2 and frozenset((a, b)) not in linked and not (unifiers[a] & unifiers[b]) \
                        and N[a]['branch'] != N[b]['branch']:
                    targets.append(dict(m1=a, m2=b, shared=len(ov), shared_observables=';'.join(sorted(ov)),
                                        branches=f"{N[a]['branch']}/{N[b]['branch']}"))
        targets.sort(key=lambda d: -d['shared'])
        C['unification_targets'] = targets
        self.C = C
        return C


# ---------------------------------------------------------------------- outputs
def write_csv(path, rows, fields=None):
    if not rows:
        with open(path, 'w', newline='') as f:
            f.write('' if fields is None else ','.join(fields) + '\n')
        return
    fields = fields or list(rows[0].keys())
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)


def run(data_dir, out_dir):
    net = gen_dsl.load(data_dir)
    errs = net.validate()
    if errs:
        raise SystemExit('validation errors: %d' % len(errs))
    R = Replay(net)
    ev = R.build_events()
    inv = R.invariants()
    years, node_years = R.year_grid()
    mby = R.metrics_by_year(years)
    pred, expl, abst = R.lags()
    disc, unmatched = R.discover_effects()
    cen = R.census(unmatched)
    laud = R.laudan_supersessions()
    os.makedirs(out_dir, exist_ok=True)
    write_csv(os.path.join(out_dir, 'events.csv'), ev)
    rule_rows = []
    for r, (name, phase, trig, guard, src) in RULES.items():
        es = [x for x in ev if x['rule'] == r]
        gt = sum(1 for x in es if x['guard'] is True)
        gf = sum(1 for x in es if x['guard'] is False)
        rule_rows.append(dict(rule=r, name=name, phase=phase, trigger=trig, guard=guard, source=src, events=len(es),
                              guard_true=gt, guard_false=gf, guard_na=len(es) - gt - gf,
                              guard_rate=round(gt / (gt + gf), 3) if gt + gf else None))
    write_csv(os.path.join(out_dir, 'rules.csv'), rule_rows)
    write_csv(os.path.join(out_dir, 'metrics_by_year.csv'), mby)
    write_csv(os.path.join(out_dir, 'lags_prediction.csv'), pred)
    write_csv(os.path.join(out_dir, 'lags_explanation.csv'), expl)
    write_csv(os.path.join(out_dir, 'lags_abstraction.csv'), abst)
    write_csv(os.path.join(out_dir, 'discovery_effects.csv'), disc)
    write_csv(os.path.join(out_dir, 'laudan_supersessions.csv'), laud)
    for k, rows in cen.items():
        write_csv(os.path.join(out_dir, f'census_{k}.csv'), rows)
    with open(os.path.join(out_dir, 'invariants.json'), 'w') as f:
        json.dump(inv, f, indent=1, default=list)
    return R, dict(events=ev, rules=rule_rows, metrics=mby, pred=pred, expl=expl, abst=abst, disc=disc,
                   unmatched=unmatched, census=cen, laudan=laud, invariants=inv)


if __name__ == '__main__':
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    run(os.path.join(here, '..', 'data'), os.path.join(here, '..', 'out'))
