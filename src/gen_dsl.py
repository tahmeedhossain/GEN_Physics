"""
gen_dsl.py -- parser for the compact text format of the complete epistemic network of physics.

One statement per line.  '#' starts a comment (only at line start or after whitespace).

Branch header
    @BR CODE | Title

Node lines            TAG id | title | year | reference(s) | kind [| description]
    TAG  = O, M, S            ground tier (T0): observables, models, state spaces / states
           O1, M1, S1         tier 1: clusters (effects, witnesses, quantifiers / frameworks, process classes / state classes)
           M2                 tier 2: cross-layer concepts (resource theories, Noether pairs, universality classes, phases)
           M3                 tier 3: meta-frameworks
    year = integer (negative = BCE), suffix '~' = approximate; '-' = never observed (O nodes that exist only as predictions)

Edge lines (first token is the edge kind; '@YEAR' optional unless stated; '| text' trailing fields)
    mot  O1,O2 > M [@Y] [:ptype]          observable(s) that motivated the model (ptype: unsolved|anomaly|data|unify)
    acc  M [S1,S2] > O ST [!] [@Y]        model (evaluated on states) accounts for O; ST: + full, ~ partial, x fails;
                                          '!' = stated before the observation (prediction)
    def  M > S OP [@Y]                    model defines state space; OP in NEW EXTEND RESTRICT MERGE REPLACE REFINE SPLIT RELABEL COMPOSE
    bld  S > M [@Y]                       model builds on an earlier state space
    cal  O > M [@Y]                       measured value calibrates a model parameter
    red  Mhi > Mlo [@Y] | limit           successor reduces to predecessor in a limit (correspondence)
    uni  M* > M1,M2 [@Y]                  unification
    eft  Mlo > Mhi [@Y] | scale           Mlo is an effective theory of Mhi
    eqv  M1 = M2 [@Y] [| note]            equivalent formulations (or empirically equivalent rivals: note 'empirical')
    ext  Mnew > Mold [@Y]                 generalization (Mold is a special case)
    sup  Mnew > Mold [@Y] | retire|restrict [| reason]
    ret  M @Y | reason                    model retired (refuted or abandoned)
    conf M1 ~ M2 @Y [| resolved=M3@Y] [| note]   conceptual problem (M1 == M2: internal)
    fam  X < Y [@Y]                       X is a special case of Y (same layer, ground tier)
    mem  X > C [@Y] ; cut X > C [@Y]      membership (full / partial) of a lower-tier node in a cluster
    crit M > C [@Y]                       model supplies the criterion (predicate) of a cluster
    test W > C [@Y]                       observable-layer functional decides membership
    nogo M > E [@Y] [| ref]               reference model cannot produce the effect (bound of a witness)
    pres P > C [@Y] [| ref]               process class maps the class into itself
    mono Q > P [@Y] [| ref]               quantifier is non-increasing under the process class
    leg  T > C | role [@Y]                component of a tier-2/3 concept
    sub  C1 < C2 [@Y] [| ref]             inclusion between clusters
    rel  X ~ Y [@Y] | note [| ref]        documented relation between clusters / concepts
    ref  X | reference                    add a reference to a node
Tags: a token '#U17' etc. anywhere in an edge line overrides the rule attribution.
"""
import re, os, glob
from collections import OrderedDict

NODE_TAGS = {'O': ('O', 0), 'M': ('M', 0), 'S': ('S', 0),
             'O1': ('O', 1), 'M1': ('M', 1), 'S1': ('S', 1),
             'M2': ('M', 2), 'M3': ('M', 3)}
EDGE_KINDS = ['mot', 'acc', 'def', 'bld', 'cal', 'red', 'uni', 'eft', 'eqv', 'ext', 'sup', 'ret', 'conf',
              'fam', 'mem', 'cut', 'crit', 'test', 'nogo', 'pres', 'mono', 'leg', 'sub', 'rel', 'comp', 'disj', 'ref']
