"""Per-shell signed-volume dump for a 3MF member, mirroring validate_3mf.py."""
import sys, collections
import numpy as np

def load_member(path):
    txt = open(path, encoding='utf-8').read()
    import xml.etree.ElementTree as ET
    r = ET.fromstring(txt)
    ns = r.tag.split('}')[0][1:]
    verts = np.array([[float(e.get('x')), float(e.get('y')), float(e.get('z'))]
                      for e in r.find('{%s}vertices' % ns)], float)
    tris = np.array([[int(e.get(a)) for a in ('v1', 'v2', 'v3')]
                     for e in r.find('{%s}triangles' % ns)], int)
    return verts, tris

def shell_volumes(verts, tris):
    parent = list(range(len(tris)))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    def union(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[a] = b
    edge_tri = {}
    for t in tris:
        for i in range(3):
            e = tuple(sorted((t[i], t[(i + 1) % 3])))
            if e in edge_tri:
                union(t, edge_tri[e])
            edge_tri[e] = t
    comp = collections.defaultdict(list)
    for t in tris:
        comp[find(t)].append(t)
    out = []
    for root in sorted(comp):
        idx = np.array(comp[root], int)
        points = verts[tris[idx]] - verts[tris[idx][:, 0]]
        terms = np.einsum('ij,ij->i', points[:, 0], np.cross(points[:, 1], points[:, 2]))
        vol = np.bincount(np.arange(len(idx)), weights=terms) / 6.0
        out.append((root, len(idx), float(vol)))
    return out

if __name__ == '__main__':
    verts, tris = load_member(sys.argv[1])
    print('verts', len(verts), 'tris', len(tris))
    total = 0.0
    for root, n, vol in shell_volumes(verts, tris):
        print('shell root=%d tris=%d vol=%.2f mm3' % (root, n, vol))
        total += vol
    print('total signed vol %.2f' % total)
