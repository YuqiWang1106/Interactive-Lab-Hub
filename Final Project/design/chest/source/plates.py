from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from itertools import combinations
from xml.etree import ElementTree as E
import numpy as np
import math

root = Path(__file__).resolve().parent.parent
out = root / 'generated' / 'plates'
box = root / 'generated' / 'print'
if not box.is_dir():
    box = root / 'print'
out.mkdir(parents=True, exist_ok=True)
core='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ctype='http://schemas.openxmlformats.org/package/2006/content-types'
rel='http://schemas.openxmlformats.org/package/2006/relationships'
E.register_namespace('',core)
def element(parent, tag, **attrs):
    return E.SubElement(parent, '{%s}%s'%(core,tag), attrs)
def xml(e):
    return E.tostring(e,encoding='utf-8',xml_declaration=True)
def as_stl(name):
    p=box/(name+'.stl')
    dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')]
    return np.frombuffer(p.read_bytes()[84:],dtype=dtype)['v'].astype(float)
def numbers(a):
    return ' '.join(format(float(x),'.12g') for x in a)
plates=[
 ('01-blue-base-and-parts','Blue','#286BC3', [('Base_Box',28,25,0),('Lid_ServoTray',60,190,0),('Pin_Axle',38,228,0)]),
 ('02-blue-lid','Blue','#286BC3', [('Lid_Canopy',28,30,0)]),
 ('03-yellow-pointer','Yellow','#FFC83D', [('Lid_Pointer',80,110,0)])]
for filename,color,rgb,layout in plates:
    model=E.Element('{%s}model'%core,{'unit':'millimeter','{http://www.w3.org/XML/1998/namespace}lang':'en-US'})
    element(model,'metadata',name='Title').text=filename
    res=element(model,'resources'); mats=element(res,'basematerials',id='1')
    element(mats,'base',name=color,displaycolor=rgb)
    build=element(model,'build')
    for idx,(name,tx,ty,ang) in enumerate(layout,2):
        ob=element(res,'object',id=str(idx),type='model',name=f'{color} - {name}',pid='1',pindex='0')
        mesh=element(ob,'mesh'); vs=element(mesh,'vertices'); ts=element(mesh,'triangles')
        coords,ix=np.unique(as_stl(name).reshape(-1,3),axis=0,return_inverse=True)
        for v in coords:
            x,y,z=numbers(v).split()
            element(vs,'vertex',x=x,y=y,z=z)
        for a,b,c in ix.reshape(-1,3):
            element(ts,'triangle',v1=str(a),v2=str(b),v3=str(c))
        theta=math.radians(ang);cos=math.cos(theta);sin=math.sin(theta)
        rot=np.array([[cos,sin,0],[-sin,cos,0],[0,0,1]])
        offset=np.array([tx,ty,0])-(coords@rot).min(0)
        element(build,'item',objectid=str(idx),transform=numbers([*rot.ravel(),*offset]))
    types=E.Element('Types',xmlns=ctype)
    E.SubElement(types,'Default',Extension='rels',ContentType='application/vnd.openxmlformats-package.relationships+xml')
    E.SubElement(types,'Default',Extension='model',ContentType='application/vnd.ms-package.3dmanufacturing-3dmodel+xml')
    relations=E.Element('Relationships',xmlns=rel)
    E.SubElement(relations,'Relationship',Target='/3D/3dmodel.model',Id='rel0',Type='http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel')
    path=out/(filename+'.3mf')
    with ZipFile(path,'w',ZIP_DEFLATED) as zp:
        for key,node in [('[Content_Types].xml',types),('_rels/.rels',relations),('3D/3dmodel.model',model)]:zp.writestr(key,xml(node))
    with ZipFile(path) as zp:
        assert zp.testzip() is None
        m=E.fromstring(zp.read('3D/3dmodel.model'))
    ns={'c':core}; bounds=[]
    obs={obj.get('id'):obj for obj in m.findall('c:resources/c:object',ns)}
    mat=m.find('c:resources/c:basematerials',ns)
    assert mat[0].get('displaycolor')==rgb
    items=m.findall('c:build/c:item',ns)
    assert len(items)==len(layout)
    for item,(name,x,y,ang) in zip(items,layout):
        obj=obs[item.get('objectid')]
        assert obj.get('pid')==mat.get('id') and obj.get('pindex')=='0'
        verts=np.array([[float(a.get(k)) for k in ('x','y','z')] for a in obj.findall('c:mesh/c:vertices/c:vertex',ns)])
        index=np.array([[int(a.get(k)) for k in ('v1','v2','v3')] for a in obj.findall('c:mesh/c:triangles/c:triangle',ns)])
        assert np.allclose(verts[index],as_stl(name),rtol=0,atol=0.000001)
        tr=np.array(list(map(float,item.get('transform').split()))).reshape(4,3)
        transformed=verts@tr[:3]+tr[3]
        lo=transformed.min(0);hi=transformed.max(0);bounds.append((lo,hi))
        assert abs(lo[2])<.00001 and min(lo[:2])>=12 and max(hi[:2])<=248 and hi[2]<255
    for (a,b),(c,d) in combinations(bounds,2):
        assert max(np.max((a-d)[:2]),np.max((c-b)[:2]))>=12
    print(filename, len(items), 'color and shape verified')
