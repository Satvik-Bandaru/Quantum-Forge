import {useState} from 'react';
import {Boxes,Info,Play} from 'lucide-react';
import {Exports,Field} from './Optimization';
import type {BusinessConfig,Mode,Run} from './types';
import './operations.css';

export type {BusinessConfig};
export const BUSINESS_PROBLEMS = [
  {id:'cost',label:'Production-mix cost',note:'Integer linear profit model. Objective stored as negative profit.'},
  {id:'supply',label:'Supplier selection',note:'Fixed opening costs plus unit costs. Demand is met exactly.'},
  {id:'inventory',label:'Inventory replenishment',note:'Finite horizon, no backorders, no salvage value.'},
  {id:'transportation',label:'Shipment planning',note:'Balanced transportation problem.'},
  {id:'warehouse',label:'Two-dock scheduling',note:'P2||Cmax makespan. Not a warehouse digital twin.'},
  {id:'production',label:'Single-machine scheduling',note:'Weighted tardiness. Not a job shop.'},
  {id:'allocation',label:'Resource allocation',note:'0-1 knapsack. A small QUBO is enumerated classically.'},
  {id:'finance',label:'Project portfolio demo',note:'Synthetic risk penalty. Not investment advice.'},
  {id:'network',label:'Industrial network flow',note:'One supply node and one demand node.'},
  {id:'routing',label:'Delivery-route toy',note:'Symmetric TSP, at most 8 cities. Not capacitated vehicle routing.'},
] as const;

export const initialBusiness:BusinessConfig={problem:'transportation',seed:42,shots:400};

interface BusinessSolver {
  algorithm:string;family:string;objective:number;absolute_gap:number;relative_gap:number;
  feasible:boolean;runtime_s:number;solution:number[];
}
interface BusinessResult {
  kind:'business';problem:string;schema_version:string;exact_optimum:number;
  natural_objective:{name:string;sense:string;value:number};
  solvers:BusinessSolver[];limitations:string[];
  classical_agreement:{methods:string[];certified:boolean;max_abs_difference:number};
  quantum_formulation:{available:boolean;execution?:string;matches_exact_cost?:boolean;variables?:number;reason?:string};
  instance:Record<string,unknown>;
}

function format(value:number){
  if(!Number.isFinite(value))return '—';
  const rounded=Math.abs(value)<1e-9?0:value;
  return rounded.toFixed(Math.abs(rounded)>=100?1:4).replace(/\.?0+$/,'').replace('-','−');
}

