import {useState} from 'react';
import {Plus,Trash2} from 'lucide-react';

type Props={name:string;value:string;change:(s:string)=>void};

export function ComponentEditor({value,change}:Omit<Props,'name'>){
 const [op,operation]=useState('BS'),[a,first]=useState(0),[b,second]=useState(1),[amount,set]=useState(.5);
 const bs=op==='BS';
 return <fieldset className="wb-editor"><legend>Optical circuit</legend>
 <label>Component<select value={op} onChange={e=>operation(e.target.value)}><option value="BS">Beam splitter</option><option value="P">Phase shifter</option></select></label>
 <div className="wb-pair"><label>Mode A<input type="number" min="0" max="5" value={a} onChange={e=>first(+e.target.value)}/></label>
 {bs&&<label>Mode B<input type="number" min="0" max="5" value={b} onChange={e=>second(+e.target.value)}/></label>}</div>
 <label>{bs?'Transmission':'Phase in radians'}<input type="number" step="any" value={amount} onChange={e=>set(+e.target.value)}/></label>
 <button className="button small" disabled={bs&&(a===b||amount<0||amount>1)} onClick={()=>change([value.trim(),bs?'BS '+a+' '+b+' '+amount:'P '+a+' '+amount].filter(Boolean).join('\n'))}><Plus size={14}/>Append component</button>
 <button className="text-button" disabled={!value.trim()} onClick={()=>change(value.trim().split('\n').slice(0,-1).join('\n'))}>Remove last component</button></fieldset>
}

const defaults:Record<string,Record<string,number>>={
 links:{a:0,b:1,km:10,depolarization:.03},
 pulses:{duration_us:.1,drive_mhz:5,phase_rad:0},
 activities:{satellite:1,station:1,start:0,duration:1,value:1,units:1}
};
const unit:Record<string,string>={links:'link',pulses:'pulse',activities:'activity'};
export function RowEditor({name,value,change}:Props){
 let data:Record<string,number>[];
 try{
  data=JSON.parse(value);
  if(!Array.isArray(data)||!data.every(x=>!!x&&typeof x==='object'))return null;
 }catch{return null}
 const patch=(i:number,key:string,v:number)=>change(JSON.stringify(data.map((row,j)=>i===j?{...row,[key]:v}:row)));
 return <details className="wb-editor"><summary>Edit {name} individually</summary>
 {data.map((row,i)=><fieldset className="wb-editor" key={i}><legend>{unit[name]} {i+1}</legend>
 <div className="wb-pair">{Object.entries(defaults[name]).map(([k,initial])=><label key={k}>{k.replaceAll('_',' ')}<input type="number" step="any" value={row[k]??initial} onChange={e=>patch(i,k,Number(e.target.value))}/></label>)}</div>
 <button className="text-button" aria-label={'Remove '+unit[name]+' '+(i+1)} onClick={()=>change(JSON.stringify(data.filter((_,j)=>i!==j)))}><Trash2 size={14}/>Remove</button>
 </fieldset>)}
 <button className="button small" onClick={()=>change(JSON.stringify([...data,defaults[name]]))}><Plus size={14}/>Add {unit[name]}</button></details>
}

export function parseNumericCSV(raw:string){
 const lines=raw.trim().split(/\r?\n/);
 if(!lines.length||lines.length>240||!lines[0])throw Error('Use at most 240 numeric CSV rows without headers.');
 return lines.map((line,i)=>line.split(',').map(cell=>{
  if(!cell.trim()||!Number.isFinite(Number(cell)))throw Error('Expected numeric values in row '+(i+1));
  return Number(cell);
 }));
}
