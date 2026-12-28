"""score.py < answer-key.json: puts next to each planted defect the grouped claims that cite its lines. Decides nothing."""
import json,re,sys
K=json.load(sys.stdin)['defects']; P={p['c']:p for p in json.load(open('group/pool-with-names.json'))}; T=json.load(open('group/compared.json'))['analyst-1']
D=open('document/tool-library.md').read().split('\n')
def ln(s): return {n for a,b in re.findall(r'(?<![\w.])(\d+)(?:-(\d+))?',s) for n in range(int(a),int(b or a)+1)}
o=['# Score sheet','','For each planted defect: what was changed, and the grouped claims that cite its line. The counts are runs out of three.','']
for k in K:
    L=int(k['line']); C=[]
    for i,(d,c,R) in enumerate(T,1):
        h=[x for x in c if L in ln(P[x]['lines'])]
        if h: C.append((len(h),i,d,R,P[h[0]]['claim']))
    o+=[f"## {k['id']} · line {L} · {k['level']} · {k.get('kind')}",'',f"- It said: {k['old']}",f"- It says now: {k['new']}",f"- Why that is wrong: {k['why_wrong']}",'','| Group | Claim | Opus | Sonnet | Sonnet, no step |','|---|---|---|---|---|']
    o+=[f"| G{i} | {d}: {t} | {R['opus']} | {R['sonnet']} | {R['sonnet-nostep']} |" for _,i,d,R,t in sorted(C,reverse=True)] or ['| none | | | | |']; o.append('')
open(sys.argv[1] if len(sys.argv)>1 else 'score/sheet.md','w').write('\n'.join(o)); print(len(K),'planted defects; the sheet is written')