export default function OperationsLab({config,setConfig,run,start,busy,mode}:{
  config:BusinessConfig;setConfig:(config:BusinessConfig)=>void;run:Run|null;
  start:(config:BusinessConfig)=>void;busy:boolean;mode:Mode;
}){
  const [error,setError]=useState('');
  const [raw,setRaw]=useState('');
  const current=run?.kind==='business'?run:null;
  const result=current?.status==='completed'&&current.result?.kind==='business'?current.result as unknown as BusinessResult:null;
  const selected=BUSINESS_PROBLEMS.find(item=>item.id===config.problem)??BUSINESS_PROBLEMS[3];
  function change(patch:Partial<BusinessConfig>){setConfig({...config,...patch,instance:undefined});setError('')}
  function execute(){
    if(!Number.isInteger(config.seed)||config.seed<0||config.seed>2147483647){setError('Seed must be an integer from 0 to 2147483647.');return}
    if(!Number.isInteger(config.shots)||config.shots<50||config.shots>2000){setError('Annealing proposals must be an integer from 50 to 2000.');return}
    let instance=config.instance;
    if(raw.trim()){
      try{const parsed=JSON.parse(raw);if(parsed===null||typeof parsed!=='object'||Array.isArray(parsed))throw new Error('Instance JSON must be an object.');instance=parsed as Record<string,unknown>}
      catch(e){setError((e as Error).message);return}
    }
    setError('');
    const next:BusinessConfig={problem:config.problem,seed:config.seed,shots:config.shots,...(instance?{instance}:{})};
    setConfig(next);
    start(next);
  }
  return <div className="ops-layout">
    <section className="panel ops-controls">
      <div className="panel-title"><div><span className="eyebrow">CLASSICAL OPERATIONS</span><h2><Boxes size={16}/>Operations Lab</h2></div></div>
      <p className="caption">Synthetic planning demos. Every optimum below is certified by a classical solver. Heuristic gaps are measured, not hidden.</p>
      <Field label="Problem">
        <select value={config.problem} onChange={e=>{setRaw('');change({problem:e.target.value})}}>
          {BUSINESS_PROBLEMS.map(item=><option key={item.id} value={item.id}>{item.label}</option>)}
        </select>
      </Field>
      <p className="caption">{selected.note}</p>
      <div className="lab-form-grid">
        <Field label="Seed" hint="Rebuilds the synthetic instance"><input type="number" value={config.seed} onChange={e=>change({seed:Number(e.target.value)})}/></Field>
        <Field label="Annealing proposals" hint="Classical Metropolis steps, not shots"><input type="number" value={config.shots} onChange={e=>change({shots:Number(e.target.value)})}/></Field>
      </div>
      <Field label="Optional instance JSON" hint="Leave empty to generate a bounded instance from the seed">
        <textarea value={raw} rows={6} spellCheck={false} onChange={e=>setRaw(e.target.value)} placeholder='{"supply":[5,4],"demand":[3,6],"cost":[[2,3],[4,1]]}'/>
      </Field>
      {error&&<p className="notice" role="alert">{error}</p>}
      <button className="button primary" disabled={busy} onClick={execute}><Play size={15}/>{busy?'Running':'Run comparison'}</button>
    </section>
    <div className="ops-results">
      <div className="ops-banner"><Info size={16}/> <span><strong>Not quantum hardware.</strong> HiGHS, OR-Tools, dynamic programming and simulated annealing run on this CPU. ChainMind and Quantum Cost Intelligence are not connected. {mode==='Research'?'Relative gap = (heuristic − certified minimum) / max(|certified minimum|, 1).':'A positive gap means the heuristic was worse than the certified minimum.'}</span></div>
      {!result?<section className="panel"><h3>No operations result yet</h3><p className="caption">Run a problem to see the certified cost, the heuristic gaps, and the instance that was actually solved.</p></section>:<>
        <section className="panel">
          <div className="panel-title"><div><span className="eyebrow">{result.schema_version} · {result.problem.toUpperCase()}</span><h2>Certified comparison</h2></div>{current&&<Exports run={current}/>}</div>
          <div className="lab-metrics">
            <div className="lab-metric"><span>Minimized objective</span><b>{format(result.exact_optimum)}</b></div>
            <div className="lab-metric"><span>{result.natural_objective.name}</span><b>{format(result.natural_objective.value)}</b><small>{result.natural_objective.sense}</small></div>
            <div className="lab-metric"><span>Cross-check</span><b>{result.classical_agreement.certified?'Certified':'Not certified'}</b><small>{result.classical_agreement.methods.join(' · ')}</small></div>
          </div>
          <div className="table-scroll"><table className="ops-table"><thead><tr><th>Method</th><th>Family</th><th>Minimized objective</th><th>Absolute gap</th><th>Relative gap</th><th>Solution</th></tr></thead>
            <tbody>{result.solvers.map(solver=><tr key={solver.algorithm}><td><b>{solver.algorithm}</b></td><td>{solver.family}</td><td className="numeric">{format(solver.objective)}</td><td className={solver.absolute_gap===0?'ops-gap-zero':'ops-gap-pos'}>{format(solver.absolute_gap)}</td><td className="numeric">{format(solver.relative_gap)}</td><td className="ops-solution">{solver.solution.join(', ')}</td></tr>)}</tbody>
          </table></div>
          {result.quantum_formulation.available?<p className="caption">Binary encoding used {result.quantum_formulation.variables} variables and was enumerated classically. It matched the certified cost: {String(result.quantum_formulation.matches_exact_cost)}. {result.quantum_formulation.execution}</p>:<p className="caption">{result.quantum_formulation.reason}</p>}
        </section>
        <section className="panel"><h3>Solved instance</h3><pre className="ops-solution">{JSON.stringify(result.instance,null,2)}</pre></section>
        <section className="panel"><h3>Limitations</h3><ul>{result.limitations.map(item=><li key={item}>{item}</li>)}</ul></section>
      </>}
    </div>
  </div>;
}
