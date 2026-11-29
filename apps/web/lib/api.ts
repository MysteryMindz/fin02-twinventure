export const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
export async function request<T>(path: string, body?: unknown): Promise<T> {
  const ctrl=new AbortController();const timer=setTimeout(()=>ctrl.abort(),90000);
  try {
    const response=await fetch(`${API}${path}`, {method:body===undefined?"GET":"POST", headers:{"Content-Type":"application/json"},body:body===undefined?undefined:JSON.stringify(body),signal:ctrl.signal,cache:"no-store"});
    if(!response.ok){const msg=await response.text(); throw new Error(`API ${response.status}: ${msg.slice(0,300)}`);}
    return await response.json() as T;
  } catch(e) {if(e instanceof Error && e.name==="AbortError")throw new Error("Request timed out. Check the API and try fewer simulation paths.");throw e;}
  finally {clearTimeout(timer);}
}
export async function requestText(path:string,body:unknown):Promise<string>{
  const response=await fetch(`${API}${path}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  if(!response.ok)throw new Error(`API ${response.status}: ${await response.text()}`);
  return response.text();
}
export function downloadText(text:string,filename:string,mime="text/plain"){
  const blob=new Blob([text],{type:mime});const href=URL.createObjectURL(blob);const a=document.createElement("a");a.href=href;a.download=filename;a.click();URL.revokeObjectURL(href);
}
