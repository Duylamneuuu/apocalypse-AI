#!/usr/bin/env node
/**
 * W1.6 Chromium E2E: REAL browser + REAL local HTTP bridge, but FAKE model.
 *
 * Self-contained synthetic data; never AWS, real GGUF, user-specific secrets,
 * publisher medical passages, or externally hosted inference.
 *
 * On checkout: npm install --no-save playwright@1.56.1
 *              npx playwright install chromium
 *              node web/test_browser_e2e.mjs
 */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {spawn} from "node:child_process";
import {createServer} from "node:http";
import {mkdtemp, readFile, rm, writeFile} from "node:fs/promises";
import {tmpdir} from "node:os";
import {resolve, join} from "node:path";
import {fileURLToPath} from "node:url";
import {chromium} from "playwright";

const ROOT = resolve(fileURLToPath(new URL("..", import.meta.url)));
const WEB = "http://127.0.0.1:8000";
const MODEL = "http://127.0.0.1:8080";
const wait = ms => new Promise(r => setTimeout(r, ms));
const evidence = {modelCalls:[], externalRequests:[], cases:[]};
const ephemeral = await mkdtemp(join(tmpdir(),"lastsignal-chromium-"));
const corpusDir = join(ephemeral,"corpus");
await import("node:fs/promises").then(({mkdir})=>mkdir(corpusDir));
let bridge = null, browser = null;
let mockReady = true;

const localModel = createServer(async (req,res) => {
  if(req.url === "/health") {
    res.writeHead(mockReady ? 200 : 503, {"Content-Type":"application/json"});
    return res.end(JSON.stringify({status:mockReady?"ok":"unavailable"}));
  }
  if(req.url !== "/v1/chat/completions" || req.method !== "POST") {
    res.writeHead(404);return res.end();
  }
  let body = "";
  for await (const chunk of req) {
    body += chunk.toString("utf8");
    if(body.length > 100_000) {
      res.writeHead(413); return res.end();
    }
  }
  try {
    const data = JSON.parse(body);
    evidence.modelCalls.push(data);
    res.writeHead(200, {"Content-Type":"application/json; charset=utf-8"});
    res.end(JSON.stringify({choices:[{message:{role:"assistant",content:"Phản hồi kiểm thử trong Chromium. Đây KHÔNG phải model AI thật."}}]}));
  } catch(e) {
    res.writeHead(400);res.end(JSON.stringify({error:"Invalid mock JSON"}));
  }
});

async function waitHealthy() {
  for(let i=0;i<80;i++) {
    if(bridge?.exitCode!==null)throw new Error("Python bridge exited before becoming ready");
    try {
      const res = await fetch(WEB+"/health", {signal:AbortSignal.timeout(1200)});
      if(res.status===200)return;
    }catch(e){}
    await wait(200);
  }
  throw Error("Python bridge localhost health not ready");
}

async function startBridge() {
  bridge = spawn(process.env.LASTSIGNAL_PYTHON || "python",["-m","android.bridge"],{
    cwd:ROOT,
    stdio:["ignore","pipe","pipe"],
    env:{...process.env,PYTHONUNBUFFERED:"1",LASTSIGNAL_APPROVED_CORPUS_DIR:corpusDir},
  });
  let output="";
  bridge.stdout.on("data",x=>output+=x.toString("utf8"));
  bridge.stderr.on("data",x=>output+=x.toString("utf8"));
  try { await waitHealthy(); } catch(e) { throw Error(e.message+"\n"+output.slice(-1800)); }
}

async function stopBridge() {
  const old = bridge;
  if(!old)return;
  bridge=null;
  if(old.exitCode!==null)return;
  old.kill("SIGTERM");
  await Promise.race([
    new Promise(r=>old.once("exit",r)),
    wait(4000).then(()=>{if(old.exitCode===null)old.kill("SIGKILL")})
  ]);
}

function collectRequests(page) {
  page.on("request",request=>{
    if(!request.url().startsWith(WEB+"/")) evidence.externalRequests.push(request.url());
  });
}

