import pytest
from backend.dynamic import Inputs, run, PRESETS
from backend.machine import MachineRequest, run_machine


@pytest.mark.parametrize('label,expected,purity,negative',[
    ('Feed-forward',[.5,.5,0,0],.5,0),('Bell density',[.5,0,0,.5],1,.5),
    ('Bernstein–Vazirani 10',[0,0,1,0],1,0)])
def test_density(label,expected,purity,negative):
    r=run(Inputs(**PRESETS[label]))
    assert [x['probability'] for x in r['tables']['Output populations']]==pytest.approx(expected)
    assert r['metrics']['purity']==pytest.approx(purity)
    assert r['metrics']['negativity']==pytest.approx(negative)
    assert r['metrics']['max_compile_error']<1e-10


def test_controlled():
    result=run_machine(MachineRequest(qubits=2,program='X q0\nCRY pi q0,q1\nCY q0,q1'))
    assert result['counts']=={'10':1024}
