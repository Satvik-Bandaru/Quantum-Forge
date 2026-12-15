import {useState,useEffect} from 'react';
import type {StudyConfig,Run} from './types';
import Advisor from './Advisor';
import {api} from './api';
import './workbench.css';

const presets:Record<string,[object,object]>={
 photons:[{experiment:'hom',shots:512},{transmission:[.25,.5,.75],contrast:[1,.5]}],
 physics:[{points:101},{drive_mhz:[.5,1],detuning_mhz:[0,.25]}],
 photonics:[{},{phase_rad:[0,1.57,3.14],upper_transmission:[1,.7]}],
 circuit:[{qubits:1,gates:[{name:'X',target:0}]},{readout_error:[0,.1,.2]}],
 machine:[{program:'H q0\nCX q0,q1\nMEASURE ALL'},{gate_error:[0,.05]}],
 experiment:[{algorithm:'interference'},{phi:[0,1.57,3.14]}],
 optimization:[{iterations:10},{layers:[1,2]}],
 qubo:[{matrix:[[-1,2],[0,-1]],iterations:10},{layers:[1,2]}]
};
type Stat={metric:string;point:Record<string,number>;n:number;mean:number;sd:number|null;sem:number|null};
const fmt=(v:number|null)=>v==null?'—':Number(v.toPrecision(5));
function stats(run:Run|null):Stat[]{return (run?.result as unknown as {summary?:Stat[]})?.summary||[]}
function point(s:Stat){return Object.entries(s.point).sort().map(([k,v])=>k+' = '+v).join(', ')||'Base'}

export function Downloads({run,formats=['json','csv']}:{run:Run;formats?:string[]}){
 return <div className="row wb-wrap"><span className="tag">Saved · {run.id.slice(0,8)}</span>{formats.map(f=><a className="button small" key={f} href={'/api/history/'+run.id+'/export?format='+f} download>{f.toUpperCase()}</a>)}</div>
}

