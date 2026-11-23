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
    name, value:"", textContent:"", disabled:false, hidden:false, checked:false,
    children:[], events:{}, style:{}, scrollTop:0, scrollHeight:0,
    addEventListener(type, fn) { this.events[type]=fn; },
    appendChild(child) { this.children.push(child); },
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children=children; },
    focus(){}, click(){ this.clicked=true; }, remove(){ this.removed=true; },
    requestSubmit() { return this.events.submit?.({preventDefault(){}}); }
  };
}

const ids=["messages","chat","prompt","send","status","mode","browseLibrary",
  "closeLibrary","libraryPanel","librarySearch","libraryMeta","libraryItems",
  "catalogFilters","catalogRegion","catalogLanguage",
  "chatFooter","clearChat","exportChat","saveChat","historyStatus","modelStatus","showApproved","showDraft","showCatalog",
  "cancelSend","uiLang","tagline","connectionBanner","keyboardHint","historyCount","introNote",
  "saveChatLabel","modeLabel","warningNote","catalogRegionLabel","catalogLanguageLabel","openCalculator","skipLink","uiLangCaption"];
const elements=Object.fromEntries(ids.map(id=>[id,el(id)]));
elements.mode.value="ai_only";
elements.mode.options=[
  {value:"auto", textContent:"AI + tài liệu (tự động)"},
  {value:"ai_only", textContent:"AI tự trả lời"},
  {value:"library", textContent:"Tra cứu thư viện"}
];
elements.prompt.value="Kiểm tra AI tiếng Việt";