function auditedFixture() {
  const text = "Đây là đoạn văn giả lập để kiểm thử chức năng tìm kiếm tiếng Việt có dấu và không dấu.";
  const document = {
    document_id:"FIXTURE:DOC-1", topic:"supplies_planning",
    title:"Tài liệu mô phỏng — không dùng cho sinh tồn",
    publisher:"Local test fixture — NOT a real publisher",
    source_url:"https://example.org/not-a-real-source",
    language:"vi",
    publisher_region:"NZ", applicability_kind:"GENERAL_INFORMATION", applicability_regions:[],
    scope_note:"Synthetic fixture only; not applicable guidance.",
    scope_review:"INDEPENDENT_REVIEWED", scope_review_evidence:"synthetic-scope-fixture-not-real-review",
    scope_reviewed_by:"synthetic-test-fixture",
    context_use:"ORDINARY_CONTEXT_REVIEWED",
    context_rights_evidence_url:"https://example.org/synthetic-context-permission",
    context_review_evidence:"synthetic-context-fixture-not-independent-review",
    context_reviewed_by:"synthetic-test-fixture",
    rights_review:"CLEARED_PER_DOCUMENT",
    permissible_offline_copy:true,
    rights_evidence_url:"https://example.org/synthetic-test-license",
    rights_verified_by:"synthetic-test-fixture-not-a-human-review",
    source_fact_review:"INDEPENDENT_REVIEWED",
    fact_review_evidence:"synthetic-fixture-not-independent-review",
    fact_reviewed_by:"synthetic-test-fixture-not-a-medical-reviewer",
  };
  const passage = {
    passage_id:"FIXTURE:P-1", document_id:document.document_id,
    section:"Phần kiểm thử 1",text,
    text_sha256:createHash("sha256").update(text,"utf8").digest("hex")
  };
  const manualDocument = {...document, document_id:"FIXTURE:DOC-2", title:"Tài liệu mô phỏng — chỉ đọc thủ công",
    applicability_kind:"REGION_SPECIFIC", applicability_regions:["NZ"], context_use:"MANUAL_ONLY"};
  for(const key of ["context_rights_evidence_url","context_review_evidence","context_reviewed_by"])delete manualDocument[key];
  const manualText="Purplebookmark là nhãn văn bản mô phỏng chỉ để đọc thủ công.";
  const manualPassage={passage_id:"FIXTURE:P-2",document_id:manualDocument.document_id,
    section:"Phần thử nghiệm đọc thủ công",text:manualText,
    text_sha256:createHash("sha256").update(manualText,"utf8").digest("hex")};
  return {document,passage,manualDocument,manualPassage};
}

