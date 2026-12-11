"""Refresh the official tree while reusing matching icons from the current atlas."""

import json
import re
import sys
from pathlib import Path

from build_node_details import build as build_details


ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / 'data' / 'ggg-export'


def clean_stat(text):
    return re.sub(r'\[([^\]]+)\]', lambda match: match[1].split('|')[-1], text)


def node_kind(node):
    if node.get('isAscendancyStart') or node.get('classStartIndex') is not None:
        return 5
    for key, kind in [('isKeystone', 2), ('isNotable', 1), ('isMastery', 3), ('isJewelSocket', 4)]:
        if node.get(key):
            return kind
    return 0


def refresh(source, version, revision):
    current = json.loads((EXPORT / 'data.json').read_text(encoding='utf-8'))
    output = ROOT / 'tree-data.js'
    previous = json.loads(output.read_text(encoding='utf-8').strip().removeprefix('window.TREE=').removesuffix(';'))
    export = json.loads(source.read_text(encoding='utf-8'))

    icons = {}
    for node_id, row in zip(previous['ids'], previous['nodes'], strict=True):
        icon = current['nodes'][node_id].get('icon')
        if icon and row[7] >= 0:
            icons.setdefault(icon.casefold(), row[7])

    ids = [node_id for node_id in export['nodes'] if node_id != 'root']
    indices = {node_id: i for i, node_id in enumerate(ids)}
    rows = []
    edges = set()
    for node_id in ids:
        node = export['nodes'][node_id]
        kind = node_kind(node)
        icon = icons.get((node.get('icon') or '').casefold(), -1) if kind != 3 else -1
        rows.append([round(node['x']), round(node['y']), kind, node.get('name') or '',
                     [clean_stat(stat) for stat in node.get('stats', [])],
                     node.get('ascendancyId') or '', node.get('classStartIndex', -1), icon])
        for target in node.get('out', []):
            if str(target) in indices and str(target) != node_id:
                edges.add(tuple(sorted((indices[node_id], indices[str(target)]))))

    classes = [{'name': c['name'], 'str': c['base_str'], 'dex': c['base_dex'], 'int': c['base_int']}
               for c in export['classes']]
    starts = [indices[str(node_id)] for node_id in export['nodes']['root']['out']]
    start_classes = sorted(c for index in starts for c in export['nodes'][ids[index]]['classStartIndex'])
    if start_classes != list(range(len(classes))):
        raise ValueError('The export does not define one start for every class')
    asc = {a['id']: a['name'] for c in export['classes'] for a in c['ascendancies'] if a.get('name')}
    legacy = previous.get('legacy') or {'ids': previous['ids'], 'classes': [c['name'] for c in previous['classes']]}
    result = {'version': version, 'ids': ids, 'nodes': rows, 'edges': sorted(edges), 'classes': classes,
              'starts': starts, 'asc': asc, 'bounds': [export[k] for k in ('min_x', 'min_y', 'max_x', 'max_y')],
              'iconCols': previous['iconCols'], 'iconSize': previous['iconSize'], 'legacy': legacy}
    (EXPORT / 'data.json').write_bytes(source.read_bytes())
    (EXPORT / 'VERSION').write_text(f'{version}\n{revision}\n', encoding='utf-8', newline='\n')
    output.write_text('window.TREE=' + json.dumps(result, ensure_ascii=False, separators=(',', ':')) + ';', encoding='utf-8')
    build_details()
    print(f'{len(ids)} nodes, {len(edges)} edges, {sum(row[7] >= 0 for row in rows)} atlas icons')


if __name__ == '__main__':
    refresh(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
