"""Independent receipt integrity and semantic score. stdin JSON keys raw,digest,source,probe.
Ground truth frozen before candidate execution, from CC0 Commons visual/caption (oldid 817855286).
One labeled right triangle, side roles vertical a, horizontal c, sloped b; right-angle literal 90°.
Source caption independently confirms marked 90-degree corner. Pixel-exact geometry not truth-annotated.
"""
import json,sys,hashlib,math,itertools,xml.etree.ElementTree as ET
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def tag(e):return e.tag.rsplit('}',1)[-1]
def ixy(v):return tuple(map(int,v))
expected={'a':'vertical','c':'horizontal','b':'sloped','90°':'right_vertex'}
def assess(r,control=False):
    assert r['status']=='REVIEW'
    g=r['geometry']
    if not g:
        assert r['svg'] is None and r['reason']
        return {'geometry':False,'label_exact':0,'association_exact':0,'editable':False}
    v=[ixy(p) for p in g['vertices']];assert len(v)==len(set(v))==3
    assert all(0<=x<800 and 0<=y<600 for x,y in v)
    angles=[]
    for p in v:
        a,b=[t for t in v if t!=p]
        # independent cosine via squared distances
        x,y,z=math.dist(a,p),math.dist(b,p),math.dist(a,b)
        angles.append(math.degrees(math.acos(max(-1,min(1,(x*x+y*y-z*z)/(2*x*y))))))
    assert all(abs(a-b)<.002 for a,b in zip(angles,g['angles_deg']))
    assert abs(sum(angles)-180)<.01
    right_index=min(range(3),key=lambda i:abs(angles[i]-90))
    is_right=abs(angles[right_index]-90)<5
    assert g['right_vertex']==(list(v[right_index]) if is_right else None)
    pairs={frozenset(p) for p in itertools.combinations(v,2)}
    roles={}
    for s in g['sides']:
        a,b=map(ixy,s['endpoints']);dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1])
        role='vertical' if dx<dy*.1 else 'horizontal' if dy<dx*.1 else 'sloped'
        assert role==s['role']
        key=frozenset([a,b]);assert key in pairs and key not in roles;roles[key]=role
    assert set(roles)==pairs and .85<=g['mask_iou']<=1
    correct_geo=is_right and sorted(roles.values())==['horizontal','sloped','vertical']
    if control:
        actual=[(200,100),(200,450),(650,450)]
        assert all(min(math.dist(p,q) for q in v)<=30 for p in actual)
        assert correct_geo
    m=r['mark'];marked=bool(m and m['near_right_vertex'])
    if m:
        x1,y1,x2,y2=m['bbox'];assert 0<=x1<x2<=800 and 0<=y1<y2<=600
        assert 8<=m['pixel_count']<=(x2-x1)*(y2-y1)
        assert m['near_right_vertex']==(is_right and math.dist(((x1+x2)/2,(y1+y2)/2),v[right_index])<160)
    boxes=[]
    for t in r['texts']:
        b=tuple(t['bbox']);assert b not in boxes;boxes.append(b)
        x1,y1,x2,y2=b;assert 0<=x1<x2<=800 and 0<=y1<y2<=600
        assert t['geometric_association'] in [None,'right_vertex','vertical','horizontal','sloped']
        assert t['literal'] is None or isinstance(t['literal'],str)
    found=[t for t in r['texts'] if t['literal']]
    literal=sum(sum(t['literal']==k for t in found)==1 for k in expected)
    assoc=sum(sum(t['literal']==k and t['geometric_association']==role for t in found)==1 and sum(t['literal']==k for t in found)==1 for k,role in expected.items())
    # independent XML reopen; line coordinates must reproduce candidate geometry
    svg=r['svg'];assert sha(svg)==r['svg_sha256'];root=ET.fromstring(svg)
    assert tag(root)=='svg' and root.get('viewBox')=='0 0 800 600'
    assert all(tag(e) in ['svg','polygon','line','rect','text'] for e in root.iter())
    polys=[e for e in root if tag(e)=='polygon'];assert len(polys)==1
    assert [tuple(map(int,p.split(','))) for p in polys[0].get('points').split()]==v
    lines=[e for e in root if tag(e)=='line'];assert len(lines)==3
    assert {frozenset([ixy([e.get('x1'),e.get('y1')]),ixy([e.get('x2'),e.get('y2')])]):e.get('data-role') for e in lines}==roles
    rects=[e for e in root if tag(e)=='rect'];assert len(rects)==int(m is not None)
    if m:
        e=rects[0];x1,y1,x2,y2=m['bbox']
        assert tuple(int(e.get(k)) for k in ['x','y','width','height'])==(x1,y1,x2-x1,y2-y1)
    txt=[e for e in root if tag(e)=='text'];assert len(txt)==len(found)
    assert [(e.text,int(e.get('x')),int(e.get('y'))) for e in txt]==[(t['literal'],t['bbox'][0],t['bbox'][3]) for t in found]
    return {'topological_geometry':correct_geo,'geometry_iou_observed':g['mask_iou'],'right_mark':marked,'literal_exact':literal,'literally_correct_association':assoc,'expected_labels':4,'nonempty_ocr':len(found),'false_or_extra_ocr':len(found)-literal,'editable_xml_elements':len(root),'angle_deg':angles[right_index],'scope':'visual/caption semantic oracle, not ground-truth pixel geometry'}
