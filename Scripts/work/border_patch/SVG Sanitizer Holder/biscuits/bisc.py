import numpy as np, shapely, re
from shapely.geometry import Polygon, Point
from collections import defaultdict
# Slot profile (cross-section), opening on the bed side of face + casing:
#   mouth chamfer CH at 45 deg (biscuit funnels in), straight walls SW wide to depth D,
#   then a 45 deg peaked roof (ridge ROOF above D) instead of a flat bridged ceiling (no sag/hang).
# Biscuit stays a plain rectangle; it seats where the roof narrows to BT (0.2 above D).
FACE_D, CASE_D = 2.0, 2.8; SW = 2.4; BT = 2.0; CH = 0.4; ROOF = SW / 2
SEAT = (SW - BT) / 2; BH = (FACE_D + SEAT) + (CASE_D + SEAT) - 0.4
MIN_SOLID = 0.8   # solid mm left above the roof ridge
def parse(body):
    V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',body),float)
    T=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',body),int); return V,T
def loops_from_edges(E):
    nxt=defaultdict(list)
    for a,b in E: nxt[a].append(b)
    seen=set(); out=[]
    for s in list(nxt):
        if s in seen: continue
        lp=[s]; seen.add(s); c=nxt[s][0]
        while c!=s:
            lp.append(c); seen.add(c); c=nxt[c][0]
        out.append(lp)
    return out
def boundary(T):
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]])
    s=set(map(tuple,e)); return [(a,b) for a,b in e if (b,a) not in s]
def pins_of(V,T):
    z0=V[:,2].min(); bot=np.all(np.abs(V[T][:,:,2]-z0)<1e-4,axis=1)
    # bottom face boundary loops (edges of bottom tris not shared with another bottom tri)
    lps=loops_from_edges([(b,a) for a,b in boundary(T[bot])])
    pins=[]
    for lp in lps:
        p=Polygon(V[lp][:,:2])
        if 3<p.area<6.5: pins.append(np.array(p.centroid.coords[0]))
    return z0,np.array(pins)
def thick_up(V,T,x,y,z0):
    P=V[T]; o=np.array([x,y,z0+1e-3]); dr=np.array([0,0,1.])
    e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; h=np.cross(dr,e2); a=np.einsum('ij,ij->i',e1,h)
    ok=np.abs(a)>1e-12; f=np.zeros_like(a); f[ok]=1/a[ok]; s=o-P[:,0]; u=f*np.einsum('ij,ij->i',s,h)
    q=np.cross(s,e1); v=f*(q@dr); t=f*np.einsum('ij,ij->i',e2,q); m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-5)
    return t[m].min() if m.any() else 0
def slots_from_pins(pins,dists=(24.0,)):
    # pair pins one biscuit apart (biscuit L -> pins L-2 apart, same casing x): slot along the pair, (centre, dir, L)
    out=[]; used=set()
    d=np.linalg.norm(pins[:,None]-pins[None],axis=2)
    for i in range(len(pins)):
        for j in range(i+1,len(pins)):
            if i in used or j in used: continue
            if any(abs(d[i,j]-x)<0.3 for x in dists): out.append(((pins[i]+pins[j])/2,(pins[j]-pins[i])/d[i,j],d[i,j]+2)); used|={i,j}
    return out
