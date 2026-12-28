"""group.py pool | ask | compare. Pools all findings without names, has two analysts group them, compares the two."""
import json,re,random,sys,itertools,subprocess,os,glob
A='document/tool-library.md'
def rows(f):
    s=open(f).read(); m=re.findall(r'```json diffract-index\s*\n(.*?)\n```',s,re.S)
    if not m: raise ValueError(f+': no index block')
    return json.loads(m[-1])['findings']
def place(l): return ', '.join(f"§ {p['heading']}" if 'heading' in p else (str(p['from']) if p['from']==p['to'] else f"{p['from']}-{p['to']}") for p in l)
if sys.argv[1]=='pool':
    P=[]
    for f in sorted(glob.glob('reviews/[os]*-[0-9].md')):
        run=os.path.basename(f)[:-3]
        for x in rows(f): P.append({'run':run,'fid':x['id'],'lines':place(x['lines']),'claim':x['claim'],'verdict':x['verdict'],'severity':x['severity'],'confidence':x['confidence']})
    random.Random(20261228).shuffle(P)
    for i,p in enumerate(P,1): p['c']=f'C{i:03}'
    json.dump(P,open('group/pool-with-names.json','w'),indent=1,ensure_ascii=False)
    doc='\n'.join(f'{i}| {l}' for i,l in enumerate(open(A).read().rstrip().split('\n'),1))
    open('group/prompt.txt','w').write('''Below are a document with line numbers, and a list of claims that several reviewers made about it, in random order. Group the claims that are the same claim.

The rule: two claims are equivalent if and only if (a) their cited lines overlap or cite the same section, and (b) they assert the same defect predicate about that text: the same thing wrong, not the same remedy. Wording does not separate claims; a different predicate at the same lines does. A contradiction between two places is one claim, whichever of the two places is cited. If a claim asserts two defects, group it by the main one.

Do not judge whether a claim is right. Every claim ID appears in exactly one group; a claim like no other is a group of one.
Reply with JSON only: {"groups":[{"defect":"a few words","claims":["C001","C007"]}]}

===== DOCUMENT =====
'''+doc+'\n\n===== CLAIMS =====\n'+'\n'.join(f"{p['c']} | lines {p['lines']} | {p['claim']}" for p in P)+'\n')
    print(len(P),'claims',{r:sum(p['run']==r for p in P) for r in sorted({p['run'] for p in P})})
def load(n):
    P=json.load(open('group/pool-with-names.json')); ids={p['c'] for p in P}; s=open(f'group/{n}.md').read(); G=json.loads(re.search(r'\{.*\}',s,re.S)[0])['groups']
    al=[c for g in G for c in g['claims']]; d={c for c in al if al.count(c)>1}; miss=ids-set(al); bad=set(al)-ids
    return P,G,sorted(d),sorted(miss),sorted(bad)
if sys.argv[1]=='compare':
    out={}
    for n in ('analyst-1','analyst-2'):
        P,G,d,m,b=load(n); run={p['c']:p['run'] for p in P}; T=[]
        for g in G:
            c=[x for x in g['claims'] if x in run]; R={x:len({run[y] for y in c if re.fullmatch(x+r'-\d',run[y])}) for x in ('opus','sonnet','sonnet-nostep')}; T.append((g['defect'],c,R))
        for c in m: T.append(('ungrouped',[c],{x:int(bool(re.fullmatch(x+r'-\d',run[c]))) for x in ('opus','sonnet','sonnet-nostep')}))
        st=lambda x:[t for t in T if t[2][x]>=2]
        print(n,'groups',len(T),'| twice',d,'missing',m,'unknown',b,'| stable opus',len(st('opus')),'sonnet',len(st('sonnet')),'nostep',len(st('sonnet-nostep')),'| shared opus+sonnet',sum(t[2]['opus']>=2 and t[2]['sonnet']>=2 for t in T),'| stable opus, never sonnet',sum(t[2]['opus']>=2 and t[2]['sonnet']==0 for t in T),'| stable sonnet, never opus',sum(t[2]['sonnet']>=2 and t[2]['opus']==0 for t in T))
        out[n]=T
    pr=lambda T:{frozenset(q) for _,c,_ in T for q in itertools.combinations(sorted(set(c)),2)}
    a,b=pr(out['analyst-1']),pr(out['analyst-2']); print('pairs called the same: analyst 1',len(a),'analyst 2',len(b),'both',len(a&b),'| agreement on pairs',round(len(a&b)/max(1,len(a|b)),2))
    json.dump(out,open('group/compared.json','w'),indent=1,ensure_ascii=False)
