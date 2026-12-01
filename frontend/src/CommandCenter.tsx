import type {ReactNode} from 'react';
import {ArrowRight,ArrowUpRight,Atom,Activity,Boxes,Check,Cpu,FlaskConical,GitBranch,History,Layers3,Sparkles,Workflow} from 'lucide-react';
import type {LucideIcon} from 'lucide-react';
import type {Page,Run} from './types';

export function ForgeMark(){return <svg viewBox="0 0 48 48" fill="none" aria-hidden="true"><path d="M24 3 42 13.5v21L24 45 6 34.5v-21L24 3Z" stroke="currentColor" strokeWidth="2"/><path d="m6 13.5 18 10.6 18-10.6M24 24.1V45M24 3v21.1M6 34.5l18-10.4 18 10.4" stroke="currentColor" strokeWidth="1.4" opacity=".8"/></svg>}

function Waves(){return <svg className="qf-waves" viewBox="0 0 720 310" aria-hidden="true"><defs><linearGradient id="qf-wave" x1="0" x2="1"><stop stopColor="#19def4"/><stop offset=".6" stopColor="#6368ff"/><stop offset="1" stopColor="#d36cff"/></linearGradient></defs>{Array.from({length:28},(_,row)=>{const pts=Array.from({length:100},(_,i)=>{const x=i*8;const y=155+Math.sin(i*.075+row*.14)*Math.cos(i*.025-1)*75+row*2.9-35;return `${i?'L':'M'}${x.toFixed(1)},${y.toFixed(1)}`}).join(' ');return <path key={row} d={pts} fill="none" stroke="url(#qf-wave)" strokeWidth=".7" opacity={.18+row*.013}/>})}</svg>}

const labs:{page:Page;title:string;icon:LucideIcon;scope:string;description:string;color:string}[]=[
 {page:'QUBO Lab',title:'QUBO & Ising Laboratory',icon:Boxes,scope:'BINARY MODELS · FIVE SOLVERS',description:'Build an energy model, inspect its couplings, and compare quantum and classical methods.',color:'violet'},
 {page:'Circuit Builder',title:'Quantum Circuit Studio',icon:Workflow,scope:'QISKIT AER · UP TO 12 QUBITS',description:'Compose gates and inspect computed probabilities, complex amplitudes, and reduced states.',color:'cyan'},
 {page:'Virtual Computer',title:'Virtual Quantum Computer',icon:Cpu,scope:'8 QUBITS · INSTRUCTION DEBUGGER',description:'Write a quantum program and step through its ideal state, one instruction at a time.',color:'blue'},
 {page:'Physical Quantum Lab',title:'Quantum Dynamics Lab',icon:Activity,scope:'TWO-LEVEL LINDBLAD MODEL',description:'Drive Rabi oscillations and examine relaxation, dephasing, and finite-shot readout.',color:'cyan'},
 {page:'Photonics Lab',title:'Photonics Studio',icon:Sparkles,scope:'CLASSICAL COHERENT-WAVE MODEL',description:'Assemble a Mach–Zehnder interferometer and explore phase, optical loss, and power.',color:'violet'},
 {page:'Experiments',title:'Quantum Experiment Library',icon:Atom,scope:'11 EXECUTABLE EXPERIMENTS',description:'Investigate entanglement, search, Fourier transforms, communication, and toy VQE.',color:'blue'},
];

