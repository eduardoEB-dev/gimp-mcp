# split vertices shared by touching shells (edges w/ 4 faces); triangles/paint untouched
import sys, re, zipfile, numpy as np
from collections import defaultdict
src, out, member, stldir = sys.argv[1:5]
import glob, struct, os
def stl_tris(fn):
    b=open(fn,'rb').read()
    n=struct.unpack('<I',b[80:84])[0]
    if 84+50*n==len(b):
        a=np.frombuffer(b[84:],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('x','<u2')]))['v'].reshape(-1,3,3).astype(float)
    else:
        a=np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)',b),float).reshape(-1,3,3)
    return a
lab_of={}
files=[f for f in glob.glob(os.path.join(stldir,'Spurs_v2 - v2_*.stl')) if 'Logo' not in f]
def key(tri):
    return tuple(sorted(tuple(float(f'{v:.6g}') for v in point) for point in tri))
for li, f in enumerate(files):
    for tri in stl_tris(f):
        lab_of[key(tri)] = li
print('stl label tris',len(lab_of),[os.path.basename(f) for f in files])
zin = zipfile.ZipFile(src); s = zin.read(member).decode()
vend = s.index('</vertices>'); tstart = s.index('<triangles>'); tend = s.index('</triangles>')
V = re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"/>', s[:vend])
tri_txt = s[tstart:tend]
tris = list(re.finditer(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', tri_txt))
T = np.array([[int(m.group(1)), int(m.group(2)), int(m.group(3))] for m in tris])
Vf=np.array(V,float)
lab = np.full(len(T), -1)
for i in range(709622, len(T)):
    lab[i] = lab_of.get(key(Vf[T[i]]), -1)
assert (lab[709622:] >= 0).all()
print('labeled tris',(lab>=0).sum())
ecount = defaultdict(int); vf = defaultdict(list)
for i, (a, b, c) in enumerate(T.tolist()):
    for u, w in ((a, b), (b, c), (c, a)):
        ecount[(min(u, w), max(u, w))] += 1
badv = {v for e, n in ecount.items() if n != 2 for v in e}
for i, t in enumerate(T.tolist()):
    for v in t:
        if v in badv: vf[v].append(i)
newV = []; nv = len(V); T2 = T.copy(); changed = set()
for v in sorted(badv):
    fs = vf[v]; par = {f: f for f in fs}
    def fd(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    by_edge = defaultdict(list)
    for f in fs:
        for w in T[f]:
            if w != v: by_edge[w].append(f)
    for w, fl in by_edge.items():
        if ecount[(min(v, w), max(v, w))] == 2 and len(fl) == 2:
            par[fd(fl[0])] = fd(fl[1])
        else:
            for i in range(len(fl)):
                for j in range(i+1,len(fl)):
                    if lab[fl[i]]==lab[fl[j]] and lab[fl[i]]>=0: par[fd(fl[i])]=fd(fl[j])
    groups = defaultdict(list)
    for f in fs: groups[fd(f)].append(f)
    for g in list(groups.values())[1:]:
        for f in g:
            T2[f][T2[f] == v] = nv; changed.add(f)
        newV.append(V[v]); nv += 1
print("bad verts", len(badv), "new verts", len(newV), "tris reindexed", len(changed))
# rebuild triangles section, changing only indices of changed tris
parts = []; last = 0
for i in sorted(changed):
    m = tris[i]; parts.append(tri_txt[last:m.start()])
    a, b, c = T2[i]; parts.append(f'<triangle v1="{a}" v2="{b}" v3="{c}"'); last = m.end()
parts.append(tri_txt[last:])
indent = re.search(r'\n(\s*)<vertex', s).group(1)
addv = ''.join(f'{indent}<vertex x="{x}" y="{y}" z="{z}"/>\n' for x, y, z in newV)
vpre = s[:vend].rstrip(' ')
ns = vpre + addv + s[len(vpre):vend] + s[vend:tstart] + ''.join(parts) + s[tend:]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zin.infolist():
        zo.writestr(it, ns.encode() if it.filename == member else zin.read(it), compress_type=zipfile.ZIP_DEFLATED)
