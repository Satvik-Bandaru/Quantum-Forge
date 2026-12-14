import pytest
from backend.fock import run,Inputs,PRESETS
from backend.photons import run_photons,PhotonRequest


@pytest.mark.parametrize('t',[.2,.5,.8])
@pytest.mark.parametrize('o',[0,.6,1])
def test_hom(t,o):
    result=run(Inputs(program=f'BS 0 1 {t}',overlap=o))
    pair=next(r for r in result['tables']['Before loss'] if r['state']==(1,1))
    ref=run_photons(PhotonRequest(experiment='hom',transmission=t,contrast=o))
    assert pair['mixture']==pytest.approx(ref['series'][40]['p_11'])
    if t==.5:
        assert result['metrics']['pure_mode_entropy_bits']==pytest.approx(1)


@pytest.mark.parametrize('preset',PRESETS)
def test_loss(preset):
    c=Inputs(**{**PRESETS[preset],'efficiency':.4,'detector':'threshold'})
    r=run(c)
    assert r['metrics']['no_click']==pytest.approx((1-.4*c.transmission)**sum(c.occupation))
    assert sum(x['count'] for x in r['tables']['Detection events'])==c.shots
