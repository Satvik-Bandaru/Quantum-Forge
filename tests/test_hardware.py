import pytest
from backend.hardware import Inputs, qutrit, run, PRESETS, compile_profiles


def test_qutrit_dark():
    c=Inputs(pulses=[dict(duration_us=1,drive_mhz=0)])
    assert qutrit(c)[0]['p0']==pytest.approx(1)
    on=qutrit(Inputs())[0]
    assert on['p1']>.99
    assert on['p0']+on['p1']+on['p2']==pytest.approx(1)


def test_ideal_ghz_profiles():
    assert all(r['aligned_fraction']==1 for r in compile_profiles(Inputs(cx_errors=[0,0]))[0])


@pytest.mark.parametrize('label',PRESETS)
def test_presets(label):
    r=run(Inputs(**PRESETS[label]))
    assert len(r['connected']['series'])>=2
