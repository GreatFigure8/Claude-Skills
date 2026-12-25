#!/usr/bin/env node
/* Checks solution.json, then writes storyboard.html and (with --final) architecture.html beside it.
   usage: node build.mjs <solution.json> [--final] [--out <dir>]
   Errors stop the build. Warnings do not. Schema: references/data-model.md */
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";

const args=process.argv.slice(2),file=args.find((a,i)=>!a.startsWith("--")&&args[i-1]!=="--out"),final=args.includes("--final");
if(!file){console.error("usage: node build.mjs <solution.json> [--final] [--out <dir>]");process.exit(2)}
const out=args.includes("--out")?args[args.indexOf("--out")+1]:path.dirname(path.resolve(file));
let D;try{D=JSON.parse(fs.readFileSync(file,"utf8").replace(/^\uFEFF/,""))}catch(e){console.error("ERROR  Not valid JSON: "+e.message);process.exit(1)}
const errs=[],warns=[],E=m=>errs.push(m),W=m=>warns.push(m),list=x=>Array.isArray(x)?x:[];
const need=(o,keys,where)=>keys.forEach(k=>{const v=o?.[k];if(v==null||v===""||(Array.isArray(v)&&!v.length))E(`${where}: '${k}' is missing or empty`)});
const one=(v,set,where)=>{if(!set.includes(v))E(`${where}: '${v}' must be one of ${set.join(", ")}`)};

need(D.meta,["client","program","eyebrow","title","lede","cycle","footer"],"meta");need(D,["zones","flows","scenes","sources"],"solution.json");
const N={};let cols=0;
list(D.zones).forEach((z,i)=>{need(z,["name","kind","cols"],`zones[${i}]`);one(z.kind,["source","oci","fusion","down"],`zones[${i}].kind`);
  list(z.cols).forEach((c,j)=>{cols++;if(!list(c.nodes).length)E(`zones[${i}].cols[${j}] has no nodes`);
    if(list(c.nodes).length>9)W(`${z.name}: ${c.nodes.length} systems in one column. Split it or group some; 8 is comfortable.`);
    list(c.nodes).forEach(n=>{const w=`node '${n.id||n.name||"?"}'`;need(n,["id","name","sub","status","desc"],w);one(n.status,["new","retained","retiring","option"],w+" status");
      if(!/^[a-z][a-z0-9_-]*$/.test(n.id||""))E(w+": ids are lowercase letters, digits, - or _");if(N[n.id])E(w+": id used twice");N[n.id]=n;
      if((n.name||"").length>34)W(w+": name is long for its box");if((n.sub||"").length>44)W(w+": sub is long for its box")})})});
if(cols>6)E(`${cols} columns. Six is the most that stays readable.`);if(cols<3)W("Fewer than three columns: is the picture too thin to be useful?");
const hubs=Object.values(N).filter(n=>n.hub).length;if(hubs>3)W(hubs+" hubs. Three at most, or nothing stands out.");

const lens=new Set(list(D.lenses).map(l=>l.id)),kdd=new Set(list(D.decisions).map(d=>d.id)),F={},used=new Set();
list(D.flows).forEach(f=>{const k=f.from+">"+f.to,w="flow "+k;need(f,["from","to","type","title","desc","freq"],w);one(f.type,["core","ai","keep","transition","option"],w+" type");
  [f.from,f.to].forEach(i=>{if(!N[i])E(`${w}: there is no node '${i}'`);used.add(i)});if(f.from===f.to)E(w+": goes to itself");
  if(F[k])E(w+": appears twice");if(F[f.to+">"+f.from])W(w+": the reverse also exists. One flow with two:1 is clearer.");F[k]=f;
  list(f.lens).forEach(l=>{if(!lens.has(l))E(`${w}: lens '${l}' is not in lenses`)});if(f.decision&&!kdd.has(f.decision))E(`${w}: decision '${f.decision}' does not exist`)});
Object.values(N).forEach(n=>{if(!used.has(n.id))W(`'${n.name}' has no flow to or from it`);list(n.decisions).forEach(k=>{if(!kdd.has(k))E(`node '${n.id}': decision '${k}' does not exist`)})});
const nodesOk=(a,w)=>{if(!list(a).length)E(w+": 'nodes' is missing or empty");list(a).forEach(i=>{if(!N[i])E(`${w}: there is no node '${i}'`)})};
const src=(a,w)=>list(a).forEach((p,i)=>{need(p,["text"],`${w}[${i}]`);if(!p.src&&!p.assume)E(`${w}[${i}]: give 'src', or mark it assume:true`)});

const scene=(s,w)=>{need(s,["title","text"],w);list(s.nodes).forEach(i=>{if(!N[i])E(`${w}: there is no node '${i}'`)});list(s.flows).forEach(k=>{if(!F[k])E(`${w}: there is no flow '${k}'`)});
  src(s.pains,w+" pains");src(s.meets,w+" meets");list(s.accounting).forEach(j=>need(j,["dr","cr"],w+" accounting"))};
list(D.scenes).forEach((s,i)=>{const w="scene "+(i+1);scene(s,w);need(s,["actor","flows"],w);if(!s.screen)W(w+": no 'screen', so the storyboard cannot say where it happens");
  if(!s.exception)W(w+": no 'exception'. What goes wrong here?")});
