"""Lossy Werner-pair networks with independent link attempts and ideal memories."""
import math
from typing import Annotated
import numpy as np
from pydantic import Field,model_validator
from .models import StrictModel,MAX_SHOTS

TITLE='Quantum networks'
DESCRIPTION=('Edit undirected fiber links and an ordered path of node numbers. Compare simultaneous '
             'transmission with stored elementary pairs, then sample protocols in separate batches.')
PRESETS={'Two-link repeater':{},'Direct channel':dict(links=[dict(a=0,b=1,km=40)],path=[0,1])}
Node=Annotated[int,Field(ge=0,le=9,strict=True)]


class Link(StrictModel):
    a:Node
    b:Node
    km:float=Field(ge=0,le=150)
    depolarization:float=Field(default=.03,ge=0,le=1)


class Inputs(StrictModel):
    links:list[Link]=Field(default_factory=lambda:[Link(a=0,b=1,km=20),Link(a=1,b=2,km=20)],
                           min_length=1,max_length=20)
    path:list[Node]=Field(default=[0,1,2],min_length=2,max_length=7)
    loss_db_km:float=Field(default=.2,ge=0,le=.3)
    swap_success:float=Field(default=.8,ge=0,le=1)
    clock_hz:float=Field(default=1000,ge=1,le=1e6)
    message:str=Field(default='01',pattern='^[01]{2}$')
    shots:int=Field(default=min(4096,MAX_SHOTS),ge=128,le=MAX_SHOTS)
    seed:int=Field(default=42,ge=0,lt=2**31)

    def route(self):
        lookup={frozenset([e.a,e.b]):e for e in self.links}
        if len(lookup)!=len(self.links) or any(len(k)!=2 for k in lookup):
            raise ValueError('Use distinct links between different nodes.')
        if len(set(self.path))!=len(self.path):
            raise ValueError('Do not revisit nodes.')
        try:
            return [lookup[frozenset(pair)] for pair in zip(self.path,self.path[1:])]
        except KeyError:
            raise ValueError('Path needs an existing link at every step.')

    @model_validator(mode='after')
    def valid(self):
        self.route()
        return self


def waiting(ps):
    # Inclusion-exclusion for the expected maximum of geometric waiting times.
    import itertools
    return sum((-1)**(k+1)/(1-math.prod(1-p for p in subset))
               for k in range(1,len(ps)+1) for subset in itertools.combinations(ps,k))


def run(c):
    rng=np.random.default_rng(c.seed)
    route=c.route()
    ps=[10**(-c.loss_db_km*e.km/10) for e in route]
    visibility=math.prod(1-e.depolarization for e in route)
    direct=math.prod(ps)
    swaps=c.swap_success**(len(ps)-1)
    pair_hz=c.clock_hz*swaps/waiting(ps)
    fidelity=(1+3*visibility)/4
    qber=(1-visibility)/2
    rows=[]
    # Independent link shots for BB84, independent stored-pair cycles for E91.
    delivered=rng.random(c.shots)<direct
    matched=rng.integers(0,2,(2,c.shots))
    sifted=delivered & (matched[0]==matched[1])
    errors=int(rng.binomial(sifted.sum(),qber))
    rows.append(dict(protocol='BB84',sifted=int(sifted.sum()),errors=errors,
                     expected_QBER=qber,expected_sifted_hz=c.clock_hz*direct/2))
    pairs=int(rng.binomial(c.shots,swaps))
    # Reserve half of distributed pairs for a common key basis.
    key=int(rng.binomial(pairs,.5))
    rows.append(dict(protocol='E91',sifted=key,errors=int(rng.binomial(key,qber)),
                     expected_QBER=qber,expected_sifted_hz=pair_hz/2))
    chsh=[]
    for n,(a,b) in zip(rng.multinomial(pairs-key,[.25]*4),[(0,45),(0,-45),(90,45),(90,-45)]):
        corr=visibility*math.cos(math.radians(a-b))
        chsh.append(dict(A_deg=a,B_deg=b,expected=corr,pairs=int(n),
                         observed=2*int(rng.binomial(n,(1+corr)/2))/int(n)-1 if n else None))
    s=sum(sign*r['observed'] for sign,r in zip([1,1,1,-1],chsh)) if all(r['pairs'] for r in chsh) else None
    # Dense coding needs one extra transmission on top of the shared pair.
    dense_success=(1+3*visibility**2)/4
    dist=[dense_success if i==int(c.message,2) else (1-dense_success)/3 for i in range(4)]
    counts=rng.multinomial(rng.binomial(pairs,direct),dist)
    dense=[dict(message=f'{i:02b}',conditional_probability=p,received=int(k)) for i,(p,k) in enumerate(zip(dist,counts))]
    return dict(metrics=dict(pair_fidelity=fidelity,teleportation_fidelity=(1+visibility)/2,
                             CHSH_expected=2*math.sqrt(2)*visibility,CHSH_observed=s),
                network=dict(nodes=[str(i) for i in range(max(max(e.a,e.b) for e in c.links)+1)],
                             edges=[[e.a,e.b] for e in c.links]),
                tables={'Distribution rates':[dict(simultaneous_pairs_s=c.clock_hz*direct*swaps,
                        repeater_pairs_s=pair_hz,teleported_states_s=pair_hz,dense_raw_bits_s=2*pair_hz*direct)],
                        'Key sifting':rows,'E91 test pairs':chsh,'Superdense decoding':dense},
                limitations=['Independent Pauli depolarization and fiber loss. Fidelity is conditional on delivery. Ideal classical messages and operations.',
                'Storage waits for the slowest link, then attempts all swaps. No decoherence, latency or additional clock cost for dense transmission.',
                'Sifted bits are not secret keys. No authentication, reconciliation, finite-key analysis or remote communication.'])
