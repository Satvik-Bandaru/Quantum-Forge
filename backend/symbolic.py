"""Named binary polynomials with integer linear constraints."""
from collections import defaultdict
import itertools
import math
import statistics
from time import perf_counter
from types import SimpleNamespace
from typing import Annotated, Literal
import numpy as np
from pydantic import Field, model_validator
from .models import StrictModel, MAX_QUBITS, MAX_SHOTS
from .qubo import qubo_to_ising, _qaoa, _annealing

TITLE = 'Constrained optimization'
DESCRIPTION = ('Minimize integer costs on named bits. Use a*b for a pair. Each constraint takes '
               'a map of integer terms, a relation (=, <= or >=) and an integer rhs. '
               'The solver checks original constraints after decoding each sample.')
Name = Annotated[str, Field(pattern='^[a-zA-Z][a-zA-Z0-9_]{0,23}$')]
Int = Annotated[int, Field(strict=True, ge=-10000, le=10000)]


class Constraint(StrictModel):
    terms: dict[Name, Int] = Field(min_length=1, max_length=32)
    relation: Literal['=', '<=', '>='] = '='
    rhs: Int


class Inputs(StrictModel):
    objective: dict[str, Int] = Field(min_length=1,max_length=300)
    constraints: list[Constraint] = Field(max_length=48)
    seeds: list[Annotated[int, Field(ge=0,lt=2**31,strict=True)]] = Field(
        default=[7,19,31],min_length=1,max_length=8)
    shots: int = Field(default=min(256, MAX_SHOTS),ge=128,le=min(2048, MAX_SHOTS))
    iterations: int = Field(default=12,ge=4,le=50)

    @model_validator(mode='after')
    def valid(self):
        import re
        if any(not re.fullmatch(r'[a-zA-Z]\w{0,23}(\*[a-zA-Z]\w{0,23})?',s,re.ASCII)
               for s in self.objective):
            raise ValueError('Use a variable name or product like x*y.')
        if len(set(self.seeds))!=len(self.seeds):
            raise ValueError('Choose distinct seeds.')
        if len(names(self))>32 or len(encode(self)[0])>64:
            raise ValueError('Limit to 32 decisions and 64 total bits with slack.')
        return self


def names(c):
    return sorted({v for term in c.objective for v in term.split('*')} |
                  {v for row in c.constraints for v in row.terms})


def encode(c):
    variables = names(c)
    penalty = 1 + sum(map(abs,c.objective.values()))
    terms = defaultdict(int)
    offset = 0
    for key,value in c.objective.items():
        pair = [variables.index(x) for x in key.split('*')]
        terms[min(pair),max(pair)] += value
    for row in c.constraints:
        coeff = {variables.index(x):v for x,v in row.terms.items()}
        if row.relation!='=':
            sign = 1 if row.relation=='<=' else -1
            upper = sign*row.rhs - sum(min(0, sign*v) for v in coeff.values())
            for j in range(max(0,upper).bit_length()):
                coeff[len(variables)] = sign*(1<<j)
                variables.append('$'+str(len(variables)))
        offset += penalty*row.rhs**2
        for i,a in coeff.items():
            terms[i,i] += penalty*(a*a-2*a*row.rhs)
            for j,b in coeff.items():
                if j>i:
                    terms[i,j] += 2*penalty*a*b
    q = np.zeros((len(variables),)*2)
    for key,val in terms.items():
        q[key] = val
    return variables,q,offset,penalty


def verify(c,x):
    ok = True
    for row in c.constraints:
        lhs = sum(v*x[k] for k,v in row.terms.items())
        ok &= {'=':lhs==row.rhs,'<=':lhs<=row.rhs,'>=':lhs>=row.rhs}[row.relation]
    cost = sum(v*math.prod(x[k] for k in keys.split('*')) for keys,v in c.objective.items())
    return bool(ok),int(cost)


def cp(c,variables):
    from ortools.sat.python import cp_model
    model = cp_model.CpModel()
    x = {v:model.new_bool_var(v) for v in variables}
    cost = []
    for key,value in c.objective.items():
        if '*' in key:
            z = model.new_bool_var(key)
            model.add_multiplication_equality(z,[x[v] for v in key.split('*')])
        else:
            z = x[key]
        cost.append(value*z)
    model.minimize(sum(cost))
    for row in c.constraints:
        lhs = sum(v*x[k] for k,v in row.terms.items())
        model.add({'=':lhs==row.rhs,'<=':lhs<=row.rhs,'>=':lhs>=row.rhs}[row.relation])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 2
    status = solver.solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        raise ValueError('CP-SAT found no feasible solution within budget. '+solver.status_name(status))
    return {k:solver.value(v) for k,v in x.items()},status==cp_model.OPTIMAL


