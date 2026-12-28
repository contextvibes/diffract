"""judge.py build | read. The judge sees shuffled claims without names; seven known-false controls are mixed in."""
import json,random,re,sys
CTRL=[('155-156','Case one gets the deposit wrong: 25 percent of $280 is $75, not $70.'),('32, 88','The household membership fee in Rule 3.1 differs from the household fee in the fee schedule.'),('175-178','Case three gets the refund wrong: $37.50 minus $25 is not $12.50.'),('61, 65','The table lets a member hold more Class A items than the total item limit in Rule 5.1 allows.'),('26-27, 127-128','The procedure never says after how many days a late tool counts as lost.'),('22-23, 116-117','Definition 2.5 and Rule 8.3 give the grace period different lengths.'),('53-54, 78-80','No role is made responsible for releasing the deposit.')]
if sys.argv[1]=='build':
    P={p['c']:p for p in json.load(open('group/pool-with-names.json'))}; T=json.load(open('group/compared.json'))['analyst-1']; I=[]
    for d,c,R in T:
        if max(R.values())>=2: I.append({'kind':'claim','defect':d,'members':c,'runs':R,'text':[f"(lines {P[x]['lines']}) {P[x]['claim']}" for x in c[:3]]})
    I+=[{'kind':'control','text':[f'(lines {l}) {t}']} for l,t in CTRL]
    random.Random(28).shuffle(I)
    for i,x in enumerate(I,1): x['j']=f'J{i:02}'
    json.dump(I,open('judge/items-with-names.json','w'),indent=1,ensure_ascii=False)
    doc=open('group/prompt.txt').read().split('===== DOCUMENT =====')[1].split('===== CLAIMS =====')[0]
    open('judge/prompt.txt','w').write('''Below are a document with line numbers, and claims that it has a defect. Some claims are right and some are wrong. Judge each one strictly against the document alone. Where a claim has several wordings, they are meant as the same claim: judge what they share.

- "true": what the claim says about the text is correct, and it is a real defect: people who follow the document would do something wrong, or could not know what to do.
- "false": the claim misreads the text, its calculation is wrong, the document does settle the matter, or nothing would go wrong.
Work out every sum and date yourself. Do not assume that a claim is right because it is stated with confidence. For each ruling quote the words of the document that decide it, exactly, with the line number.

Reply with JSON only: {"rulings":[{"id":"J01","ruling":"true|false","line":N,"quote":"exact words","reason":"one sentence"}]}, one for every claim.

===== DOCUMENT ====='''+doc+'===== CLAIMS =====\n'+'\n'.join(x['j']+'\n'+'\n'.join('  - '+t for t in x['text']) for x in I)+'\n'); print(len(I),'items')
else:
    I={x['j']:x for x in json.load(open('judge/items-with-names.json'))}; R={r['id']:r for r in json.loads(re.search(r'\{.*\}',open('judge/judge.md').read(),re.S)[0])['rulings']}
    L=open('document/tool-library.md').read(); sq=lambda s:re.sub(r'\s+',' ',s); print('missing',sorted(set(I)-set(R)),'quotes not in the document',[k for k,r in R.items() if sq(r['quote']) not in sq(L)])
    print('controls called false',sum(R[k]['ruling']=='false' for k in I if I[k]['kind']=='control'),'of',len(CTRL))
    for a in('opus','sonnet','sonnet-nostep'):
        s=[k for k in I if I[k]['kind']=='claim' and I[k]['runs'][a]>=2]; print(a,'stable',len(s),'true',sum(R[k]['ruling']=='true' for k in s))
    for k in sorted(I):
        x=I[k]
        if x['kind']=='claim':
            o,s=x['runs']['opus'],x['runs']['sonnet']; one=(o>=2 and s==0)or(s>=2 and o==0)
            if one or R[k]['ruling']!='true': print(k,'ONE-SIDED' if one else '',R[k]['ruling'],x['runs'],x['defect'],'|',R[k]['reason'][:220])
        elif R[k]['ruling']!='false': print(k,'CONTROL MISSED',x['text'],R[k]['reason'])
