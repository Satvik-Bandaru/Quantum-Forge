import {useState,useEffect,useCallback,useRef} from 'react';
import {Atom,Sparkles,LayoutDashboard,FlaskConical,Workflow,BookOpen,Trophy,History,Map,ChevronRight,ArrowUpRight,ArrowRight,Play,Activity,Cpu,CheckCircle2,Info,X,Square,Loader2,MessageCircle,Send,Menu,ExternalLink,Download,Satellite,Boxes,BrainCircuit,Factory} from 'lucide-react';
import type {LucideIcon} from 'lucide-react';
import type {Page,Mode,Run,OptConfig,CircuitConfig,BusinessConfig} from './types';
import {api,ApiError,download} from './api';
import Optimization,{initialOpt} from './Optimization';
import CommandCenter,{ForgeMark} from './CommandCenter';
import MainQuantumLab from './main-lab/MainQuantumLab';
import ResearchLab from './research/ResearchLab';
import {initialResearch} from './research/types';
import type {ResearchConfig} from './research/types';
import ConnectedLab from './connected/ConnectedLab';
import {initialConnected} from './connected/types';
import type {ConnectedConfig,SavedApparatus,InstrumentId} from './connected/types';
import QuboLab,{initialQubo} from './QuboLab';
import OperationsLab,{initialBusiness} from './OperationsLab';
import type {QuboConfig} from './QuboLab';
import Circuits,{bell,emptyCircuit} from './Circuits';
import Experiments from './Experiments';
import PhysicalLab,{initialPhysics} from './PhysicalLab';
import PhotonicsLab,{initialPhotonics} from './PhotonicsLab';
import type {PhysicsConfig,PhotonicsConfig} from './types';
import VirtualComputer,{initialMachine} from './VirtualComputer';
import {initialExperiment,algorithmTitle,catalog} from './catalog';
import type {MachineConfig,ExperimentConfig} from './types';

const navigation:{page:Page;icon:LucideIcon;tag?:string}[]=[{page:'Main Quantum Lab',icon:Atom},{page:'Connected Instruments',icon:Workflow},{page:'Overview',icon:LayoutDashboard},{page:'Physical Quantum Lab',icon:Activity},{page:'Photonics Lab',icon:Sparkles},{page:'Quantum Optics',icon:Sparkles},{page:'Error Correction',icon:Workflow},{page:'Experiments',icon:Atom},{page:'Virtual Computer',icon:Cpu},{page:'QUBO Lab',icon:Boxes},{page:'Optimization Lab',icon:FlaskConical},{page:'Operations Lab',icon:Factory},{page:'Circuit Builder',icon:Workflow},{page:'Algorithm Studio',icon:BookOpen},{page:'Challenges',icon:Trophy},{page:'History',icon:History},{page:'Roadmap',icon:Map}];
const guides=[
 {title:'QAOA',type:'Gate-based · simulated',description:'A quantum circuit proposes solutions; a classical optimizer adjusts its angles.',math:'|ψ(γ,β)⟩ = ∏ₗ exp(−iβₗ Σ Xᵢ) exp(−iγₗ C/s) |+⟩⊗ⁿ',steps:['Encode the objective as a diagonal cost Hamiltonian C. Max-Cut minimizes the negative cut. Knapsack adds a capacity penalty and slack bits.','Put each qubit into superposition with a Hadamard gate. This initially gives all bitstrings equal probability.','Alternate cost phases and X rotations for p layers. Cost phases change relative phases; the mixer converts interference into changed probabilities.','Use SciPy COBYLA to minimize the exact expected cost. The evaluation budget includes every objective call.','Sample the optimized distribution and validate the observed bitstrings. Compare the best feasible sample with an independently calculated optimum.'],limit:'This implementation uses dense diagonal evolution on at most 12 qubits. Angles are scaled by s = max |C(x)|. Training has exact expectations, so it does not model hardware shot noise. Logical depth is not native gate depth.'},
 {title:'Simulated annealing',type:'Classical · quantum-inspired comparison',description:'Explore binary choices using thermal randomness, then gradually cool the search.',math:'P(accept uphill ΔE) = exp(−ΔE / T)',steps:['Use the same QUBO energy as QAOA, including the knapsack penalty.','Initialize independent binary states. Each annealing read is a separate candidate trajectory.','Consider variable flips; accept improvements and sometimes accept worse moves.','Reduce temperature over 200 sweeps. Run up to 1024 reads with a fixed random seed.','Validate observed candidates and compare their feasible objectives.'],limit:'D-Wave Ocean’s CPU sampler is a classical algorithm. It does not use a quantum annealer, and an annealing read is not the same computational work as a QAOA shot.'},
 {title:'Classical baselines',type:'OR-Tools CP-SAT + exhaustive verification',description:'Give every quantum experiment a strong, independently verified reference.',math:'quality = best observed feasible objective / exact optimum',steps:['Build a direct Boolean model of the original optimization objective.','For Max-Cut, constrain each edge variable to the XOR of its two endpoints.','For knapsack, enforce the weight budget directly rather than with a penalty.','Run OR-Tools CP-SAT with a single worker and a five-second solver budget.','Independently enumerate the bounded instance to obtain the exact objective used in quality calculations.'],limit:'A strong classical method will often win on these small cases. Quality and timing answer different questions. These experiments cannot demonstrate quantum advantage.'},
 {title:'Bell-state circuit',type:'Gate-based · Qiskit Aer',description:'Make a two-qubit state with correlations that cannot be explained by two independent pure qubit states.',math:'H₀ → CX₀,₁ : |00⟩ ↦ (|00⟩ + |11⟩) / √2',steps:['Initialize two qubits in |00⟩.','Apply H to q0. The ideal state is (|00⟩ + |10⟩)/√2 in this app’s q0-first convention.','Apply CNOT with q0 as control and q1 as target. The control flips the other qubit only on the |10⟩ branch.','Run shots. Only 00 and 11 appear in the ideal histogram, each with probability 1/2.','Inspect each reduced Bloch vector: it lies at the center. Each qubit alone is mixed, while the joint ideal state is pure.'],limit:'Matching measurement frequencies alone is not a general entanglement witness. The ideal simulator’s joint statevector supplies additional information. Noise changes the sampled counts; the displayed statevector remains ideal.'}
];

