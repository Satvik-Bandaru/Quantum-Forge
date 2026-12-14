"""Creation-operator propagation through a passive linear network."""
import itertools
import math
from collections import defaultdict
from typing import Annotated, Literal
import numpy as np
from pydantic import Field,model_validator
from .models import StrictModel, MAX_SHOTS

TITLE='Programmable photonics'
DESCRIPTION=('Enter 2–6 input occupations, then one component per line. BS 0 1 0.5 mixes modes 0 and 1 '
             'at half power. P 0 1.57 applies a phase in radians. Compare ideal and detected outcomes.')
PRESETS={'HOM pair':{},'Dual rail X':dict(occupation=[1,0],program='BS 0 1 0'),
         'Three-mode interference':dict(occupation=[1,1,1],program='BS 0 1 0.5\nP 0 1.3\nBS 1 2 0.4\nBS 0 2 0.6'),
         'Lossy fringe':dict(occupation=[1,0],program='BS 0 1 0.5\nP 0 2\nBS 0 1 0.5',transmission=.7)}


def components(c):
    ops=[]
    for line in c.program.strip().splitlines():
        args=line.split()
        if not args or (args[0],len(args)) not in [('P',3),('BS',4)]:
            raise ValueError('Use BS i j T or P i radians per line.')
        modes=list(map(int,args[1:-1]))
        v=float(args[-1])
        if min(modes)<0 or max(modes)>=len(c.occupation) or len(set(modes))!=len(modes):
            raise ValueError('Use distinct valid mode indices.')
        if not math.isfinite(v) or abs(v)>100 or (len(modes)==2 and not 0<=v<=1):
            raise ValueError('Use transmission 0–1 or phase within ±100 radians.')
        ops.append((modes,v))
    if not 1<=len(ops)<=40:
        raise ValueError('Use 1–40 components.')
    return ops


class Inputs(StrictModel):
    occupation:list[Annotated[int,Field(ge=0,le=4)]]=Field(default=[1,1],min_length=2,max_length=6)
    program:str=Field(default='BS 0 1 0.5',max_length=1800)
    overlap:float=Field(default=1,ge=0,le=1)
    transmission:float=Field(default=1,ge=0,le=1)
    efficiency:float=Field(default=1,ge=0,le=1)
    detector:Literal['number','threshold']='number'
    shots:int=Field(default=min(MAX_SHOTS,1024),ge=1,le=MAX_SHOTS)
    seed:int=Field(default=42,ge=0,lt=2**31)

    @model_validator(mode='after')
    def valid(self):
        if not 1<=sum(self.occupation)<=4:
            raise ValueError('Use one to four photons.')
        components(self)
        return self


def run(c):
    n=len(c.occupation)
    u=np.eye(n,dtype=complex)
    edges=[]
    for modes,v in components(c):
        if len(modes)==1:
            u[modes[0]]*=np.exp(1j*v)
        else:
            a,b=math.sqrt(v),1j*math.sqrt(1-v)
            u[modes]=np.array([[a,b],[b,a]])@u[modes]
            edges.append(modes)
    initial=(0,)*n
    amplitude={initial:1}
    labelled={initial:1}
    for source,count in enumerate(c.occupation):
        for j in range(1,count+1):
            new,independent=defaultdict(complex),defaultdict(float)
            for occ,value in amplitude.items():
                for target,z in enumerate(u[:,source]):
                    out=list(occ)
                    out[target]+=1
                    new[tuple(out)]+=value*z*math.sqrt(out[target]/j)
                    independent[tuple(out)]+=labelled[occ]*abs(z)**2
            amplitude,labelled=new,independent
    detected=defaultdict(float)
    marginal=defaultdict(float)
    ideal=[]
    eta=c.transmission*c.efficiency
    for occ,a in amplitude.items():
        marginal[occ[0]]+=abs(a)**2
        p=c.overlap*abs(a)**2+(1-c.overlap)*labelled[occ]
        ideal.append(dict(state=occ,bosonic=abs(a)**2,distinguishable=labelled[occ],mixture=p))
        for out in itertools.product(*(range(x+1) for x in occ)):
            factor=math.prod(math.comb(x,y)*eta**y*(1-eta)**(x-y) for x,y in zip(occ,out))
            clicks=out if c.detector=='number' else tuple(int(k>0) for k in out)
            detected[clicks]+=p*factor
    if abs(sum(detected.values())-1)>1e-10:
        raise ArithmeticError('Probability conservation failure')
    counts=np.random.default_rng(c.seed).multinomial(c.shots,list(detected.values()))
    rows=[dict(outcome=k,probability=p,count=int(cnt)) for (k,p),cnt in zip(detected.items(),counts)]
    entropy=-sum(p*math.log2(p) for p in marginal.values() if p>0)
    return dict(metrics=dict(photons=sum(c.occupation),pure_mode_entropy_bits=max(0,entropy),
                             no_click=detected[initial]),tables={'Detection events':rows,'Before loss':ideal},
                network=dict(nodes=[f'm{i}' for i in range(n)],edges=edges),
                limitations=['Entropy is for mode 0 versus all others in the pure indistinguishable output before loss.',
                 'Overlap mixes fully indistinguishable and labelled trials. It is squared pair overlap for HOM only.',
                 'Uniform independent output loss followed by detector inefficiency. Threshold detectors saturate at one.'])
