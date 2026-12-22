"""MCP ecosystem figures from one snapshot dir (registry_*.json.gz pages + gh_topic_*.json.gz pages).
Usage: python -I mcp_stats.py 2026-12 > summary.txt"""
import gzip, json, glob, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from urllib.parse import urlparse
D = sys.argv[1]; SNAP = datetime(2026, 12, 14, tzinfo=timezone.utc)
load = lambda f: json.loads(gzip.open(f).read() or b'{}')
ts = lambda s: datetime.fromisoformat(re.sub(r'\.\d+', '', s).replace('Z', '+00:00'))
pc = lambda k, n: f'{k:,} ({100*k/n:.1f}%)' if n else '0'
def med(v): v = sorted(v); return v[len(v)//2] if v else None
vers = defaultdict(list); bad = 0
for f in glob.glob(D + '/registry_*.gz'):
    for e in load(f).get('servers') or []:
        m = e['_meta'].get('io.modelcontextprotocol.registry/official')
        if not m: bad += 1; continue
        vers[e['server']['name']].append((e['server'], m))
tot = sum(map(len, vers.values()))
print(f'REGISTRY entries (versions) {tot:,}; names {len(vers):,}; no meta {bad}')
L = {}
for n, v in vers.items():
    c = [x for x in v if x[1].get('isLatest')] or [max(v, key=lambda x: x[1]['publishedAt'])]; L[n] = c[0]
print('status of latest', Counter(m['status'] for _, m in L.values()))
A = {n: x for n, x in L.items() if x[1]['status'] == 'active'}; N = len(A); print('active', N)
first = {n: min(ts(m['publishedAt']) for _, m in vers[n]) for n in A}; last = {n: max(ts(m['publishedAt']) for _, m in vers[n]) for n in A}
print('first published by month', sorted(Counter(d.strftime('%Y-%m') for d in first.values()).items()))
print('only one version', pc(sum(len(vers[n]) == 1 for n in A), N), 'median versions', med([len(vers[n]) for n in A]))
for d in (30, 90, 180): print(f'latest version older than {d}d', pc(sum((SNAP - last[n]).days > d for n in A), N))
old = [n for n in A if (SNAP - first[n]).days > 90]; print('first published >90d ago', len(old), 'of those never updated', pc(sum(len(vers[n]) == 1 for n in old), len(old)))
ns = Counter(n.split('/')[0] for n in A); print('publishers (namespaces)', len(ns), 'with one server', pc(sum(v == 1 for v in ns.values()), len(ns)))
print('top publishers', ns.most_common(15)); c = [v for _, v in ns.most_common()]
for k in (10, 100): print(f'top {k} publishers hold', pc(sum(c[:k]), N))
print('github namespaces', pc(sum(n.startswith('io.github.') for n in A), N), 'publishers', pc(sum(n.startswith('io.github.') for n in ns), len(ns)))
def kind(s): r, p = bool(s.get('remotes')), bool(s.get('packages')); return 'both' if r and p else 'remote only' if r else 'package only' if p else 'neither'
print('kind', {k: pc(v, N) for k, v in Counter(kind(s) for s, _ in A.values()).items()})
big = {n for n, _ in ns.most_common(100)}; R = [s for n, (s, _) in A.items() if n.split('/')[0] not in big]
print('kind without top 100 publishers', len(R), {k: pc(v, len(R)) for k, v in Counter(kind(s) for s in R).items()})
print('kind per publisher (any)', {k: pc(len(v), len(ns)) for k, v in (lambda d: d)({k: {n.split('/')[0] for n, (s, _) in A.items() if kind(s) == k} for k in ('remote only', 'package only', 'both', 'neither')}).items()})
P = [p for s, _ in A.values() for p in s.get('packages') or []]; print('packages', len(P), Counter(p.get('registryType') for p in P).most_common(8))
print('transports pkg', Counter((p.get('transport') or {}).get('type') for p in P).most_common(5)); RM = [r for s, _ in A.values() for r in s.get('remotes') or []]
print('transports remote', Counter(r.get('type') for r in RM).most_common(5)); hosts = Counter('.'.join((urlparse(r.get('url', '')).hostname or '').split('.')[-2:]) for r in RM); print('remote hosts', len(hosts), hosts.most_common(15))
print('needs secret (package env isSecret or remote header isSecret)', pc(sum(any(e.get('isSecret') for p in s.get('packages') or [] for e in p.get('environmentVariables') or []) or any(h.get('isSecret') for r in s.get('remotes') or [] for h in r.get('headers') or []) for s, _ in A.values()), N))
repo = lambda s: (re.match(r'https?://github\.com/([^/]+/[^/#?]+)', (s.get('repository') or {}).get('url') or '') or [None, None])[1]
rp = {n: re.sub(r'\.git$', '', x).lower() for n, (s, _) in A.items() if (x := repo(s))}
print('lists a GitHub repo', pc(len(rp), N), 'distinct repos', len(set(rp.values())), 'no repository field', pc(sum(not (s.get('repository') or {}).get('url') for s, _ in A.values()), N))
G = {}
for f in glob.glob(D + '/gh_topic_*.gz'):
    for r in load(f).get('items') or []: G[r['id']] = r
G = list(G.values()); M = len(G); print(f'\nGITHUB topic mcp-server repos {M:,}')
print('created by month', sorted(Counter(r['created_at'][:7] for r in G if r['created_at'] >= '2024-11').items()), 'before Nov 2024', sum(r['created_at'] < '2024-11' for r in G))
st = sorted((r['stargazers_count'] for r in G), reverse=True); print('stars total', sum(st), 'median', med(st), '0 stars', pc(sum(s == 0 for s in st), M), '<=1', pc(sum(s <= 1 for s in st), M), '>=10', pc(sum(s >= 10 for s in st), M), '>=100', pc(sum(s >= 100 for s in st), M), '>=1000', pc(sum(s >= 1000 for s in st), M), 'top 1% share', f'{100*sum(st[:M//100])/sum(st):.1f}%')
age = lambda r, k: (SNAP - ts(r[k])).days
for d in (30, 90, 180, 365): print(f'no push in {d}d', pc(sum(age(r, 'pushed_at') > d for r in G), M))
O = [r for r in G if age(r, 'created_at') > 180]; print('older than 180d', len(O), 'no push in 180d', pc(sum(age(r, 'pushed_at') > 180 for r in O), len(O)), 'abandoned within 7 days of creation', pc(sum((ts(r['pushed_at']) - ts(r['created_at'])).days < 7 for r in O), len(O)))
for lo, hi in ((0, 1), (1, 10), (10, 100), (100, 1000), (1000, 10**9)):
    q = [r for r in O if lo <= r['stargazers_count'] < hi]; print(f'  stars {lo}-{hi}: {len(q)} idle 180d', pc(sum(age(r, 'pushed_at') > 180 for r in q), len(q)))
print('archived', pc(sum(r['archived'] for r in G), M), 'forks', sum(r['fork'] for r in G)); print('language', [(k, pc(v, M)) for k, v in Counter(r['language'] for r in G).most_common(12)])
lic = Counter((r.get('license') or {}).get('spdx_id') for r in G); print('licence', [(k, pc(v, M)) for k, v in lic.most_common(8)])
F = [r for r in G if r['stargazers_count'] >= 100]; print('licence missing at >=100 stars', pc(sum(not r.get('license') for r in F), len(F)))
print('top 20', [(r['full_name'], r['stargazers_count']) for r in sorted(G, key=lambda r: -r['stargazers_count'])[:20]])
g = {r['full_name'].lower() for r in G}; reps = set(rp.values()); print('\nOVERLAP topic repos listed in registry', pc(len(g & reps), M), '| registry repos that carry the topic', pc(len(g & reps), len(reps)))
b = [r for r in G if r['stargazers_count'] >= 100]; print('topic repos >=100 stars listed in registry', pc(sum(r['full_name'].lower() in reps for r in b), len(b)))
