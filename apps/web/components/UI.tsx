"use client";
import type {ReactNode} from "react";
import { CheckCircle2, AlertTriangle } from "lucide-react";
export const money=(n?:number|null)=>n==null?"—":new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:0}).format(n);
export const fmt=(n?:number|null)=>n==null?"—":new Intl.NumberFormat("en-IN",{maximumFractionDigits:2}).format(n);
export function Metric({label,value,sub,kind="neutral"}:{label:string;value:string;sub?:string;kind?:"neutral"|"good"|"bad"}){return <div className={`metric ${kind}`}><div className="metric-label">{label}</div><div className="metric-value">{value}</div>{sub&&<div className="metric-sub">{sub}</div>}</div>}
export function Panel({title,subtitle,children,toolbar}:{title:string;subtitle?:string;children:ReactNode;toolbar?:ReactNode}){return <section className="panel"><div className="panel-head"><div><h2>{title}</h2>{subtitle&&<p>{subtitle}</p>}</div>{toolbar}</div>{children}</section>}
export function Notice({children,tone="info"}:{children:ReactNode;tone?:"info"|"warn"|"good"}){return <div className={`notice ${tone}`}>{tone==="good"?<CheckCircle2 size={17}/>:<AlertTriangle size={17}/>}<div>{children}</div></div>}
export function NumberField({label,value,onChange,min=0,max,step=1,sub}:{label:string;value:number;onChange:(n:number)=>void;min?:number;max?:number;step?:number;sub?:string}){return <label className="field"><span>{label}</span><input type="number" min={min} max={max} step={step} value={value} onChange={e=>onChange(Number(e.target.value)||0)} />{sub&&<small>{sub}</small>}</label>}
