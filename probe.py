import json,os,sys,re,urllib.request
P=sys.argv[1]  # permission removed (docs key, e.g. pull_requests)
T=os.environ.get('TOK') or os.environ.get('INPUT_GITHUB-TOKEN') or os.environ.get('GT'); R=os.environ['REPO']; fx=json.load(open('fx.json'))
eps=json.load(open('eps.json'))
def sub(path,vb):
    global CUR
    f=dict(fx)
    if '/issues/comments/' in path: f['comment_id']=fx['IC']; f['reaction_id']=fx['RX2']
    elif '/pulls/comments/' in path: f['comment_id']=fx['PC']; f['reaction_id']=fx['RX3']
    elif '/comments/' in path: f['comment_id']=fx['CC']; f['reaction_id']=fx['RX4']
    elif '/issues/{issue_number}/reactions' in path: f['reaction_id']=fx['RX1']
    onlypr=all(p[0]=='pull_requests' for p in CUR) 
    f['issue_number']=fx['P1'] if (P=='pull_requests' or onlypr) else fx['I1']
    if '/blocked_by/' in path: f['issue_id']=fx['ID3']
    elif '/relates_to/' in path: f['issue_id']=fx['ID2']
    f['pull_number']=fx['P3'] if '/reviews' in path else fx['P1']
    def rep(m):
        k=m.group(1)
        return str(f.get(k,'1'))
    return re.sub(r'\{(\w+)\}',rep,path.replace('{owner}/{repo}',R))
order=sorted([e for e in eps if P=='ALL' or any(p[0]==P for p in e[2])],key=lambda e:(e[0]=='delete',e[1]))
for vb,path,perms in order:
    if vb=='get': continue
    CUR=perms
    url='https://api.github.com'+sub(path,vb)
    data=b'{}' if vb in('post','put','patch') else None
    req=urllib.request.Request(url,data=data,method=vb.upper(),headers={'Authorization':'Bearer '+T,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':'application/json'})
    try:
        r=urllib.request.urlopen(req,timeout=30); st=r.status; body=r.read()[:200].decode('utf8','replace')
    except urllib.error.HTTPError as e:
        st=e.code; body=e.read()[:200].decode('utf8','replace')
    except Exception as e:
        st=0; body=str(e)
    print('RES',json.dumps({'minus':P,'m':vb.upper(),'path':path,'url':url,'st':st,'b':body.replace('\n',' ')}))