def validate(d):
    assert sha(d['raw'])==d['digest']
    assert sha(d['probe'].rstrip()+'\n')==d['source']
    v=json.loads(d['raw']);c=assess(v['control'],True)
    blank=v['blank'];assert blank['status']=='REVIEW' and blank['geometry'] is None and blank['mark'] is None and blank['texts']==[] and blank['svg'] is None
    s=v['source']
    assert s['url']=='https://upload.wikimedia.org/wikipedia/commons/e/e8/Basic_right_triangle_cba.png'
    if s['status']=='acquired':
        assert (s['bytes'],s['sha1'],s['size'],s['format'])==(28497,'af0772c29e1e921133909d6a15c5b4e2ecc0304a',[800,600],'PNG')
        assert len(s['sha256'])==64 and all(t in '0123456789abcdef' for t in s['sha256'])
        real=assess(v['real'])
    else:
        assert s['status']=='failed' and s['error'] and v['real'] is None
        real=None
    return {'control':c,'blank':'abstained','source':s,'real':real,'receipt':d['digest']}
if __name__=='__main__':
    d=json.load(sys.stdin);print(json.dumps(validate(d),ensure_ascii=False,sort_keys=True))
    # Rehashed falsifications (not relying on receipt digest alone).
    import copy
    v=json.loads(d['raw'])
    mutants=[]
    for name in ['angle','duplicate','svg','blank','line','mark','source']:
        m=copy.deepcopy(v)
        if name=='angle':m['control']['geometry']['angles_deg'][0]+=8
        elif name=='duplicate':m['control']['texts'].append(m['control']['texts'][0])
        elif name=='svg':m['control']['svg']='<svg><image/></svg>';m['control']['svg_sha256']=sha(m['control']['svg'])
        elif name=='blank':m['blank']['texts']=[{'literal':'x'}]
        elif name=='line':m['control']['geometry']['sides'][0]['role']='vertical'
        elif name=='mark':m['control']['mark']['near_right_vertex']=False
        else:m['source']['url']='https://example.com/fixture.png'
        raw=json.dumps(m,ensure_ascii=False,sort_keys=True,separators=(',',':'))
        q=dict(d,raw=raw,digest=sha(raw))
        try:validate(q)
        except (AssertionError,ValueError,TypeError,KeyError):mutants.append(name)
        else:raise AssertionError('falsified receipt accepted: '+name)
    print(json.dumps({'rehashed_falsifications_rejected':mutants}))
