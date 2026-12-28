"""build_prompt.py PROMPT.md ARTIFACT COMPASS > text a reviewer gets. Nothing else is sent."""
import sys,os
p,a,c=sys.argv[1:4]; name=os.path.basename(a); L=open(a,encoding='utf-8').read().split('\n')
if L[-1]=='': L.pop()
print(f'''Read the review framework below and follow it exactly.

This is one independent review run. You have no tools, no repository, no network and no scripts: work from this message alone, and write the index block by hand. If something could not be checked for that reason, say so.

===== BEGIN FRAMEWORK: PROMPT.md =====
{open(p,encoding='utf-8').read().rstrip()}
===== END FRAMEWORK =====

Artifact to review: `{name}`. Each line below starts with its line number and "| ", added so that you can cite lines. They are not part of the file: leave them out of quotes.

===== BEGIN ARTIFACT: {name} =====
'''+'\n'.join(f'{i}| {l}' for i,l in enumerate(L,1))+f'''
===== END ARTIFACT =====

Use this Compass: "{c}"
Do not wait for confirmation: proceed directly (async review).
Apply all 10 lenses + W5H1. Vet through governors. Provide retro.
This run is review-only: fix nothing, and end with the Findings Index and its block.
Reply with the review itself, as one Markdown document, and nothing around it.''')
