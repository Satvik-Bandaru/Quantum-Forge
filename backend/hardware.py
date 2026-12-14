"""Connected instrument model plus independent qutrit and compiler experiments."""
from typing import Annotated
import numpy as np
from pydantic import Field
from scipy.linalg import expm
from .connected import ConnectedRequest,run_connected
from .models import StrictModel,MAX_SHOTS,MAX_QUBITS

TITLE='Hardware engineering'
DESCRIPTION=('Simulated calibration and dynamics. The connected two-level experiment, editable three-level '
             'pulse train and native compilation benchmark are independent device models.')
PRESETS={name:{'sequence':key,'sweep_stop':stop} for name,key,stop in [
    ('Ramsey','ramsey',5),('Spin echo','echo',10),('T1 decay','t1',100),('Dephasing','dephasing',50),
    ('Driven Rabi','rabi',1),('Amplitude calibration','amplitude_calibration',2),
    ('Readout calibration','readout_calibration',1),('Spectrum','frequency_sweep',10)]}


class Pulse(StrictModel):
    duration_us:float=Field(ge=.00001,le=100)
    drive_mhz:float=Field(ge=0,le=100)
    phase_rad:float=Field(default=0,ge=-10,le=10)


class Inputs(ConnectedRequest):
    shots:int=Field(default=min(1024,MAX_SHOTS),ge=128,le=min(8192,MAX_SHOTS))
    pulses:list[Pulse]=Field(default_factory=lambda:[Pulse(duration_us=.1,drive_mhz=5)],
                             min_length=1,max_length=32,description='Separate resonant qutrit experiment.')
    anharmonicity_mhz:float=Field(default=-200,ge=-500,le=0)
    cx_errors:list[Annotated[float,Field(ge=0,le=.3)]]=Field(default=[.005,.02],min_length=2,max_length=2,
                                                            description='Line and fully connected depolarization.')


def qutrit(c):
    a=np.diag([1.,np.sqrt(2)],1)
    psi=np.array([1,0,0],complex)
    rows=[]
    elapsed=0
    for p in c.pulses:
        v=a*np.exp(-1j*p.phase_rad)
        h=np.diag([0,0,c.anharmonicity_mhz])+p.drive_mhz/2*(v+v.conj().T)
        psi=expm(-2j*np.pi*h*p.duration_us)@psi
        elapsed+=p.duration_us
        rows.append(dict(time_us=elapsed,**{f'p{i}':float(abs(z)**2) for i,z in enumerate(psi)}))
    return rows


def compile_profiles(c):
    from qiskit import QuantumCircuit,transpile
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel,depolarizing_error
    n=min(4,MAX_QUBITS)
    circuit=QuantumCircuit(n)
    circuit.h(0)
    for i in range(1,n):
        circuit.cx(0,i)
    circuit.measure_all()
    rows=[]
    for line,err in zip([True,False],c.cx_errors):
        edges=[[i,j] for i in range(n) for j in range(n) if i!=j and (not line or abs(i-j)==1)]
        compiled=transpile(circuit,coupling_map=edges,basis_gates=['rz','sx','x','cx'],
                           optimization_level=2,seed_transpiler=c.seed)
        model=NoiseModel()
        if err:
            model.add_all_qubit_quantum_error(depolarizing_error(err,2),['cx'])
        counts=AerSimulator(noise_model=model,max_parallel_threads=1,max_memory_mb=256).run(
            compiled,shots=c.shots,seed_simulator=c.seed).result().get_counts()
        aligned=sum(counts.get(bit*n,0) for bit in '01')/c.shots
        rows.append(dict(profile='Line' if line else 'All pairs',cx_noise=err,depth=compiled.depth(),
                         cx=compiled.count_ops().get('cx',0),aligned_fraction=aligned))
    return rows,dict(nodes=[f'q{i}' for i in range(n)],edges=[[i,i+1] for i in range(n-1)])


def run(c):
    result=run_connected(ConnectedRequest(**c.model_dump(include=set(ConnectedRequest.model_fields))))
    bench,network=compile_profiles(c)
    axes=result['axes']
    key=axes['x_label']+' '+axes['x_unit']
    trace=[{key:r['x'],**{k:r[k] for k in ('probability','measured_probability','confidence_low','confidence_high')}}
           for r in result['series']]
    tables={'Simulated '+c.sequence:trace,'Qutrit after each pulse':qutrit(c),'GHZ compiler profiles':bench}
    for k in ['calibration','amplitude_calibration']:
        if k in result:
            tables['Simulated calibration']=[dict(quantity=a,estimate=b) for a,b in result[k].items()
                                             if type(b) in (int,float,str)]
    return dict(metrics={r['label']+' '+r['unit']:r['value'] for r in result['metrics']},
        tables=tables,network=network,connected=result,plots=[dict(table='Simulated '+c.sequence,x=key,
        label='Excited population',lines=['probability','measured_probability'])],
        limitations=['Line graph shows the first GHZ device. Only CX gates have noise. Aligned counts alone cannot certify entanglement.',
                     'Qutrit uses a truncated harmonic ladder with anharmonic shift and no damping. All calibrations are simulated.']+result['limitations'])
