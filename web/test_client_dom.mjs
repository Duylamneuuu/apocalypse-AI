#!/usr/bin/env node
/**
 * W1.3 UI smoke with a minimal DOM/fetch stub; no browser, model, network or AWS.
 * Run from repo root: node web/test_client_dom.mjs
 * Full browser/real GGUF acceptance is separately required.
 */
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import vm from "node:vm";

const html = readFileSync("android/web/index.html", "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script, "Inline web client missing");

function el(name) {
  return {
    name, value:"", textContent:"", disabled:false, hidden:false,
    children:[], events:{}, style:{}, scrollTop:0, scrollHeight:0,
    addEventListener(type, fn) { this.events[type]=fn; },
    appendChild(child) { this.children.push(child); },
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children=children; },
    focus(){}, click(){ this.clicked=true; }, remove(){ this.removed=true; }
  };
}

const ids=["messages","chat","prompt","send","status","mode","browseLibrary",
  "closeLibrary","libraryPanel","librarySearch","libraryMeta","libraryItems",
  "chatFooter","clearChat","exportChat","modelStatus","showApproved","showDraft","showCatalog"];
const elements=Object.fromEntries(ids.map(id=>[id,el(id)]));
elements.mode.value="ai_only";
elements.prompt.value="Kiểm tra AI tiếng Việt";

const requests=[],downloads=[],revocations=[];
const document = {
  getElementById(id){ assert.ok(elements[id], "Missing "+id); return elements[id]; },
  createElement(name){ return el(name); },
  body:el("body"),
};
async function fetch(path) {
  requests.push(path);
  assert.ok(path.startsWith("/"), "Only local relative API paths allowed");
  return {
    ok:true, status:200,
    async json() {
      if(path==="/model/status")return {local_only:true,model_ready:true};
      if(path==="/chat")return {answer:"Kết quả mô phỏng",sources:[],retrieval_used:false};
      if(path==="/library/cards")return {local_only:true,cards:[]};
      if(path==="/library/documents")return {local_only:true,documents:[],count:0};
      if(path==="/library/source-catalog")return {local_only:true,approved_originals:false,
        source_type:"link_only_metadata",sources:[{id:"DEMO",title:"Nguồn mẫu",
        topic_title_vi:"Định vị",publisher:"GPS.gov",access_evidence:"DIRECT_OPEN",source_url:"https://www.gps.gov/faq"}]};
      if(path.startsWith("/library/search?q="))return {local_only:true,matches:[],count:0};
      throw Error("Unexpected API path: "+path);
    }
  };
}
const window = {events:{},addEventListener(type,fn){this.events[type]=fn;}};
class AbortController {constructor(){this.signal={};} abort(){this.aborted=true;}}
class Blob {constructor(parts, opts){downloads.push({parts,opts});}}
const URL = {
  createObjectURL(){return "blob:mock-local";},
  revokeObjectURL(value){revocations.push(value);}
};
const context={document,window,fetch,AbortController,Blob,URL,
  setTimeout:()=>1,clearTimeout:()=>{}};
vm.runInNewContext(script,context,{timeout:3000,filename:"android/web/index.html"});
// vm microtasks may settle on a later event-loop turn on Node runners.
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.match(elements.modelStatus.textContent,/đã sẵn sàng/);

await elements.chat.events.submit({preventDefault(){}});
assert.ok(elements.messages.children.some(x=>x.textContent==="Kết quả mô phỏng"));
elements.exportChat.events.click();
assert.equal(downloads.length,1);
assert.equal(revocations[0],"blob:mock-local");
const exported=JSON.parse(downloads[0].parts[0]);
assert.equal(exported.local_only,true);
assert.equal(exported.messages.length,2);
assert.equal(exported.messages[0].role,"user");
assert.equal(exported.messages[1].role,"assistant");

elements.clearChat.events.click();
assert.equal(elements.messages.children.length,1);
assert.match(elements.messages.children[0].textContent,/Đã xóa/);
assert.ok(requests.includes("/chat"));
assert.ok(requests.includes("/model/status"));
elements.browseLibrary.events.click();
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.ok(requests.includes("/library/documents"), "Approved library must open first");
assert.match(elements.libraryMeta.textContent,/0 tài liệu gốc offline/);
assert.equal(elements.libraryPanel.hidden, false);
elements.showDraft.events.click();
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.ok(requests.includes("/library/cards"), "Draft cards must have separate view");
elements.showCatalog.events.click();
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.ok(requests.includes("/library/source-catalog"));
assert.match(elements.libraryMeta.textContent,/Chỉ danh mục liên kết/);
elements.librarySearch.value="dinh vi";
elements.librarySearch.events.input();
assert.match(elements.libraryMeta.textContent,/1 \/ 1 nguồn ứng viên/);
elements.librarySearch.value="unmatched";
elements.librarySearch.events.input();
assert.match(elements.libraryMeta.textContent,/0 \/ 1 nguồn ứng viên/);
elements.closeLibrary.events.click();
assert.equal(elements.libraryPanel.hidden, true);
console.log("PASS: model status, local chat, JSON export, clear, separated offline-original and draft library, local paths");

