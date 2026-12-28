"""reviews.py ID...: runs cut-off Claude reviews at the same time. IDs: opus-1..3, sonnet-1..3, sonnet-nostep-1..3."""
import subprocess,sys,json,tempfile,os
from concurrent.futures import ThreadPoolExecutor
W=os.path.dirname(os.path.abspath(__file__)); S=sys.argv[1]
def run(i):
    m='claude-opus-5-6' if i.startswith('opus') else 'claude-sonnet-5-6'; p='prompt-nostep.txt' if 'nostep' in i else 'prompt.txt'
    d=tempfile.mkdtemp(prefix='review',dir=S)
    r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--disable-slash-commands','--system-prompt','You are a careful reviewer.','--no-session-persistence','--model',m,'--effort','high','--output-format','stream-json','--verbose'],stdin=open(f'{W}/reviews/{p}'),capture_output=True,text=True,cwd=d,env={**os.environ,'CLAUDE_CODE_MAX_OUTPUT_TOKENS':'64000'})
    open(f'{W}/reviews/{i}.jsonl','w').write(r.stdout); out='';stops=[];n=0
    for l in r.stdout.splitlines():
        e=json.loads(l)
        if e.get('type')=='result': out=e.get('result') or ''; n=e.get('num_turns'); x=e
        if e.get('type')=='assistant': stops.append(e['message'].get('stop_reason'))
    open(f'{W}/reviews/{i}.md','w').write(out.rstrip()+'\n')
    return i,'exit',r.returncode,'turns',n,'error',x.get('is_error'),'words',len(out.split()),'models',list(x.get('modelUsage') or {}),'s',round(x.get('duration_ms',0)/1000)
with ThreadPoolExecutor(9) as ex:
    for r in ex.map(run,sys.argv[2:]): print(*r,flush=True)