const isObject=(value:unknown):value is Record<string,unknown>=>value!==null&&typeof value==='object'&&!Array.isArray(value);
const isNumber=(value:unknown):value is number=>typeof value==='number'&&Number.isFinite(value);
const isNumberList=(value:unknown):value is number[]=>Array.isArray(value)&&value.every(isNumber);
const fitsRegister=(value:unknown,max:number)=>isNumber(value)&&Number.isInteger(value)&&value>=1&&value<=max;

// Check what each editor relies on before installing the saved inputs.
function canOpenConfig(kind:Run['kind'],config:unknown):boolean {
 if(!isObject(config)||!isNumber(config.shots)||!isNumber(config.seed))return false;
 switch(kind){
  case 'circuit':
   return fitsRegister(config.qubits,12)&&Array.isArray(config.gates)&&config.gates.every(gate=>
    isObject(gate)&&typeof gate.name==='string'&&isNumber(gate.target)&&
    (gate.control==null||isNumber(gate.control))&&(gate.control2==null||isNumber(gate.control2))&&
    (gate.angle===undefined||isNumber(gate.angle)));
  case 'machine':
   return fitsRegister(config.qubits,8)&&typeof config.program==='string';
  case 'experiment':
   return catalog.some(entry=>entry.id===config.algorithm)&&typeof config.marked_state==='string';
  case 'optimization':
   return (config.problem==='maxcut'||config.problem==='knapsack')&&fitsRegister(config.nodes,12)&&
    Array.isArray(config.edges)&&config.edges.every(edge=>isNumberList(edge)&&edge.length===3)&&
    isNumberList(config.weights)&&isNumberList(config.values);
  case 'qubo': {
   const matrix=config.matrix;
   return Array.isArray(matrix)&&matrix.length>=2&&matrix.length<=8&&
    matrix.every(row=>isNumberList(row)&&row.length===matrix.length);
  }
  case 'physics':
   return ['ground','excited','plus'].some(state=>state===config.initial_state)&&
    isNumber(config.drive_mhz)&&isNumber(config.duration_us);
  case 'photonics':
   return Array.isArray(config.bench_components)&&config.bench_components.every(component=>typeof component==='string')&&
    [config.splitter1,config.splitter2,config.upper_transmission,config.lower_transmission].every(isNumber);
  case 'research':
   return config.experiment==='repetition_code'||config.experiment==='single_photon_mzi';
  case 'business':
   return typeof config.problem==='string'&&config.problem.length>0;
  case 'connected': {
   const apparatus=config.apparatus;
   if(!isObject(apparatus)||!isObject(apparatus.cryostat))return false;
   const {thermal_model,network}=apparatus.cryostat;
   if(thermal_model!==undefined&&thermal_model!=='legacy_exponential'&&thermal_model!=='thermal_network')return false;
   if((thermal_model==='thermal_network'||network!=null)&&
    (!isObject(network)||!['shield','cold_plate','mixing_chamber'].every(stage=>isObject(network[stage]))))return false;
   return ['rabi','ramsey','echo','t1','frequency_sweep','amplitude_sweep','readout_calibration','amplitude_calibration','dephasing']
    .some(sequence=>sequence===config.sequence)&&
    ['microwave','controller','device','readout'].every(instrument=>isObject(apparatus[instrument]))&&
    Array.isArray(apparatus.connections)&&apparatus.connections.every(link=>
     isObject(link)&&typeof link.source==='string'&&typeof link.target==='string');
  }
  default:
   return false;
 }
}

