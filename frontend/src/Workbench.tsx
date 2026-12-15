import {useEffect,useState} from 'react';
import Provider from './Provider';
import {api,sameConfig} from './api';
import type {Run,LabConfig} from './types';
import {Downloads} from './StudyCenter';
import {LabMetric,Scope} from './LabCommon';

type Values=Record<string,unknown>;
type Field={enum?:string[];minimum?:number;maximum?:number;description?:string};
interface Module {id:string;lessons?:Record<string,[string,string]>;title:string;description:string;presets:Record<string,Values>;fields:Record<string,Field>}
type Network={nodes:string[];edges:[number,number][]};
function Topology({nodes,edges}:Network){
 const coords=nodes.map((_,i)=>{const t=Math.PI*2*i/nodes.length;return [200+134*Math.cos(t),100+74*Math.sin(t)]});
 return <svg role="img" aria-label={'Connections '+edges.map(([a,b])=>nodes[a]+' to '+nodes[b]).join(', ')} viewBox="0 0 400 200" style={{maxHeight:230}}>
 {edges.map(([a,b],i)=><line key={i} x1={coords[a][0]} y1={coords[a][1]} x2={coords[b][0]} y2={coords[b][1]} stroke="#917bdf" strokeWidth="2"/>)}
 {nodes.map((n,i)=><g key={i} transform={'translate('+coords[i].join(',')+')'}><circle r="17" fill="#182e41" stroke="#6cded0"/><text textAnchor="middle" fill="white" y="4" fontSize="11">{n}</text></g>)}
 </svg>
}
interface Output {network?:Network;density?:number[][][];metrics:Values;tables:Record<string,Values[]>;plots?:{table:string;x:string;lines:string[];label:string}[];limitations:string[]}
const label=(s:string)=>s.replaceAll('_',' ');
const display=(v:unknown)=>v==null?'—':typeof v==='number'?Number(v.toPrecision(6)):typeof v==='object'?JSON.stringify(v):String(v);
const format=(inputs:Values)=>Object.fromEntries(Object.entries(inputs).map(([k,v])=>[k,typeof v==='string'?v:JSON.stringify(v)]));
const colors=['#65decf','#ad9bff','#f4b970','#ec87aa','#7db2ff'];

function Grid({rows,title}:{rows:Values[];title:string}){
 const keys=[...new Set(rows.flatMap(x=>Object.keys(x)))];
 if(!rows.length)return null;
 return <><h3>{title}</h3><div className="table-scroll" tabIndex={0} role="region" aria-label={title}><table><thead><tr>{keys.map(k=><th scope="col" key={k}>{label(k)}</th>)}</tr></thead>
 <tbody>{rows.map((r,i)=><tr key={i}>{keys.map(k=><td key={k}>{display(r[k])}</td>)}</tr>)}</tbody></table></div></>
}