if(D.scenes?.length<4||D.scenes?.length>10)W(D.scenes.length+" scenes. 5 to 9 tells the story best.");
if(!list(D.scenes).some(s=>list(s.accounting).length))W("No scene shows accounting. Fine only if the process never posts.");
if(D.gate)scene(D.gate,"gate");
if(final){
  const h=(k,on)=>{if(on)need(D.headings?.[k],["title","lead"],"headings."+k)};
  h("steps",1);["pains","functions","ai","decisions"].forEach(k=>h(k,list(D[k]).length));
  if(!list(D.pains).length)W("No pain points section. The document loses its 'why'.");
}
list(D.figures).forEach((f,i)=>{need(f,["value","text"],`figures[${i}]`);if(!f.src&&!f.assume)E(`figures[${i}]: a number needs 'src', or assume:true`)});
list(D.pains).forEach((p,i)=>{const w=`pains[${i}]`;need(p,["title","text","design"],w);if(!p.src&&!p.assume)E(w+": give 'src', or assume:true");nodesOk(p.nodes,w)});
list(D.functions).forEach((p,i)=>{need(p,["from","detail","to"],`functions[${i}]`);nodesOk(p.nodes,`functions[${i}]`)});
list(D.ai).forEach((p,i)=>{need(p,["source","title","text","control"],`ai[${i}]`);one(p.source,["fusion","oci","partner"],`ai[${i}].source`);nodesOk(p.nodes,`ai[${i}]`)});
const seen=new Set();
list(D.decisions).forEach((d,i)=>{const w=`decisions[${i}]`;need(d,["id","question","by","options","why"],w);nodesOk(d.nodes,w);if(seen.has(d.id))E(w+": id used twice");seen.add(d.id);if(!/^[\w-]+$/.test(d.id||""))E(w+": id must be like KDD-01");
  const l=list(d.options).filter(o=>o.lean).length;if(l>1)E(w+": only one option can be the lean");if(!l)W(`${d.id}: no lean. Say which way we would go.`);if(list(d.options).length<2)E(w+": a decision needs at least two options");list(d.options).forEach(o=>need(o,["name","note"],w+" option"))});
const optN=Object.values(N).some(n=>n.status==="option")||Object.values(F).some(f=>f.type==="option");
if(optN&&!D.option)E("There are option nodes or flows but no 'option' toggle, so nobody could ever see them");
if(D.option){need(D.option,["label","a","b"],"option");if(!optN)E("option: no node or flow has status/type 'option', so the toggle does nothing");list(D.option.nodes).forEach(i=>{if(!N[i])E(`option: there is no node '${i}'`)});if(D.option.decision&&!kdd.has(D.option.decision))E("option: that decision does not exist")}

const marked=(JSON.stringify(D).match(/"assume":true/g)||[]).length;
if(marked&&!list(D.assumptions).length)E(marked+" items are marked assume:true but 'assumptions' is empty. List them for the reader.");
if(/\b(TBD|TODO|lorem)\b/i.test(JSON.stringify(D)))W("TBD / TODO / lorem found. Turn it into a decision or an assumption.");

/* contrast of the brand colours that carry text */
const B=Object.assign({primary:"#184389",accent:"#80BCF9",bg:"#070f1e","on-accent":"#061224"},D.brand||{});
const lum=h=>{const c=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255).map(v=>v<=.03928?v/12.92:((v+.055)/1.055)**2.4);return .2126*c[0]+.7152*c[1]+.0722*c[2]};
const cr=(a,b)=>{const [x,y]=[lum(a),lum(b)].sort((p,q)=>q-p);return (x+.05)/(y+.05)};
const colours=Object.entries(B).filter(([k])=>k!=="font");colours.forEach(([k,v])=>{if(!/^#[0-9a-f]{6}$/i.test(v))E(`brand.${k}: use a six-digit hex colour`)});
if(colours.every(([,v])=>/^#[0-9a-f]{6}$/i.test(v)))[["white on primary","#ffffff",B.primary],["accent on background",B.accent,B.bg],["accent on primary",B.accent,B.primary],["dark text on accent",B["on-accent"],B.accent]].forEach(([n,a,b])=>{const r=cr(a,b);if(r<4.5)E(`brand: ${n} is ${r.toFixed(1)}:1 and must be 4.5:1. Use a ${n.startsWith("white")?"darker primary":"lighter accent or darker primary"}.`)});

warns.forEach(w=>console.log("warn   "+w));errs.forEach(e=>console.log("ERROR  "+e));
if(errs.length){console.log(`FAILED: ${errs.length} errors. Nothing was written.`);process.exit(1)}
const here=path.join(path.dirname(fileURLToPath(import.meta.url)),"..","assets");fs.mkdirSync(out,{recursive:true});
const slug=(D.meta.client+"-"+(D.meta.slug||D.meta.cycle)).toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"");
const write=(tpl,suffix,label)=>{const t=fs.readFileSync(path.join(here,tpl),"utf8"),title=`${D.meta.client} ${label}`.replace(/[&<>]/g,"");
  const p=path.join(out,`${slug}-${suffix}.html`);fs.writeFileSync(p,t.replace("__TITLE__",()=>title).replace("__DATA__",()=>JSON.stringify(D).replace(/</g,"\\u003c")));console.log("wrote  "+p)};
write("storyboard.html","storyboard","storyboard");if(final)write("architecture.html","architecture","target-state architecture");
console.log(`OK: ${Object.keys(N).length} systems, ${Object.keys(F).length} flows, ${D.scenes.length} scenes, ${list(D.assumptions).length} assumptions, ${warns.length} warnings`);
