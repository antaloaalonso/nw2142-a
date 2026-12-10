import json,os,urllib.request
T=os.environ.get('TOK'); fx=json.load(open('fx.json')); N=fx['nodes']
def q(query,variables=None):
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':variables or {}}).encode(),headers={'Authorization':'Bearer '+T,'Content-Type':'application/json'})
    try: return json.loads(urllib.request.urlopen(req,timeout=30).read())
    except urllib.error.HTTPError as e: return {'http':e.code,'body':e.read()[:300].decode()}
TR='kind name ofType{kind name ofType{kind name ofType{kind name}}}'
sch=q('{__schema{mutationType{fields{name args{name type{%s}}}} types{name kind inputFields{name type{%s}} enumValues{name}}}}'%(TR,TR))['data']['__schema']
types={t['name']:t for t in sch['types']}
def unwrap(t):
    nn=False;lst=False
    while t['kind'] in('NON_NULL','LIST'):
        if t['kind']=='NON_NULL': nn=True
        else: lst=True
        t=t['ofType']
    return t,nn,lst
def pick(fname,mname):
    f=fname.lower();m=mname.lower()
    if 'subissue' in f or 'blocking' in f or 'blockedby' in f or 'relat' in f or 'duplicate' in f: return N['issue2']
    if 'pullrequestreview' in f and 'comment' not in f: return N['review']
    if 'pullrequest' in f or ('pullrequest' in m and f in('subjectid','id','labelableid','assignableid','closableid','lockableid','reopenableid','updatableid','pinnableid')) or (f=='subjectid' and 'review' in m): return N['pr']
    if 'issue' in f: return N['issue']
    if 'label' in f: return N['label']
    if 'milestone' in f: return N['milestone']
    if 'repositor' in f: return N['repo']
    if 'environment' in f: return N['environment']
    if 'deployment' in f: return N['deployment']
    if 'release' in f: return N['release']
    if f in('refid',) or 'ref' == f[:3] and f.endswith('id'): return N['ref']
    if 'comment' in f or 'comment' in m:
        if 'review' in m or 'pullrequest' in m: return N['prcomment']
        if 'commit' in m: return N['ccomment']
        return N['icomment']
    if 'user' in f or 'actor' in f or 'assignee' in f or 'owner' in f or 'reviewer' in f: return N['user']
    return N['issue']
def val(fname,t,mname,depth=0):
    b,nn,lst=unwrap(t)
    if b['kind']=='SCALAR':
        v={'ID':pick(fname,mname),'String':'x','Boolean':False,'Int':1,'Float':1.0,'URI':'https://example.com','GitObjectID':fx['sha'],'DateTime':'2030-01-01T00:00:00Z','Base64String':'eA==','HTML':'x','GitRefname':'refs/heads/nw2142-f3'}.get(b['name'],'x')
    elif b['kind']=='ENUM': v=types[b['name']]['enumValues'][0]['name']
    elif b['kind']=='INPUT_OBJECT':
        if depth>2: return None
        v={}
        for f in types[b['name']]['inputFields']:
            _,fnn,_=unwrap(f['type'])
            if fnn or (depth==0 and f['type']['kind']=='NON_NULL'):
                x=val(f['name'],f['type'],mname,depth+1)
                if x is not None: v[f['name']]=x
            elif depth==0 and f['name'].lower().endswith('id') and unwrap(f['type'])[0]['name']=='ID':
                v[f['name']]=val(f['name'],f['type'],mname,depth+1)
    else: v=None
    return [v] if lst else v
muts=sorted(sch['mutationType']['fields'],key=lambda m:(m['name'].startswith(('delete','remove','close','lock','archive','transfer','unlink')),m['name']))
for m in muts:
    if not m['args']: continue
    a=m['args'][0]
    inp=val(a['name'],a['type'],m['name'])
    t,_,_=unwrap(a['type'])
    r=q('mutation($i:%s!){%s(input:$i){clientMutationId}}'%(t['name'],m['name']),{'i':inp})
    errs=r.get('errors') or []
    ok = 'data' in r and r['data'] and r['data'].get(m['name']) is not None and not errs
    e=';'.join((x.get('type','')+':'+x.get('message','')[:110]) for x in errs)[:240] if errs else (r.get('body','')[:200] if 'http' in r else '')
    print('GQL',json.dumps({'m':m['name'],'ok':ok,'e':e}))
