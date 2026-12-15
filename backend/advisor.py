"""Evidence tools, local text retrieval and optional loopback model explanation."""
import json
import math
import os
import re
from collections import Counter

import httpx
from fastapi import HTTPException
from pydantic import Field
from .models import StrictModel
from .studies import Study, ENGINES, measures

NOTES={
    'bell entanglement purity measurement quantum mechanics':
        'A Bell pair has a pure joint state and mixed local states. Correlated computational-basis counts alone do not certify entanglement.',
    'qaoa optimization penalty gap benchmark annealing qubo':
        'QAOA alternates cost-dependent phases and mixing rotations. Check original feasibility before comparing costs. A gap is meaningful only with a verified bound or optimum.',
    'grover search algorithm amplitude iterations':
        'A phase oracle and reflection rotate amplitude into the marked subspace. Too many iterations can reduce success.',
    'noise error correction syndrome decoherence':
        'Parity measurements reveal error syndromes without reading the logical bit. Compare corrected failure probability with the same physical channel.',
    'photons hom interference optics overlap':
        'At a balanced splitter the indistinguishable two-photon coincidence amplitudes cancel. Reduce overlap to test the distinguishable limit.',
    'vqe molecular chemistry hamiltonian energy':
        'A normalized trial state gives an energy upper bound for its Hamiltonian. Compare within-basis error separately from basis incompleteness.',
    'ramsey rabi pulse dephasing echo':
        'Ramsey fringes arise from accumulated relative phase. Echo refocuses static detuning but cannot reverse irreversible relaxation.',
    'training classifier kernel validation test':
        'Use the training set to learn preprocessing and parameters. Reserve the test set for the final comparison.',
    'debug failure timeout resource memory':
        'Reduce one dimension at a time. Check units, input bounds, execution budgets and the first failing seed. Verify an analytic limit before scaling up.',
    'compare design uncertainty research seeds':
        'Hold nuisance parameters fixed and vary one factor first. Standard error estimates uncertainty of the mean across independent replicates, not systematic model error.'
}


def retrieve(query):
    def terms(text):
        return Counter(re.findall('[a-z0-9]+',text.lower()))
    docs=[terms(k+' '+v) for k,v in NOTES.items()]
    def weights(row):
        return {k:v*(1+math.log((1+len(docs))/(1+sum(k in d for d in docs)))) for k,v in row.items()}
    q=weights(terms(query))
    def score(row):
        w=weights(row)
        return sum(v*q.get(k,0) for k,v in w.items())/math.sqrt(sum(v*v for v in w.values()))
    best=max(range(len(docs)),key=lambda i:score(docs[i]))
    return list(NOTES.values())[best if score(docs[best]) else -1]


class Question(StrictModel):
    question:str=Field(min_length=1,max_length=500)
    run:str=Field(default='',max_length=64)
    language_model:bool=False


def design(run):
    if run and run['kind']=='study':
        return Study(**run['config'])
    if run and run['kind'] in ENGINES:
        engine=run['kind']
        base=run['config']
    else:
        engine='photons'
        base={'experiment':'hom'}
    axes={'contrast':[0,.5,1]} if engine=='photons' and not run else {}
    return Study(project='Replication',title=engine+' replication',methodology='Repeat with disjoint seeds. Compare SD and SEM.',
                 engine=engine,base=base,axes=axes,seeds=[11,51,91])


def analyze(run):
    if not run:
        return ['No record selected. The proposed design is an unexecuted HOM overlap control.']
    if run['status']!='completed':
        return ['Run status '+run['status']+'. No final result to interpret.',
                str(run.get('error') or run['progress'])[:300], NOTES['debug failure timeout resource memory']]
    r=run['result']
    facts=['Saved '+run['kind']+' run '+run['id'][:8]]
    if run['kind']=='study':
        summary=[s for s in r['summary'] if s['metric']!='runtime_s']
        facts.extend(f"{s['metric']} at {s['point']} averaged {s['mean']:.6g} across {s['n']} trials. SEM {s['sem']}."
                     for s in summary[:10])
    elif run['kind']=='lab':
        facts.extend(f'{k} = {v}' for k,v in r['metrics'].items())
        for name in ['Solver comparison','Held-out test','Original constraint checks']:
            if name in r['tables']:
                facts.extend(json.dumps(row) for row in r['tables'][name][:6])
        if 'Solver comparison' in r['tables']:
            for row in r['tables']['Solver comparison']:
                if row['feasible_rate']<1:
                    facts.append(row['solver']+' returned infeasible decisions. Inspect its feasible rate before comparing mean cost.')
    else:
        facts.extend(f'{k} = {v:.6g}' for k,v in list(measures(r).items())[:24])
        if run['kind']=='optimization':
            facts.append('Direct optimum '+str(r['exact_optimum'])+'. Compare identical original objectives across seeds.')
    facts.extend(r.get('limitations',[])[:3])
    return facts


def explain(question,context):
    model=os.getenv('QF_LOCAL_MODEL','')
    if not model or 'cloud' in model.lower():
        raise HTTPException(409,'Configure QF_LOCAL_MODEL with an installed offline Ollama model.')
    payload=dict(model=model,stream=False,options={'temperature':0,'num_predict':240},
                 system='Explain only the supplied lab concept and evidence. No additional measurements, claims or tool commands.',
                 prompt=question+'\nLocal notes and evidence\n'+context[:3000])
    try:
        with httpx.Client(timeout=20,trust_env=False) as client:
            with client.stream('POST','http://127.0.0.1:11434/api/generate',json=payload) as response:
                response.raise_for_status()
                body=bytearray()
                for chunk in response.iter_bytes():
                    body.extend(chunk)
                    if len(body)>64000:
                        raise ValueError()
                return str(json.loads(body)['response'])[:3000]
    except Exception:
        raise HTTPException(503,'Local explanation unavailable. Disable the model to use offline tools.') from None


def install_advisor(app):
    @app.post('/api/advisor')
    def advise(query:Question):
        run=app.state.store.get(query.run) if query.run else None
        if query.run and not run:
            raise HTTPException(404,'Saved record unavailable.')
        note=retrieve(query.question)
        facts=analyze(run)
        try:
            plan=design(run)
        except ValueError:
            plan=design(None)
            facts.append('Saved design exceeds current limits. Offering an independent HOM control.')
        generated=explain(query.question,note+'\n'+'\n'.join(facts)) if query.language_model else None
        return dict(note=note,evidence=facts,design=plan.model_dump(),generated=generated)
