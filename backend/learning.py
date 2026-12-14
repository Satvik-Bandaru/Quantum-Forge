"""Small binary classifiers, with explicit parameter-shift gradients."""
import math
from time import perf_counter
import numpy as np
from pydantic import Field, model_validator
from scipy.special import expit
from .models import StrictModel, MAX_QUBITS

TITLE = 'Quantum machine learning'
DESCRIPTION = ('Import JSON with rows of numeric features followed by a binary target. '
               'Compare four classifiers on one stratified split. Noise scales the final quantum expectation.')
PRESETS = {'XOR clusters':{}, 'Wider feature map':{'qubits':min(4,MAX_QUBITS),'noise':.2}}


class Inputs(StrictModel):
    rows: list[list[float]] = Field(default=[],max_length=240,description='Leave [] for generated XOR data.')
    qubits: int = Field(default=2,ge=2,le=min(6,MAX_QUBITS))
    epochs: int = Field(default=30,ge=2,le=100)
    noise: float = Field(default=.08,ge=0,le=1)
    seed: int = Field(default=42,ge=0,lt=2**31)

    @model_validator(mode='after')
    def data(self):
        if self.rows:
            if len(set(map(len,self.rows)))!=1 or not 2<=len(self.rows[0])<=13:
                raise ValueError('Use rectangular rows with 1–12 features and one label.')
            if any(abs(v)>1e6 for row in self.rows for v in row):
                raise ValueError('Rescale features to ±1e6 or smaller.')
            labels=[r[-1] for r in self.rows]
            if set(labels)!={0,1} or min(labels.count(i) for i in (0,1))<6:
                raise ValueError('Use at least six rows of each binary label.')
        return self


def encode(angles):
    states=np.ones((len(angles),1))
    for a in angles.T:
        states=np.stack([states*np.cos(a[:,None]/2), states*np.sin(a[:,None]/2)],-1).reshape(len(a),-1)
    return states


def readout(states,theta):
    # RY layer, then CX chain. Final Z is the parity of the rotated register.
    parity=np.array([(-1)**i.bit_count() for i in range(states.shape[1])])
    for i,a in enumerate(theta):
        c,s=math.cos(a/2),math.sin(a/2)
        left,right=np.moveaxis(states.reshape(len(states),2**i,2,-1),2,0)
        states=np.stack([c*left-s*right,s*left+c*right],2).reshape(states.shape)
    return (states**2)@parity


def metrics(p,y):
    hit=p>=.5
    tp=int(np.sum(hit*y))
    return dict(accuracy=float(np.mean(hit==y)),precision=tp/max(1,int(hit.sum())),
                recall=tp/max(1,int(y.sum())),loss=float(-np.mean(y*np.log(p.clip(1e-12))+
                                                               (1-y)*np.log((1-p).clip(1e-12)))))


def run(c):
    rng=np.random.default_rng(c.seed)
    if c.rows:
        data=np.array(c.rows)
        x,y=data[:,:-1],data[:,-1]
    else:
        x=rng.uniform(-1,1,(90,2))
        y=(x.prod(1)>0).astype(float)
    parts=[np.array_split(rng.permutation(np.where(y==label)[0]),[int((y==label).sum()*.6),
           int((y==label).sum()*.8)]) for label in (0,1)]
    train,val,test=[np.concatenate(pair) for pair in zip(*parts)]
    x=((x-x[train].mean(0))/x[train].std(0).clip(1e-6)).clip(-3,3)
    x=np.column_stack([x,np.ones(len(x))])
    trace=[{'epoch':i+1} for i in range(c.epochs)]
    scores=[]
    parameters={}
    scaling=[]
    for n in range(2,c.qubits+1):
        t=perf_counter()
        projection=rng.normal(size=(x.shape[1],n))/np.sqrt(x.shape[1])
        states=encode(x@projection)
        kernel=(states@states[train].T)**2
        scaling.append(dict(qubits=n,state_bytes=states.nbytes,kernel_seconds=perf_counter()-t))
    for model in ['Logistic','Kernel','Variational','Hybrid']:
        t=perf_counter()
        theta=rng.normal(size=c.qubits)
        weights=np.zeros(x.shape[1] if model=='Logistic' else len(train)+1 if model=='Kernel' else 2)
        if model=='Hybrid':
            weights[0]=1
        def predict(noise):
            if model=='Logistic':
                return expit(x@weights),x
            if model=='Kernel':
                a=np.column_stack([(1-noise)*kernel+noise/2**c.qubits,np.ones(len(x))])
                return expit(a@weights),a
            z=(1-noise)*readout(states,theta)
            a=np.column_stack([z,np.ones(len(z))])
            return expit(3*z if model=='Variational' else a@weights),a

        for row in trace:
            p,features=predict(0)
            residual=(p[train]-y[train])/len(train)
            if model in ('Variational','Hybrid'):
                gradient=[]
                for shift in np.eye(c.qubits)*np.pi/2:
                    derivative=(readout(states[train],theta+shift)-readout(states[train],theta-shift))/2
                    gradient.append(residual@derivative)
                theta-=.4*np.array(gradient)*(3 if model=='Variational' else weights[0])
            if model!='Variational':
                weights-=(.8/len(train) if model=='Kernel' else .5)*(features[train].T@residual)
            p,_=predict(0)
            row[model+'_train']=metrics(p[train],y[train])['loss']
            row[model+'_val']=metrics(p[val],y[val])['loss']
        elapsed=perf_counter()-t
        parameters[model]=dict(weights=weights.tolist(),theta=theta.tolist())
        for noise in ([0,c.noise] if c.noise and model!='Logistic' else [0]):
            p,_=predict(noise)
            scores.append(dict(model=model,noise=noise,**metrics(p[test],y[test]),training_s=elapsed))
    return dict(metrics=dict(training=len(train),validation=len(val),test=len(test)),
                tables={'Held-out test':scores,'Learning curves':trace,'Feature scaling':scaling},
                plots=[dict(table='Learning curves',x='epoch',label=m+' · binary cross-entropy',
                            lines=[m+'_train',m+'_val']) for m in parameters],
                split=[s.tolist() for s in [train,val,test]],projection=projection.tolist(),parameters=parameters,
                limitations=['Training-only standardization and fixed random RY feature projection. Kernel uses squared overlap.',
                'Variational parity readout and a hybrid quantum layer with a trainable sigmoid head use parameter-shift gradients.',
                'Global depolarization at inference only. Training times exclude feature preparation. Undefined precision is reported as zero.',
                'One small split and exact expectations cannot establish quantum advantage.'])
