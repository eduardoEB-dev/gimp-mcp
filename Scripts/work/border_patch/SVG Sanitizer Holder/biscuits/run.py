import zipfile,re,sys,os,struct,numpy as np
from shapely.geometry import Polygon
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))   # works with python -I
from bisc import *
L=26.0; SL=L+0.4
src,outdir=sys.argv[1],sys.argv[2]
os.makedirs(outdir,exist_ok=True)
z=zipfile.ZipFile(src); name=os.path.basename(src)[:-4]
files={}
def edit(path,oid,depth,tag):
    t=(files.get(path) or z.read(path)).decode()
    m=re.search(r'(<object id="%s"[^>]*>)(.*?)(</object>)'%oid,t,re.S); V,T=parse(m.group(2))
    z0,pins=pins_of(V,T); assert len(pins)==4,(tag,len(pins))
    sl=[(c,u,SL) for c,u,_ in slots_from_pins(pins)]; assert len(sl)==2
    outline=Polygon(V[np.abs(V[:,2]-z0)<1e-4][:,:2]).convex_hull
    for c,u,_ in sl:
        for s in np.linspace(-SL/2,SL/2,9):
            th=thick_up(V,T,*(c+s*u),z0)
            if th<depth+ROOF+MIN_SOLID and not any(np.linalg.norm(c+s*u-p)<1.4 for p in pins): raise SystemExit(f'{tag}: thin {th:.2f} at {c+s*u}')
    v,tr=rebuild(V,T,pins,sl,depth)
    bad,dup,vol=check(v,tr); vol0=check(V,T)[2]
    print(f'{tag}: pins filled 4, slots 2, tris {len(T)}->{len(tr)}, bad edges {bad}, dup {dup}, vol {vol0:.0f}->{vol:.0f} mm3')
    assert bad==0 and dup==0 and vol>0
    vx=''.join(f'     <vertex x="{p[0]:.7g}" y="{p[1]:.7g}" z="{p[2]:.7g}"/>\n' for p in v)
    tx=''.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a,b,c in tr)
    mesh=f'\n   <mesh>\n    <vertices>\n{vx}    </vertices>\n    <triangles>\n{tx}    </triangles>\n   </mesh>\n  '
    t=t[:m.start(2)]+mesh+t[m.end(2):]
    files[path]=t.encode(); return len(T),len(tr),v,tr
# find Face body + Casing meshes from the object names (any file layout Bambu saves)
ms=z.read('Metadata/model_settings.config').decode(); main0=z.read('3D/3dmodel.model').decode()
def comps(suffix):
    oid=re.search(r'<object id="(\d+)">\s*<metadata key="name" value="[^"]*%s"/>'%suffix,ms)
    if not oid: raise SystemExit(f'FAIL no object named "... {suffix}" in {src}')
    blk=re.search(r'<object id="%s"[^>]*>(.*?)</object>'%oid.group(1),main0,re.S).group(1)
    return re.findall(r'p:path="/([^"]+)" objectid="(\d+)"',blk)
fc,cc=comps('Face'),comps('Casing')
if {p for p,_ in fc}&{p for p,_ in cc}:
    raise SystemExit('FAIL Face and Casing share one mesh file: this is the BUILD 3MF. '
                     'Run biscuits on the optimized 3MFs (Project.md step 9 output), not the build 3MF.')
def with_pins(cs):
    for p,o in cs:
        m=re.search(r'<object id="%s"[^>]*>(.*?)</object>'%o,z.read(p).decode(),re.S)
        if m and len(pins_of(*parse(m.group(1)))[1])==4: return p,o
    raise SystemExit(f'FAIL no part with 4 pin holes in {cs} (already converted to biscuits?)')
fp,fo_=with_pins(fc); cpath,coid=with_pins(cc)
nb0,nb1,_,_=edit(fp,fo_,FACE_D,'face body')
nc0,nc1,vc,tc=edit(cpath,coid,CASE_D,'casing')
# face_count updates
ms=ms.replace(f'face_count="{nb0}"',f'face_count="{nb1}"',1)
fo=re.search(r'<object id="(\d+)">\s*<metadata key="name" value="[^"]*Face"/>',ms)
blk=re.search(r'<object id="%s">.*?</object>'%fo.group(1),ms,re.S).group(0)
tot=int(re.search(r'<metadata face_count="(\d+)"/>',blk).group(1)); nb=blk.replace(f'<metadata face_count="{tot}"/>',f'<metadata face_count="{tot-nb0+nb1}"/>')
ms=ms.replace(blk,nb); ms=ms.replace(f'face_count="{nc0}"',f'face_count="{nc1}"')
files['Metadata/model_settings.config']=ms.encode()
mid=os.path.join(outdir,'_work'); os.makedirs(mid,exist_ok=True)
tmp=os.path.join(mid,name+'_mesh.3mf')
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.filename.endswith('.gcode') or i.filename.endswith('.md5'): continue
        o.writestr(i.filename,files.get(i.filename) or z.read(i.filename))
# STLs for split: casing (local mesh as printed) + biscuits
def wstl(p,v,t):
    tri=v[t]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    with open(p,'wb') as f:
        f.write(b'\0'*80+struct.pack('<I',len(t)))
        for nn,tt in zip(n,tri): f.write(struct.pack('<12fH',*nn,*tt.ravel(),0))
cname=re.search(r'<object id="\d+">\s*<metadata key="name" value="([^"]*Casing)"/>',ms).group(1)
short=cname.split(' Sanitizer')[0]
wstl(os.path.join(mid,f'{short} Casing.stl'),vc,tc)
b1=biscuit_mesh(L,0,0); b2=biscuit_mesh(L,0,BH+6)
bv=np.vstack([b1[0],b2[0]]); bt=np.vstack([b1[1],b2[1]+len(b1[0])]); print('biscuits',check(bv,bt))
wstl(os.path.join(mid,f'{short} Biscuits.stl'),bv,bt)
main=z.read('3D/3dmodel.model').decode()
coid_main=re.search(r'<object id="(\d+)">\s*<metadata key="name" value="%s"/>'%re.escape(cname),ms).group(1)
tr_=re.search(r'<item objectid="%s"[^>]*transform="([^"]+)"'%coid_main,main).group(1).split()
cx,cy=float(tr_[9]),float(tr_[10])
spec=f'{cname}={short} Casing.stl@{cx},{cy}+{short} Biscuits.stl@{cx},{cy-25.5-15-(BH+6+BH)/2}'
print('SPEC',spec)
open(os.path.join(mid,name+'.spec'),'w').write(spec)