export default function CommandCenter({runs,busy,connected,navigate,recent}:{runs:Run[];busy:boolean;connected:boolean;navigate:(page:Page)=>void;recent:ReactNode}){
 const completed=runs.filter(run=>run.status==='completed');
 const runtime=completed.reduce<number|null>((sum,run)=>{
  const seconds=run.summary?.runtime_s;
  return sum!==null&&typeof seconds==='number'&&Number.isFinite(seconds)&&seconds>=0?sum+seconds:null;
 },completed.length?0:null);
 const largest=completed.reduce<number|null>((max,run)=>{
  const qubits=run.summary?.qubits;
  return max!==null&&typeof qubits==='number'&&Number.isInteger(qubits)&&qubits>=0?Math.max(max,qubits):null;
 },completed.length?0:null);
 return <div className="qf-command-center">
  <div className="qf-command-heading"><div><span className="eyebrow">LEARN / DESIGN / SIMULATE / RESEARCH</span><h1>Quantum Forge <span>Research Command Center</span></h1><p>Your workspace for quantum computing, scientific simulation, and reproducible experiments.</p></div><span className="badge"><span className={`dot ${connected?'':'offline'}`}/>{connected?'Local CPU simulation':'Service disconnected'}</span></div>
  <section className="qf-command-hero"><Waves/><div className="qf-hero-copy"><span className="qf-kicker"><FlaskConical size={14}/>THE LAB IS YOURS TO EXPLORE</span><h2>Build an idea.<br/><span>Put it to the test.</span></h2><p>Design quantum circuits, program a virtual computer, and benchmark optimization methods. Every result comes from an executed model you can inspect and reproduce.</p><div className="qf-hero-actions"><button className="button primary" onClick={()=>navigate('QUBO Lab')}><Boxes size={16}/>Open QUBO Lab<ArrowRight size={15}/></button><button className="button" onClick={()=>navigate('Circuit Builder')}><Workflow size={16}/>Build a circuit</button></div></div><div className="qf-engine-console"><div className="qf-console-heading"><Cpu size={17}/><span>LOCAL RESEARCH ENGINE</span><span className={`dot ${connected?'':'offline'}`}/></div><div className="qf-console-core"><ForgeMark/><div><b>Quantum Forge</b><span>{!connected?'Awaiting local service':busy?'Worker executing an experiment':'Ready for your next experiment'}</span></div></div><div className="qf-engine-row"><span>Quantum circuits</span><b>Qiskit Aer</b></div><div className="qf-engine-row"><span>Variational optimization</span><b>PennyLane</b></div><div className="qf-engine-row"><span>Classical reference</span><b>OR-Tools / Ocean</b></div><div className="qf-console-foot"><Check size={13}/>Local simulation · reproducible seeds</div></div></section>
  <div className="qf-evidence-strip">
   <span><History size={16}/>YOUR SAVED EVIDENCE <small>Latest {runs.length} records · up to 200</small></span>
   <div><b>{completed.length}</b><span>completed runs</span></div>
   <div><b>{largest===null?'—':<>{largest}<small> qubits</small></>}</b><span>largest completed simulation</span></div>
   <div><b>{runtime===null||!Number.isFinite(runtime)?'—':<>{runtime.toFixed(2)}<small> s</small></>}</b><span>compute time in these records</span></div>
  </div>
  <div className="qf-lab-heading"><div><span className="eyebrow">ONE WORKSPACE. REAL COMPUTATION.</span><h2>Enter a laboratory</h2></div><button className="text-button" onClick={()=>navigate('Optimization Lab')}>Max-Cut & knapsack<ArrowUpRight size={15}/></button></div>
  <div className="qf-laboratories">{labs.map(({page,title,icon:Icon,scope,description,color},index)=><button className={`qf-lab-card ${color}`} key={page} onClick={()=>navigate(page)}><div className="qf-card-top"><span className={`icon-square ${color}`}><Icon size={22}/></span><span className="qf-card-index">0{index+1}</span><ArrowUpRight size={17}/></div><span className="qf-card-scope">{scope}</span><h3>{title}</h3><p>{description}</p><span className="qf-card-open">Open workspace<ArrowRight size={14}/></span></button>)}</div>
  <div className="qf-workflow"><span><Layers3 size={18}/>THE RESEARCH WORKFLOW</span>{['Define','Simulate','Compare','Inspect','Reproduce'].map((step,i)=><span key={step}><small>0{i+1}</small>{step}{i<4&&<ArrowRight size={13}/>}</span>)}</div>
  <section className="panel qf-recent"><div className="panel-title"><h2><GitBranch size={18}/>Recent experiments</h2><button className="text-button" onClick={()=>navigate('History')}>Open research history<ArrowUpRight size={14}/></button></div>{runs.length?recent:<div className="empty-history"><History size={26}/><h3>Your research notebook starts here</h3><p>Run an experiment to save its inputs, software versions, and actual results.</p><button className="button" onClick={()=>navigate('Experiments')}>Choose an experiment<ArrowRight size={14}/></button></div>}</section>
  <p className="qf-model-note"><Check size={14}/>Computed models, explicit limits, and classical reference solutions. Quantum AI, molecular chemistry, and external hardware connections are on the <button className="text-button" onClick={()=>navigate('Roadmap')}>research roadmap<ArrowUpRight size={12}/></button>.</p>
 </div>
}
