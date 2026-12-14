import numpy as np
import pytest
from backend.molecules import hamiltonian,vqe


def test_hydrogen_reference():
    h=hamiltonian('H2',.7414)
    assert np.linalg.eigvalsh(h)[0]==pytest.approx(-1.13727,abs=3e-5)
    assert np.linalg.eigvalsh(hamiltonian('H2+',2*.529177210903))[0]==pytest.approx(-.5827,abs=.0002)


@pytest.mark.parametrize('m',['H2','H2+','HeH+'])
@pytest.mark.parametrize('r',[.35,.74,2.4])
def test_variational(m,r):
    h=hamiltonian(m,r)
    assert np.allclose(h,h.T)
    assert vqe(h)[0]==pytest.approx(np.linalg.eigvalsh(h)[0],abs=1e-7)
