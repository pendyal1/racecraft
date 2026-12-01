"""Conservative feedback: concepts and evidence use are not a proof of causation."""
import re
from .cases import CASES
ISSUES={
 'unsupported_cause':'Mechanical faults, deliberate actions, team instructions, and private intent are not established by this evidence. Treat those as unresolved hypotheses.',
 'missing_evidence':'Connect your explanation to at least two evidence types you inspected.',
 'missing_sequence':'Explain the order of the changes and how it connects to the observed pace or gap.',
 'overclaim':'A supported interpretation is not proof of a single cause. Leave room for traffic, execution, and conditions.',
 'review_numbers':'Any numerical claim in your explanation needs a matching source row. The evaluator does not certify user-written numbers.',
 'contradiction':'Check whether your claimed stop order, compound, and pace direction match the evidence.',
}
# A strict marker: even negated/speculative mentions receive a caution, never endorsement.
UNSUPPORTED=re.compile(r'\b(engine|mechanical|gearbox|puncture|sabotage|team order|ordered|instructed|deliberate|brake fail|power unit|hydraulic|broken|damage|failure|let .{0,30}pass|told .{0,30}(?:slow|stay|pit)|rigged|cheat)\w*',re.I)

def assess(case_id:str,text:str,citations:list[str],discovered:list[str])->dict:
    c=CASES[case_id]; t=text.lower()
    cited=sorted(set(citations)&set(discovered)); issues=[]
    if UNSUPPORTED.search(text):issues.append('unsupported_cause')
    if len(cited)<2:issues.append('missing_evidence')
    groups=sum(any(term in t for term in group) for group in c['concepts'])
    if groups<3:issues.append('missing_sequence')
    if re.search(r'\b(proves?|definitely|certainly|only reason|guaranteed|inevitable)\b',t):issues.append('overclaim')
    if re.search(r'\d',text):issues.append('review_numbers')
    ready=groups==3 and len(cited)>=2 and not any(i in issues for i in ['unsupported_cause','overclaim'])
    return {'verdict':'supported_direction' if ready else 'needs_revision','concepts_connected':groups,'concepts_total':len(c['concepts']),
            'evidence_used':len(cited),'citations':cited,'issues':issues,
            'summary':'Your explanation connects the main evidence. It is a supported direction, with causal uncertainty still open.' if ready else 'Your explanation needs a clearer connection to the evidence before it can be treated as supported.',
            'notes':[ISSUES[i] for i in issues], 'rubric':'Feedback measures evidence use and conceptual connections. It does not certify every claim or score writing style.'}