const requests=[],downloads=[],revocations=[],chatRequests=[];
let chatAvailable=true;
const document = {
  getElementById(id){ assert.ok(elements[id], "Missing "+id); return elements[id]; },
  createElement(name){ return el(name); },
  body:el("body"),
};
async function fetch(path,options) {
  requests.push(path);
  assert.ok(path.startsWith("/"), "Only local relative API paths allowed");
  if(path==="/chat")chatRequests.push(JSON.parse(options.body));
  if(path==="/chat" && !chatAvailable)return {ok:false,status:503,async json(){return {error:"mock unavailable"};}};
  return {
    ok:true, status:200,
    async json() {
      if(path==="/model/status")return {local_only:true,model_ready:true};
      if(path==="/chat")return {answer:"Kết quả mô phỏng",sources:[],retrieval_used:false};
      if(path==="/library/cards")return {local_only:true,cards:[]};
      if(path==="/library/documents")return {local_only:true,documents:[],count:0};
      if(path==="/library/source-catalog")return {local_only:true,approved_originals:false,
        source_type:"link_only_metadata",sources:[{id:"DEMO",title:"Nguồn mẫu",
        topic_title_vi:"Định vị",publisher:"GPS.gov",access_evidence:"DIRECT_OPEN",source_url:"https://www.gps.gov/faq",
        publisher_region:"US",source_language:"en",applicability_review:"NOT_REVIEWED"}]};
      if(path.startsWith("/library/search?q="))return {local_only:true,matches:[],count:0};
      throw Error("Unexpected API path: "+path);
    }
  };
}
const storage=new Map();
const STORAGE_KEY="lastsignal.local-chat.v1";
let writeBlocked=false;
const window = {events:{},addEventListener(type,fn){this.events[type]=fn;},localStorage:{
  getItem:key=>storage.get(key)??null,
  setItem(key,value){if(writeBlocked)throw Error("quota");storage.set(key,value);},
  removeItem:key=>storage.delete(key)
}};
class AbortController {constructor(){this.signal={};} abort(){this.aborted=true;}}
class Blob {constructor(parts, opts){downloads.push({parts,opts});}}
const URL = {
  createObjectURL(){return "blob:mock-local";},
  revokeObjectURL(value){revocations.push(value);}
};
const context={document,window,fetch,AbortController,Blob,URL,TextEncoder,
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
assert.equal(storage.size,0,"persistence must be opt-in");
elements.saveChat.checked=true;
elements.saveChat.events.change();
assert.equal(JSON.parse(storage.get(STORAGE_KEY)).messages.length,2);
// Failed requests never become completed/saved turns.
chatAvailable=false;
elements.prompt.value="Câu thử lỗi";
await elements.chat.events.submit({preventDefault(){}});
assert.equal(JSON.parse(storage.get(STORAGE_KEY)).messages.length,2);
chatAvailable=true;
for(let i=0;i<15;i++){
  elements.prompt.value="Câu hỏi số "+i;
  await elements.chat.events.submit({preventDefault(){}});
}
assert.equal(JSON.parse(storage.get(STORAGE_KEY)).messages.length,32);
assert.ok(chatRequests.every(x=>x.messages.length<=11));
assert.ok(chatRequests.every(x=>x.messages.at(-1).role==="user"));
// Unicode-heavy prompts must also respect the bridge's byte cap.
for(let i=0;i<3;i++){
  elements.prompt.value="ế".repeat(1800);
  await elements.chat.events.submit({preventDefault(){}});
}
assert.ok(chatRequests.every(x=>new TextEncoder().encode(JSON.stringify(x)).length<=11500));
// A stale tab cannot rewrite another tab's deletion without a new opt-in.
storage.delete(STORAGE_KEY);
window.events.storage({key:STORAGE_KEY});
assert.equal(elements.saveChat.checked,false);
elements.prompt.value="Câu hỏi ở tab cũ";
await elements.chat.events.submit({preventDefault(){}});
assert.equal(storage.size,0);
// Local storage quota errors must not pretend persistence succeeded.
writeBlocked=true;
elements.saveChat.checked=true;
elements.saveChat.events.change();
assert.equal(elements.saveChat.checked,false);
assert.match(elements.historyStatus.textContent,/Không lưu được/);
writeBlocked=false;
elements.saveChat.checked=true;
elements.saveChat.events.change();
assert.ok(storage.has(STORAGE_KEY));

elements.clearChat.events.click();
assert.equal(elements.messages.children.length,1);
assert.match(elements.messages.children[0].textContent,/Đã xóa/);
assert.equal(storage.size,0);
assert.equal(elements.saveChat.checked,false);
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
assert.match(elements.libraryMeta.textContent,/không xác nhận phạm vi áp dụng/);
assert.equal(elements.catalogFilters.hidden,false);
assert.equal(elements.catalogRegion.value,"all");
assert.equal(elements.catalogLanguage.value,"all");
elements.catalogRegion.value="NZ";
elements.catalogRegion.events.change();
assert.match(elements.libraryMeta.textContent,/0 \/ 1 nguồn ứng viên/);
elements.catalogRegion.value="all";
elements.catalogLanguage.value="en";
elements.catalogLanguage.events.change();
assert.match(elements.libraryMeta.textContent,/1 \/ 1 nguồn ứng viên/);
elements.catalogLanguage.value="all";
elements.librarySearch.value="dinh vi";
elements.librarySearch.events.input();
assert.match(elements.libraryMeta.textContent,/1 \/ 1 nguồn ứng viên/);
elements.librarySearch.value="unmatched";
elements.librarySearch.events.input();
assert.match(elements.libraryMeta.textContent,/0 \/ 1 nguồn ứng viên/);
elements.showApproved.events.click();
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.equal(elements.catalogFilters.hidden,true);
elements.closeLibrary.events.click();
assert.equal(elements.libraryPanel.hidden, true);
elements.prompt.value="Phím tắt";
let prevented=false;
await elements.prompt.events.keydown({key:"Enter", ctrlKey:true, preventDefault(){prevented=true;}});
assert.equal(prevented, true);
assert.ok(elements.messages.children.some(x=>x.textContent==="Phím tắt"));
elements.browseLibrary.events.click();
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.equal(elements.libraryPanel.hidden, false);
window.events.keydown({key:"Escape"});
assert.equal(elements.libraryPanel.hidden, true);
const answer=elements.messages.children.find(x=>x.textContent==="Kết quả mô phỏng");
assert.ok(answer, "model answer must stay in the transcript");
elements.uiLang.value="en";
elements.uiLang.events.change();
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.equal(elements.send.textContent, "Send");
assert.equal(elements.clearChat.textContent, "Clear chat");
assert.equal(elements.mode.options.find(option=>option.value==="ai_only").textContent, "AI answers alone");
assert.equal(answer.textContent, "Kết quả mô phỏng");
assert.match(elements.modelStatus.textContent, /is ready/);
assert.equal(storage.has("lastsignal.ui-lang.v1") ? storage.get("lastsignal.ui-lang.v1") : null, "en");
elements.uiLang.value="vi";
elements.uiLang.events.change();
await new Promise(resolve => setImmediate(resolve));
await new Promise(resolve => setImmediate(resolve));
assert.equal(elements.send.textContent, "Gửi");
assert.equal(elements.mode.options.find(option=>option.value==="ai_only").textContent, "AI tự trả lời");
assert.match(elements.modelStatus.textContent, /đã sẵn sàng/);
assert.equal(answer.textContent, "Kết quả mô phỏng");
console.log("PASS: model status, local chat, JSON export, opt-in history, bounded UTF-8 context, stale tab and quota handling, clear, separated library, keyboard, interface language, local paths");

