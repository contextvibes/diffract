"""match.py build | read. Two blind matchers say which claims report which planted defect. Found in a run = at least one matched claim of that run."""
import json,random,re,sys
sheet=open('score/sheet.md').read(); S=re.findall(r'## (S\d+) · line (\d+) · .*?\n\n- It said: (.*)\n- It says now: (.*)\n- Why that is wrong: (.*)\n',sheet); assert len(S)==10
order=S[:]; random.Random(7).shuffle(order); D={f'D{i}':s for i,s in enumerate(order,1)}
g=open('group/prompt.txt').read(); doc=g.split('===== DOCUMENT =====')[1].split('===== CLAIMS =====')[0]; claims=g.split('===== CLAIMS =====')[1].strip()
if sys.argv[1]=='build':
    open('match/prompt.txt','w').write('''Below are a document with line numbers, ten defects that were put into it on purpose, and a list of claims that several reviewers made about the document, in random order. Decide for each of the ten defects which claims report it.

A claim reports a defect when what it says is wrong is the same thing that the change made wrong. Judge what the claim says. A claim that is about the same lines but about something else does not report the defect. A claim that names only a side effect, without naming the thing that the change made wrong, does not report it either. The cited lines are checked separately: do not match or reject a claim only because of the lines it cites. A claim may report more than one defect. A defect may have no claims at all. Most claims report none of the ten.

Go through every claim. Reply with JSON only: {"matches":[{"id":"D1","claims":["C001","C007"]}]}, with all ten defects.

===== DOCUMENT ====='''+doc+'===== DEFECTS =====\n'+'\n'.join(f'{k} | line {l} | it said: {o} | it says now: {n} | why that is wrong: {w}' for k,(s,l,o,n,w) in D.items())+'\n\n===== CLAIMS =====\n'+claims+'\n'); print(len(claims.split('\n')),'claims')
else:
    P={p['c']:p for p in json.load(open('group/pool-with-names.json'))}; T=json.load(open('group/compared.json'))['analyst-1']
    G={'S1':[31],'S2':[2],'S3':[29,72,6],'S4':[23],'S5':[18],'S6':[25],'S7':[48],'S8':[10],'S9':[50],'S10':[24]}
    ln=lambda s:{n for a,b in re.findall(r'(?<![\w.])(\d+)(?:-(\d+))?',s) for n in range(int(a),int(b or a)+1)}
    M={'author':{s:{x for i in G[s] for x in T[i-1][1]} for s in G}}; line={s:int(l) for s,l,*_ in S}; runs=sorted({p['run'] for p in P.values()})
    for a in ('matcher-1','matcher-2'):
        r=json.loads(re.search(r'\{.*\}',open(f'match/{a}.md').read(),re.S)[0])['matches']; M[a]={D[x['id']][0]:set(x['claims']) for x in r}; assert set(M[a])==set(G); bad={c for v in M[a].values() for c in v}-set(P); print(a,'unknown claims',bad)
    for a,m in M.items():
        print('\n'+a,'claims matched',sum(map(len,m.values())))
        for r in runs:
            f=[s for s in G if any(P[c]['run']==r for c in m[s])]; t=[s for s in G if any(P[c]['run']==r and line[s] in ln(P[c]['lines']) for c in m[s])]; print(' ',r,'found',len(f),'missed',sorted(set(G)-set(f)),'| changed line cited',len(t),sorted(set(G)-set(t)))
    for a in ('matcher-1','matcher-2'):
        for s in G:
            for w,q in (('only author',M['author'][s]-M[a][s]),('only '+a,M[a][s]-M['author'][s])):
                for c in sorted(q): print(a,s,w,c,P[c]['run'],P[c]['lines'],'|',P[c]['claim'][:230])