export default function Workbench({run,history,start,busy}:{run:Run|null;history:Run[];start:(config:LabConfig)=>void;busy:boolean}){
 const [labs,setLabs]=useState<Module[]>([]),[lab,L]=useState(''),[preset,P]=useState(''),[inputs,I]=useState<Record<string,string>>({}),[error,F]=useState('');
 const [passed,grades]=useState<string[]>([]);
 useEffect(()=>{if(lab==='academy')api<string[]>('/academy').then(grades).catch(e=>F(String(e)))},[lab,run?.id]);
 const active=labs.find(m=>m.id===lab);
 const c=run?.config as LabConfig|undefined;
 const output=c?.lab===lab?run?.result as unknown as Output:null;
 const fields=active?.presets[preset]||{};
 function choose(m:Module,p=Object.keys(m.presets)[0],initial=m.presets[p]){
  L(m.id);P(p);I(format(initial));F('');
 }
 useEffect(()=>{api<Module[]>('/labs').then(setLabs).catch(e=>F(String(e)))},[]);
 useEffect(()=>{if(labs.length){const m=labs.find(l=>l.id===c?.lab)||labs[0];choose(m,m.lessons?String(c?.inputs.lesson):undefined,c?.inputs)}},[labs,run?.id]);
 function set(key:string,value:string){I(current=>({...current,[key]:value}))}
 function submit(){
  try{
   const values=Object.fromEntries(Object.entries(inputs).map(([k,v])=>{
    if(typeof fields[k]==='string')return [k,v];
    try{return [k,JSON.parse(v)]}catch{throw Error('Invalid JSON or number in '+label(k))}
   }));
   F('');start({lab,inputs:values});
  }catch(e){F(String(e))}
 }
 async function upload(file:File){
  try{
   if(file.size>220000)throw Error('Use files under 220 KB.');
   const raw=await file.text();
   const data=JSON.parse(raw);
   const source=data?.config?.inputs||data;
   if(!source||Array.isArray(source)||typeof source!=='object'||Object.keys(source).some(k=>!(k in fields)))throw Error('Choose a JSON input object matching this lab.');
   I(format({...fields,...source}));F('');
  }catch(e){F(String(e))}
 }
 return <><div className="section-intro"><div><span className="eyebrow">ADVANCED LABS · LOCAL COMPUTATION</span><h1>{active?.title||'Advanced Labs'}</h1><p>{active?.description}</p></div></div>
 <Provider/>
 <div className="wb-grid"><section className="panel wb">
 <label>Laboratory<select aria-label="Laboratory" value={lab} onChange={e=>choose(labs.find(m=>m.id===e.target.value)!)}>{labs.map(m=><option key={m.id} value={m.id}>{m.title}</option>)}</select></label>
 {active&&<>
 <label>{active.lessons?"Lesson":"Example"}<select aria-label="Example" value={preset} onChange={e=>choose(active,e.target.value)}>{Object.keys(active.presets).map(k=><option key={k} value={k}>{passed.includes(k)?"✓ ":""}{k}</option>)}</select></label>
 <details><summary>Import inputs or exported run</summary><input type="file" aria-label="Import lab JSON" accept=".json" onChange={e=>{if(e.target.files?.[0])upload(e.target.files[0])}}/><p>JSON input fields replace the selected example. Imported data is stored in local history when executed.</p></details>
 {active.lessons&&<><h3>{passed.length} of {Object.keys(active.lessons).length} passed</h3><p>{active.lessons[preset][0]}</p><strong>{active.lessons[preset][1]}</strong></>}
 {Object.entries(fields).filter(([k])=>!active.lessons||k===(preset.includes('Code /')?'assembly':'prediction')).map(([k,v])=>{
 const f=active.fields[k]||{},bind={value:inputs[k]??'',onChange:(e:{target:{value:string}})=>set(k,e.target.value)};
 const options=f.enum||(typeof v==='boolean'?['true','false']:null);
 return <label key={k}>{label(k)}
 {options?<select {...bind}>{options.map(o=><option key={o}>{o}</option>)}</select>:
 typeof v==='number'?<input type="number" step="any" min={f.minimum} max={f.maximum} {...bind}/>:
 <textarea rows={Math.min(10,Math.max(2,Math.ceil(bind.value.length/36),bind.value.split('\n').length))} spellCheck={false} {...bind}/>}
 {f.description&&<small>{f.description}</small>}</label>
 })}
 <button className="button primary" disabled={busy} onClick={submit}>Run model</button>
 </>}
 {error&&<p role="alert">{error}</p>}
 </section><section className="panel wb">
 {output&&run?<><Downloads run={run}/>
 {!sameConfig(format(c!.inputs),inputs)&&<p>Controls changed. Results below belong to the saved inputs.</p>}
 <h2>Computed results</h2><div className="wb-metrics">{Object.entries(output.metrics).map(([k,v])=><LabMetric key={k} label={label(k)} value={v}/>)}</div>
 {output.network&&<Topology {...output.network}/>}
 {output.density&&<><h3>Density magnitude · row and column in basis order</h3><div style={{display:'grid',gridTemplateColumns:'repeat('+output.density.length+',1fr)',maxWidth:380}}>{output.density.flatMap((row,i)=>row.map((v,j)=><div key={i+'-'+j} style={{aspectRatio:1,background:'rgba(101,222,207,'+Math.hypot(...v)+')',border:'1px solid #223146'}} title={i+','+j+' · '+v.join(' + i ')}/>))}</div></>}
 {output.plots?.map(p=><Scope key={p.table+p.label} data={output.tables[p.table] as Record<string,number>[]} x={p.x} xLabel={label(p.x)} yLabel={p.label} lines={p.lines.map((k,i)=>({key:k,name:label(k),color:colors[i%colors.length]}))}/>)}
 {Object.entries(output.tables).map(([name,rows])=><Grid key={name} rows={rows} title={name}/>)}
 <h3>Model boundaries</h3>{output.limitations.map(l=><p key={l}>{l}</p>)}
 <details><summary>Inputs, software and complete evidence</summary><pre>{JSON.stringify(run,null,2)}</pre></details></>:<>
 <h2>Run a local experiment</h2><p>Start with a working example or edit its inputs. Lists and objects use JSON. Each saved run includes inputs, results, model limits and software versions.</p>
 <h3>Available examples</h3>{active&&Object.keys(active.presets).map(p=><button key={p} className="button" onClick={()=>choose(active,p)}>{p}</button>)}
 <p>{history.filter(r=>r.kind==='lab'&&(r.config as LabConfig).lab===lab&&r.status==='completed').length} completed in recent history</p></>}
 </section></div></>
}
