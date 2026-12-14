import {useState} from 'react';
import type {Run,StudyConfig} from './types';
import {api,download} from './api';

type Advice={note:string;evidence:string[];design:StudyConfig;generated?:string};
export default function Advisor({history,load}:{history:Run[];load:(c:StudyConfig)=>void}){
 const [run,R]=useState(''),[question,Q]=useState('How should I compare uncertainty across seeds?');
 const [model,M]=useState(false),[data,D]=useState<Advice|null>(null),[error,F]=useState(''),[busy,B]=useState(false);
 async function ask(){
  F('');B(true);D(null);
  try{D(await api<Advice>('/advisor',{method:'POST',body:JSON.stringify({question,run,language_model:model})}))}
  catch(e){F(String(e))}
  finally{B(false)}
 }
 return <details className="panel wb" style={{marginBottom:16}}><summary>Research assistant · inspect evidence and design a study</summary>
 <p>Local text retrieval and evidence tools. The optional offline model receives your question and evidence on this computer. It cannot run experiments or contact a provider.</p>
 <label>Saved evidence<select disabled={busy} value={run} onChange={e=>{R(e.target.value);D(null)}}><option value="">Concepts and a starter design</option>
 {history.map(r=><option value={r.id} key={r.id}>{r.kind} · {r.id.slice(0,8)} · {r.status}</option>)}</select></label>
 <label>Research question<textarea disabled={busy} value={question} onChange={e=>{Q(e.target.value);D(null)}}/></label>
 <label><input type="checkbox" style={{width:20}} disabled={busy} checked={model} onChange={e=>M(e.target.checked)}/>Include offline Ollama explanation</label>
 <button className="button" disabled={busy} onClick={ask}>Analyze evidence</button>
 {error&&<p role="alert">{error}</p>}
 {data&&<><h3>Reference note</h3><p>{data.note}</p><h3>Record evidence</h3>{data.evidence.map((s,i)=><p key={i}>{s}</p>)}
 {data.generated&&<><h3>Unverified model explanation</h3><p>{data.generated}</p></>}
 <h3>Proposed study · {data.design.engine}</h3><pre>{JSON.stringify(data.design,null,2)}</pre>
 <button className="button" onClick={()=>load(data.design)}>Load into designer</button>
 <button className="button" onClick={()=>download('study.json',JSON.stringify(data.design,null,2))}>Download study design</button></>}
 </details>
}
