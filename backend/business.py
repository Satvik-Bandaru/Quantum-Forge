"""Small integer-cost operations models, independent of external projects."""
from typing import Literal
from pydantic import Field, model_validator
from .models import StrictModel, MAX_SHOTS
from . import symbolic

TITLE='Supply chain'
DESCRIPTION=('Edit the cost matrix or import a JSON scenario. Dispatch assigns unit orders to sources. '
             'For scheduling, columns are time slots. Routes start and end at depot 0. '
             'Costs use a common integer unit, such as cents.')
PRESETS={
    'Transport · orders by source':{},
    'Warehouse · picks by shift':dict(problem='warehouse',costs=[[1,4],[2,7]],capacity=[1,1]),
    'Production · jobs by slot':dict(problem='production',costs=[[2,4],[3,2]],capacity=[1,1]),
    'Inventory · fixed lots covering demand':dict(problem='inventory',costs=[[5,3,4]],quantity=[4,2,3],budget=5),
    'Resource allocation · negative benefits':dict(problem='allocation',costs=[[-7,-4,-5]],quantity=[4,3,2],budget=5),
    'Vehicle routing · depot and two deliveries':dict(problem='route',costs=[[0,3,5],[4,0,1],[2,4,0]]),
    'Network · least cost path from first to last':dict(problem='network',costs=[[0,2,8],[0,0,3],[0,0,0]])}


class Inputs(StrictModel):
    problem:Literal['transport','warehouse','production','inventory','allocation','route','network']='transport'
    costs:list[list[symbolic.Int]]=Field(default=[[3,6],[5,2],[1,3]],min_length=1,max_length=8)
    capacity:list[symbolic.Int]=Field(default=[2,1],max_length=8,description='Per source or time slot.')
    quantity:list[symbolic.Int]=Field(default=[],max_length=32,description='Per inventory lot or resource choice.')
    budget:int=Field(default=5,ge=0,le=10000,description='Minimum inventory or maximum resource consumption.')
    seed:int=Field(default=42,ge=0,lt=2**31-2)

    @model_validator(mode='after')
    def validate_data(self):
        if not self.costs[0] or len(set(map(len,self.costs)))!=1 or len(self.costs[0])>32:
            raise ValueError('Use a rectangular cost matrix with 1–32 columns.')
        model(self)
        return self


def model(c):
    q={}
    cons=[]
    a=c.costs
    n,m=len(a),len(a[0])
    def x(i,j):
        return f'x{i}_{j}'
    if c.problem in ('transport','production','warehouse'):
        if len(c.capacity)!=m or min(c.capacity)<0:
            raise ValueError('One nonnegative capacity per column required.')
        for i in range(n):
            cons.append(symbolic.exactly([x(i,j) for j in range(m)]))
            for j in range(m):
                q[x(i,j)]=a[i][j]
        for j,v in enumerate(c.capacity):
            if v<n:
                cons.append(dict(terms={x(i,j):1 for i in range(n)},relation='<=',rhs=v))
    elif c.problem in ('inventory','allocation'):
        if n!=1 or len(c.quantity)!=m or min(c.quantity)<1:
            raise ValueError('Use one cost row and one positive quantity per decision.')
        q={f'lot{i}':cost for i,cost in enumerate(a[0])}
        cons=[dict(terms=dict(zip(q,c.quantity)),relation='>=' if c.problem=='inventory' else '<=',rhs=c.budget)]
    else:
        if m!=n or n<2 or min(map(min,a))<0:
            raise ValueError('Use a square nonnegative matrix of at least two nodes.')
        if c.problem=='network':
            for i in range(n):
                terms={}
                for j in range(n):
                    if i!=j and a[i][j]:
                        q[x(i,j)]=a[i][j]
                        terms[x(i,j)]=1
                    if i!=j and a[j][i]:
                        terms[x(j,i)]=-1
                if terms or i in [0,n-1]:
                    cons.append(dict(terms=terms,rhs=int(i==0)-int(i==n-1)))
        else:
            for i in range(1,n):
                cons.extend([symbolic.exactly([x(i,j) for j in range(1,n)]),
                             symbolic.exactly([x(j,i) for j in range(1,n)])])
                q[x(i,1)]=a[0][i]
                q[x(i,n-1)]=q.get(x(i,n-1),0)+a[i][0]
                for j in range(1,n):
                    if j!=i:
                        for t in range(1,n-1):
                            q[x(i,t)+'*'+x(j,t+1)]=a[i][j]
    return symbolic.Inputs(objective=q,constraints=cons,seeds=[c.seed,c.seed+1],shots=min(MAX_SHOTS,256))


def run(c):
    instance=model(c)
    result=symbolic.run(instance)
    result['formulation']=instance.model_dump()
    result['limitations'].append('Unit orders, single-slot jobs or one vehicle. Network zeros mean no arc. No live planning connection.')
    result['limitations'].append('xI_J selects row I and column J. Routes use stop I at position J starting from 1. Lot indices start at 0.')
    return result