try {
  await new Promise((yes,no)=>localModel.once("error",no).listen(8080,"127.0.0.1",yes));
  await startBridge();
  // An explicitly supplied local Chromium can be used in offline Work environments.
  const executablePath = process.env.LASTSIGNAL_CHROMIUM_EXECUTABLE;
  browser = await chromium.launch({headless:true, args:["--no-sandbox"], ...(executablePath ? {executablePath} : {})});
  const context = await browser.newContext({
    acceptDownloads:true, viewport:{width:1366,height:850}, deviceScaleFactor:1,
    offline:false, // Local browser test does not imply the real GGUF is installed.
  });
  const page = await context.newPage();
  collectRequests(page);
  await page.goto(WEB+"/",{waitUntil:"domcontentloaded"});
  await page.locator("#modelStatus").filter({hasText:/sẵn sàng/}).waitFor({timeout:10000});

  // A separate tab keeps the current chat in memory. Once assets load, no more HTTP.
  const callsBeforeCalculator=evidence.modelCalls.length;
  const calculatorRequests=[];
  context.on("request",req=>calculatorRequests.push(req.url()));
  const [calculator] = await Promise.all([
    context.waitForEvent("page"), page.locator("#openCalculator").click(),
  ]);
  collectRequests(calculator);
  await calculator.waitForLoadState("networkidle");
  assert.equal(calculator.url(),WEB+"/calculator");
  const requestCount=calculatorRequests.length;
  // The browser is disconnected only after loading the local calculator assets.
  await context.setOffline(true);
  await calculator.locator("#expression").fill("0,1 + 0,2");
  await calculator.getByRole("button",{name:"Tính",exact:true}).click();
  assert.equal(await calculator.locator("#calcResult").textContent(),"0.3");
  await calculator.locator("#expression").fill("1/3");
  await calculator.getByRole("button",{name:"Tính",exact:true}).click();
  assert.equal(await calculator.locator("#calcResult").textContent(),"1/3");
  assert.match(await calculator.locator("#calcStatus").textContent(),/0\.333333333333/);
  await calculator.locator("#expression").fill("1/0");
  await calculator.getByRole("button",{name:"Tính",exact:true}).click();
  assert.equal(await calculator.locator("#calcResult").textContent(),"—");
  assert.match(await calculator.locator("#calcStatus").textContent(),/chia cho 0/);
  await calculator.getByRole("button",{name:"Xóa",exact:true}).click();
  assert.equal(await calculator.locator("#expression").inputValue(),"");
  assert.equal(await calculator.locator("#calcStatus").textContent(),"");
  assert.equal(calculatorRequests.length,requestCount,"calculator triggered network after asset load");
  assert.equal(evidence.modelCalls.length,callsBeforeCalculator);
  assert.ok(calculatorRequests.every(url=>url.startsWith(WEB+"/")));
  await context.setOffline(false);
  await calculator.close();
  evidence.cases.push("standalone exact arithmetic calculator; browser offline after asset load; zero model calls");

  await page.selectOption("#mode","ai_only");
  await page.locator("#prompt").fill("Phép cộng hai cộng ba bằng mấy?");
  await page.locator("#send").click();
  await page.locator(".message.assistant").last().filter({hasText:/Phản hồi kiểm thử trong Chromium/}).waitFor();
  await page.selectOption("#uiLang","en");
  await page.locator("#send").filter({hasText:"Send"}).waitFor();
  assert.match(await page.locator(".message.assistant").last().innerText(), /Phản hồi kiểm thử trong Chromium/);
  await page.selectOption("#uiLang","vi");
  await page.locator("#send").filter({hasText:"Gửi"}).waitFor();
  assert.equal(evidence.modelCalls.length,1);
  assert.equal(evidence.modelCalls[0].model,"lastsignal-qwen3-0.6b");
  assert.ok(!evidence.modelCalls[0].messages[0].content.includes("[FIXTURE:P-1]"));
  evidence.cases.push("real Chromium AI-only chat with local HTTP model stub");

  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.locator("#exportChat").click(),
  ]);
  const exportPath=join(ephemeral,"mock-chat-export.json");
  await download.saveAs(exportPath);
  const exported=JSON.parse(await readFile(exportPath,"utf8"));
  assert.equal(exported.local_only,true);
  assert.equal(exported.messages.length,2);
  assert.equal(await page.locator("#saveChat").isChecked(),false);
  assert.equal(await page.evaluate(()=>localStorage.getItem("lastsignal.local-chat.v1")),null);
  await page.reload({waitUntil:"domcontentloaded"});
  assert.equal(await page.locator(".message.user").count(),0,"no restore without opt-in");
  await page.selectOption("#mode","ai_only");
  await page.locator("#saveChat").check();
  await page.locator("#prompt").fill("Kiểm tra lưu hội thoại <b>văn bản</b>");
  await page.locator("#send").click();
  await page.locator(".message.assistant").last().filter({hasText:/Phản hồi kiểm thử trong Chromium/}).waitFor();
  await page.waitForFunction(()=>JSON.parse(localStorage.getItem("lastsignal.local-chat.v1")).messages.length===2);
  const callsBeforeRestore=evidence.modelCalls.length;
  await page.reload({waitUntil:"domcontentloaded"});
  assert.equal(await page.locator("#saveChat").isChecked(),true);
  assert.equal(await page.locator(".message.user").textContent(),"Kiểm tra lưu hội thoại <b>văn bản</b>");
  assert.equal(await page.locator(".message.user b").count(),0,"stored text must never become markup");
  assert.equal(await page.locator("#mode").inputValue(),"ai_only");
  await page.getByText(/Nguồn tham khảo và trạng thái cảnh báo cũ không được khôi phục/).waitFor();
  assert.equal(evidence.modelCalls.length,callsBeforeRestore,"restore should not invoke model");
  await page.locator("#prompt").fill("Đây là câu hỏi tiếp theo");
  await page.locator("#send").click();
  await page.locator(".message.assistant").last().filter({hasText:/Phản hồi kiểm thử trong Chromium/}).waitFor();
  assert.equal(evidence.modelCalls.at(-1).messages.filter(x=>x.role==="user").length,2);
  const staleTab=await context.newPage();
  collectRequests(staleTab);
  await staleTab.goto(WEB+"/",{waitUntil:"domcontentloaded"});
  assert.equal(await staleTab.locator("#saveChat").isChecked(),true);
  await staleTab.locator("#saveChat").uncheck();
  await page.waitForFunction(()=>!document.getElementById("saveChat").checked);
  await staleTab.close();
  assert.equal(await page.evaluate(()=>localStorage.getItem("lastsignal.local-chat.v1")),null);
  await page.locator("#saveChat").check();
  await page.locator("#clearChat").click();
  assert.equal(await page.locator(".message.user").count(),0);
  assert.equal(await page.evaluate(()=>localStorage.getItem("lastsignal.local-chat.v1")),null);
  await page.reload({waitUntil:"domcontentloaded"});
  assert.equal(await page.locator(".message.user").count(),0);
  await page.evaluate(()=>localStorage.setItem("lastsignal.local-chat.v1","{invalid"));
  await page.reload({waitUntil:"domcontentloaded"});
  assert.equal(await page.locator("#saveChat").isChecked(),false);
  assert.equal(await page.evaluate(()=>localStorage.getItem("lastsignal.local-chat.v1")),null);
  await page.locator("#historyStatus").filter({hasText:/Bản lưu không hợp lệ/}).waitFor();
  evidence.cases.push("download JSON + clear chat in browser");
  evidence.cases.push("opt-in text-only chat persistence, reload and follow-up context, cross-tab deletion, corrupt storage recovery");

  await page.locator("#browseLibrary").click();
  await page.locator("#libraryMeta").filter({hasText:/0 tài liệu gốc offline/}).waitFor();
  await page.locator("#showDraft").click();
  await page.locator(".library-card").first().waitFor();
  assert.equal(await page.locator(".library-card").count(),25);
  await page.locator("#showCatalog").click();
  await page.locator("#libraryMeta").filter({hasText:/22 \/ 22 nguồn ứng viên/}).waitFor();
  assert.equal(await page.locator(".library-card").count(),22);
  assert.match(await page.locator("#libraryMeta").textContent(),/không xác nhận phạm vi áp dụng/);
  assert.equal(await page.locator("#catalogRegion").inputValue(),"all");
  assert.equal(await page.locator("#catalogLanguage").inputValue(),"all");
  await page.selectOption("#catalogRegion","NZ");
  await page.locator("#libraryMeta").filter({hasText:/3 \/ 22 nguồn ứng viên/}).waitFor();
  await page.selectOption("#catalogLanguage","vi");
  await page.locator("#libraryMeta").filter({hasText:/1 \/ 22 nguồn ứng viên/}).waitFor();
  assert.match(await page.locator(".library-card").first().textContent(),/New Zealand.*Tiếng Việt.*Chưa rà soát phạm vi áp dụng/s);
  await page.selectOption("#catalogRegion","US");
  await page.locator("#libraryMeta").filter({hasText:/0 \/ 22 nguồn ứng viên/}).waitFor();
  await page.selectOption("#catalogRegion","all");
  await page.selectOption("#catalogLanguage","und");
  await page.locator("#libraryMeta").filter({hasText:/5 \/ 22 nguồn ứng viên/}).waitFor();
  await page.selectOption("#catalogLanguage","all");
  await page.locator("#librarySearch").fill("gps.gov");
  await page.locator("#libraryMeta").filter({hasText:/2 \/ 22 nguồn ứng viên/}).waitFor();
  assert.equal(await page.locator(".library-card").count(),2);
  await page.locator("#librarySearch").fill("NEMA");
  await page.locator("#libraryMeta").filter({hasText:/3 \/ 22 nguồn ứng viên/}).waitFor();
  assert.equal(await page.locator(".library-card").count(),3);
  const viPlan = page.locator(".library-card").filter({hasText:"Tiếng Việt (Vietnamese)"});
  await viPlan.waitFor();
  assert.equal(await viPlan.locator("a").getAttribute("href"),"https://getready.govt.nz/assets/Uploads/documents/preparedness/make-a-plan/make-a-plan-template-vi-sep23.pdf");
  assert.match(await viPlan.textContent(),/Chưa duyệt quyền lưu offline và nội dung/);
  await page.locator("#showApproved").click();
  await page.locator("#libraryMeta").filter({hasText:/0 tài liệu gốc offline/}).waitFor();
  assert.equal(await page.locator("#catalogFilters").isVisible(),false);
  evidence.cases.push("link-only source catalog is browsable, searchable and distinct from originals");
  await page.locator("#closeLibrary").click();
  evidence.cases.push("empty real-source corpus + 25 clearly separated draft cards");

  mockReady=false;
  await page.evaluate(()=>window.dispatchEvent(new Event("focus")));
  await page.locator("#modelStatus").filter({hasText:/chưa chạy/}).waitFor();
  await page.locator("#browseLibrary").click();
  await page.locator("#showDraft").click();
  await page.locator(".library-card").first().waitFor();
  evidence.cases.push("draft library browsable while model is unavailable");
  await context.close();

  // Synthetic local corpus is in an ephemeral temp dir, never GitHub or users' docs.
  const {document,passage,manualDocument,manualPassage}=auditedFixture();
  await writeFile(join(corpusDir,"manifest.jsonl"),[document,manualDocument].map(x=>JSON.stringify(x)).join("\n")+"\n","utf8");
  await writeFile(join(corpusDir,"passages.jsonl"),[passage,manualPassage].map(x=>JSON.stringify(x)).join("\n")+"\n","utf8");
  await stopBridge();
  mockReady=true;
  await startBridge();
  const ctx2=await browser.newContext({viewport:{width:1366,height:850}});
  const page2=await ctx2.newPage();
  collectRequests(page2);
  await page2.goto(WEB+"/",{waitUntil:"domcontentloaded"});
  await page2.locator("#browseLibrary").click();
  await page2.locator("#libraryMeta").filter({hasText:/2 tài liệu gốc offline/}).waitFor();
  const contextCard=page2.locator(".library-card").filter({hasText:"không dùng cho sinh tồn"});
  assert.match(await contextCard.textContent(),/Có hồ sơ riêng cho ngữ cảnh AI thông thường/);
  await contextCard.getByRole("button",{name:"Đọc nội dung lưu offline"}).click();
  await page2.getByText(/Đây là đoạn văn giả lập/).waitFor();
  await page2.locator("#librarySearch").fill("tim kiem tieng viet");
  await page2.locator("#libraryMeta").filter({hasText:/1 đoạn trích gốc/}).waitFor();
  evidence.cases.push("approved synthetic document detail and accent-insensitive passage search");
  await page2.locator("#librarySearch").fill("purplebookmark");
  await page2.locator("#libraryMeta").filter({hasText:/1 đoạn trích gốc/}).waitFor();
  const manualCard=page2.locator(".library-card").filter({hasText:"Purplebookmark"});
  await manualCard.waitFor();
  assert.match(await manualCard.textContent(),/Phạm vi khu vực đã ghi nhận: NZ.*Chỉ đọc thủ công; không đưa vào AI/s);

  await page2.locator("#closeLibrary").click();
  await page2.locator("#mode").selectOption("auto");
  await page2.locator("#prompt").fill("purplebookmark");
  await page2.locator("#send").click();
  await page2.locator(".message.assistant").last().filter({hasText:/Phản hồi kiểm thử trong Chromium/}).waitFor();
  const excludedCall=evidence.modelCalls.at(-1);
  assert.ok(!excludedCall.messages[0].content.includes("FIXTURE:P-2"));
  assert.ok(!excludedCall.messages[0].content.includes(manualPassage.text));
  assert.equal(await page2.locator(".message.assistant").last().getByText("FIXTURE:P-2").count(),0);
  evidence.cases.push("manual-only region-specific original remains browsable and excluded from AI requests and citations");
  await page2.locator("#prompt").fill("Giải thích việc tìm kiếm tiếng Việt của tài liệu kiểm thử?");
  await page2.locator("#send").click();
  await page2.locator(".message.assistant").last().filter({hasText:/Phản hồi kiểm thử trong Chromium/}).waitFor();
  await page2.getByText("FIXTURE:P-1").first().waitFor();
  assert.ok(evidence.modelCalls.some(call=>call.messages[0].content.includes("[FIXTURE:P-1]")));
  evidence.cases.push("auto mode cites synthetic local passage and invokes local mock model");

  assert.deepEqual(evidence.externalRequests,[], "unexpected external browser request");
  evidence.cases.push("all browser HTTP requests stayed on 127.0.0.1:8000");

  const screenshot=process.env.LASTSIGNAL_BROWSER_SCREENSHOT;
  if(screenshot)await page2.screenshot({path:screenshot,fullPage:true});
  await ctx2.close();
  console.log("PASS Chromium browser E2E (FAKE MODEL; synthetic-only corpus)");
  for(const c of evidence.cases)console.log("PASS:",c);
} finally {
  await browser?.close().catch(()=>{});
  await stopBridge();
  await new Promise(r=>localModel.close(r));
  await rm(ephemeral,{recursive:true,force:true});
}

