#!/usr/bin/env python3
"""Local-only RAG bridge for LastSignal Android/Termux prototype.

Serves android/web/index.html and proxies a question to a local llama-server on
127.0.0.1:8080 with retrieved knowledge cards. No external network requests.
Not certified survival guidance. Works on standard-library Python.
"""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
from urllib.parse import parse_qs, unquote, urlsplit
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from knowledge.retriever import BM25Retriever, read_cards  # noqa: E402
from knowledge.document_library import DocumentLibrary  # noqa: E402
from android.safety_gate import maybe_guard  # noqa: E402

KNOWLEDGE = BM25Retriever(read_cards(ROOT / "knowledge/v1/facts.jsonl"))
# Approved source pack is intentionally empty until rights and source review pass.
# Any malformed/incomplete pack makes startup fail closed, not silently degrade.
# A local reviewed-corpus directory avoids copying licensed texts into Git.
# This override is explicit: it never downloads content or bypasses review gates.
APPROVED_DIR = Path(
    os.environ.get("LASTSIGNAL_APPROVED_CORPUS_DIR", str(ROOT / "knowledge/approved"))
).expanduser()
LIBRARY = DocumentLibrary.load(APPROVED_DIR)


def read_link_catalog(path: Path) -> list[dict]:
    """Metadata only. Candidate links never become model context or originals."""
    if not path.is_file():
        return []
    rows = []
    seen = set()
    fields = {"id", "topic", "topic_title_vi", "publisher", "title", "source_url",
              "publisher_policy_url", "observed_page_date", "checked_on", "access_evidence",
              "rights_basis", "rights_review", "permissible_offline_copy", "source_fact_review",
              "publisher_region", "source_language", "applicability_review"}
    regions = {"www.cdc.gov": "US", "www.weather.gov": "US", "www.gps.gov": "US",
               "www.ready.gov": "US", "www.redcross.org": "US", "getready.govt.nz": "NZ",
               "support.google.com": "PRODUCT"}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        if set(item) != fields or item["id"] in seen:
            raise ValueError("Invalid/duplicate link catalog metadata")
        if (item["rights_review"] != "LINK_ONLY_PENDING_REVIEW" or
                item["permissible_offline_copy"] is not False or
                item["source_fact_review"] != "NOT_INDEPENDENTLY_REVIEWED" or
                item["applicability_review"] != "NOT_REVIEWED" or
                item["access_evidence"] not in {"DIRECT_OPEN", "DIRECT_403", "INDEX_ONLY_DIRECT_403"}):
            raise ValueError("Link candidates may not claim approval")
        if (item["source_language"] not in {"vi", "en", "und"} or
                (item["access_evidence"] != "DIRECT_OPEN" and item["source_language"] != "und")):
            raise ValueError("Unverified source language")
        for key in ("source_url", "publisher_policy_url"):
            if item[key] is None and key == "publisher_policy_url":
                continue
            parsed = urlsplit(item[key])
            if parsed.scheme != "https" or parsed.hostname not in regions or parsed.username or parsed.password:
                raise ValueError("Invalid official catalog link")
            if key == "source_url" and regions[parsed.hostname] != item["publisher_region"]:
                raise ValueError("Publisher region does not match source metadata")
        rows.append(item)
        seen.add(item["id"])
    return sorted(rows, key=lambda x: (x["topic"], x["id"]))


LINK_CATALOG = read_link_catalog(ROOT / "knowledge/sources/source_review_v1.jsonl")
HTML = (ROOT / "android/web/index.html").read_bytes()
CALCULATOR_HTML = (ROOT / "android/web/calculator.html").read_bytes()
CALCULATOR_JS = (ROOT / "android/web/calculator.mjs").read_bytes()
PORT = 8000
API_URL = "http://127.0.0.1:8080/v1/chat/completions"
MODEL_ALIAS = "lastsignal-qwen3-0.6b"
SYSTEM = (
    "Bạn là LastSignal, trợ lý AI offline thử nghiệm. Trả lời ngắn, rõ bằng tiếng Việt. "
    "Với câu hỏi thông thường, hãy tự tính toán hoặc trả lời bằng kiến thức của mình. "
    "Nếu thiếu dữ kiện, hãy hỏi lại hoặc nói không chắc. Không bịa dữ liệu hiện tại, "
    "khả năng gọi cứu hộ hay nguồn tài liệu. Với nước, thức ăn, thuốc, điện và khí độc, "
    "không khẳng định an toàn chắc chắn; nêu giới hạn. Không thay thế cứu hộ hoặc tư vấn y tế."
)


VALID_MODES = frozenset(("ai_only", "auto", "library"))


