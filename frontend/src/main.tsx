import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import catalog from '../../data/opportunities.json'
import registry from '../../data/source_registry.json'
import pilot from '../../data/pilot_summary.json'
import './style.css'

type Opportunity = {id:string;title:string;institution?:string;category?:string;country?:string;discipline?:string;funding_status?:string;summary:string;deadline?:string;original_url:string;application_url?:string;verification:string;status:string}
const categories=['undergraduate research','summer internship or REU','research assistantship','graduate research','funded PhD','doctoral studentship','postdoc','postdoctoral fellowship']
const all=(catalog.opportunities as Opportunity[]).filter(o=>o.verification==='verified'&&o.status==='open'&&o.deadline&&o.deadline>new Date().toISOString().slice(0,10))
const options=(key:'country'|'discipline'|'funding_status')=>Array.from(new Set(all.map(o=>o[key]).filter((v):v is string=>Boolean(v)))).sort()
const safe=(url:string)=>{try{return new URL(url).protocol==='https:'?url:undefined}catch{return undefined}}
function App(){
 const [query,setQuery]=useState('')
 const [category,setCategory]=useState('')
 const [country,setCountry]=useState('')
 const [discipline,setDiscipline]=useState('')
 const [funding,setFunding]=useState('')
 const [selected,setSelected]=useState<string|null>(null)
 const results=all.filter(o=>(!category||o.category===category)&&(!country||o.country===country)&&(!discipline||o.discipline===discipline)&&(!funding||o.funding_status===funding)&&[o.title,o.institution,o.summary,o.discipline,o.country].join(' ').toLowerCase().includes(query.trim().toLowerCase()))
 const detail=results.find(o=>o.id===selected)
 const filter=(label:string,value:string,update:(s:string)=>void,values:string[])=><label>{label}<select value={value} onChange={e=>update(e.target.value)}><option value="">All</option>{values.map(v=><option key={v}>{v}</option>)}</select></label>
 return <main className="shell">
 <nav><a href="#home" className="brand">Research<span>Swarm</span></a><div><a href="#catalog">Explore</a><a href="#intelligence">Intelligence</a><a href="https://github.com/demibanerjee/researchswarm">GitHub ↗</a></div></nav>
 <header id="home" className="hero"><div><p className="eyebrow">OPEN SOURCE · DEVELOPMENT PREVIEW</p><h1>Research knows no borders.</h1><p>Collective intelligence for finding academic research opportunities across disciplines and around the world.</p><a className="cta" href="#catalog">Explore opportunities →</a></div><div className="hero-art" aria-hidden="true"><svg viewBox="0 0 320 280">{[[35,55],[100,20],[250,35],[285,120],[245,230],[95,250],[25,190],[125,100],[200,175]].map(([x,y],i)=><g key={i}><path d={`M160 140 Q ${x} 140 ${x} ${y}`} fill="none" stroke="currentColor" opacity=".35"/><circle cx={x} cy={y} r={i%3===0?9:5} fill="currentColor"/></g>)}<circle cx="160" cy="140" r="48" fill="currentColor" opacity=".12"/><circle cx="160" cy="140" r="21" fill="currentColor"/></svg></div></header>
 <div className="stats">{[[registry.sources.length,'Candidate sources'],[pilot.candidates,'External pilot candidates'],[all.length,'Verified open in catalog']].map(([n,l])=><div key={l}><strong>{n}</strong><span>{l}</span></div>)}</div>
 <section id="catalog"><p className="eyebrow">01 / OPPORTUNITIES</p><h2>Find your next research opportunity.</h2><label className="search">Search by title, institution or keyword<input type="search" value={query} onChange={e=>setQuery(e.target.value)} placeholder="e.g. neuroscience, photonics, history"/></label><div className="filters">{filter('Position',category,setCategory,categories)}{filter('Country',country,setCountry,options('country'))}{filter('Discipline',discipline,setDiscipline,options('discipline'))}{filter('Funding',funding,setFunding,options('funding_status'))}</div><p role="status">{results.length} verified open opportunities</p>{results.length===0?<div className="empty"><h3>{all.length===0?'Verification in progress':'No matching opportunities'}</h3><p>{all.length===0?'The external pilot discovered 15 candidate links. None has yet been verified open, so the public catalog remains empty.':'Try changing your filters.'}</p><button onClick={()=>{setQuery('');setCategory('');setCountry('');setDiscipline('');setFunding('')}}>Clear filters</button></div>:results.map(o=><article key={o.id}><button onClick={()=>setSelected(o.id)}>{o.title}</button><p>{o.institution??'Institution not specified'} · {o.category??'Category not specified'}</p></article>)}{detail&&<article className="empty"><button onClick={()=>setSelected(null)}>Close details</button><h3>{detail.title}</h3><p>{detail.summary}</p><p>Deadline: {detail.deadline??'Unknown'}</p>{safe(detail.original_url)&&<a href={safe(detail.original_url)} target="_blank" rel="noreferrer">Original announcement ↗</a>}</article>}</section>
 <section id="intelligence"><p className="eyebrow">02 / SWARM INTELLIGENCE</p><h2>Transparent discovery.</h2><p>Scout and forager agents share source memory. Only newly verified open opportunities earn positive reinforcement.</p><div className="dashboard"><div><h3>External pilot · {pilot.date}</h3><dl><dt>Source</dt><dd>{pilot.source}</dd><dt>Network requests</dt><dd>{pilot.requests}</dd><dt>Candidate links</dt><dd>{pilot.candidates}</dd><dt>Verified open</dt><dd>{pilot.verified_open}</dd></dl><a href={pilot.run_url}>Inspect actual experiment ↗</a></div><div><h3>Pheromone strength</h3><p>Before · {pilot.tau_before.toFixed(2)}</p><div className="track"><i style={{width:'100%'}}/></div><p>After · {pilot.tau_after.toFixed(2)}</p><div className="track"><i style={{width:'90%'}}/></div><p>No positive reward; 10% evaporation.</p></div></div><p className="note">One source, one acquisition iteration. These are recorded pilot measurements, not evidence of real-world superiority. The 33 registry entries are proposed sources, not 33 active integrations.</p></section>
 <footer><strong>ResearchSwarm</strong><p>Independent open-source project founded by Debasmita Banerjee · CREOL, University of Central Florida.</p><a href="https://github.com/demibanerjee/researchswarm/issues/new">Suggest a source via GitHub ↗</a><p>Development preview · No automated social media integration.</p></footer>
 </main>
}
createRoot(document.getElementById('root')!).render(<App />)