def rect(c,u,L,W=SW):
    v=np.array([-u[1],u[0]]); return [c+su*L/2*u+sv*W/2*v for su,sv in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def rebuild(V,T,pins,slots,depth):
    z0=V[:,2].min()
    P=V[T]; bot=np.all(np.abs(P[:,:,2]-z0)<1e-4,axis=1)
    # pin hole triangles: all verts within 1.35 of a pin center and z<z0+5
    hole=np.zeros(len(T),bool)
    for c in pins:
        dd=np.linalg.norm(P[:,:,:2]-c,axis=2); hole|=np.all(dd<1.35,axis=1)&np.all(P[:,:,2]<z0+5,axis=1)
    keep=~(bot|hole); K=T[keep]
    lps=loops_from_edges(boundary(K))
    # all remaining open loops must be on the bottom plane
    for lp in lps: assert np.all(np.abs(V[lp][:,2]-z0)<1e-4),'open loop off plane'
    polys=[(lp,Polygon(V[lp][:,:2])) for lp in lps]; polys.sort(key=lambda q:-q[1].area)
    ext=polys[0]; ints=polys[1:]
    for _,p in ints: assert ext[1].contains(p.representative_point())
    verts=[*V]; key={}
    for lp,_ in polys:
        for i in lp: key[tuple(np.round(V[i][:2],9))]=i
    srings=[]
    for c,u,L in slots:
        r=[]
        for q in rect(c,u,L+2*CH,SW+2*CH):   # chamfered mouth on the bottom plane
            r.append(len(verts)); verts.append(np.array([q[0],q[1],z0])); key[tuple(np.round(q,9))]=r[-1]
        srings.append(r)
    holes=[V[lp][:,:2] for lp,_ in ints]+[[verts[i][:2] for i in r] for r in srings]
    cap=Polygon(V[ext[0]][:,:2],holes)
    assert cap.is_valid, 'cap invalid (slot hits edge/hole?)'
    tris=[list(t) for t in K]
    for g in shapely.constrained_delaunay_triangles(cap).geoms:
        ids=[key[tuple(np.round(c,9))] for c in np.array(g.exterior.coords)[:3]]
        a,b,c=[verts[i] for i in ids]
        if np.cross(b-a,c-a)[2]>0: ids=[ids[0],ids[2],ids[1]]   # bottom faces down
        tris.append(ids)
    assert depth>CH
    def ring(pts,z):
        ids=[]
        for q in pts: ids.append(len(verts)); verts.append(np.array([q[0],q[1],z]))
        return ids
    for (c,u,L),r in zip(slots,srings):
        r1=ring(rect(c,u,L),z0+CH)            # end of mouth chamfer
        r2=ring(rect(c,u,L),z0+depth)         # top of straight walls
        ra,rb=ring([c-u*L/2,c+u*L/2],z0+depth+ROOF)   # roof ridge ends (u-, u+)
        cen=np.array([c[0],c[1],z0+depth/2]); fs=[]
        for lo,hi in ((r,r1),(r1,r2)):
            for m in range(4):
                a,b=lo[m],lo[(m+1)%4]; a2,b2=hi[m],hi[(m+1)%4]; fs+=[[a,b,b2],[a,b2,a2]]
        # rect order: 0(u-,v-) 1(u+,v-) 2(u+,v+) 3(u-,v+); long sides 0-1 / 2-3 slope to the ridge
        fs+=[[r2[0],r2[1],rb],[r2[0],rb,ra],[r2[2],r2[3],ra],[r2[2],ra,rb],[r2[1],r2[2],rb],[r2[3],r2[0],ra]]
        for f in fs:
            pa,pb,pc=[verts[i] for i in f]
            if np.cross(pb-pa,pc-pa)@(cen-(pa+pb+pc)/3)<0: f=[f[0],f[2],f[1]]
            tris.append(f)
    verts=np.array(verts); tris=np.array(tris)
    used=np.unique(tris); rm=-np.ones(len(verts),int); rm[used]=np.arange(len(used))
    return verts[used],rm[tris]
def check(v,t):
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    _,c=np.unique(np.sort(e,1),axis=0,return_counts=True); _,dc=np.unique(e,axis=0,return_counts=True)
    p=v[t]; vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
    return int((c!=2).sum()), int((dc>1).sum()), vol
def biscuit_mesh(L,ox,oy):
    r=1.0; pts=[]
    for cx,cy,a0 in [(L/2-r,BH/2-r,0),(-L/2+r,BH/2-r,90),(-L/2+r,-BH/2+r,180),(L/2-r,-BH/2+r,270)]:
        for a in np.radians(np.linspace(a0,a0+90,6)): pts.append([cx+r*np.cos(a)+ox,cy+r*np.sin(a)+oy])
    pts=np.array(pts); n=len(pts)
    v=np.r_[np.c_[pts,np.zeros(n)],np.c_[pts,np.full(n,BT)],[[ox,oy,0],[ox,oy,BT]]]
    t=[]
    for m in range(n):
        k=(m+1)%n; t+=[[m,k,n+k],[m,n+k,n+m],[2*n,k,m],[2*n+1,n+m,n+k]]
    return v,np.array(t)
def convert(V,T,depth,tag,L=26.0,lens=None):
    """Pins -> biscuit slots on one mesh (pin holes open on its bottom plane). lens = biscuit lengths (default 2 x L). Returns v,t,message."""
    lens=list(lens) if lens else [L,L]; z0,pins=pins_of(V,T)
    if len(pins)!=2*len(lens): raise SystemExit(f'FAIL {tag}: {len(pins)} pin holes found, need {2*len(lens)} for {len(lens)} biscuits (bigger --width-mm or --cap-inset)')
    sl=slots_from_pins(pins,[x-2 for x in lens])
    if len(sl)!=len(lens): raise SystemExit(f'FAIL {tag}: pins do not pair into {len(lens)} slots')
    sl=[(c,u,Lb+0.4) for c,u,Lb in sl]
    for c,u,SL in sl:
        for s in np.linspace(-SL/2,SL/2,9):
            th=thick_up(V,T,*(c+s*u),z0)
            if th<depth+ROOF+MIN_SOLID and not any(np.linalg.norm(c+s*u-p)<1.4 for p in pins):
                raise SystemExit(f'FAIL {tag}: only {th:.2f} mm thick at {c+s*u} (need {depth+ROOF+MIN_SOLID:.1f})')
    v,t=rebuild(V,T,pins,sl,depth)
    bad,dup,vol=check(v,t); vol0=check(V,T)[2]
    if bad or dup or vol<=0: raise SystemExit(f'FAIL {tag}: slot mesh not watertight (bad {bad}, dup {dup})')
    return v,t,f'{tag}: pins filled {len(pins)}, slots {len(sl)} ({", ".join(f"{s[2]:.1f}" for s in sl)} mm), tris {len(T)}->{len(t)}, bad edges 0, dup 0, vol {vol0:.0f}->{vol:.0f} mm3'
def biscuit_pair(L=26.0,ox=0.0,oy=0.0):
    Ls=list(L) if isinstance(L,(list,tuple)) else [L,L]; vs,ts,n=[],[],0
    for k,Lb in enumerate(Ls):
        v,t=biscuit_mesh(Lb,ox,oy+k*(BH+6)); vs.append(v); ts.append(t+n); n+=len(v)
    return np.vstack(vs),np.vstack(ts)
def wstl(p,v,t):
    import struct
    tri=v[t]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    with open(p,'wb') as f:
        f.write(b'\0'*80+struct.pack('<I',len(t)))
        for nn,tt in zip(n,tri): f.write(struct.pack('<12fH',*nn,*tt.ravel(),0))
