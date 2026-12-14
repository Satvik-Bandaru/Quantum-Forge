"""Dynamic circuits as classical branches of unnormalized density operators."""
import re
import numpy as np
from pydantic import Field, model_validator
from .machine import compile_program
from .models import StrictModel, MAX_QUBITS
from .quantum import circuit_from_config

TITLE='Dynamic circuits'
DESCRIPTION=('Enter one assembly instruction per line. READ q0 stores the latest bit, IF1 X q1 uses it, '
             'and RESET q0 discards and prepares a qubit. Inspect q0 versus the remaining register.')
PRESETS={'Feed-forward':{},'Bell density':{'program':'H q0\nCX q0,q1'},
         'Bernstein–Vazirani 10':{'program':'H q0\nH q1\nZ q0\nH q0\nH q1'},
         'SWAP test · orthogonal inputs':dict(qubits=3,program='X q1\nH q0\nCX q2,q1\nCCX q0,q1,q2\nCX q2,q1\nH q0')} if MAX_QUBITS>=3 else {'Feed-forward':{}}


def parse(c):
    seen=False
    ops=[]
    for text in c.program.strip().splitlines():
        line=text.strip()
        if not line:
            continue
        m=re.fullmatch(r'(READ|RESET) q([0-9])',line)
        if m:
            if int(m[2])>=c.qubits:
                raise ValueError('Missing wire.')
            seen |= m[1]=='READ'
            ops.append((m[1],int(m[2])))
        else:
            condition=line.startswith('IF1 ')
            if condition and not seen:
                raise ValueError('READ a bit before feedback.')
            cfg,_=compile_program(line.removeprefix('IF1 '),c.qubits)
            if len(cfg.gates)!=1 or ';' in line:
                raise ValueError('Enter one unitary per line. Use READ for measurement.')
            ops.append(('IF1' if condition else 'gate',cfg))
        if len(ops)>48:
            raise ValueError('Limit to 48 instructions.')
    if not ops:
        raise ValueError('Add an instruction.')
    return ops


class Inputs(StrictModel):
    qubits:int=Field(default=2,ge=2,le=min(4,MAX_QUBITS))
    program:str=Field(default='H q0\nREAD q0\nIF1 X q1\nRESET q0',max_length=2000)

    @model_validator(mode='after')
    def check(self):
        parse(self)
        return self


def simulate(c,optimized):
    from qiskit import QuantumCircuit, transpile
    from qiskit.quantum_info import Operator
    d=2**c.qubits
    branches=np.zeros((2,d,d),complex)
    branches[0,0,0]=1
    circuit=QuantumCircuit(c.qubits)
    depth=count=0
    for op,arg in parse(c)+[('end',None)]:
        if op=='gate':
            circuit.compose(circuit_from_config(arg),inplace=True)
            continue
        if circuit.size():
            if optimized:
                circuit=transpile(circuit,basis_gates=['rz','sx','x','cx'],optimization_level=2,seed_transpiler=1)
            u=Operator(circuit).data
            branches=u@branches@u.conj().T
            depth+=circuit.depth()
            count+=circuit.size()
            circuit=QuantumCircuit(c.qubits)
        if op=='end':
            break
        count+=1
        depth+=1
        if op=='IF1':
            u=Operator(circuit_from_config(arg)).data
            branches[1]=u@branches[1]@u.conj().T
        else:
            zero=np.where((np.arange(d)&(1<<arg))==0)[0]
            one=zero+(1<<arg)
            old=branches
            branches=np.zeros_like(old)
            for i,src in enumerate([zero,one]):
                if op=='READ':
                    branches[i][np.ix_(src,src)]=old.sum(0)[np.ix_(src,src)]
                else:
                    for j in range(2):
                        branches[j][np.ix_(zero,zero)]+=old[j][np.ix_(src,src)]
    rev=[int(f'{i:0{c.qubits}b}'[::-1],2) for i in range(d)]
    return branches.sum(0)[np.ix_(rev,rev)],dict(path='Optimized blocks' if optimized else 'Original',
        depth=depth,operations=count,last_bit_one=float(branches[1].trace().real))


def run(c):
    rho,a=simulate(c,False)
    native,b=simulate(c,True)
    partial=rho.reshape(2,len(rho)//2,2,-1).transpose(2,1,0,3).reshape(rho.shape)
    labels=[f'{i:0{c.qubits}b}' for i in range(len(rho))]
    # The simulator assumes an all-to-all coupling graph.
    return dict(network=dict(nodes=[f'q{i}' for i in range(c.qubits)],
                             edges=[[i,j] for i in range(c.qubits) for j in range(i)]),
                metrics=dict(purity=float(np.trace(rho@rho).real),
                negativity=float(max(0,-np.minimum(np.linalg.eigvalsh(partial),0).sum())),
                max_compile_error=float(np.max(abs(rho-native)))),
                tables={'Execution paths':[a,b],
                'Output populations':[dict(state=s,probability=float(rho[i,i].real)) for i,s in enumerate(labels)],
                'Density matrix · q0 first':[{'ket':s,**{t:f'{v:.3g}' for t,v in zip(labels,row)}}
                                             for s,row in zip(labels,rho)]},
                density=np.stack([rho.real,rho.imag],-1).tolist(),
                limitations=['All-to-all graph. Ideal CPU ensemble with one classical bit. Negativity tests the q0 partition.',
                             'Depth sums unitary blocks and treats feedback, reset and read as one operation each. No device timing.'])
