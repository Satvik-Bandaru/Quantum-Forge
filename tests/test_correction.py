import pytest
from backend.correction import CODES, decode, run, Inputs


@pytest.mark.parametrize('code',CODES)
def test_check_operators(code):
    ops=CODES[code]
    for i,a in enumerate(ops):
        for j,b in enumerate(ops[:i]):
            parity=sum(x!=y and 'I' not in (x,y) for x,y in zip(a,b))%2
            assert parity==int(j==len(ops)-2)
    noise='X' if code.startswith('Bit') else 'Z' if code.startswith('Phase') else 'XYZ'
    rate,rows=decode(ops,noise,1e-5)
    assert sum(r['probability'] for r in rows)==pytest.approx(1)
    assert rate<=len(ops[0])**2*1e-10
    if noise!='XYZ':
        assert decode(ops,noise,.2)[0]==pytest.approx(.104)


def test_density_crosscheck():
    m=run(Inputs())['metrics']
    assert m['density_reference']==pytest.approx(m['repetition_exact'])
    # All 15 nonidentity stabilizers have weight four. Their products
    # with correctable single-site Paulis have weights three, four or five.
    a,b=.9,.1/3
    success=a**5+15*b*a**4+60*b**3*a**2+135*b**4*a+45*b**5
    assert decode(CODES['Perfect 5'],'XYZ',.1)[0]==pytest.approx(1-success,abs=1e-12)