def select_mode(value: str) -> str:
    if not isinstance(value, str) or value not in VALID_MODES:
        raise ValueError("Invalid chat mode")
    return value


def source_cards(knowledge: list[dict]) -> list[dict]:
    return [{"id": card["id"], "url": card["reference_url"],
             "claim": card["claim"], "source_type": "draft_ai_card",
             "review_status": "unreviewed"} for card in knowledge]


def library_catalog(knowledge: list[dict]) -> list[dict]:
    """Return offline card excerpts; remote URLs are only provenance links."""
    return [
        {"id": card["id"], "category": card.get("category", ""),
         "claim": card["claim"], "source_url": card["reference_url"],
         "review_status": card.get("status", "unreviewed")}
        for card in sorted(knowledge, key=lambda x: x["id"])
    ]




def original_passage_sources(passages: list[dict]) -> list[dict]:
    return [
        {
            "id": p["passage_id"], "document_id": p["document_id"],
            "title": p["title"], "publisher": p["publisher"],
            "section": p["section"], "url": p["url"],
            "source_type": "original_offline_passage",
            "review_status": p["review_status"],
            "claim": p["text"],
            "language": p["language"], "publisher_region": p["publisher_region"],
            "applicability_kind": p["applicability_kind"],
            "applicability_regions": p["applicability_regions"],
            "scope_note": p["scope_note"], "context_use": p["context_use"],
        } for p in passages
    ]


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status: int, data: dict):
        out = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(HTML)))
            self.end_headers()
            self.wfile.write(HTML)
        elif self.path in ("/calculator", "/calculator.mjs"):
            data, content_type = (CALCULATOR_HTML, "text/html; charset=utf-8") if self.path == "/calculator" else (CALCULATOR_JS, "text/javascript; charset=utf-8")
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/health":
            self.send_json(200, {"bridge": "ok", "local_only": True,
                                 "knowledge_cards": len(KNOWLEDGE.cards),
                                 "approved_offline_documents": len(LIBRARY.catalog()),
                                 "approved_offline_passages": len(LIBRARY.passages)})
        elif self.path == "/model/status":
            # Only consult the local model process; no network or cloud backend.
            try:
                with urllib.request.urlopen(
                    "http://127.0.0.1:8080/health", timeout=2
                ) as response:
                    ready = response.status == 200
            except (urllib.error.URLError, TimeoutError, ValueError, OSError):
                ready = False
            self.send_json(200, {"local_only": True,
                                 "model_ready": ready,
                                 "model_alias": MODEL_ALIAS})
        elif self.path == "/library/documents":
            self.send_json(200, {
                "local_only": True, "library_only": True,
                "source_type": "original_offline_passage",
                "documents": LIBRARY.catalog(),
                "count": len(LIBRARY.catalog()),
                "disclaimer": (
                    "Chỉ những tài liệu có bằng chứng quyền sử dụng và kiểm tra "
                    "nội dung mới được nạp; không có tài liệu nếu chưa được duyệt."
                ),
            })
        elif self.path == "/library/source-catalog":
            self.send_json(200, {"local_only": True, "library_only": True,
                                 "source_type": "link_only_metadata", "sources": LINK_CATALOG,
                                 "count": len(LINK_CATALOG), "approved_originals": False,
                                 "disclaimer": "Chỉ danh mục liên kết; không chứa nội dung gốc offline."})
        elif self.path.startswith("/library/documents/"):
            # UI sends encodeURIComponent(document ID), including ':' in stable IDs.
            # Decode exactly once; DocumentLibrary matches only IDs in the corpus.
            document_id = unquote(self.path[len("/library/documents/"):])
            document = LIBRARY.get_document(document_id)
            if document is None:
                self.send_json(404, {"error": "Unknown approved offline document"})
            else:
                self.send_json(200, {"local_only": True, "library_only": True,
                                     "document": document})
        elif urlsplit(self.path).path == "/library/search":
            query = parse_qs(urlsplit(self.path).query).get("q", [""])[0]
            if len(query) > 500:
                self.send_json(400, {"error": "Offline query is too long"})
            else:
                matches = LIBRARY.search(query, limit=8)
                self.send_json(200, {
                    "local_only": True, "library_only": True,
                    "source_type": "original_offline_passage",
                    "matches": original_passage_sources(matches),
                    "count": len(matches),
                })
        elif self.path == "/library/cards":
            cards = library_catalog(KNOWLEDGE.cards)
            self.send_json(200, {
                "local_only": True, "library_only": True,
                "count": len(cards),
                "disclaimer": "Các thẻ là bản tóm tắt AI chưa được chuyên gia kiểm chứng.",
                "cards": cards,
            })
        elif self.path.startswith("/library/cards/"):
            card_id = self.path[len("/library/cards/"):]
            cards = library_catalog(KNOWLEDGE.cards)
            card = next((item for item in cards if item["id"] == card_id), None)
            if card is None:
                self.send_json(404, {"error": "Unknown library card"})
            else:
                self.send_json(200, {"local_only": True, "library_only": True,
                                     "card": card})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/chat":
            self.send_json(404, {"error": "Not found"})
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > 12000:
                self.send_json(413, {"error": "Request too large"})
                return
            payload = json.loads(self.rfile.read(n).decode("utf-8"))
            messages = payload.get("messages", [])
            if not isinstance(messages, list) or not 1 <= len(messages) <= 24:
                raise ValueError("Invalid conversation")
            sanitized = []
            for item in messages[-12:]:
                role = item.get("role")
                content = item.get("content")
                if role not in ("user", "assistant") or not isinstance(content, str) or len(content) > 1800:
                    raise ValueError("Invalid message")
                sanitized.append({"role": role, "content": content})
            if sanitized[-1]["role"] != "user":
                raise ValueError("Latest message must be user")
            mode = select_mode(payload.get("mode", "auto"))
            # Draft AI-authored cards are only browsable, NOT authoritative RAG.
            # Manual browsing and AI context have different approval gates.
            knowledge = (KNOWLEDGE.search(sanitized[-1]["content"], limit=3)
                         if mode == "library" else [])
            if mode == "library":
                message = (
                    "Thư viện hiện chưa có thẻ phù hợp với câu hỏi này."
                    if not knowledge else
                    "THẺ KIẾN THỨC OFFLINE (BẢN NHÁP CHƯA THẨM ĐỊNH):\n\n"
                    + "\n\n".join(
                        f"{idx}. [{card['id']}] {card['claim']}"
                        for idx, card in enumerate(knowledge, 1)
                    )
                )
                self.send_json(200, {"answer": message, "mode": mode,
                                     "local_only": True, "library_only": True,
                                     "sources": source_cards(knowledge)})
                return
            guarded = maybe_guard(sanitized[-1]["content"])
            if guarded is not None:
                self.send_json(200, {**guarded, "local_only": True,
                                     "mode": mode, "guard_override": True})
                return
            # Region-specific and manual-only material never enters model context.
            reviewed = (LIBRARY.search_context(sanitized[-1]["content"], limit=3)
                        if mode == "auto" else [])
            if reviewed:
                context = "\n".join(
                    f"[{p['passage_id']}] {p['title']} / {p['section']}: {p['text']}"
                    for p in reviewed
                )
                context = ("Đoạn tài liệu gốc có hồ sơ nguồn; chỉ dựa vào đoạn phù hợp và không tự tạo ID:\n"
                           + context)
            elif mode == "ai_only":
                context = ("Chế độ AI tự trả lời, không tra tài liệu. Hãy tự giải câu hỏi thông thường "
                           "bằng kiến thức hoặc phép tính; không cần tài liệu để làm phép tính.")
            else:
                context = (
                    "Chưa có đoạn tài liệu gốc đã kiểm chứng phù hợp. "
                    "Vẫn tự trả lời câu hỏi thông thường bằng kiến thức hoặc phép tính. "
                    "Không bịa nguồn và không bảo đảm lời khuyên nguy hiểm."
                )
            request_body = json.dumps({
                "model": MODEL_ALIAS,
                "messages": [{"role": "system", "content": SYSTEM + "\n\n" + context}] + sanitized,
                "max_tokens": 180,
                "temperature": 0,
                # Qwen3 thinking can consume the whole short answer budget.
                # Request the supported non-thinking chat template explicitly.
                "chat_template_kwargs": {"enable_thinking": False},
                "stream": False
            }, ensure_ascii=False).encode("utf-8")
            # The only outbound target is a loopback endpoint on the same phone.
            request = urllib.request.Request(API_URL, data=request_body,
                                             headers={"Content-Type": "application/json"},
                                             method="POST")
            with urllib.request.urlopen(request, timeout=120) as response:
                output = json.loads(response.read(512000).decode("utf-8"))
            answer = output.get("choices", [{}])[0].get("message", {}).get("content", "")
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("Local model returned an empty answer")
            self.send_json(200, {"answer": answer,
                                 "sources": original_passage_sources(reviewed),
                                 "sources_reviewed": bool(reviewed),
                                 "local_only": True, "mode": mode,
                                 "retrieval_used": bool(reviewed)})
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
        except (urllib.error.URLError, TimeoutError) as exc:
            self.send_json(502, {"error": "Local llama-server not available: " + str(exc)})
        except Exception as exc:
            self.send_json(500, {"error": "Local bridge failed: " + str(exc)})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()

