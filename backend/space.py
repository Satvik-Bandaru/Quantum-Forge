"""Planning over supplied opportunities only. No flight or orbit propagation."""
from itertools import combinations
from math import exp, log, tanh
from time import perf_counter
from typing import Literal

import numpy as np
from pydantic import Field, model_validator

from . import symbolic, business
from .models import StrictModel, MAX_SHOTS

TITLE = 'Space mission planning'
DESCRIPTION = ('Supply contact windows in minutes, priority points and integer resource units. '
               'The optimizer schedules a subset or finds a minimum-cost relay path. '
               'Windows are inputs. The model makes no orbital or flight predictions.')


class Activity(StrictModel):
    satellite: int = Field(ge=0, le=99)
    station: int = Field(ge=0, le=99)
    start: int = Field(ge=0, le=100000)
    duration: int = Field(gt=0, le=10000)
    value: int = Field(ge=1, le=10000)
    units: int = Field(ge=1, le=1000)


EXAMPLES = [
    dict(satellite=1, station=1, start=0, duration=4, value=7, units=2),
    dict(satellite=1, station=2, start=2, duration=4, value=5, units=1),
    dict(satellite=2, station=1, start=2, duration=3, value=6, units=1),
    dict(satellite=1, station=1, start=6, duration=2, value=3, units=1),
]
PRESETS = {
    'Satellite and ground-station schedule': {},
    'Mission power allocation': dict(task='resources', budget=2),
    'Logistics · payload manifest': dict(task='cargo', budget=3),
    'Communications · relay selection': dict(task='relay'),
}


class Inputs(StrictModel):
    task: Literal['contacts','resources','cargo','relay'] = 'contacts'
    activities: list[Activity] = Field(default_factory=lambda:[Activity(**v) for v in EXAMPLES],
                                       min_length=1, max_length=16)
    budget: int = Field(default=3, ge=1, le=10000,
                        description='Shared energy, mass or mission budget. Ignored for relay routing.')
    relay_costs: list[list[symbolic.Int]] = Field(default=[[0,3,10],[0,0,4],[0,0,0]], max_length=8,
        description='Relay only. Directed costs from first to last node. Zero means no arc.')
    seed: int = Field(default=41, ge=0, lt=2**31-2)

    @model_validator(mode='after')
    def validate_plan(self):
        model(self)
        return self


def conflict(a,b):
    exclusive = a.satellite == b.satellite or a.station == b.station
    return exclusive and max(a.start,b.start) < min(a.start+a.duration,b.start+b.duration)


def model(c):
    if c.task == 'relay':
        return business.model(business.Inputs(problem='network', costs=c.relay_costs, seed=c.seed))
    items = {f'a{i}':v for i,v in enumerate(c.activities)}
    constraints = [dict(terms={k:v.units for k,v in items.items()}, relation='<=', rhs=c.budget)]
    if c.task == 'contacts':
        for a,b in combinations(items,2):
            if conflict(items[a],items[b]):
                constraints.append(dict(terms={a:1,b:1},relation='<=',rhs=1))
    return symbolic.Inputs(objective={k:-v.value for k,v in items.items()},constraints=constraints,
                           seeds=[c.seed,c.seed+1], shots=min(MAX_SHOTS,256))


def action_change(q,replicas,r,i,beta,coupling):
    # Ring of Trotter slices. A bit flip changes two temporal bonds.
    x=replicas[r]
    field=q[i,i]+x[:i]@q[:i,i]+q[i,i+1:]@x[i+1:]
    spin=1-2*x[i]
    neighbors=2-2*(replicas[r-1,i]+replicas[(r+1)%len(replicas),i])
    return beta*spin*field/len(replicas)+2*coupling*spin*neighbors


def trotter(q,seed):
    rng=np.random.default_rng(seed)
    q=q/max(float(abs(q).max()),1.)
    slices=6
    x=rng.integers(0,2,size=(slices,len(q)))
    best=None
    for t in np.linspace(0,1,60):
        beta=1+30*t
        gamma=2*(.01**t)
        coupling=-.5*log(tanh(beta*gamma/slices))
        for index in rng.permutation(x.size):
            r,i=divmod(index,len(q))
            delta=action_change(q,x,r,i,beta,coupling)
            if delta<=0 or rng.random()<exp(-delta):
                x[r,i]^=1
        for row in x:
            energy=row@q@row
            if best is None or energy<best[0]:
                best=(energy,row.copy())
    return best[1].tolist()


def run(c):
    binary=model(c)
    result=symbolic.run(binary)
    names,q,_,_=symbolic.encode(binary)
    rows=[]
    for seed in binary.seeds:
        start=perf_counter()
        x=dict(zip(names,trotter(q,seed)))
        feasible,cost=symbolic.verify(binary,x)
        optimum=result['metrics']['optimum']
        rows.append(dict(solver='Path integral · CPU',seed=seed,feasible=feasible,cost=cost,
                         seconds=perf_counter()-start,gap=cost-optimum if feasible and optimum is not None else None,
                         selected=', '.join(k for k in symbolic.names(binary) if x[k]) or '∅'))
    costs=[r['cost'] for r in rows if r['feasible']]
    result['tables']['Solver comparison'].append(dict(solver=rows[0]['solver'],trials=len(rows),
        feasible_rate=len(costs)/len(rows),mean_cost=sum(costs)/len(costs) if costs else None,
        cost_sd=float(np.std(costs,ddof=1)) if len(costs)>1 else None,
        mean_s=sum(r['seconds'] for r in rows)/len(rows)))
    result['tables']['Original constraint checks'].extend(rows)
    result['formulation']=binary.model_dump()
    if c.task=='relay':
        result['network']=dict(nodes=[str(i) for i in range(len(c.relay_costs))],
                               edges=[[i,j] for i,row in enumerate(c.relay_costs) for j,v in enumerate(row) if v and i!=j])
    else:
        chosen=next(r for r in result['tables']['Original constraint checks'] if r['solver']=='CP-SAT')
        result['tables']['CP-SAT plan']=[dict(id=f'a{i}',selected=f'a{i}' in chosen['selected'].split(', '),
                                              **v.model_dump()) for i,v in enumerate(c.activities)]
    result['limitations'] += [
        'Minimize negative priority for contacts, cargo and resources. Only contacts enforce nonoverlapping windows. Relay cost uses a single directed unit flow.',
        'Path integral uses six imaginary-time slices and 60 sweeps. It is a quantum-inspired classical heuristic, with no optimality guarantee.',
        'Synthetic discrete planning only. No orbit verification, station slew, trajectories or flight control.']
    return result
