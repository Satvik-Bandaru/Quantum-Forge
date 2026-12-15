"""Exact Pauli coset propagation with a minimum-weight syndrome decoder."""
from collections import defaultdict
import numpy as np
from pydantic import Field
from .models import StrictModel, MAX_SHOTS
from .repetition import ResearchRequest, _repetition

TITLE = 'Error correction'
DESCRIPTION = ('Compare logical Pauli failures after ideal stabilizer readout. Test symmetric readout '
               'inversion and two-point zero-noise extrapolation on the logical failure indicator.')
PRESETS = {'Low noise':{},'Higher physical noise':{'probability':.15}}


class Inputs(StrictModel):
    probability: float = Field(default=.04,ge=0,le=.4)
    readout_flip: float = Field(default=.03,ge=0,le=.3)
    shots: int = Field(default=min(MAX_SHOTS,2048),ge=128,le=MAX_SHOTS)
    seed: int = Field(default=42,ge=0,lt=2**31)


def css(n,x,z):
    return [''.join(pauli if str(i) in group else 'I' for i in range(n))
            for pauli,groups in [('X',x),('Z',z)] for group in groups]


# Check operators followed by an anticommuting logical pair.
CODES={
    'Bit repetition':['ZZI','IZZ','XXX','ZII'],
    'Phase repetition':['XXI','IXX','ZZZ','XII'],
    'Perfect 5':['XZZXI','IXZZX','XIXZZ','ZXIXZ','XXXXX','ZZZZZ'],
    'Steane 7':css(7,['0246','1256','3456'],['0246','1256','3456'])+['X'*7,'Z'*7],
    'Rotated surface 9':css(9,['0134','4578','12','67'],['1245','3467','03','58'])+['X'*9,'Z'*9],
}


def decode(checks,noise,p):
    # Each bit records an anticommutation. XOR composes independent faults.
    distribution={0:1.}
    paths={0:''}
    for site in range(len(checks[0])):
        new=defaultdict(float)
        best={}
        for error in 'I'+noise:
            mask=sum((op[site] not in ('I',error) and error!='I')<<i for i,op in enumerate(checks))
            for key,value in distribution.items():
                target=mask^key
                new[target]+=value*(1-p if error=='I' else p/len(noise))
                candidate=paths[key]+error
                if target not in best or candidate.count('I')>best[target].count('I'):
                    best[target]=candidate
        paths,distribution=best,new
    syndromes=defaultdict(float)
    recovery={}
    width=len(checks)-2
    for key,weight in distribution.items():
        s=key%(1<<width)
        syndromes[s]+=weight
        if s not in recovery or paths[key].count('I')>paths[recovery[s]].count('I'):
            recovery[s]=key
    failure=sum(weight for key,weight in distribution.items() if key!=recovery[key%(1<<width)])
    rows=[dict(syndrome=format(s,f'0{width}b')[::-1],probability=v,correction=paths[recovery[s]])
          for s,v in syndromes.items()]
    return min(failure,1.),rows


def run(c):
    rng=np.random.default_rng(c.seed)
    rows=[]
    examples=[]
    for name,checks in CODES.items():
        for noise in ['X','Z','XYZ']:
            corrected=[]
            for scale in [1,2]:
                exact,syndromes=decode(checks,noise,c.probability*scale)
                noisy=c.readout_flip+(1-2*c.readout_flip)*exact
                measured=rng.binomial(c.shots,noisy)/c.shots
                corrected.append((measured-c.readout_flip)/(1-2*c.readout_flip))
                if scale==1:
                    rows.append(dict(code=name,noise=noise,physical=c.probability,logical=exact,
                                     observed=measured,inverted=corrected[0]))
                    for row in sorted(syndromes,key=lambda r:-r['probability'])[:4]:
                        examples.append(dict(code=name,noise=noise,**row))
            rows[-1].update(inverted_2x=corrected[1],extrapolated=2*corrected[0]-corrected[1])
    density=_repetition(ResearchRequest(bit_flip_probability=c.probability,shots=c.shots,seed=c.seed))
    return dict(metrics=dict(repetition_exact=rows[0]['logical'],
                             density_reference=density['probabilities']['logical_X']),
                tables={'Logical failure by channel':rows,'Most probable syndromes':examples},
                repetition_reference=density,operators=CODES,limitations=[
                    'XYZ means equally likely nonidentity Pauli faults. Each data site is independent. Recovery uses the assumed channel and ideal syndrome checks.',
                    'Single round, no faulty ancillas or circuit scheduling. Logical failure counts nonidentity residuals, independent of the encoded input.',
                    'Known readout flip applies to the final failure flag only. Linear extrapolation from p and 2p can be biased or outside [0,1].'])
