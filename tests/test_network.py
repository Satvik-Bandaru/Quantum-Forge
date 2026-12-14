import pytest
from backend.network import Inputs,run,waiting


def test_wait_time():
    assert waiting([.5,.5])==pytest.approx(8/3)
    assert waiting([1,.25])==pytest.approx(4)


@pytest.mark.parametrize('p',[0,1])
def test_network_extremes(p):
    c=Inputs(links=[dict(a=2,b=0,km=0,depolarization=p)],path=[0,2])
    r=run(c)
    assert r['metrics']['teleportation_fidelity']==1-p/2
    assert r['metrics']['pair_fidelity']==1-.75*p
    assert r['tables']['Distribution rates'][0]['repeater_pairs_s']==c.clock_hz
    if not p:
        assert r['tables']['Superdense decoding'][1]['received']==c.shots
        assert all(not row['errors'] for row in r['tables']['Key sifting'])
    with pytest.raises(ValueError):
        Inputs(path=[0,7])
