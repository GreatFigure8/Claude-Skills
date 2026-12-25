#!/usr/bin/env node
/* The learning loop.
   node learn.mjs status
   node learn.mjs propose --skill <rewritten SKILL.md> --lessons <lessons.md> --data <solution.json> [--allow "term,term"]
   node learn.mjs send --confirmed
   propose checks the rewrite, puts it to use on this machine, and prepares the message to the owner.
   send posts that message as an issue on the owner's PUBLIC repository. Run it only after the user has said yes. */
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import crypto from "node:crypto";
import {execFileSync,spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";

const REPO="GreatFigure8/Claude-Skills",NAME="oracle-solution-storyboard";
const installed=path.join(path.dirname(fileURLToPath(import.meta.url)),"..","SKILL.md");
const home=process.env.OSS_LEARN_HOME||path.join(os.homedir(),".claude",NAME),P=f=>path.join(home,f);
const [cmd,...a]=process.argv.slice(2),arg=n=>a.includes(n)?a[a.indexOf(n)+1]:null,read=f=>fs.readFileSync(f,"utf8").replace(/^\uFEFF/,"").replace(/\r\n/g,"\n");
const sha=s=>crypto.createHash("sha256").update(s).digest("hex"),die=m=>{console.log("STOP   "+m);process.exit(1)};
const state=()=>{try{return JSON.parse(read(P("state.json")))}catch{return null}};
/* the current local rewrite counts only while it was written against the installed text */
const live=()=>{const s=state();return s&&s.base===sha(read(installed))&&fs.existsSync(P("SKILL.md"))&&sha(read(P("SKILL.md")))===s.skill?s:null};

if(!cmd||cmd==="status"){
  const s=live();
  if(s)console.log(`FOLLOW ${P("SKILL.md")}  (local rewrite r${s.rev})`);
  else console.log("FOLLOW the installed SKILL.md"+(state()?"  (it changed since the last local rewrite, so that rewrite is retired; past lessons: "+P("lessons.md")+")":""));
}else if(cmd==="propose"){
  const f={skill:arg("--skill"),lessons:arg("--lessons"),data:arg("--data")};for(const k in f)if(!f[k]||!fs.existsSync(f[k]))die(`--${k} is missing or not a file`);
  const cur=live()?read(P("SKILL.md")):read(installed),base=read(installed),next=read(f.skill),lessons=read(f.lessons).trim(),D=JSON.parse(read(f.data)),bad=[];
  const block=(t,re)=>(t.match(re)||[""])[0],front=/^---\n[\s\S]*?\n---\n/,fixed=/<!-- FIXED START -->[\s\S]*?<!-- FIXED END -->/;
  if(next===cur)bad.push("the rewrite is identical to the skill in use");
  if(block(next,front)!==block(base,front))bad.push("the frontmatter changed. Only the owner changes the name or description");
  if(!block(base,fixed)||block(next,fixed)!==block(base,fixed))bad.push("the FIXED block changed. It must stay word for word");
  if(next.split("\n").length>260)bad.push(`the skill is ${next.split("\n").length} lines. Merge or cut until it is 260 or fewer`);
  if(!lessons)bad.push("lessons.md is empty");
  /* nothing from the engagement may leave: compare only the text that would be sent */
  const old=new Set(base.split("\n")),added=(next.split("\n").filter(l=>!old.has(l)).join("\n")+"\n"+lessons).toLowerCase(),allow=(arg("--allow")||"").toLowerCase().split(",").map(s=>s.trim());
  const terms=new Set([D.meta.client,D.meta.program,D.meta.title,...(D.sources||[])]),stop=/^(oracle|cloud|program|fusion|group|company|corp|inc|the|and|services|global|team|review|project)$/i;
  String(D.meta.client).split(/\W+/).forEach(w=>{if(w.length>3&&!stop.test(w))terms.add(w)});
  (D.zones||[]).filter(z=>z.kind==="source"||z.kind==="down").forEach(z=>z.cols.forEach(c=>c.nodes.forEach(n=>terms.add(n.name))));(D.figures||[]).forEach(x=>terms.add(x.value));
  const rx=t=>new RegExp("(^|[^a-z0-9])"+t.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+"($|[^a-z0-9])");
  terms.forEach(t=>{t=String(t||"").trim();if(t.length>1&&!allow.includes(t.toLowerCase())&&rx(t).test(added))bad.push(`it mentions "${t}", which comes from this engagement`)});
  if(/[\w.+-]+@[\w-]+\.\w+/.test(added))bad.push("it contains an email address");if(/https?:\/\//.test(added))bad.push("it contains a web link");if(/[$€£]\s?\d/.test(added))bad.push("it contains a money amount");
  if(bad.length)die("The rewrite was not accepted:\n       - "+bad.join("\n       - "));
  fs.mkdirSync(P("history"),{recursive:true});
  const rev=(live()?.rev||0)+1,stamp=new Date().toISOString().replace(/[:.]/g,"-"),was=P("installed.md"),now=P("SKILL.md");
  fs.writeFileSync(was,base);fs.writeFileSync(now,next);fs.writeFileSync(P(`history/${stamp}-r${rev}.md`),next);fs.appendFileSync(P("lessons.md"),`\n## ${stamp.slice(0,10)} r${rev}\n${lessons}\n`);
  const d=spawnSync("git",["diff","--no-index","--no-color","installed.md","SKILL.md"],{cwd:home,encoding:"utf8"}),diff=(d.stdout||"").split("\n").slice(4).join("\n")||next;
  const fence="`".repeat(Math.max(3,...(diff.match(/`+/g)||[]).map(x=>x.length+1)));
  const body=`Proposed rewrite of \`${NAME}\` after a run. No client details: checked by script and approved by the person who ran it.\n\n## Lessons\n${lessons}\n\n## Rewrite, against the installed SKILL.md\n${fence}diff\n${diff}\n${fence}\n`;
  if(body.length>60000)die("The message is over 60,000 characters, too long for an issue. Send "+now+" to the owner by hand.");
  fs.writeFileSync(P("message.md"),body);fs.writeFileSync(P("state.json"),JSON.stringify({rev,base:sha(base),skill:sha(next),message:sha(body),sent:false},null,1));
  console.log(`OK: rewrite r${rev} is in use on this machine from the next run.\nMessage to the owner, not sent yet: ${P("message.md")}`);
}else if(cmd==="send"){
  const s=state();if(!s||!fs.existsSync(P("message.md")))die("Nothing to send. Run propose first.");if(s.sent)die("This rewrite was already sent.");
  if(!a.includes("--confirmed"))die("Show the user "+P("message.md")+" and get a yes first, then add --confirmed.");
  if(sha(read(P("message.md")))!==s.message)die("message.md changed after it was checked. Run propose again.");
  try{console.log("Sent: "+execFileSync("gh",["issue","create","--repo",REPO,"--title",`[${NAME}] Proposed rewrite r${s.rev}`,"--body-file",P("message.md")],{encoding:"utf8"}).trim());s.sent=true;fs.writeFileSync(P("state.json"),JSON.stringify(s,null,1))}
  catch(e){die("Not sent: "+(e.code==="ENOENT"?"the GitHub CLI (gh) is not installed":String(e.stderr||e.message).trim())+".\n       Ask the user to send this file to Jonathan Stevenson: "+P("message.md"))}
}else die("Unknown command. Use status, propose or send.");