def run(c):
    variables,q,offset,penalty = encode(c)
    decisions = names(c)
    n = len(variables)
    t = perf_counter()
    reference,proven = cp(c,decisions)
    elapsed = perf_counter()-t
    ok,cost = verify(c,reference)
    if not ok:
        raise ValueError('CP-SAT result violates original constraints.')
    optimum = cost if proven else None
    rows = []

    def add(label,seed,x,seconds):
        feasible,value = verify(c,x)
        rows.append(dict(solver=label, seed=seed, feasible=feasible, cost=value,
                         gap=value-optimum if feasible and optimum is not None else None,
                         seconds=seconds, selected=', '.join(k for k in decisions if x[k]) or '∅'))

    if len(decisions)<=14:
        t=perf_counter()
        candidates = (dict(zip(decisions,b)) for b in itertools.product([0,1],repeat=len(decisions)))
        _,optimum,_,best = min((not feasible,value,i,x) for i,x in enumerate(candidates)
                               for feasible,value in [verify(c,x)])
        if proven and cost!=optimum:
            raise ArithmeticError('Independent optima disagree.')
        add('Enumeration',None,best,perf_counter()-t)
    add('CP-SAT',None,reference,elapsed)
    problem = dict(n=n,matrix=q,offset=offset)
    if n<=min(10,MAX_QUBITS):
        states = np.array(list(itertools.product([0,1],repeat=n)))
        problem['energy'] = np.sum((states@q)*states,axis=1)+offset
    for seed in c.seeds:
        config = SimpleNamespace(seed=seed,shots=c.shots,offset=offset,matrix=q.tolist(),
                                 layers=1,iterations=c.iterations)
        for name,solver in [('Annealing',_annealing),('QAOA · CPU',_qaoa)]:
            if solver is _qaoa and 'energy' not in problem:
                continue
            t=perf_counter()
            sample=solver(config,problem)
            add(name,seed,dict(zip(variables,sample['solution'])),perf_counter()-t)
    summary=[]
    for name in dict.fromkeys(r['solver'] for r in rows):
        group=[r for r in rows if r['solver']==name]
        costs=[r['cost'] for r in group if r['feasible']]
        summary.append(dict(solver=name,trials=len(group),feasible_rate=len(costs)/len(group),
                            mean_cost=statistics.mean(costs) if costs else None,
                            cost_sd=statistics.stdev(costs) if len(costs)>1 else None,
                            mean_s=statistics.mean(r['seconds'] for r in group)))
    return dict(metrics=dict(optimum=optimum,penalty=penalty,encoded_bits=n),
                tables={'Solver comparison':summary,'Original constraint checks':rows},
                variables=variables,qubo=q.tolist(),offset=offset,ising=qubo_to_ising(q,offset),
                limitations=['Penalty exceeds the total absolute objective coefficients. Integer violations cost at least one penalty.',
                             'Enumeration through 14 decisions. Simulated QAOA through 10 encoded bits or the configured qubit cap.',
                             'Cost SD uses feasible best samples. Gap requires a proven optimum. Times include solver setup. No hardware or speedup claim.'])


def exactly(keys):
    return dict(terms=dict.fromkeys(keys,1),rhs=1)


PAIR = [exactly(s) for s in ['ab','cd','ac','bd']]
PRESETS = {
    'Assignment':dict(objective=dict(a=3,b=1,c=2,d=4),constraints=PAIR),
    'Scheduling · jobs A and B in early or late slots':dict(
        objective=dict(a=0,b=2,c=0,d=5),constraints=PAIR),
    'Knapsack':dict(objective=dict(a=-6,b=-4,c=-5),constraints=[
        dict(terms=dict(a=4,b=3,c=2),relation='<=',rhs=5)]),
    'Route · depot and two stops in position order':dict(
        objective={'a':1,'b':3,'c':2,'d':4,'a*d':2,'b*c':4},constraints=PAIR),
}
