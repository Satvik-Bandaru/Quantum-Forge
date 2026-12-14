import pytest
from backend.business import Inputs,PRESETS,model
from backend.symbolic import cp,names,verify


@pytest.mark.parametrize('preset,answer',list(zip(PRESETS,[6,6,4,7,-9,6,5])))
def test_cost(preset,answer):
    m=model(Inputs(**PRESETS[preset]))
    solution,proven=cp(m,names(m))
    assert proven and verify(m,solution)==(True,answer)


def test_bad_quantity():
    with pytest.raises(ValueError):
        Inputs(problem='allocation',costs=[[1,2]],quantity=[1])
