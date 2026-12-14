import {useState} from 'react';
import {api} from './api';

export default function Provider(){
 const [device,D]=useState(''),[task,T]=useState(''),[shots,S]=useState(128);
 const [data,R]=useState(''),[busy,B]=useState(false);
 async function call(operation:string){
  const approval=operation==='submit'?'PAY '+shots+' '+device:'';
  if(approval&&!window.confirm('Approve one potentially billable Braket Bell task with '+shots+' shots on '+device+'? Check provider pricing first.'))return;
  B(true);
  try{
   const result=await api<{task?:string}>('/provider',{method:'POST',headers:{'X-QF-Provider':'braket'},
    body:JSON.stringify({operation,device,task,shots,approval})});
   if(result.task)T(result.task);
   R(JSON.stringify(result,null,2));
  }catch(e){R(String(e))}
  finally{B(false)}
 }
 return <details className="panel wb" style={{marginBottom:16}}><summary>External hardware · Amazon Braket</summary>
 <p>Off by default. Configure the AWS credential chain and region locally as described in docs/provider.md. Never paste a key here. Discovery lists provider-reported simulators and hardware. Pricing applies to remote tasks. Keep your task ARN to check status later.</p>
 <button className="button" disabled={busy} onClick={()=>call('discover')}>Discover devices</button>
 <label>Device ARN<input value={device} onChange={e=>D(e.target.value)}/></label>
 <label>Bell shots<input type="number" value={shots} onChange={e=>S(+e.target.value)}/></label>
 <div className="row wb-wrap"><button className="button" disabled={busy||!device} onClick={()=>call('inspect')}>Inspect device</button>
 <button className="button" disabled={busy||!device} onClick={()=>call('submit')}>Review paid submission</button></div>
 <label>Task ARN<input value={task} onChange={e=>T(e.target.value)}/></label>
 <button className="button" disabled={busy||!task} onClick={()=>call('track')}>Check task and compare</button>
 {data&&<pre role="status">{data}</pre>}</details>
}
