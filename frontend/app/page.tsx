"use client";
import { useCallback, useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Activity, Bot, BrainCircuit, CheckCircle2, Database, FileText, KeyRound, LayoutDashboard, Loader2, Play, Plus, Search, Send, ShieldCheck, Sparkles, Upload, Workflow } from "lucide-react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, API_URL } from "@/lib/api";

type User = { id:string; name:string; email:string; role:string };
type Task = { id:string; instruction:string; status:string; progress:number; result:string; steps:{id:string;title:string;tool:string;status:string;output:string}[] };
type Doc = { id:string; title:string; summary:string; source_type:string };
type Project = { id:string; workspace_id:string; name:string; goal:string; status:string };
type Workspace = { id:string; name:string; description:string };

const chart = [
  {name:"Mon",tasks:4,docs:2},{name:"Tue",tasks:7,docs:4},{name:"Wed",tasks:6,docs:5},
  {name:"Thu",tasks:11,docs:7},{name:"Fri",tasks:9,docs:8},{name:"Sat",tasks:14,docs:10},{name:"Sun",tasks:12,docs:9}
];

export default function Home() {
  const [token,setToken]=useState(""); const [user,setUser]=useState<User|null>(null);
  const [email,setEmail]=useState("demo@nexus.ai"); const [password,setPassword]=useState("demo1234");
  const [tasks,setTasks]=useState<Task[]>([]); const [docs,setDocs]=useState<Doc[]>([]);
  const [projects,setProjects]=useState<Project[]>([]); const [workspaces,setWorkspaces]=useState<Workspace[]>([]);
  const [instruction,setInstruction]=useState("Research my knowledge base and create a launch plan for NEXUS AI");
  const [chat,setChat]=useState("How can NEXUS AI help me execute complex work?");
  const [answer,setAnswer]=useState(""); const [query,setQuery]=useState("autonomous intelligence");
  const [results,setResults]=useState<any[]>([]); const [docTitle,setDocTitle]=useState("My Knowledge Note");
  const [docContent,setDocContent]=useState(""); const [message,setMessage]=useState("");
  const [loading,setLoading]=useState(false); const [stats,setStats]=useState<any>(null);
  const [apiKey,setApiKey]=useState("");

  const refresh=useCallback(async(activeToken=token)=>{
    if(!activeToken)return;
    const [t,d,p,w,s]=await Promise.all([
      api<Task[]>("/tasks",activeToken),api<Doc[]>("/documents",activeToken),
      api<Project[]>("/projects",activeToken),api<Workspace[]>("/workspaces",activeToken),
      api<any>("/admin/stats",activeToken).catch(()=>null)
    ]);
    setTasks(t);setDocs(d);setProjects(p);setWorkspaces(w);setStats(s);
  },[token]);

  useEffect(()=>{const saved=localStorage.getItem("nexus-token");if(saved){setToken(saved);api<User>("/auth/me",saved).then(u=>{setUser(u);refresh(saved);}).catch(()=>localStorage.removeItem("nexus-token"));}},[refresh]);
  useEffect(()=>{if(!token)return;const id=setInterval(()=>refresh(),2500);return()=>clearInterval(id);},[token,refresh]);

  async function login(){
    setLoading(true);setMessage("");
    try{
      const data=await api<{token:string;user:User}>("/auth/login","",{method:"POST",body:JSON.stringify({email,password})});
      localStorage.setItem("nexus-token",data.token);setToken(data.token);setUser(data.user);await refresh(data.token);
      setMessage(`Welcome back, ${data.user.name} 👑`);
    }catch(e:any){setMessage(e.message);}finally{setLoading(false);}
  }
  async function createTask(){
    setLoading(true);
    try{
      const task=await api<Task>("/tasks",token,{method:"POST",body:JSON.stringify({instruction,project_id:projects[0]?.id||null})});
      await api(`/tasks/${task.id}/execute`,token,{method:"POST"});await refresh();setMessage("Agent workflow started. Watch the live timeline below.");
    }catch(e:any){setMessage(e.message);}finally{setLoading(false);}
  }
  async function ask(){
    setLoading(true);
    try{const data=await api<any>("/chat",token,{method:"POST",body:JSON.stringify({message:chat})});setAnswer(data.answer);setResults(data.sources||[]);}
    catch(e:any){setMessage(e.message);}finally{setLoading(false);}
  }
  async function search(){
    const data=await api<any>("/search",token,{method:"POST",body:JSON.stringify({query,limit:6})});setResults(data.results);
  }
  async function addDocument(){
    await api("/documents",token,{method:"POST",body:JSON.stringify({title:docTitle,content:docContent,project_id:projects[0]?.id||null})});
    setDocContent("");await refresh();setMessage("Document indexed for semantic search ✅");
  }
  async function upload(file:File){
    const form=new FormData();form.append("file",file);if(projects[0])form.append("project_id",projects[0].id);
    const response=await fetch(`${API_URL}/documents/upload`,{method:"POST",headers:{Authorization:`Bearer ${token}`},body:form});
    if(!response.ok)throw new Error("Upload failed");await refresh();setMessage("File uploaded and indexed ✅");
  }
  async function createKey(){
    const data=await api<any>("/api-keys",token,{method:"POST",body:JSON.stringify({name:"Dashboard key"})});setApiKey(data.api_key);
  }
  const completed=useMemo(()=>tasks.filter(t=>t.status==="completed").length,[tasks]);

  if(!user)return <main className="relative min-h-screen overflow-hidden px-4 py-10">
    <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_15%_0%,#0891b255,transparent_34%),radial-gradient(circle_at_90%_10%,#7c3aed66,transparent_36%),radial-gradient(circle_at_50%_110%,#db277744,transparent_42%)]"/>
    <section className="relative mx-auto grid max-w-6xl items-center gap-10 lg:grid-cols-2">
      <motion.div initial={{opacity:0,y:24}} animate={{opacity:1,y:0}}>
        <span className="chip">👑 Built by Vinay</span>
        <h1 className="mt-6 text-6xl font-black leading-none sm:text-7xl">NEXUS <span className="bg-gradient-to-r from-cyan-300 via-violet-400 to-fuchsia-400 bg-clip-text text-transparent">AI</span></h1>
        <p className="mt-5 text-xl leading-relaxed text-slate-300">Autonomous Intelligence Platform that plans complex work, searches your knowledge, executes approved workflows and reports every step.</p>
        <div className="mt-8 grid gap-3 sm:grid-cols-2">
          {[[Workflow,"Agent orchestration"],[Database,"RAG semantic search"],[Activity,"Real-time execution"],[ShieldCheck,"Secure by design"]].map(([Icon,label]:any)=><div className="card flex items-center gap-3 !p-4" key={label}><Icon className="text-cyan-300"/><b>{label}</b></div>)}
        </div>
      </motion.div>
      <motion.div className="card" initial={{opacity:0,scale:.96}} animate={{opacity:1,scale:1}}>
        <BrainCircuit className="text-cyan-300" size={44}/><h2 className="mt-4 text-3xl font-black">Enter command center</h2>
        <p className="mt-2 text-slate-400">Demo account is ready for Vinay.</p>
        <div className="mt-6 grid gap-4">
          <div><label className="label">Email</label><input className="input" value={email} onChange={e=>setEmail(e.target.value)}/></div>
          <div><label className="label">Password</label><input className="input" type="password" value={password} onChange={e=>setPassword(e.target.value)}/></div>
          <button className="btn w-full" onClick={login} disabled={loading}>{loading?<Loader2 className="animate-spin"/>:<Sparkles/>}Launch NEXUS AI</button>
          {message&&<p className="rounded-2xl bg-red-500/15 p-3 font-bold text-red-200">{message}</p>}
        </div>
      </motion.div>
    </section>
  </main>;

  return <main className="relative min-h-screen px-4 py-5 sm:px-6">
    <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_10%_0%,#0891b244,transparent_32%),radial-gradient(circle_at_95%_5%,#7c3aed55,transparent_34%)]"/>
    <header className="relative mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3">
      <div className="flex items-center gap-3"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-gradient-to-br from-cyan-400 to-violet-600"><BrainCircuit/></span><div><h1 className="text-2xl font-black">NEXUS AI</h1><p className="text-xs font-bold text-slate-400">Autonomous Intelligence Platform</p></div></div>
      <div className="flex items-center gap-2"><span className="chip">👑 Built by Vinay</span><span className="chip !bg-white/10 !text-white">{user.name} • {user.role}</span></div>
    </header>

    <section className="relative mx-auto mt-7 max-w-7xl">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[[LayoutDashboard,"Projects",projects.length],[Workflow,"Agent tasks",tasks.length],[CheckCircle2,"Completed",completed],[FileText,"Documents",docs.length]].map(([Icon,label,value]:any)=><motion.div className="card" key={label} initial={{opacity:0,y:16}} animate={{opacity:1,y:0}}><Icon className="text-cyan-300"/><p className="mt-4 text-sm font-bold text-slate-400">{label}</p><p className="mt-1 text-4xl font-black">{value}</p></motion.div>)}
      </div>
      {message&&<p className="mt-4 rounded-2xl bg-cyan-400/15 p-4 font-bold text-cyan-100">{message}</p>}

      <div className="mt-5 grid gap-5 lg:grid-cols-5">
        <section className="card lg:col-span-3">
          <h2 className="flex items-center gap-2 text-2xl font-black"><Bot className="text-violet-300"/> Autonomous Agent</h2>
          <p className="mt-2 text-slate-400">Give one instruction. NEXUS plans, searches knowledge, executes and reports.</p>
          <textarea className="input mt-5 min-h-28 resize-none" value={instruction} onChange={e=>setInstruction(e.target.value)}/>
          <button className="btn mt-4 w-full sm:w-auto" onClick={createTask} disabled={loading}>{loading?<Loader2 className="animate-spin"/>:<Play/>}Plan & Execute Workflow</button>
          <div className="mt-7 space-y-4">
            {tasks.slice(0,3).map(task=><article className="rounded-3xl border border-white/10 bg-slate-950/50 p-4" key={task.id}>
              <div className="flex flex-wrap justify-between gap-2"><b>{task.instruction}</b><span className="chip">{task.status} • {task.progress}%</span></div>
              <div className="mt-3 h-3 overflow-hidden rounded-full bg-white/10"><motion.div className="h-full bg-gradient-to-r from-cyan-400 to-fuchsia-500" animate={{width:`${task.progress}%`}}/></div>
              <ol className="mt-4 space-y-3">{task.steps.map(step=><li className="flex gap-3" key={step.id}><span className={`mt-1 h-3 w-3 shrink-0 rounded-full ${step.status==="completed"?"bg-green-400":step.status==="running"?"animate-pulse bg-cyan-300":"bg-slate-600"}`}/><div><b>{step.title}</b><span className="ml-2 text-xs font-bold text-slate-500">{step.tool}</span>{step.output&&<p className="mt-1 line-clamp-3 whitespace-pre-wrap text-sm text-slate-400">{step.output}</p>}</div></li>)}</ol>
              {task.status==="completed"&&<a className="btn2 mt-4" href={`${API_URL}/tasks/${task.id}/report`} target="_blank">Export report</a>}
            </article>)}
            {!tasks.length&&<p className="text-slate-500">No agent tasks yet.</p>}
          </div>
        </section>

        <section className="card lg:col-span-2">
          <h2 className="text-2xl font-black">Intelligence Analytics</h2>
          <div className="mt-4 h-64"><ResponsiveContainer width="100%" height="100%"><AreaChart data={chart}><CartesianGrid stroke="#ffffff18"/><XAxis dataKey="name" stroke="#94a3b8"/><YAxis stroke="#94a3b8"/><Tooltip contentStyle={{background:"#0f172a",border:"1px solid #ffffff22",borderRadius:16}}/><Area type="monotone" dataKey="tasks" stroke="#22d3ee" fill="#22d3ee44"/><Area type="monotone" dataKey="docs" stroke="#e879f9" fill="#e879f944"/></AreaChart></ResponsiveContainer></div>
          <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
            <div className="rounded-2xl bg-white/5 p-4"><p className="text-slate-400">Workspace</p><b>{workspaces[0]?.name||"—"}</b></div>
            <div className="rounded-2xl bg-white/5 p-4"><p className="text-slate-400">Admin users</p><b>{stats?.users??"—"}</b></div>
          </div>
          <button className="btn2 mt-4 w-full" onClick={createKey}><KeyRound/>Create API key</button>
          {apiKey&&<p className="mt-3 break-all rounded-2xl bg-amber-400/15 p-3 text-sm font-bold text-amber-100">{apiKey}</p>}
        </section>
      </div>

      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <section className="card">
          <h2 className="flex items-center gap-2 text-2xl font-black"><Sparkles className="text-fuchsia-300"/> AI Chat Workspace</h2>
          <textarea className="input mt-5 min-h-24 resize-none" value={chat} onChange={e=>setChat(e.target.value)}/>
          <button className="btn mt-4" onClick={ask} disabled={loading}><Send/>Ask NEXUS</button>
          {answer&&<div className="mt-5 whitespace-pre-wrap rounded-3xl bg-slate-950/60 p-5 leading-relaxed text-slate-200">{answer}</div>}
        </section>

        <section className="card">
          <h2 className="flex items-center gap-2 text-2xl font-black"><Database className="text-cyan-300"/> Knowledge Intelligence</h2>
          <div className="mt-5 flex gap-2"><input className="input" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search your knowledge"/><button className="btn shrink-0" onClick={search}><Search/>Search</button></div>
          <div className="mt-4 space-y-3">{results.slice(0,4).map((r,i)=><article className="rounded-2xl bg-white/5 p-4" key={r.chunk_id||i}><div className="flex justify-between gap-2"><b>{r.title}</b><span className="chip">{r.score}</span></div><p className="mt-2 line-clamp-3 text-sm text-slate-400">{r.content}</p></article>)}</div>
          <div className="mt-6 border-t border-white/10 pt-5">
            <label className="label">Document title</label><input className="input" value={docTitle} onChange={e=>setDocTitle(e.target.value)}/>
            <label className="label mt-4">Paste knowledge</label><textarea className="input min-h-28 resize-none" value={docContent} onChange={e=>setDocContent(e.target.value)} placeholder="Paste notes, research or project information…"/>
            <div className="mt-4 flex flex-wrap gap-2">
              <button className="btn" onClick={addDocument} disabled={docContent.trim().length<20}><Plus/>Index document</button>
              <label className="btn2 cursor-pointer"><Upload/>Upload PDF/TXT<input className="hidden" type="file" accept=".pdf,.txt,.md" onChange={e=>e.target.files?.[0]&&upload(e.target.files[0]).catch(err=>setMessage(err.message))}/></label>
            </div>
          </div>
        </section>
      </div>

      <footer className="py-10 text-center text-slate-500">NEXUS AI • <b className="text-amber-300">👑 Built by Vinay 👑</b> • B.Tech CSE, CMR University Bangalore</footer>
    </section>
  </main>;
}