export default function StudyCenter({run,history,start,open,busy,resume}:{run:Run|null;history:Run[];start:(c:StudyConfig)=>void;open:(id:string)=>void;busy:boolean;resume:(id:string)=>void}){
 const [project,P]=useState('Interference'),[title,T]=useState('Coupler scan'),[method,M]=useState('Compare outcomes at each grid point across independent seeds.');
 const [engine,E]=useState('photons'),[base,B]=useState(JSON.stringify(presets.photons[0])),[axes,A]=useState(JSON.stringify(presets.photons[1]));
 const [seeds,S]=useState('42, 100, 200'),[repeat,R]=useState(1),[error,F]=useState(''),[metric,K]=useState('center_frequency'),[ref,H]=useState<Run|null>(null);
 const studies=history.filter(h=>h.kind==='study');
 const config=run?.config as StudyConfig|undefined;
 const metrics=[...new Set(stats(run).map(s=>s.metric))],key=metrics.includes(metric)?metric:metrics[0];
 const rows=stats(run).filter(s=>s.metric===key),scale=Math.max(...rows.map(r=>Math.abs(r.mean)),1e-12);
 function load(d:StudyConfig){
  P(d.project);T(d.title);M(d.methodology);E(d.engine);B(JSON.stringify(d.base));A(JSON.stringify(d.axes));S(d.seeds.join(', '));R(d.repeats);H(null);F('');
 }
 useEffect(()=>{if(config)load(config)},[run?.id]);
 async function importStudy(file:File){
  try{
   if(file.size>4000000)throw Error('Import a study JSON file under 4 MB.');
   const item=JSON.parse(await file.text());
   const design=item.config??item;
   const checked=await api<StudyConfig>('/studies/validate',{method:'POST',body:JSON.stringify(design)});
   load(checked);
  }catch(e){F(String(e))}
 }
 function submit(){
  try{
   if(!/^\s*\d+(\s*,\s*\d+)*\s*$/.test(seeds))throw Error('Enter comma-separated integer seeds.');
   F('');start({project,title,methodology:method,engine,base:JSON.parse(base),axes:JSON.parse(axes),seeds:seeds.split(',').map(Number),repeats:repeat});
  }catch(e){F(String(e))}
 }
 return <><div className="section-intro"><div><span className="eyebrow">REPRODUCIBLE EXPERIMENTS</span><h1>Research Experiment Center</h1><p>Design a grid, run trials in the background and compare saved estimates.</p></div></div>
 <Advisor history={history} load={load}/>
 <div className="wb-grid"><section className="panel wb"><h2>Experiment designer</h2><details><summary>Import a study or design</summary><label>Study JSON<input type="file" accept=".json" onChange={e=>{if(e.target.files?.[0])importStudy(e.target.files[0])}}/></label></details>
 <label>Research project<input list="projects" value={project} onChange={e=>P(e.target.value)}/></label>
 <datalist id="projects">{[...new Set(studies.map(s=>(s.config as StudyConfig).project))].map(p=><option key={p}>{p}</option>)}</datalist>
 <label>Study title<input value={title} onChange={e=>T(e.target.value)}/></label>
 <label>Methodology<textarea value={method} onChange={e=>M(e.target.value)}/></label>
 <label>Engine<select value={engine} onChange={e=>{const v=e.target.value;E(v);B(JSON.stringify(presets[v][0]));A(JSON.stringify(presets[v][1]))}}>{Object.keys(presets).map(v=><option key={v}>{v}</option>)}</select></label>
 <label>Fixed inputs · JSON<textarea value={base} onChange={e=>B(e.target.value)}/></label>
 <label>Sweep axes · JSON<textarea rows={3} value={axes} onChange={e=>A(e.target.value)}/></label>
 <label>Starting seeds<input value={seeds} onChange={e=>S(e.target.value)}/></label>
 <label>Repeats per seed<input type="number" min={1} max={8} value={repeat} onChange={e=>R(+e.target.value)}/></label>
 <p>Each repeat increments its seed. Use disjoint ranges and up to 96 trials across four axes.</p>
 {error&&<p role="alert">{error}</p>}<button className="button primary" disabled={busy} onClick={submit}>Run study</button></section>
 <div className="wb"><section className="panel wb"><h2>{config?config.project+' / '+config.title:'Across-seed estimates'}</h2>
 {!run?<p>Run the preset to measure how splitter transmission and photon overlap change the coincidence rate. Each row compares repeated trials at one setting.</p>:<>
 <p>{config?.methodology} · {run.status}</p>
 <details><summary>Saved design and software</summary><pre>{JSON.stringify({config,versions:run.result?.versions},null,2)}</pre></details>
 <Downloads run={run} formats={['json','csv','md','html']}/>
 {run.status!=='completed'&&run.status!=='running'&&<button className="button" disabled={busy} onClick={()=>resume(run.id)}>Resume saved trials</button>}
 {rows.length>0&&<>
 <label>Measure<select value={key} onChange={e=>K(e.target.value)}>{metrics.map(k=><option key={k}>{k}</option>)}</select></label>
 <label>Compare with saved study<select value={ref?.id||''} onChange={e=>e.target.value?api<Run>('/history/'+e.target.value).then(H).catch(e=>F(String(e))):H(null)}><option value="">No reference</option>{studies.filter(s=>s.id!==run.id&&s.status==='completed'&&(s.config as StudyConfig).engine===config?.engine).map(h=><option key={h.id} value={h.id}>{(h.config as StudyConfig).title} · {h.id.slice(0,8)}</option>)}</select></label>
 {ref&&<details><summary>Reference design</summary><pre>{JSON.stringify(ref.config,null,2)}</pre></details>}
 <div className="table-scroll"><table><thead><tr>{['Setting','n','Mean','SD','SEM',...(ref?['Δ mean']:[])].map(k=><th key={k}>{k}</th>)}</tr></thead><tbody>{rows.map(s=>{
 const other=stats(ref).find(o=>o.metric===s.metric&&point(s)===point(o));
 return <tr key={point(s)}><td>{point(s)}</td><td>{s.n}</td><td>{fmt(s.mean)}<div className="wb-bar" style={{width:100*Math.abs(s.mean)/scale+'%'}}/></td><td>{fmt(s.sd)}</td><td>{fmt(s.sem)}</td>{ref&&<td>{other?fmt(s.mean-other.mean):'—'}</td>}</tr>})}</tbody></table></div>
 <p>Bars show absolute means. Δ compares matching settings with the reference. Check fixed inputs before interpreting differences.</p>
 {run.result?.limitations.map(s=><p key={s}>{s}</p>)}</>}</>}</section>
 <section className="panel wb"><h2>Project notebook</h2><p>Enter a project name to filter recent studies, or clear the field to show all.</p>
 {studies.filter(h=>!project||(h.config as StudyConfig).project===project).map(h=><button key={h.id} className="button" onClick={()=>open(h.id)}>{(h.config as StudyConfig).title} · {h.status} · {h.id.slice(0,8)}</button>)}</section></div></div></>
}