export default function App(){
 const [page,setPage]=useState<Page>('Main Quantum Lab'),[mode,setMode]=useState<Mode>(()=>(localStorage.getItem('qf-mode') as Mode)||'Beginner'),[opt,setOpt]=useState<OptConfig>(initialOpt),[circuit,setCircuit]=useState<CircuitConfig>(emptyCircuit),[lastOpt,setLastOpt]=useState<Run|null>(null),[lastCircuit,setLastCircuit]=useState<Run|null>(null),[active,setActive]=useState<Run|null>(null),[toast,setToast]=useState<{text:string;error:boolean}|null>(null),[connected,setConnected]=useState<boolean|null>(null),[guideOpen,setGuideOpen]=useState(false),[mobile,setMobile]=useState(false);
 const [savedHistory,setHistory]=useState<Run[]|null>(null);
 const [historyError,setHistoryError]=useState<string|null>(null);
 const historyRequest=useRef(0);
 const history=savedHistory??[];
 const [machine,setMachine]=useState<MachineConfig>(initialMachine),[experiment,setExperiment]=useState<ExperimentConfig>(initialExperiment),[lastMachine,setLastMachine]=useState<Run|null>(null),[lastExperiment,setLastExperiment]=useState<Run|null>(null);
 const [physics,setPhysics]=useState<PhysicsConfig>(initialPhysics),[photonics,setPhotonics]=useState<PhotonicsConfig>(initialPhotonics),[lastPhysics,setLastPhysics]=useState<Run|null>(null),[lastPhotonics,setLastPhotonics]=useState<Run|null>(null);
 const [connectedConfig,setConnectedConfig]=useState<ConnectedConfig>(initialConnected),[lastConnected,setLastConnected]=useState<Run|null>(null);
 const [connectedInstrument,setConnectedInstrument]=useState<InstrumentId>('cryostat'),[pinnedConnected,setPinnedConnected]=useState<Run|null>(null);
 const [apparatusRecord,setApparatusRecord]=useState<SavedApparatus|null>(null);
 const connectedEdited=useRef(false);
 function editConnected(config:ConnectedConfig){connectedEdited.current=true;setConnectedConfig(config)}
 useEffect(()=>{let mounted=true;api<SavedApparatus>('/apparatus').then(saved=>{if(mounted){setApparatusRecord(previous=>previous??saved);if(!connectedEdited.current)setConnectedConfig(config=>({...config,apparatus:saved.config}))}}).catch(()=>{});return()=>{mounted=false}},[]);
 const [research,setResearch]=useState<ResearchConfig>(initialResearch),[lastResearch,setLastResearch]=useState<Run|null>(null);
 const [lastLabBell,setLastLabBell]=useState<Run|null>(null);
 const [qubo,setQubo]=useState<QuboConfig>(initialQubo),[lastQubo,setLastQubo]=useState<Run|null>(null);
 const [business,setBusiness]=useState<BusinessConfig>(initialBusiness),[lastBusiness,setLastBusiness]=useState<Run|null>(null);
 const notify=useCallback((text:string,error=false)=>setToast({text,error}),[]);
 const refresh=useCallback(async()=>{
  const request=++historyRequest.current;
  try{
   const runs=await api<Run[]>('/history');
   if(request!==historyRequest.current)return;
   setHistory(runs);
   setConnected(true);
   setHistoryError(null);
   const running=runs.find(run=>run.status==='running');
   if(running)setActive(previous=>previous??running);
  }catch(e){
   if(request!==historyRequest.current)return;
   setHistoryError((e as Error).message);
   const health=await api<{status:string}>('/health').catch(()=>null);
   if(request===historyRequest.current)setConnected(health?.status==='ready');
  }
 },[]);
 useEffect(()=>{
  void refresh();
  return()=>{historyRequest.current++};
 },[refresh]);
 useEffect(()=>localStorage.setItem('qf-mode',mode),[mode]);
 const busy=active?.status==='running';
 useEffect(()=>{
  if(!busy||!active)return;
  let stopped=false;
  const timer=setInterval(async()=>{
   try{
    const run=await api<Run>('/jobs/'+encodeURIComponent(active.id));
    if(stopped)return;
    setActive(run);
    setLastLabBell(previous=>previous?.id===run.id?run:previous);
    setLastConnected(previous=>previous?.id===run.id?run:previous);
    setLastResearch(previous=>previous?.id===run.id?run:previous);
    setLastBusiness(previous=>previous?.id===run.id?run:previous);
    if(run.status==='completed'){
     if(run.kind==='research')setLastResearch(run);
     else if(run.kind==='connected')setLastConnected(run);
     else if(run.kind==='qubo')setLastQubo(run);
     else if(run.kind==='business')setLastBusiness(run);
     else if(run.kind==='physics')setLastPhysics(run);
     else if(run.kind==='photonics')setLastPhotonics(run);
     else if(run.kind==='optimization')setLastOpt(run);
     else if(run.kind==='machine')setLastMachine(run);
     else if(run.kind==='experiment')setLastExperiment(run);
     else setLastCircuit(run);
     notify(({research:'Quantum research experiment complete',connected:'Connected instrument experiment complete',qubo:'QUBO comparison complete',business:'Operations comparison complete',physics:'Rabi simulation complete',photonics:'Optical simulation complete',circuit:'Simulation complete',optimization:'Comparison complete',machine:'Program execution complete',experiment:'Quantum experiment complete'})[run.kind]);
     refresh();
    }else if(run.status!=='running'){
     notify(run.error||'Run '+run.status,run.status!=='cancelled');
     refresh();
    }
   }catch(e){
    if(stopped)return;
    if(e instanceof ApiError&&e.status===500&&e.code==='corrupt_record'){
     stopped=true;
     clearInterval(timer);
     const unknown:Run={...active,status:'unknown',progress:'',result:null,error:e.message};
     const stopTracking=(previous:Run|null)=>previous?.id===active.id&&previous.status==='running'?unknown:previous;
     setActive(stopTracking);
     setLastLabBell(stopTracking);
     setLastConnected(stopTracking);
     setLastResearch(stopTracking);
     setLastBusiness(stopTracking);
     notify(`Experiment status is unknown. ${e.message}`,true);
    }else{
     notify((e as Error).message,true);
    }
   }
  },400);
  return()=>{stopped=true;clearInterval(timer)};
 },[busy,active?.id,notify,refresh]);
 async function start(kind:Run['kind'],config:Run['config']){if(busy)return;setToast(null);try{const run=await api<Run>('/jobs',{method:'POST',body:JSON.stringify({kind,config})});setActive(run);refresh();return run}catch(e){notify((e as Error).message,true)}}
 async function startLabBell(){const run=await start('experiment',{...initialExperiment,algorithm:'bell',qubits:2,shots:1024,seed:42,gate_error:0,readout_error:0});if(run)setLastLabBell(run)}
 async function cancel(){if(!active)return;try{const run=await api<Run>('/jobs/'+active.id,{method:'DELETE'});setActive(run);setLastLabBell(previous=>previous?.id===run.id?run:previous);setLastConnected(previous=>previous?.id===run.id?run:previous);setLastResearch(previous=>previous?.id===run.id?run:previous);setLastBusiness(previous=>previous?.id===run.id?run:previous);notify('Run cancelled');refresh()}catch(e){notify((e as Error).message,true)}}
 async function openRun(id:string){
  try{
   const run=await api<Run>('/history/'+encodeURIComponent(id));
   if(!canOpenConfig(run.kind,run.config)){
    throw new Error('The saved experiment configuration is incomplete or unsupported.');
   }
   switch(run.kind){
    case 'research':
     setResearch(run.config as ResearchConfig);
     setLastResearch(run);
     navigate((run.config as ResearchConfig).experiment==='single_photon_mzi'?'Quantum Optics':'Error Correction');
     break;
    case 'connected': editConnected(run.config as ConnectedConfig);setLastConnected(run);navigate('Connected Instruments');break;
    case 'qubo': setQubo(run.config as QuboConfig);setLastQubo(run);navigate('QUBO Lab');break;
    case 'business': setBusiness(run.config as BusinessConfig);setLastBusiness(run);navigate('Operations Lab');break;
    case 'physics': setPhysics(run.config as PhysicsConfig);setLastPhysics(run);navigate('Physical Quantum Lab');break;
    case 'photonics': setPhotonics(run.config as PhotonicsConfig);setLastPhotonics(run);navigate('Photonics Lab');break;
    case 'machine': setMachine(run.config as MachineConfig);setLastMachine(run);navigate('Virtual Computer');break;
    case 'experiment': setExperiment(run.config as ExperimentConfig);setLastExperiment(run);navigate('Experiments');break;
    case 'circuit': setCircuit(run.config as CircuitConfig);setLastCircuit(run);navigate('Circuit Builder');break;
    case 'optimization': setOpt(run.config as OptConfig);setLastOpt(run);navigate('Optimization Lab');break;
   }
   if(run.status==='completed')setToast(null);
   else notify(run.error||'Run '+run.status,run.status==='failed');
  }catch(e){notify((e as Error).message,true)}
 }
 function navigate(next:Page){if(next==='Quantum Optics'||next==='Error Correction')setResearch(previous=>({...previous,experiment:next==='Quantum Optics'?'single_photon_mzi':'repetition_code'}));setPage(next);setMobile(false);window.scrollTo({top:0})}
 function openInstrument(id:InstrumentId){setConnectedInstrument(id);navigate('Connected Instruments')}
 function preset(which:string){if(which==='bell'||which==='noise'){setCircuit({...bell,readout_error:which==='noise'?0.12:0});navigate('Circuit Builder')}else if(which==='triangle'){setOpt({...initialOpt,nodes:3,edges:[[0,1,1],[1,2,1],[0,2,1]],layers:1});navigate('Optimization Lab')}else{setOpt({...initialOpt,problem:'knapsack'});navigate('Optimization Lab')}}
 const currentRun=(page==='Quantum Optics'||page==='Error Correction')?lastResearch:page==='Connected Instruments'?lastConnected:page==='Main Quantum Lab'?lastLabBell:page==='QUBO Lab'?lastQubo:page==='Operations Lab'?lastBusiness:page==='Physical Quantum Lab'?lastPhysics:page==='Photonics Lab'?lastPhotonics:page==='Circuit Builder'?lastCircuit:page==='Virtual Computer'?lastMachine:page==='Experiments'?lastExperiment:lastOpt;
 const currentResult=currentRun?.result;
 function openMachine(c:MachineConfig){setMachine(c);navigate('Virtual Computer')}
 function openBuilder(c:CircuitConfig){setCircuit(c);navigate('Circuit Builder')}
 return <div className="app-shell"><aside className={`sidebar ${mobile?'mobile-open':''}`}><a className="brand" href="#" onClick={e=>{e.preventDefault();navigate('Main Quantum Lab')}}><div className="brand-mark"><ForgeMark/></div><div>Quantum Forge<span>RESEARCH PLATFORM</span></div></a><div className="workspace-label"><span className="tiny-orbit"/>QUANTUM COMPUTING + SCIENCE</div><div className="nav-heading">WORKSPACE</div><nav aria-label="Main navigation">{navigation.map(({page:p,icon:Icon})=><button key={p} className={page===p?'active':''} onClick={()=>navigate(p)}><Icon size={18}/><span>{p}</span>{p==='Challenges'&&<span className="nav-count">3</span>}{page===p&&<span className="active-indicator"/>}</button>)}</nav><div className="sidebar-bottom"><div className="local-card"><div className="row"><span className={`dot ${connected?'':'offline'}`}/><b>{connected?'Local simulator ready':'Connecting to service'}</b></div><p>CPU powered. Curiosity driven.<br/>No quantum hardware required.</p><div className="local-limits"><Cpu size={13}/>12 qubits max<span>1 job at a time</span></div></div><button className="guide-link" onClick={()=>{setGuideOpen(!guideOpen);setMobile(false);window.scrollTo({top:0,behavior:'smooth'})}}><MessageCircle size={16}/>Open learning guide<ArrowUpRight size={14}/></button><div className="sidebar-version">Quantum Forge <span>v0.6 · Connected physical lab</span></div></div></aside>
 <main className="main"><header className="topbar"><div className="row"><button className="icon-button mobile-menu" aria-label="Toggle navigation" onClick={()=>setMobile(!mobile)}><Menu size={20}/></button><span className="breadcrumb">Workspace</span><ChevronRight size={13}/><span>{page}</span></div><div className="row"><div className="mode-switch" aria-label="Experience mode">{(['Beginner','Experiment','Research'] as Mode[]).map(m=><button key={m} className={mode===m?'selected':''} onClick={()=>setMode(m)}>{m}</button>)}</div><span className="avatar">QF</span></div></header>
 <div className="page-content">{connected===false&&<div className="notice">The local Python service is not connected. Start the app with start.command, then <button className="text-button" onClick={refresh}>retry connection</button>.</div>}
 {historyError&&<div className="toast error" role="alert">
  <Info size={17} aria-hidden="true"/>
  <span><b>{savedHistory?'History could not be refreshed.':'History could not be loaded.'}</b> {historyError}
   {savedHistory&&' Showing previously loaded history.'}
  </span>
  {page!=='History'&&<button className="text-button" onClick={refresh}>Retry history</button>}
 </div>}
 {busy&&<div className="job-banner" role="status"><Loader2 size={18} className="spin"/><div><b>Experiment in progress</b><span>{active.progress} · {active.id.slice(0,8)}</span></div><div className="indeterminate"/><button className="button small" onClick={cancel}><Square size={12}/>Cancel run</button></div>}
 {toast&&<div className={`toast ${toast.error?'error':''}`} role={toast.error?'alert':'status'}>{toast.error?<Info size={17}/>:<CheckCircle2 size={17}/>}<span>{toast.text}</span><button aria-label="Dismiss notification" className="icon-button" onClick={()=>setToast(null)}><X size={15}/></button></div>}
 {guideOpen&&<LearningGuide key={page+':'+(currentRun?.id||'none')} result={currentResult} close={()=>setGuideOpen(false)}/>}
 {page==='Main Quantum Lab'&&<MainQuantumLab openInstrument={openInstrument} navigate={navigate} connected={!!connected} busy={!!busy} onStartBell={startLabBell} bellRun={lastLabBell} openRun={openRun}/>}
 {page==='Connected Instruments'&&<ConnectedLab selected={connectedInstrument} setSelected={setConnectedInstrument} pinned={pinnedConnected} setPinned={setPinnedConnected} saved={apparatusRecord} setSaved={setApparatusRecord} notify={notify} config={connectedConfig} setConfig={editConnected} run={lastConnected} start={async config=>{const run=await start('connected',config);if(run)setLastConnected(run)}} busy={!!busy}/> }
 {(page==='Quantum Optics'||page==='Error Correction')&&<ResearchLab config={research} setConfig={setResearch} run={lastResearch} start={async config=>{const run=await start('research',config);if(run)setLastResearch(run)}} busy={!!busy}/> }
 {page==='Overview'&&<CommandCenter runs={history} busy={!!busy} connected={!!connected} navigate={navigate} recent={<HistoryTable runs={history.slice(0,5)} open={openRun}/>}/>}
 {page==='QUBO Lab'&&<QuboLab config={qubo} setConfig={setQubo} run={lastQubo} start={c=>start('qubo',c)} busy={!!busy} mode={mode}/>}
 {page==='Physical Quantum Lab'&&<PhysicalLab config={physics} setConfig={setPhysics} run={lastPhysics} start={c=>start('physics',c)} busy={!!busy} mode={mode}/>}
 {page==='Photonics Lab'&&<PhotonicsLab config={photonics} setConfig={setPhotonics} run={lastPhotonics} start={c=>start('photonics',c)} busy={!!busy} mode={mode}/>}
 {page==='Experiments'&&<Experiments config={experiment} setConfig={setExperiment} run={lastExperiment} start={c=>start('experiment',c)} busy={!!busy} mode={mode} openMachine={openMachine}/>}
 {page==='Virtual Computer'&&<VirtualComputer config={machine} setConfig={setMachine} run={lastMachine} start={c=>start('machine',c)} busy={!!busy} mode={mode} notify={notify} openBuilder={openBuilder}/>}
 {page==='Optimization Lab'&&<Optimization config={opt} setConfig={setOpt} run={lastOpt} start={c=>start('optimization',c)} busy={!!busy} mode={mode}/>}
 {page==='Operations Lab'&&<OperationsLab config={business} setConfig={setBusiness} run={lastBusiness} start={c=>start('business',c)} busy={!!busy} mode={mode}/>}
 {page==='Circuit Builder'&&<Circuits config={circuit} setConfig={setCircuit} run={lastCircuit} start={c=>start('circuit',c)} busy={!!busy} mode={mode} notify={notify}/>}
 {page==='Algorithm Studio'&&<Studio mode={mode} preset={preset} navigate={navigate}/>}
 {page==='History'&&<>
  <div className="section-intro"><div><span className="eyebrow">YOUR REPRODUCIBLE RESEARCH RECORD</span><h1>Experiment history</h1><p>Every run, its exact inputs, and the evidence it produced.</p></div><button className="button" onClick={refresh}>Refresh history</button></div>
  <section className="panel">
   <div className="panel-title"><h2>Saved experiments</h2>{savedHistory&&<span className="tag">{history.length} runs · latest 200</span>}</div>
   {history.length>0&&<HistoryTable runs={history} open={openRun}/>}
   {savedHistory?.length===0&&<div className="empty-history"><History size={30}/><h3>No experiments yet</h3><p>Run a circuit or optimization comparison to create your first record.</p></div>}
   {!savedHistory&&!historyError&&<p className="caption" role="status">Loading saved experiments…</p>}
  </section>
  <p className="caption">Open a completed experiment to inspect its results, replay its inputs, or export its full JSON and CSV record. Failed and cancelled runs are retained too.</p>
 </>}
 {page==='Challenges'&&<Challenges history={history} preset={preset}/>}
 {page==='Roadmap'&&<Roadmap/>}
 <footer className="page-footer"><span><Atom size={13}/>Quantum Forge Lab</span><span>Personal research playground · All execution is local CPU simulation</span></footer></div></main>
 </div>;
}

