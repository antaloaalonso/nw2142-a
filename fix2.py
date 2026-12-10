import json,os,sys,urllib.request
T=os.environ['TOK']; R=os.environ['REPO']; fx=json.load(open('fx.json')); S=fx['sha']
mode=sys.argv[1]
calls=[('POST',f'/repos/{R}/branches/feat3/rename',{'new_name':'feat3-'+mode}),
('POST',f'/repos/{R}/git/refs',{'ref':'refs/heads/nw2142-'+mode,'sha':S}),
('PATCH',f'/repos/{R}/git/refs/heads/feat3',{'sha':S,'force':True}),
('POST',f'/repos/{R}/releases',{'tag_name':'nw2142-'+mode,'target_commitish':'main','draft':True}),
('POST',f'/repos/{R}/issues/{fx["I3"]}/relates_to',{'issue_id':fx['ID2']}),
('POST',f'/repos/{R}/issues/{fx["I1"]}/dependencies/blocked_by',{'issue_id':fx['ID3']}),
('POST',f'/repos/{R}/issues/{fx["I3"]}/sub_issues',{'sub_issue_id':fx['ID2'],'replace_parent':True}),
('DELETE',f'/repos/{R}/issues/{fx["I3"]}/sub_issue',{'sub_issue_id':fx['ID2']}),
]
for m,p,b in calls:
    req=urllib.request.Request('https://api.github.com'+p,data=json.dumps(b).encode(),method=m,headers={'Authorization':'Bearer '+T,'Accept':'application/vnd.github+json','Content-Type':'application/json'})
    try: r=urllib.request.urlopen(req); st=r.status; body=r.read()[:150].decode()
    except urllib.error.HTTPError as e: st=e.code; body=e.read()[:150].decode()
    print('FIX',json.dumps({'mode':mode,'m':m,'p':p,'st':st,'b':body}))
