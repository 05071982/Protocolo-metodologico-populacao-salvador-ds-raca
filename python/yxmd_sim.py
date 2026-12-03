# Simulador mínimo do .yxmd (só as ferramentas usadas), para conferir ligações e configurações
import xml.etree.ElementTree as ET, pandas as pd, numpy as np, re, os, sys
WF = sys.argv[1]; BASE = os.path.dirname(WF)
root = ET.parse(WF).getroot()
nodes = {int(n.get('ToolID')): n for n in root.find('Nodes')}
conns = [(int(c.find('Origin').get('ToolID')), c.find('Origin').get('Connection'), int(c.find('Destination').get('ToolID')),
          c.find('Destination').get('Connection'), c.get('name')) for c in root.find('Connections')]
out = {}
def inputs(t):
    return [(oa, ib, nm, out[(a, oa)]) for a, oa, b, ib, nm in conns if b == t]
def cast(df, f, ty):
    if ty == 'Int32': df[f] = pd.to_numeric(df[f]).round().astype('int64')
    elif ty == 'Double': df[f] = df[f].map(lambda v: float(v) if isinstance(v, str) else v).astype(float)
    else: df[f] = df[f].astype(str)
def apply_select(df, sf):
    keep_unknown = True; cols = []; seen = set()
    for s in sf:
        f = s.get('field')
        if f == '*Unknown': keep_unknown = s.get('selected') == 'True'; continue
        seen.add(f)
        if f not in df.columns: continue
        if s.get('selected') == 'True':
            if s.get('type'): cast(df, f, s.get('type'))
            cols.append(f)
    if keep_unknown: cols += [c for c in df.columns if c not in seen]
    return df[cols].copy()
def expr(e):
    p = re.sub(r'\[([A-Za-z_0-9]+)\]', r'D["\1"]', e)
    p = p.replace('FLOOR(', 'np.floor(').replace('IIF(', 'np.where(')
    p = re.sub(r'Round\(([^,]+),1\)', r'np.floor(\1+0.5)', p)
    p = re.sub(r'(?<![<>=!])=(?!=)', '==', p)
    return p
def tool(t):
    n = nodes[t]; pl = n.find('GuiSettings').get('Plugin').split('.')[-1]; cfg = n.find('Properties/Configuration')
    ins = inputs(t)
    if pl == 'TextBox': return
    if pl == 'TextInput':
        f = [x.get('name') for x in cfg.find('Fields')]; r = [c.text for c in cfg.find('Data/r')]
        out[(t, 'Output')] = pd.DataFrame([r], columns=f)
    elif pl == 'DbFileInput':
        p = os.path.join(BASE, cfg.find('File').text.replace('.\\', '').replace('\\', '/'))
        out[(t, 'Output')] = pd.read_csv(p, dtype=str)
    elif pl == 'AlteryxSelect':
        out[(t, 'Output')] = apply_select(ins[0][3].copy(), cfg.find('SelectFields'))
    elif pl == 'Join':
        L = [d for oa, ib, nm, d in ins if ib == 'Left'][0]; R = [d for oa, ib, nm, d in ins if ib == 'Right'][0]
        kl = [f.get('field') for f in cfg.findall('JoinInfo')[0]]; kr = [f.get('field') for f in cfg.findall('JoinInfo')[1]]
        R2 = R.rename(columns={c: 'Right_' + c for c in R.columns if c in L.columns})
        J = L.merge(R2, left_on=kl, right_on=['Right_' + k if k in L.columns else k for k in kr])
        out[(t, 'Join')] = apply_select(J, cfg.find('SelectConfiguration/Configuration/SelectFields'))
    elif pl == 'Formula':
        D = ins[0][3].copy()
        for ff in cfg.find('FormulaFields'):
            v = eval(expr(ff.get('expression')), {'np': np, 'D': D})
            D[ff.get('field')] = v if np.ndim(v) else np.repeat(v, len(D))
            cast(D, ff.get('field'), ff.get('type')) if ff.get('type') != 'V_WString' else None
        out[(t, 'Output')] = D
    elif pl == 'Summarize':
        D = ins[0][3]; g = []; agg = {}
        for s in cfg.find('SummarizeFields'):
            a = s.get('action')
            if a == 'GroupBy': g.append(s.get('field'))
            else: agg[s.get('rename')] = (s.get('field'), {'Sum': 'sum', 'Min': 'min'}[a])
        out[(t, 'Output')] = D.groupby(g, as_index=False).agg(**agg) if g else pd.DataFrame({k: [D[f].agg(fn)] for k, (f, fn) in agg.items()})
    elif pl == 'AppendFields':
        T = [d for oa, ib, nm, d in ins if ib == 'Targets'][0]; S = [d for oa, ib, nm, d in ins if ib == 'Source'][0]
        S2 = S.rename(columns={c: 'Source_' + c for c in S.columns if c in T.columns})
        out[(t, 'Output')] = apply_select(T.merge(S2, how='cross'), cfg.find('SelectFields'))
    elif pl == 'Sort':
        f = [(x.get('field'), x.get('order') == 'Ascending') for x in cfg.find('SortInfo')]
        out[(t, 'Output')] = ins[0][3].sort_values([a for a, b in f], ascending=[b for a, b in f], kind='mergesort').reset_index(drop=True)
    elif pl == 'RecordID':
        D = ins[0][3].copy(); D.insert(0, 'RID', np.arange(1, len(D) + 1)); out[(t, 'Output')] = D
    elif pl == 'Union':
        out[(t, 'Output')] = pd.concat([d for oa, ib, nm, d in sorted(ins, key=lambda z: z[2])], ignore_index=True)
    elif pl == 'DbFileOutput':
        p = os.path.join(BASE, cfg.find('File').text.replace('.\\', '').replace('\\', '/')); ins[0][3].to_csv(p, index=False)
    elif pl == 'BrowseV2':
        print('Browse', t, ins[0][3].to_dict('records'))
    else: raise ValueError(pl)
done = set()
while len(done) < len(nodes):
    for t in nodes:
        if t in done: continue
        if all((a, oa) in out for a, oa, b, ib, nm in conns if b == t):
            tool(t); done.add(t)
print('ok')
