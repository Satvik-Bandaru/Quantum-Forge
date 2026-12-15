"""Short computational courses. Grading always uses the current simulation."""
import numpy as np
from pydantic import Field,model_validator
from .models import StrictModel, MAX_SHOTS
from .machine import MachineRequest,run_machine
from .photons import PhotonRequest,run_photons
from .learning import encode
from .symbolic import Inputs as Binary, PRESETS as PROBLEMS,cp,names,verify

TITLE='Quantum Academy'
DESCRIPTION='Choose a lesson, make a prediction and run the model to grade it. Coding lessons use the assembly editor below.'
LESSONS={
 '01 · Mathematics / Born rule':('A rotation RY(θ) prepares amplitudes cos(θ/2) and sin(θ/2). Measurement squares their magnitudes.',
                            'Predict P(1) after RY(π/3).'),
 '02 · Mechanics / mixed states':('Tracing out one half of a Bell pair leaves I/2. Purity is the trace of the squared reduced density matrix.',
                            'Predict the purity of q0 after H q0 and CX q0,q1.'),
 '03 · Algorithms / oracle':('A phase oracle applies a minus sign for odd overlap with its bit mask. Hadamards turn that phase pattern back into the mask.',
                            'Predict the decimal readout of H on both wires, Z on q0, then H on both. Read q0 first.'),
 '04 · Quantum AI / kernel':('A fidelity kernel squares the inner product of two feature states. Each feature is encoded by an RY rotation.',
                            'Predict the kernel between [0,0] and [π/2,0].'),
 '05 · Optimization / feasibility':('The objective is minimized over feasible bits. Enumerate the possible subsets and discard those exceeding capacity.',
                            'Weights [4,3,2], values [6,4,5], capacity 5. Predict the maximum value.'),
 '06 · Photonics / interference':('For one photon per input the two coincidence paths differ in sign. Their amplitudes are T and −(1−T).',
                            'Predict the exact zero-delay coincidence probability at T = 0.75 for indistinguishable photons.'),
 '07 · Code / Bell state':('Use H for a superposition and CX for controlled inversion. A relative minus sign matters.',
                            'Edit assembly to prepare (|00⟩ + |11⟩)/√2. Aim for unit fidelity.'),
 '08 · Code / amplitude cancellation':('H maps the minus state to one. An intermediate phase operation reverses the sign of the one amplitude.',
                            'Use two H gates on q0 and a phase gate between them to produce |10⟩.')}
PRESETS={k:dict(lesson=k) for k in LESSONS}


class Inputs(StrictModel):
    lesson:str=next(iter(LESSONS))
    prediction:float=Field(default=0,ge=-100,le=100)
    assembly:str=Field(default='H q0',max_length=2000)

    @model_validator(mode='after')
    def valid(self):
        if self.lesson not in LESSONS:
            raise ValueError('Choose a lesson.')
        return self


def run(c):
    i=list(LESSONS).index(c.lesson)
    def machine(program):
        return run_machine(MachineRequest(qubits=2,program=program,shots=min(512,MAX_SHOTS)))
    accepted=True
    if i==0:
        truth=machine('RY pi/3 q0')['probabilities'][2]
    elif i==1:
        truth=machine('H q0\nCX q0,q1')['registers'][0]['purity']
    elif i==2:
        truth=int(np.argmax(machine('H q0\nH q1\nZ q0\nH q0\nH q1')['probabilities']))
    elif i==3:
        a,b=encode(np.array([[0.,0.],[np.pi/2,0.]]))
        truth=float((a@b)**2)
    elif i==4:
        problem=Binary(**PROBLEMS['Knapsack'])
        solution,_=cp(problem,names(problem))
        truth=-verify(problem,solution)[1]
    elif i==5:
        truth=run_photons(PhotonRequest(experiment='hom',transmission=.75))['series'][40]['p_11']
    else:
        result=machine(c.assembly)
        vector=np.array([complex(*z) for z in result['amplitudes']])
        target=np.array([1,0,0,1])/np.sqrt(2) if i==6 else np.array([0,0,1,0])
        truth=float(abs(vector@target)**2)
        if i==7:
            gates=[(g['name'],g['target']) for g in result['compiled_config']['gates']]
            accepted=len(gates)==3 and gates[0]==gates[2]==('H',0) and gates[1] in [('Z',0),('P',0),('RZ',0)]
    target=1 if i>=6 else c.prediction
    passed=accepted and abs(truth-target)<1e-6
    return dict(metrics=dict(grade='Passed' if passed else 'Try again',computed=truth),
                tables={'Assessment':[dict(lesson=c.lesson,reference=truth,prediction_or_goal=target,
                                           structure_passed=accepted,passed=passed)]},
                limitations=['Numerical tolerance is 0.000001. Coding exercises compare ideal state fidelity and any specified gate structure.'])
