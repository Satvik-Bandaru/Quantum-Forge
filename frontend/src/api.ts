export class ApiError extends Error {
  constructor(message:string,readonly status:number,readonly code?:string){
    super(message);
    this.name='ApiError';
  }
}

export async function api<T>(path:string,options:RequestInit={}):Promise<T>{
  const response=await fetch('/api'+path,{...options,headers:{'Content-Type':'application/json',...options.headers}});
  if(!response.ok){
    const data=await response.json().catch(()=>({detail:response.statusText}));
    const detail=data?.detail;
    const message=Array.isArray(detail)
      ? detail.map((issue:{loc:(string|number)[];msg:string})=>`${issue.loc.join('.')}: ${issue.msg}`).join(' · ')
      : typeof detail==='string'&&detail||'Request failed';
    throw new ApiError(message,response.status,typeof data?.error_code==='string'?data.error_code:undefined);
  }
  return response.json();
}
export function download(name:string,content:string,type='application/json'){
  const url=URL.createObjectURL(new Blob([content],{type}));const link=document.createElement('a');link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}

// Compare meaning, not JSON property insertion order or unused gate defaults.
export function sameConfig(a:unknown,b:unknown):boolean {
  function canonical(value:unknown):unknown {
    if(Array.isArray(value))return value.map(canonical);
    if(value!==null&&typeof value==='object'){
      const object=value as Record<string,unknown>;
      return Object.fromEntries(Object.keys(object).sort().filter(k=>object[k]!==undefined&&object[k]!==null&&!(k==='angle'&&typeof object.name==='string'&&!['RX','RY','RZ','P','CP'].includes(object.name))).map(k=>[k,canonical(object[k])]));
    }
    return value;
  }
  return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
}