function historyTitle(kind:Run['kind'],config:Record<string,unknown>|null){
 switch(kind){
  case 'research':
   if(config?.experiment==='single_photon_mzi')return 'Single-photon interferometer';
   if(config?.experiment==='repetition_code')return 'Bit-flip repetition code';
   return 'Quantum research experiment';
  case 'connected': return 'Connected instrument experiment';
  case 'qubo': return 'QUBO solver comparison';
  case 'physics': return 'Rabi dynamics';
  case 'photonics': return 'Classical Mach–Zehnder';
  case 'machine': return 'Virtual computer program';
  case 'experiment': return algorithmTitle(typeof config?.algorithm==='string'?config.algorithm:undefined);
  case 'circuit': return 'Circuit simulation';
  case 'optimization':
   if(config?.problem==='knapsack')return 'Knapsack comparison';
   if(config?.problem==='maxcut')return 'Max-Cut comparison';
   return 'Optimization comparison';
  case 'business': return 'Operations comparison';
  default: return 'Unknown experiment type';
 }
}
function HistoryTable({runs,open}:{runs:Run[];open:(id:string)=>void}){
 return <div className="table-scroll"><table className="history-table">
  <thead><tr><th>Experiment</th><th>Status</th><th>Created</th><th>Runtime</th><th/></tr></thead>
  <tbody>{runs.map(run=>{
   const config=isObject(run.config)?run.config:null;
   const created=typeof run.created_at==='string'?Date.parse(run.created_at):NaN;
   const runtime=run.summary?.runtime_s;
   const qubits=isNumber(run.summary?.qubits)?run.summary.qubits:config?.qubits;
   const system=run.kind==='business'?'classical operations research':run.kind==='photonics'?'2 classical optical modes':
    run.kind==='research'&&config?.experiment==='single_photon_mzi'?'1 photon · 2 optical modes':
    isNumber(qubits)?`${qubits} qubits`:'qubits unknown';
   return <tr key={run.id}>
    <td><b>{historyTitle(run.kind,config)}</b><small>{system} · {isNumber(config?.seed)?`seed ${config.seed}`:'seed unknown'} · {run.id.slice(0,8)}</small></td>
    <td><span className={`status ${run.status==='completed'?'success':run.status==='running'?'running':'warning'}`}>{run.status.replace('_',' ')}</span></td>
    <td className="muted">{Number.isFinite(created)?new Date(created).toLocaleString(undefined,{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'}):'—'}</td>
    <td className="numeric">{isNumber(runtime)?`${runtime.toFixed(3)} s`:'—'}</td>
    <td><button className="icon-button" aria-label="Open experiment" title="Open experiment" onClick={()=>open(run.id)}><ArrowUpRight size={17}/></button></td>
   </tr>;
  })}</tbody>
 </table></div>;
}
function Studio({mode,preset,navigate}:{mode:Mode;preset:(s:string)=>void;navigate:(p:Page)=>void}){
 const [selected,setSelected]=useState(0),guide=guides[selected];return <><div className="section-intro"><div><span className="eyebrow">THE IDEAS BEHIND THE EXPERIMENTS</span><h1>Algorithm Studio</h1><p>Understand the moving parts, one step at a time.</p></div><span className="badge">4 working experiment guides</span></div><div className="studio-layout"><div className="studio-tabs">{guides.map((g,i)=><button key={g.title} className={selected===i?'selected':''} onClick={()=>setSelected(i)}><span className="studio-index">0{i+1}</span><span><b>{g.title}</b><small>{g.type}</small></span><ChevronRight size={16}/></button>)}</div><section className="panel guide-article"><span className="eyebrow">{guide.type}</span><h2>{guide.title}</h2><p className="article-lead">{guide.description}</p>{mode==='Research'?<div className="math-block"><code>{guide.math}</code></div>:<details className="math-details"><summary>Show the mathematics</summary><code>{guide.math}</code></details>}<h3>How this implementation works</h3><ol className="steps">{guide.steps.map((s,i)=><li key={s}><span>{i+1}</span><p>{s}</p></li>)}</ol><div className="notice"><Info size={16}/><span>{guide.limit}</span></div><button className="button primary" onClick={()=>selected===3?preset('bell'):navigate('Optimization Lab')}><Play size={15}/>Try this experiment<ArrowRight size={15}/></button></section></div><section className="panel sources"><h3>Implementation references</h3><a href="https://pennylane.ai/demos/tutorial_qaoa_maxcut" target="_blank" rel="noreferrer">PennyLane · QAOA for Max-Cut<ExternalLink size={13}/></a><a href="https://qiskit.github.io/qiskit-aer/" target="_blank" rel="noreferrer">Qiskit Aer · Simulation and noise<ExternalLink size={13}/></a><a href="https://docs.dwavequantum.com/en/latest/ocean/api_ref_samplers/api_ref.html" target="_blank" rel="noreferrer">D-Wave Ocean · Classical samplers<ExternalLink size={13}/></a><a href="https://developers.google.com/optimization" target="_blank" rel="noreferrer">Google OR-Tools · Classical optimization<ExternalLink size={13}/></a></section></>;
}
function Challenges({history,preset}:{history:Run[];preset:(s:string)=>void}){
 const successful=history.filter(r=>r.status==='completed');
 const optimalRuns=successful.filter(run=>run.kind==='optimization'&&run.summary?.best_quality===1);
 const triangleVerified=optimalRuns.some(run=>{
  const config=run.config as Partial<OptConfig>|null|undefined;
  return config?.problem==='maxcut'&&config.nodes===3&&Array.isArray(config.edges)&&
   config.edges.length===3&&config.edges.every(edge=>isNumberList(edge)&&edge.length===3&&edge[2]===1);
 });
 const challenges=[{key:'bell',icon:Workflow,title:'Make your first Bell pair',description:'Apply H to q0, then CNOT from q0 to q1. Run the circuit and inspect the correlated 00 and 11 outcomes.',goal:'Ideal probabilities: 50% |00⟩, 50% |11⟩. Reduced Bloch vectors at the center.',done:successful.some(r=>r.kind==='circuit'&&r.summary?.bell),points:100},
 {key:'triangle',icon:FlaskConical,title:'Cut the triangle',description:'Three nodes, three equally weighted edges. Can QAOA find the maximum cut? Try changing the angles indirectly through its evaluation budget.',goal:'Find a QAOA sample with cut weight 2. Compare to the proven optimum.',done:triangleVerified,points:150},
 {key:'knapsack',icon:Boxes,title:'Pack a smarter payload',description:'Fit valuable items into a limited weight budget. See how slack qubits and penalty energy affect QAOA’s sampling.',goal:'Find a feasible QAOA sample that matches the exhaustive optimum.',done:optimalRuns.some(run=>(run.config as Partial<OptConfig>|null|undefined)?.problem==='knapsack'),points:200}];
 const count=challenges.filter(c=>c.done).length;return <><div className="section-intro"><div><span className="eyebrow">LEARN BY DOING</span><h1>Small experiments. Real discoveries.</h1><p>Replay a challenge, change one thing, and see what you learn.</p></div><span className="badge"><Trophy size={14}/>{challenges.filter(c=>c.done).reduce((s,c)=>s+c.points,0)} / 450 points</span></div><section className="panel progress-card"><div><h2>Your learning journey</h2><p>{count} of 3 challenges verified from saved experiments</p></div><div className="progress-track"><div style={{width:`${count/3*100}%`}}/></div></section><div className="challenge-grid">{challenges.map((c,i)=><section className="panel challenge-card" key={c.key}><div className="row between"><span className="icon-square violet"><c.icon size={23}/></span><span className={c.done?'status success':'tag'}>{c.done?'Verified':`${c.points} points`}</span></div><span className="eyebrow">CHALLENGE 0{i+1}</span><h2>{c.title}</h2><p>{c.description}</p><div className="challenge-goal"><CheckCircle2 size={15}/><span>{c.goal}</span></div><button className="button full" onClick={()=>preset(c.key)}>{c.done?'Replay challenge':'Start challenge'}<ArrowRight size={15}/></button></section>)}</div><div className="learning-note"><Info size={20}/><p><b>A useful next question</b>After the Bell challenge, add 0.12 readout error. Does the ideal statevector change? Do the measurement counts change? Separate what the circuit prepares from what the detector reports.</p></div></>;
}
function Roadmap(){const tracks=[{icon:Activity,title:'Advanced physics & quantum optics',items:['Multilevel devices and calibrated pulse distortion','Quantum state tomography','Two-photon HOM interference and multimode optics','FDTD and integrated photonics']},{icon:BrainCircuit,title:'Quantum algorithms & AI',items:['Quantum classifiers and quantum feature maps','Quantum kernels and hybrid networks','Train/validation/test evaluation','General-noise error correction and noisy syndrome cycles']},{icon:Satellite,title:'Space optimization',items:['Satellite contact and ground-station scheduling','Task allocation and power-constrained mission planning','Synthetic constellation coordination','Validated constraints and OR-Tools comparisons']},{icon:Boxes,title:'Supply chain experiments',items:['Capacitated vehicle routing beyond the toy TSP','Live ChainMind and Quantum Cost Intelligence adapters','Multi-site stochastic inventory','Industrial schedules beyond the bounded Operations Lab']}];return <><div className="section-intro"><div><span className="eyebrow">BUILD ON A WORKING FOUNDATION</span><h1>The research roadmap</h1><p>A clear distinction between what works today and what comes next.</p></div><span className="badge">General laboratory release</span></div><section className="panel"><div className="panel-title"><h2><CheckCircle2 size={19}/>Available now</h2><span className="status success">Implemented</span></div><div className="available-list">{['Single-photon quantum interferometry with loss, coherence and detection','Three-qubit bit-flip recovery with an independent logical-error reference','Connected cryogenic, microwave, pulse and readout instruments with Ramsey / echo / calibration','Driven Rabi dynamics with validated Lindblad evolution','Classical Mach–Zehnder bench with power and phase analysis','Editable QUBO and Ising models with five executed solver baselines','Programmable virtual quantum computer with instruction stepping','11 general experiments: Grover, QFT, QPE, VQE, communication and more','Qiskit circuit builder and CPU simulation','PennyLane QAOA for Max-Cut and knapsack','Ocean classical simulated annealing','OR-Tools CP-SAT and exact verification','Operations Lab: synthetic cost, supply, inventory, transport, scheduling, allocation, portfolio, network and TSP comparisons with optimality gaps','Ideal statevectors, Bloch vectors, gate and readout noise','Cancellable jobs, SQLite history and JSON/CSV exports','Learning guides and replayable, evidence-scored challenges'].map(t=><p key={t}><CheckCircle2 size={15}/>{t}</p>)}</div></section><div className="discovery-grid roadmap-grid">{tracks.map(({icon:Icon,title,items})=><section className="panel" key={title}><div className="row between"><span className="icon-square violet"><Icon size={22}/></span><span className="tag">Planned</span></div><h2>{title}</h2><ul>{items.map(i=><li key={i}>{i}</li>)}</ul></section>)}</div><div className="learning-note"><Info size={20}/><p><b>Integration boundaries</b>Orbital Forge and ChainMind are future research contexts. This application uses no production data, spacecraft command systems, cloud quantum accounts, or paid AI services. The learning guide uses curated explanations; a generative AI assistant is planned.</p></div></>}

function LearningGuide({result,close}:{result:Run['result']|undefined;close:()=>void}){
 const [question,setQuestion]=useState(''),[answer,setAnswer]=useState('Choose a topic, or ask about QAOA, noise, qubits, knapsack, or the current result.');
 function respond(text:string){const q=text.toLowerCase();let reply='This local guide has curated explanations for QAOA, noise, qubits, knapsack, and result interpretation. It does not use a generative AI model. Try selecting a topic below.';if(/virtual|program|debug|assembly/.test(q))reply='The virtual computer executes bounded quantum assembly and records an ideal state after each instruction. Step or rewind the debugger to inspect these snapshots. The final-shot histogram is separate and includes configured noise. It does not collapse earlier snapshots. Start with H q0, CX q0,q1, MEASURE ALL on a two-qubit register.';else if(/grover|search/.test(q))reply='Grover starts in uniform superposition, flips the supplied marked state’s phase, then reflects amplitudes around their average. After r iterations the one-marked-state ideal success probability is sin²((2r+1)asin(1/√N)). More iterations are not always better. Run Grover in Experiments and inspect its analytic reference alongside actual samples.';else if(/fourier|qft/.test(q))reply='The quantum Fourier transform changes phase relationships between basis states. For an input |x⟩ it produces amplitudes exp(2πixy/N)/√N. Those amplitudes all have equal magnitude, so a probability histogram alone hides the transform. Inspect the Amplitudes tab and compare the independent classical DFT fidelity.';else if(/teleport|communication|superdense/.test(q))reply='Superdense coding recovers two classical bits using shared entanglement and one transmitted qubit. Teleportation transfers a qubit state using shared entanglement and classical information. This lab simulates both; its teleportation circuit uses coherent corrections in the deferred-measurement equivalent, with ideal receiver-state fidelity calculated from the reduced state. It does not communicate remotely.';else if(/interference/.test(q))reply='H RZ(φ) H converts relative phase into measurement probability. The ideal probability of zero is cos²(φ/2). Run Quantum interference with φ=0 and then φ=π to see the outcome change. Probabilities do not reveal every phase, so compare the amplitude inspector too.';else if(/qaoa|angle|layer/.test(q))reply=guides[0].steps.join('\n\n');else if(/noise|error/.test(q))reply='Readout error flips a reported bit with the configured probability. Gate depolarization mixes the state after a gate. In the circuit builder, the sampled histogram includes both noise settings; the probability bars and Bloch vectors always show the ideal state. Finite shot counts introduce additional sampling fluctuations.';else if(/qubit|bloch|entangl/.test(q))reply='A qubit has complex amplitudes α and β, with |α|² + |β|² = 1. The Bloch sphere represents a single qubit’s reduced state. A pure state lies on the surface; a mixed state lies inside. For an ideal Bell pair, each single-qubit reduced state is maximally mixed, so its Bloch vector is zero.';else if(/knapsack|penalty|slack/.test(q))reply='The lab minimizes E = −Σvᵢxᵢ + A(Σwᵢxᵢ + slack − capacity)². Binary slack bits encode unused capacity. A = sum of all item values + 1, so any integer capacity-equality violation costs more than the maximum possible reward. Samples are still validated against the original capacity constraint.';else if(/result|run|compar|better|speed|advantage/.test(q)){if(!result)reply='Run or open an experiment first. I can describe its actual outputs once they are available in the current lab.';else if(result.kind==='qubo')reply=`This saved QUBO run minimizes the submitted binary energy model. The exact minimum is ${(result as unknown as {exact_energy:number}).exact_energy}. Inspect the five actual solver outputs, absolute energy gaps, and saved coefficients in QUBO Lab. Constraints exist only through the supplied penalties. QAOA is simulated on a classical CPU; these wall times do not demonstrate quantum advantage.`;else if(result.kind==='research')reply=`This bounded research run preserves its input state, noise channel, seed and probabilities in History. Numerical checks: ${JSON.stringify(result.metrics)}. Repetition-code logical I/X outcomes label noise branches, and photon no-click outcomes include loss and detector inefficiency. These are CPU simulations under ideal-operation assumptions.`;else if(result.kind==='connected')reply=`This saved connected-bench run uses the instrument snapshot in History. Its thermal two-level, finite-pulse and readout-assignment approximations are recorded with the result. Exact density predictions and finite-shot samples are separate. Computed diagnostics: ${JSON.stringify(result.metrics)}. It is local CPU simulation, not a hardware calibration.`;else if(result.kind==='physics')reply=`This saved Rabi run uses a rotating-frame two-level Lindblad model. Diagnostics: ${JSON.stringify(result.metrics)}. The deterministic ideal/noisy evolution is distinct from independently sampled readouts at each time point. Frequencies are MHz (cycles per microsecond), and the Hamiltonian includes 2π.`;else if(result.kind==='photonics')reply=`This is a classical coherent-wave interferometer calculation. Actual diagnostics: ${JSON.stringify(result.metrics)}. The displayed meter samples model electronic readout noise, not photon counts. It is not a quantum-optical or physical hardware experiment.`;else if(result.kind==='experiment')reply=`This saved experiment is ${algorithmTitle(result.algorithm)}. Actual computed diagnostics: ${JSON.stringify(result.metrics)}. Ideal diagnostics are calculated from the noiseless state; histogram counts include the configured noise. See the experiment limitations for the interpretation.`;else if(result.kind==='machine')reply=`This executed program used ${result.qubits} qubits and ${result.instructions?.length} instructions. The debugger records ideal pre-measurement states; final counts include the configured noise. Statevector payload: ${result.statevector_bytes} bytes. This is classical simulation.`;else if(result.kind==='circuit')reply=`This actual run used ${result.qubits} qubits, ${result.shots} shots, and circuit depth ${result.depth}. Local simulation took ${result.runtime_s.toFixed(4)} seconds. The ideal probability distribution and sampled frequencies answer different questions: preparation versus observed measurement. Check the noise settings saved with the run.`;else if(result.kind==='business')reply=`This operations run certified a minimized classical objective of ${result.exact_optimum} for ${result.problem}. ${result.solvers?.map(s=>`${s.algorithm}: objective ${s.objective??'unavailable'}.`).join(' ')} The gaps are in the Operations Lab table. This is CPU optimization, not a quantum processor, and it is not a ChainMind or market dataset.`;else reply=`The exact optimum for this saved ${result.problem} instance is ${result.exact_optimum}.\n\n${result.solvers?.map(s=>`${s.algorithm}: objective ${s.objective??'no feasible sample'}, ${s.quality!==null?(100*s.quality).toFixed(1)+'% quality':'quality unavailable'}, ${s.runtime_s.toFixed(4)} seconds.`).join('\n')}\n\nThis is one small CPU experiment. These simulator wall times cannot establish quantum advantage.`;}setAnswer(reply);setQuestion('')}
 return <aside className="learning-drawer"><div className="panel-title"><div><span className="eyebrow">CURATED EXPLANATIONS + RUN EVIDENCE</span><h2><MessageCircle size={19}/>Learning guide</h2></div><button className="icon-button" aria-label="Close learning guide" onClick={close}><X size={18}/></button></div><p className="caption">Local reference guide · no AI model or cloud service</p><div className="guide-topics">{['Virtual computer programs','Grover search','Fourier transform','Quantum communication','Understand noise','Qubits & Bloch vectors','Explain QAOA','Interpret this result'].map(t=><button className="button small" key={t} onClick={()=>respond(t)}>{t}</button>)}</div><div className="guide-answer">{answer.split('\n').map((p,i)=><p key={i}>{p}</p>)}</div><form onSubmit={e=>{e.preventDefault();respond(question)}}><input aria-label="Ask the learning guide" value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Ask about the current result…"/><button className="icon-button" aria-label="Ask guide" type="submit"><Send size={18}/></button></form></aside>
}