DEF_OPS = {'NEW', 'EXTEND', 'RESTRICT', 'MERGE', 'REPLACE', 'REFINE', 'SPLIT', 'RELABEL', 'COMPOSE'}
YEAR_RE = re.compile(r'^(-?\d{1,4})(~?)$')


class ParseError(Exception):
    pass


def parse_year(tok, where):
    tok = tok.strip()
    if tok == '-':
        return None, False
    m = YEAR_RE.match(tok)
    if not m:
        raise ParseError(f'{where}: bad year {tok!r}')
    return int(m.group(1)), bool(m.group(2))


def _split_at(line):
    """extract '@YEAR' and '#TAG' tokens; return (rest, year, approx, tags)"""
    year, approx, tags = None, False, []
    out = []
    for tok in line.split(' '):
        if tok.startswith('@') and YEAR_RE.match(tok[1:]):
            year, approx = int(tok[1:].rstrip('~')), tok.endswith('~')
        elif re.match(r'^#U\d+$', tok):
            tags.append(tok[1:])
        else:
            out.append(tok)
    return ' '.join(out), year, approx, tags


def ids(s):
    return [x.strip() for x in s.split(',') if x.strip()]


class Network:
    def __init__(self):
        self.nodes = OrderedDict()
        self.edges = []
        self.branches = OrderedDict()
        self.errors = []

    # ------------------------------------------------------------------ parsing
    def parse_file(self, path):
        branch = None
        fname = os.path.basename(path)
        with open(path, encoding='utf-8') as fh:
            for ln, raw in enumerate(fh, 1):
                where = f'{fname}:{ln}'
                line = raw.rstrip('\n')
                # strip comments ('#' at start, or ' #' not followed by U<digits>)
                line = re.sub(r'(^|\s)#(?!U\d).*$', '', line).strip()
                if not line:
                    continue
                try:
                    if line.startswith('@BR'):
                        code, title = [x.strip() for x in line[3:].split('|', 1)]
                        branch = code
                        self.branches.setdefault(code, {'code': code, 'title': title, 'order': len(self.branches)})
                        continue
                    head = line.split(' ', 1)[0]
                    if head in NODE_TAGS:
                        self._node(head, line[len(head):].strip(), branch, where)
                    elif head in EDGE_KINDS:
                        self._edge(head, line[len(head):].strip(), branch, where)
                    else:
                        raise ParseError(f'{where}: unknown statement {head!r}')
                except ParseError as e:
                    self.errors.append(str(e))
                except Exception as e:  # noqa
                    self.errors.append(f'{where}: {type(e).__name__}: {e} :: {line}')

    def _node(self, tag, rest, branch, where):
        parts = [p.strip() for p in rest.split('|')]
        if len(parts) < 5:
            raise ParseError(f'{where}: node needs 5 fields: {rest}')
        nid = parts[0]
        if nid in self.nodes:
            raise ParseError(f'{where}: duplicate node id {nid}')
        layer, tier = NODE_TAGS[tag]
        year, approx = parse_year(parts[2], where)
        if year is None and not (layer == 'O' and tier == 0):
            raise ParseError(f'{where}: only ground observables may have year "-"')
        self.nodes[nid] = dict(id=nid, layer=layer, tier=tier, title=parts[1], year=year, approx=approx,
                               refs=[r.strip() for r in parts[3].split(';') if r.strip()] if parts[3] else [],
                               kind=parts[4], desc=parts[5] if len(parts) > 5 else '', branch=branch,
                               where=where)

    def _edge(self, kind, rest, branch, where):
        fields = [p.strip() for p in rest.split('|')]
        main, year, approx, tags = _split_at(fields[0])
        extra = fields[1:]
        e = dict(kind=kind, year=year, approx=approx, tags=tags, branch=branch, where=where, extra=extra)
        if kind == 'ref':
            nid = main.strip()
            e.update(src=nid)
            self.edges.append(e)
            return
        if kind == 'ret':
            e.update(src=main.strip(), tgt=main.strip(), reason=extra[0] if extra else '')
            if year is None:
                raise ParseError(f'{where}: ret needs @YEAR')
            self.edges.append(e)
            return
        if kind == 'conf':
            a, b = [x.strip() for x in main.split('~')]
            e.update(src=a, tgt=b, resolved=None, resolved_year=None, note='')
            for x in extra:
                if x.startswith('resolved='):
                    r = x[len('resolved='):]
                    if '@' in r:
                        rid, ry = r.split('@')
                        e['resolved'], e['resolved_year'] = rid.strip(), int(ry.strip().rstrip('~'))
                    else:
                        e['resolved'] = r.strip()
                else:
                    e['note'] = x
            if year is None:
                raise ParseError(f'{where}: conf needs @YEAR')
            self.edges.append(e)
            return
        if kind in ('eqv',):
            a, b = [x.strip() for x in main.split('=')]
            e.update(src=a, tgt=b, note=extra[0] if extra else '')
            self.edges.append(e)
            return
        if kind in ('rel', 'comp', 'disj'):
            a, b = [x.strip() for x in main.split('~')]
            e.update(src=a, tgt=b, note=extra[0] if extra else '', ref=extra[1] if len(extra) > 1 else '')
            self.edges.append(e)
            return
        if kind in ('fam', 'sub'):
            a, b = [x.strip() for x in main.split('<')]
            e.update(src=a, tgt=b, ref=extra[0] if extra else '')
            self.edges.append(e)
            return
        if kind == 'mot':
            ptype = None
            m = re.search(r':(\w+)\s*$', main)
            if m:
                ptype = m.group(1)
                main = main[:m.start()].strip()
            a, b = [x.strip() for x in main.split('>')]
            for src in ids(a):
                ee = dict(e)
                ee.update(src=src, tgt=b, ptype=ptype)
                self.edges.append(ee)
            return
        if kind == 'acc':
            pred = False
            m = re.match(r'^(\S+)\s*(\[[^\]]*\])?\s*>\s*(\S+)\s+([+~x])\s*(!?)\s*$', main)
            if not m:
                raise ParseError(f'{where}: bad acc: {main}')
            mid, on, oid, st, bang = m.groups()
            on_ids = ids(on[1:-1]) if on else []
            e.update(src=mid, tgt=oid, on=on_ids, status={'+': 'full', '~': 'partial', 'x': 'fail'}[st],
                     pred=(bang == '!'), ref=extra[0] if extra else '')
            self.edges.append(e)
            return
        if kind == 'def':
            m = re.match(r'^(\S+)\s*>\s*(\S+)\s+(\w+)\s*$', main)
            if not m or m.group(3) not in DEF_OPS:
                raise ParseError(f'{where}: bad def: {main}')
            e.update(src=m.group(1), tgt=m.group(2), op=m.group(3))
            self.edges.append(e)
            return
        if kind in ('uni',):
            a, b = [x.strip() for x in main.split('>')]
            for t in ids(b):
                ee = dict(e)
                ee.update(src=a, tgt=t, note=extra[0] if extra else '')
                self.edges.append(ee)
            return
        if kind == 'sup':
            a, b = [x.strip() for x in main.split('>')]
            mode = extra[0] if extra else 'restrict'
            if mode not in ('retire', 'restrict'):
                raise ParseError(f'{where}: sup mode must be retire|restrict')
            e.update(src=a, tgt=b, mode=mode, reason=extra[1] if len(extra) > 1 else '')
            self.edges.append(e)
            return
        if kind == 'leg':
            a, b = [x.strip() for x in main.split('>')]
            e.update(src=a, tgt=b, role=extra[0] if extra else '')
            self.edges.append(e)
            return
        # generic binary  A > B
        if '>' not in main:
            raise ParseError(f'{where}: expected ">" in {kind}: {main}')
        a, b = [x.strip() for x in main.split('>', 1)]
        srcs = ids(a) if kind in ('mem', 'cut', 'crit', 'test', 'nogo', 'pres', 'mono', 'cal', 'bld') else [a]
        for src in srcs:
            ee = dict(e)
            ee.update(src=src, tgt=b)
            if kind in ('red', 'eft'):
                ee['note'] = extra[0] if extra else ''
            elif kind in ('nogo', 'pres', 'mono', 'cal', 'ext'):
                ee['ref'] = extra[0] if extra else ''
            self.edges.append(ee)

    # --------------------------------------------------------------- validation
    LAYER_RULES = {
        'mot': ('O', 'M'), 'acc': ('M', 'O'), 'def': ('M', 'S'), 'bld': ('S', 'M'), 'cal': ('O', 'M'),
        'red': ('M', 'M'), 'uni': ('M', 'M'), 'eft': ('M', 'M'), 'eqv': ('M', 'M'), 'ext': ('M', 'M'),
        'sup': ('M', 'M'), 'ret': ('M', 'M'), 'conf': ('M', 'M'), 'crit': ('M', None), 'test': ('O', None),
        'nogo': ('M', 'O'), 'pres': ('M', None), 'mono': ('O', 'M'), 'leg': ('M', None),
    }

    def validate(self):
        errs = list(self.errors)
        N = self.nodes
        for e in self.edges:
            k = e['kind']
            for end in ('src', 'tgt'):
                if end in e and e[end] not in N:
                    errs.append(f"{e['where']}: unknown node {e[end]!r} in {k}")
            if k == 'acc':
                for s in e['on']:
                    if s not in N:
                        errs.append(f"{e['where']}: unknown state {s!r} in acc")
                    elif N[s]['layer'] != 'S':
                        errs.append(f"{e['where']}: acc 'on' must be S: {s}")
            if k == 'ref' or e.get('src') not in N or e.get('tgt', e.get('src')) not in N:
                continue
            a, b = N[e['src']], N[e.get('tgt', e['src'])]
            rule = self.LAYER_RULES.get(k)
            if rule:
                la, lb = rule
                if la and a['layer'] != la:
                    errs.append(f"{e['where']}: {k} source must be {la}: {a['id']}")
                if lb and b['layer'] != lb:
                    errs.append(f"{e['where']}: {k} target must be {lb}: {b['id']}")
            if k in ('fam', 'sub', 'comp', 'disj') and a['layer'] != b['layer']:
                errs.append(f"{e['where']}: {k} must stay in one layer: {a['id']} {b['id']}")
            if k in ('mem', 'cut'):
                if a['layer'] != b['layer']:
                    errs.append(f"{e['where']}: {k} must stay in one layer: {a['id']} -> {b['id']}")
                if a['tier'] >= b['tier']:
                    errs.append(f"{e['where']}: {k} must go up a tier: {a['id']}(T{a['tier']}) -> {b['id']}(T{b['tier']})")
            if k in ('crit', 'test', 'leg', 'pres') and b['tier'] < 1:
                errs.append(f"{e['where']}: {k} target must be a cluster: {b['id']}")
            if k == 'leg' and a['tier'] < 2:
                errs.append(f"{e['where']}: leg source must be tier 2/3: {a['id']}")
            if k == 'mono' and (a['tier'] < 1 or b['tier'] < 1):
                errs.append(f"{e['where']}: mono between clusters: {a['id']} {b['id']}")
        return errs


def load(data_dir):
    net = Network()
    for path in sorted(glob.glob(os.path.join(data_dir, '*.gen'))):
        net.parse_file(path)
    for e in net.edges:  # apply 'ref' statements
        if e['kind'] == 'ref' and e['src'] in net.nodes:
            net.nodes[e['src']]['refs'].extend([r.strip() for r in e['extra'][0].split(';') if r.strip()])
    net.edges = [e for e in net.edges if e['kind'] != 'ref']
    return net
