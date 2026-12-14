import math
import numpy as np
import pytest
from backend.learning import Inputs, encode, readout, run


def test_rotation_gradient_and_kernel():
    a=np.array([[.4,-.8],[.2,.7]])
    state=encode(a)
    assert (state[0]@state[1])**2==pytest.approx(math.cos(.1)**2*math.cos(.75)**2)
    theta=np.array([.2,.35])
    shift=np.array([np.pi/2,0])
    derivative=(readout(state,theta+shift)-readout(state,theta-shift))/2
    assert np.allclose(derivative,-np.sin(a[:,0]+.2)*np.cos(a[:,1]+.35))


def test_repeated_split():
    c=Inputs(rows=[[i,i%2] for i in range(40)],epochs=3)
    a,b=run(c),run(c)
    assert sorted(sum(a['split'],[]))==list(range(40))
    assert a['parameters']==b['parameters']
    assert len(a['tables']['Held-out test'])==7
    with pytest.raises(ValueError):
        Inputs(rows=[[1,1]]*10)
