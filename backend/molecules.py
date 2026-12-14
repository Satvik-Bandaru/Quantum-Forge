"""Born–Oppenheimer diatomics in the minimal STO-3G hydrogen/helium 1s basis."""
from typing import Literal
import itertools
import numpy as np
from scipy.special import erf
from scipy.optimize import minimize
from pydantic import Field,model_validator
from .models import StrictModel

TITLE='Molecular chemistry'
DESCRIPTION=('Scan internuclear distance in ångströms. Compare noiseless variational energies '
             'with full diagonalization in the same minimal basis. Total energies include nuclear repulsion.')
PRESETS={'Hydrogen':{},'Hydrogen molecular ion':{'molecule':'H2+'},'Helium hydride ion':{'molecule':'HeH+'}}


class Inputs(StrictModel):
    molecule:Literal['H2','H2+','HeH+']='H2'
    start_angstrom:float=Field(default=.4,ge=.2,le=4)
    end_angstrom:float=Field(default=2,ge=.21,le=5)
    points:int=Field(default=17,ge=3,le=41)

    @model_validator(mode='after')
    def ascending(self):
        if self.end_angstrom<=self.start_angstrom:
            raise ValueError('Use increasing distances.')
        return self


def boys(t):
    r=np.sqrt(np.maximum(t,1e-20))
    return np.sqrt(np.pi)*erf(r)/(2*r)


def hamiltonian(species,distance):
    # Normalized primitive s Gaussians, contracted with STO-3G coefficients.
    he=species=='HeH+'
    hydrogen=[3.42525091,.62391373,.16885540]
    radius=distance/.529177210903
    charges=[2 if he else 1,1]
    centers=[0.,radius]
    z=np.repeat(centers,3)
    alpha=np.array(([6.36242139,1.158923,.31364979] if he else hydrogen)+hydrogen)
    d=np.tile([.15432897,.53532814,.44463454],2)*(2*alpha/np.pi)**.75
    p=alpha[:,None]+alpha
    mu=alpha[:,None]*alpha/p
    delta=(z[:,None]-z)**2
    center=((alpha*z)[:,None]+alpha*z)/p
    k=np.outer(d,d)*np.exp(-mu*delta)
    overlap=k*(np.pi/p)**1.5
    core=mu*(3-2*mu*delta)*overlap
    for charge,pos in zip(charges,centers):
        core-=charge*k*2*np.pi/p*boys(p*(center-pos)**2)
    q=p[:,:,None,None]
    eri=(2*np.pi**2.5*k[:,:,None,None]*k/(p*q*np.sqrt(p+q))*
         boys(p*q/(p+q)*(center[:,:,None,None]-center)**2))
    # Symmetric orthogonalization of the contracted basis.
    b=np.repeat(np.eye(2),3,axis=0)
    vals,vecs=np.linalg.eigh(b.T@overlap@b)
    basis=b@(vecs/np.sqrt(vals))@vecs.T
    h=basis.T@core@basis
    if species=='H2+':
        electronic=h
    else:
        g=np.einsum('abcd,ai,bj,ck,dl->ijkl',eri,basis,basis,basis,basis,optimize=True)
        # Spatial product |i,j> for electron 1 and 2. Singlet spin requires symmetric space.
        product=np.kron(h,np.eye(2))+np.kron(np.eye(2),h)+g.transpose(0,2,1,3).reshape(4,4)
        projection=np.array([[1,0,0],[0,2**-.5,0],[0,2**-.5,0],[0,0,1]])
        electronic=projection.T@product@projection
    return electronic+np.eye(len(electronic))*charges[0]/radius


def vqe(h):
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    def cost(params):
        circuit=QuantumCircuit(1 if len(h)==2 else 2)
        circuit.ry(params[0],0)
        if len(h)==3:
            circuit.cry(params[1],0,1)
            # Physical order of the symmetric subspace is 00, 01, 11.
            state=Statevector.from_instruction(circuit).data[[0,1,3]]
        else:
            state=Statevector.from_instruction(circuit).data
        return float(np.vdot(state,h@state).real)
    result=minimize(cost,[1.5]*(len(h)-1),method='BFGS',tol=1e-8,options={'maxiter':60})
    return result.fun,result.x.tolist(),result.nfev


def run(c):
    rows=[]
    evidence=[]
    for r in np.linspace(c.start_angstrom,c.end_angstrom,c.points):
        h=hamiltonian(c.molecule,r)
        exact=float(np.linalg.eigvalsh(h)[0])
        energy,angles,calls=vqe(h)
        rows.append(dict(distance_A=float(r),VQE_Ha=energy,exact_Ha=exact,error_mHa=1000*(energy-exact)))
        evidence.append(dict(H_hartree=h.tolist(),angles_rad=angles,calls=calls))
    best=min(rows,key=lambda r:r['VQE_Ha'])
    return dict(metrics=dict(grid_min_Ha=best['VQE_Ha'],grid_bond_A=best['distance_A'],
                max_abs_error_mHa=max(abs(r['error_mHa']) for r in rows)),
                tables={'Bond scan':rows},hamiltonians=evidence,
                plots=[dict(table='Bond scan',x='distance_A',label='Total energy · Hartree',lines=['VQE_Ha','exact_Ha'])],
                limitations=['STO-3G 1s only, fixed nuclei, nonrelativistic. Two-electron wavefunctions restricted to singlets.',
                'Qiskit RY and controlled RY expectations are exact. Optimization error excludes basis and physical model errors.',
                'The lowest sampled point is a grid estimate. No experimental accuracy or bulk-material prediction is implied.'])
