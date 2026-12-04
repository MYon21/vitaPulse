import json, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8'))
W = d['scoringRule']['weights']; D = d['scoringRule']['deductions']; floor = d['scoringRule']['floor']
cats = list(W)
res = []
for s in d['screens']:
    sc = {}
    for c in cats:
        if c in s['excluded']:
            sc[c] = None; continue
        ded = sum(D[x['sev']] for x in d['defects'] for (sid, cat) in x['impacts'] if sid == s['id'] and cat == c)
        sc[c] = max(floor, 10 - ded)
    wsum = sum(W[c] for c in cats if sc[c] is not None)
    overall = round(sum(W[c] * sc[c] for c in cats if sc[c] is not None) / wsum, 2)
    open_p01 = sorted({x['id'] for x in d['defects'] if x['sev'] in ('P0', 'P1') and any(i[0] == s['id'] for i in x['impacts'])})
    below = [c for c in cats if sc[c] is not None and sc[c] < d['gates']['categoryMin']]
    passed = overall >= d['gates']['screenOverallMin'] and not below and not open_p01 and not any(v.startswith('NV') for v in s['excluded'].values())
    res.append({'id': s['id'], 'name': s['name'], 'scores': sc, 'overall': overall, 'provisional': any(v.startswith('NV') for v in s['excluded'].values()),
                'categoriesBelow8': below, 'openP0P1': open_p01, 'gate': 'PASS' if passed else 'FAIL'})
sev = {k: sum(1 for x in d['defects'] if x['sev'] == k) for k in ['P0', 'P1', 'P2', 'P3']}
app = round(sum(r['overall'] for r in res) / len(res), 2)
catavg = {c: round(sum(r['scores'][c] for r in res if r['scores'][c] is not None) / max(1, sum(1 for r in res if r['scores'][c] is not None)), 2) for c in cats}
summary = {'run': d['run'], 'screens': res, 'appOverall': app, 'categoryAverages': catavg, 'defectCounts': sev, 'totalDefects': len(d['defects']),
           'releaseReadiness': 'NOT READY — quality gates fail (open P1 defects; Accessibility below 8/10 on 6 of the 7 screens where it was measured; 4 screens have unverified categories)'}
json.dump(summary, open(out, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
for r in res: print(r['id'], r['overall'], 'prov' if r['provisional'] else '', r['gate'], {k: v for k, v in r['scores'].items()}, r['openP0P1'])
print('app', app, catavg, sev)
