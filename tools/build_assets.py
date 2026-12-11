# Buduje atlasy ikon i dane drzewka/klejnotow z lokalnego eksportu gry.
import json, os, re, sys
from pathlib import Path
from PIL import Image
X = sys.argv[1]            # extract-20261210
ROOT = sys.argv[2]         # site folder
T = lambda n: json.load(open(f'{X}/data/tables/{n}.json', encoding='utf8'))
def png(dds): return f"{X}/png/" + dds.lower().replace('.dds', '.png')
def clean(s):
    s = re.sub(r'\[([^\]|]+)\|([^\]]+)\]', r'\2', s)
    return re.sub(r'\[([^\]]+)\]', r'\1', s)
os.makedirs(f'{ROOT}/img', exist_ok=True)

def atlas(paths, size, cols, out, q=82):
    rows = (len(paths) + cols - 1) // cols
    im = Image.new('RGBA', (cols * size, rows * size), (0, 0, 0, 0))
    for i, p in enumerate(paths):
        try:
            t = Image.open(p).convert('RGBA').resize((size, size), Image.LANCZOS)
            im.paste(t, ((i % cols) * size, (i // cols) * size))
        except Exception as e:
            print('brak', p, e)
    im.save(out, 'WEBP', quality=q, method=6)
    print(out, im.size, os.path.getsize(out) // 1024, 'KB')

# --- drzewko
P = T('PassiveSkills')
by = {p['PassiveSkillGraphId']: p for p in P if p.get('PassiveSkillGraphId') is not None}
d = json.load(open(f'{ROOT}/data/ggg-export/data.json', encoding='utf8'))
ids = [k for k in d['nodes'] if k != 'root']
idx = {k: i for i, k in enumerate(ids)}
icons, iidx = [], {}
nodes = []
for k in ids:
    n = d['nodes'][k]
    t = 0
    if n.get('isKeystone'): t = 2
    elif n.get('isNotable'): t = 1
    elif n.get('isMastery'): t = 3
    elif n.get('isJewelSocket'): t = 4
    if n.get('isAscendancyStart') or n.get('classStartIndex') is not None: t = 5
    ic = -1
    p = by.get(int(k))
    if p and p.get('Icon_DDSFile') and os.path.exists(png(p['Icon_DDSFile'])) and t != 3:
        f = png(p['Icon_DDSFile'])
        if f not in iidx: iidx[f] = len(icons); icons.append(f)
        ic = iidx[f]
    nodes.append([round(n['x']), round(n['y']), t, n.get('name', ''), [clean(s) for s in n.get('stats', [])],
                  n.get('ascendancyId') or '', n['classStartIndex'] if n.get('classStartIndex') is not None else -1, ic])
edges, seen = [], set()
for k in ids:
    for o in d['nodes'][k].get('out', []):
        o = str(o)
        if o in idx:
            a, b = idx[k], idx[o]; key = (min(a, b), max(a, b))
            if key not in seen: seen.add(key); edges.append(list(key))
rootout = [idx[str(x)] for x in d['nodes']['root']['out'] if str(x) in idx]
classes = [{'name': c['name'], 'str': c['base_str'], 'dex': c['base_dex'], 'int': c['base_int']} for c in d['classes']]
AS = T('Ascendancy')
asc = {}
for a in AS:
    nm = a.get('Name') or ''
    if a['Id'] in {n.get('ascendancyId') for n in d['nodes'].values()} and not nm.startswith('[DNT'):
        asc[a['Id']] = nm
data = {'ids': ids, 'nodes': nodes, 'edges': edges, 'classes': classes, 'starts': rootout, 'asc': asc,
        'bounds': [d['min_x'], d['min_y'], d['max_x'], d['max_y']], 'iconCols': 32, 'iconSize': 48}
tree_path = Path(ROOT) / 'tree-data.js'
data['version'] = (Path(ROOT) / 'data/ggg-export/VERSION').read_text(encoding='utf-8').splitlines()[0]
if tree_path.exists():
    previous = json.loads(tree_path.read_text(encoding='utf-8').strip().removeprefix('window.TREE=').removesuffix(';'))
    if 'legacy' in previous:
        data['legacy'] = previous['legacy']
open(f'{ROOT}/tree-data.js', 'w', encoding='utf8').write('window.TREE=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';')
print('wezly', len(nodes), 'z ikona', sum(1 for n in nodes if n[7] >= 0), 'unikalne ikony', len(icons))
atlas(icons, 48, 32, f'{ROOT}/img/passives.webp')

# --- klejnoty (aktywne umiejetnosci)
A = T('ActiveSkills'); B = T('BaseItemTypes'); S = T('SkillGems')
act = {a['DisplayedName']: a for a in A if a.get('DisplayedName') and a.get('Icon_DDSFile')}
gems, gp, seen = [], [], set()
for g in S:
    bi = B[g['BaseItemType']]
    name = bi['Name']
    nm = re.sub(r'^(Skill|Support|Spirit|Uncut)\s*Gem:\s*', '', name)
    if g.get('IsVaalVariant') or nm in seen: continue
    a = act.get(nm)
    if not a or not os.path.exists(png(a['Icon_DDSFile'])): continue
    seen.add(nm)
    gp.append(png(a['Icon_DDSFile']))
    gems.append({'n': nm, 'c': g['GemColour'], 'l': g['MinLevelReq'], 'd': clean(a.get('Description') or ''), 'i': len(gp) - 1})
gems.sort(key=lambda x: x['n'])
open(f'{ROOT}/gems-data.js', 'w', encoding='utf8').write('window.GEMS=' + json.dumps({'gems': gems, 'cols': 24, 'size': 64}, ensure_ascii=False, separators=(',', ':')) + ';')
print('klejnoty', len(gems))
atlas(gp, 64, 24, f'{ROOT}/img/gems.webp')

# --- ilustracje klas
for c in ['witch','ranger','warrior','sorceress','huntress','mercenary','monk','druid']:
    f = f'{X}/png/art/2dart/baseclassillustrations/{c}baseillustration.png'
    if os.path.exists(f):
        im = Image.open(f).convert('RGBA'); im.thumbnail((640, 640), Image.LANCZOS)
        im.save(f'{ROOT}/img/class-{c}.webp', 'WEBP', quality=80, method=6)
    else: print('brak klasy', c)
