# Released under the MIT License. PORT BY ONYX$OUL-1
"""Build original geometry and suit paint in memory. User data is never executed."""
import hashlib
import json
import re
import struct
from pathlib import Path
from types import SimpleNamespace
import _babase
import bascenev1 as bs
from bascenev1 import _classicmapassets
from bascenev1lib.gameutils import SharedObjects
from bauiv1 import _classiccatalogassets as previews

# Unpublished, process-local namespace, not an asset service or account package.
PKG = 1869508605
PARTS = {}

def asset(prefix, part, data):
    h = hashlib.sha256(data).hexdigest()
    dst = Path('/cache/assets') / h[:2] / h[2:]
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists(): dst.write_bytes(data)
    path = prefix + '/lab_' + h[:24]
    PARTS[path] = {part: h}
    return path

def commit():
    if PARTS:
        _babase.register_asset_package_buckets([(PKG,'constant',{k:v for k,v in PARTS.items() if 'c.cob' in v}),(PKG,'meshes/bob_v1.regular',{k:v for k,v in PARTS.items() if 'm.bob' in v}),(PKG,'textures/fallback_v1.gamma.regular',{k:v for k,v in PARTS.items() if k.startswith('textures/')})])

def ktx(size, pixels, data_role=False):
    """RGBA8 sRGB KTX2, conventional DFD, complete box-filtered mip pyramid."""
    levels=[]; side=size; data=bytes(pixels)
    while True:
        levels.append(data)
        if side==1:break
        data=bytes(sum(data[4*((2*y+j)*side+2*x+i)+c] for j in (0,1) for i in (0,1))//4 for y in range(side//2) for x in range(side//2) for c in range(4));side//=2
    dfd=struct.pack('<IHHHH4B4B8B',92,0,0,2,88,1,1,2,0,0,0,0,0,4,0,0,0,0,0,0,0)+b''.join(struct.pack('<HBB4BII',8*i,7,c,0,0,0,0,0,255) for i,c in enumerate((0,1,2,15)))
    entry=b'baTextureRole\0data\0';kvd=struct.pack('<I',len(entry))+entry+bytes((-len(entry))%4) if data_role else b''
    start=80+24*len(levels); pos=start+len(dfd)+len(kvd); indices=[]; blocks=[]
    for layer in reversed(levels):
        pad=(-pos)%8;blocks.append(bytes(pad));pos+=pad;indices.append(struct.pack('<3Q',pos,len(layer),len(layer)));blocks.append(layer);pos+=len(layer)
    return b'\xabKTX 20\xbb\r\n\x1a\n'+struct.pack('<13I2Q',43,1,size,size,0,0,1,len(levels),0,start,len(dfd),start+len(dfd) if kvd else 0,len(kvd),0,0)+b''.join(reversed(indices))+dfd+kvd+b''.join(blocks)

def rgb8(s):
    if not isinstance(s,str) or not re.fullmatch('#[0-9a-fA-F]{6}',s):raise ValueError('invalid paint')
    return tuple(int(s[i:i+2],16) for i in (1,3,5))

def grid(rows,w,h,alphabet):
    if not isinstance(rows,list) or len(rows)!=h or any(not isinstance(r,str) or len(r)!=w or set(r)-set(alphabet) for r in rows):raise ValueError('invalid tile or paint grid')
    return rows

def workshop_map(row):
    rows=grid(row['tiles'],7,5,'0123'); color=rgb8(row['tint']); cells={(x,z):int(v) for z,r in enumerate(rows) for x,v in enumerate(r) if v!='0'}
    if len(cells)<8:raise ValueError('need eight connected floor tiles')
    seen=set();stack=[next(iter(cells))]
    while stack:
        x,z=stack.pop()
        if (x,z) not in cells or (x,z) in seen:continue
        seen.add((x,z));stack.extend(((x+1,z),(x-1,z),(x,z+1),(x,z-1)))
    if seen!=set(cells):raise ValueError('disconnected floor')
    verts=[];tri=[]; uv=[(0,0),(0,65535),(65535,65535),(65535,0)]; widths=2.60
    def face(v,n):
        s=len(verts);verts.extend((p,t,n) for p,t in zip(v,uv));tri.extend((s,s+1,s+2,s,s+2,s+3))
    for (x,z),height in cells.items():
        a=(x-3.5)*widths;b=a+widths;c=(z-2.5)*widths;d=c+widths;t=2+(height-1)*.46
        face([(a,t,c),(a,t,d),(b,t,d),(b,t,c)],(0,1,0))
        for adj,edge1,edge2,n in [((x-1,z),(a,c),(a,d),(-1,0,0)),((x+1,z),(b,d),(b,c),(1,0,0)),((x,z-1),(b,c),(a,c),(0,0,-1)),((x,z+1),(a,d),(b,d),(0,0,1))]:
            other=cells.get(adj,0);lo=2+(other-1)*.46 if other else -.4
            if lo<t:
                (xx,zz),(X,Z)=edge1,edge2;face([(xx,lo,zz),(X,lo,Z),(X,t,Z),(xx,t,zz)],n)
    cob=struct.pack('<III',13467,len(verts),len(tri)//3)+b''.join(struct.pack('<3f',*p) for p,_,_ in verts)+struct.pack(f'<{len(tri)}I',*tri)
    bob=struct.pack('<IIII',45623,1,len(verts),len(tri)//3)+b''.join(struct.pack('<3f2H3h2x',*p,*u,*(v*32767 for v in n)) for p,u,n in verts)+struct.pack(f'<{len(tri)}H',*tri)
    mesh=asset('meshes','m.bob',bob); collide=asset('meshes','c.cob',cob)
    pixels=bytearray();sz=32
    for y in range(sz):
        for x in range(sz):
            rim=min(x,y,sz-1-x,sz-1-y);f=.50 if rim==0 else 1.2 if rim==1 else .82+.10*((x//8+y//8)%2)+.04*((x+y)%3==0)
            if 3<=rim<=5 and (x<6 or x>25) and (y<6 or y>25):f=1.42
            pixels.extend((*[min(255,round((38+.85*v)*f)) for v in color],255))
    tex=asset('textures','t.ktx2',ktx(sz,pixels));name='Tiles / '+row['name']
    coords={(x,z):((x-3)*widths,2.28+(h-1)*.46,(z-2)*widths) for (x,z),h in cells.items()}; order=sorted(coords,key=lambda k:(k[0],abs(k[1]-2),k[1]));left=order[0];right=max(order,key=lambda k:((k[0]-left[0])**2+(k[1]-left[1])**2));mid=min(order,key=lambda k:(k[0]-3)**2+(k[1]-2)**2); picks=[left,right];
    while len(picks)<min(8,len(order)):
        picks.append(max((k for k in order if k not in picks),key=lambda k:min((k[0]-q[0])**2+(k[1]-q[1])**2 for q in picks)))
    pts={'flag_default':coords[mid],'flag1':coords[left],'flag2':coords[right]}
    for i,k in enumerate((left,right),1):pts[f'spawn{i}']=coords[k]+(.25,0,.25)
    for i,k in enumerate(picks,1):
        pts[f'ffa_spawn{i}']=coords[k]+(.27,0,.27)
        if i<=4:
            x,y,z=coords[k];pts[f'powerup_spawn{i}']=(x,y+1.8,z)
    class TileArena(bs.Map):
        defs=SimpleNamespace(points=pts,boxes={'area_of_interest_bounds':(0,3.0,0,0,0,0,20,8,14),'map_bounds':(0,3,0,0,0,0,29,17,23)})
        @classmethod
        def get_play_types(cls):return ['melee','keep_away','team_flag','king_of_the_hill']
        @classmethod
        def get_preview_texture_spec(cls):return previews.textures.the_pad_preview
        @classmethod
        def on_preload(cls):return (bs.MeshHandle(PKG,mesh).get(),bs.CollisionMeshHandle(PKG,collide).get(),bs.TextureHandle(PKG,tex).get(),_classicmapassets.meshes.the_pad_bg.get(),_classicmapassets.textures.menu_bg.get())
        def __init__(self):
            super().__init__();m,c,t,b,bg=self.preloaddata;self.node=bs.newnode('terrain',delegate=self,attrs={'mesh':m,'collision_mesh':c,'color_texture':t,'materials':[SharedObjects.get().footing_material]});self.back=bs.newnode('terrain',attrs={'mesh':b,'color_texture':bg,'background':True,'lighting':False});g=bs.getactivity().globalsnode;g.tint=(1.1,1.08,1.06);g.ambient_color=(.93,.96,1.0);g.vignette_outer=(.49,.46,.60)
            print('Workshop terrain: '+name+' / '+str(len(cells))+' solid tiles',flush=True)
    TileArena.name=name;bs.register_map(TileArena)

_BODY=None
def cas(h):
    if not re.fullmatch('[a-f0-9]{64}',h):raise ValueError('invalid asset hash')
    for base in ('/cache/assets','/ba_data/assets'):
        path=Path(base)/h[:2]/h[2:]
        if path.is_file():return path.read_bytes()
    raise ValueError('Missing Spaz texture in local game data')

def atlas():
    global _BODY
    if _BODY is not None:return _BODY
    bundle=json.loads(Path('/ba_data/manifest.json').read_bytes()); warm=json.loads(Path('/cache/manifest.json').read_bytes()); coord='textures/fallback_v1.gamma.regular';key='1230'; hashes=[warm.get('p',{}).get(key,{}).get('fm',{}).get(coord),bundle['asset_package_versions'].get(key,{}).get('flavor_manifests',{}).get(coord)]
    entries={}
    for h in reversed(hashes):
        if h:entries.update(json.loads(cas(h))['e'])
    planes=[]
    for name in ('neo_spaz_color','neo_spaz_color_mask'):
        data=cas(entries['textures/'+name]['t.ktx2']['h']);fmt,_,w,h=struct.unpack_from('<4I',data,12);offset,length,_=struct.unpack_from('<3Q',data,80)
        if fmt not in (37,43) or w!=h or w>1024 or offset+length>len(data) or length!=w*h*4:raise ValueError('Unsupported local Spaz texture format')
        planes.append((w,data[offset:offset+length]))
    _BODY=planes;return planes

def painted(row, std):
    """Keep the local default Spaz's face and lighting; repaint its suit panels."""
    paint=grid(row['paint'],8,8,'0123');c=rgb8(row['color']);a=rgb8(row['accent']);pal=[c,a,tuple((v+w)//2 for v,w in zip(c,a)),(246,241,213)];(w,body),(mw,mask)=atlas();s=64;pixels=bytearray()
    for y in range(s):
        for x in range(s):
            i=((y*w//s)*w+x*w//s)*4;j=((y*mw//s)*mw+x*mw//s)*4; ink=pal[int(paint[(y//2)%8][(x//2)%8])]; weight=min(1,(mask[j]+mask[j+1])/200);shade=.40+.6*max(body[i:i+3])/255
            pixels.extend((*[min(255,int(body[i+k]*(1-weight)+ink[k]*shade*weight)) for k in range(3)],255))
    path=asset('textures','t.ktx2',ktx(s,pixels));spec=json.loads(std.character._data[0]);spec['b']['ct']={'a':PKG,'n':path};blank=asset('textures','t.ktx2',ktx(2,bytes((0,0,0,255))*4,True));spec['b']['cm']={'a':PKG,'n':blank}
    return bs.CharacterHandle(PKG,path,(json.dumps(spec,separators=(',',':')),std.character._data[1],std.character._data[2]))
