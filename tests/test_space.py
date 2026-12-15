import numpy as np
import pytest

from backend.space import Inputs, model, conflict, action_change, run, trotter
from backend.symbolic import cp, names, verify


@pytest.mark.parametrize('task,budget,expected',[('contacts',3,-14),('resources',2,-11),('cargo',3,-14),('relay',3,7)])
def test_plan(task,budget,expected):
    problem=model(Inputs(task=task,budget=budget))
    solution,proven=cp(problem,names(problem))
    assert proven and verify(problem,solution)==(True,expected)


def test_windows_and_independent_schedule():
    a,b,c,d=Inputs().activities
    assert conflict(a,b) and conflict(a,c)
    assert not conflict(b,c) and not conflict(b,d)
    result=run(Inputs())
    assert [r['id'] for r in result['tables']['CP-SAT plan'] if r['selected']]==['a1','a2','a3']
    assert len(result['tables']['Original constraint checks'])==8


def test_action_by_full_energy_difference():
    rng=np.random.default_rng(9)
    q=np.triu(rng.normal(size=(4,4)))
    x=rng.integers(0,2,(6,4))
    def action(z):
        s=1-2*z
        return 3*sum(row@q@row for row in z)/6-.7*(s*np.roll(s,1,axis=0)).sum()
    for r,i in np.ndindex(x.shape):
        y=x.copy()
        y[r,i]^=1
        assert action_change(q,x,r,i,3,.7)==pytest.approx(action(y)-action(x))
    assert trotter(q,3)==trotter(q,3)
